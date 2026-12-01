# =============================================================================
# Violet Pool Controller – Home Assistant Custom Integration
# Copyright © 2026 Xerolux
# Developed and created by Xerolux
# https://github.com/Xerolux/violet-hass
# =============================================================================

"""Base entity class with performance optimizations for Violet Pool Controller."""

from __future__ import annotations

import asyncio
import logging
import re
from typing import TYPE_CHECKING, Any, cast

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import slugify

from .compat import Undefined
from .const import RELABELLED_ENTITY_IDS
from .device import VioletPoolDataUpdateCoordinator
from .device_hierarchy import build_device_info
from .state_constants import ON_STATES, get_state_definition

# CoordinatorEntity is generic in the type stubs but not subscriptable at runtime.
if TYPE_CHECKING:
    # Annotation-only import: resolved by static checkers against the minimum
    # supported release, where the sentinel type is still spelled
    # UndefinedType. Never imported at runtime, so it cannot trip the
    # deprecation warning HA Core 2026.12+ logs for that alias.
    from homeassistant.helpers.typing import UndefinedType

    _VioletCoordinatorEntity = CoordinatorEntity[VioletPoolDataUpdateCoordinator]
else:
    _VioletCoordinatorEntity = CoordinatorEntity

_LOGGER = logging.getLogger(__name__)

# =============================================================================
# SHARED UTILITY FUNCTIONS
# =============================================================================

# Boolean State Mapping (used by switches and other boolean entities)
# States per getReadings spec (Rev. 14-07-2024) and
# violet_poolcontroller_api.const_devices.DEVICE_STATE_MAPPING:
# 0 = Auto - Standby (off)
# 1 = Auto - Active/Scheduled (on)
# 2 = Auto - Priority OFF, blocked by control rule (off)
# 3 = Auto - Priority ON by emergency rule (on)
# 4 = Manual ON, forced (on)
# 5 = OFF by emergency rule (off)
# 6 = Manual OFF (off)
STATE_MAP = {
    0: False,  # Auto - Standby
    1: True,  # Auto - Active (Scheduled)
    2: False,  # Auto - Priority OFF (Rule Blocked)
    3: True,  # Auto - Priority ON (Emergency Rule)
    4: True,  # Manual ON (Forced)
    5: False,  # Rule OFF (Emergency Rule)
    6: False,  # Manual OFF
}

# PVSURPLUS does not use the 0-6 output state scheme:
# 0 = off, 1 = on (digital input), 2 = on (HTTP request)
PV_SURPLUS_STATE_MAP = {0: False, 1: True, 2: True}


# Pre-compiled numeric pattern for performance
NUMERIC_PATTERN = re.compile(r"^-?\d+$")

# Pre-compiled patterns for performance
TRUE_PATTERN = re.compile(r"^(TRUE|ON|1|YES|ACTIVE|ENABLED)$")
FALSE_PATTERN = re.compile(r"^(FALSE|OFF|0|NO|INACTIVE|DISABLED)$")


def convert_to_int(value: Any) -> int | None:
    """
    Convert value to integer if possible.

    Args:
        value: Value to convert.

    Returns:
        Integer value or None if conversion fails.
    """
    # Fast path for common cases
    if isinstance(value, int):
        return value
    if isinstance(value, str) and NUMERIC_PATTERN.match(value.strip()):
        return int(value.strip())

    # Fallback for complex cases
    try:
        if isinstance(value, (int, float)):
            return int(value)
        return int(float(value)) if "." in str(value) else int(value)
    except (ValueError, TypeError):
        return None


def parse_composite_state(raw_state: str) -> tuple[str, str]:
    """Parse composite state strings from the Violet controller.

    Handles formats like "3|PUMP_ANTI_FREEZE", "3|PUMP_ANTI_FREEZE|NEW_FLAG",
    plain integers, and plain strings.

    Returns:
        Tuple of (status_code, status_text).
    """
    if not raw_state:
        return "UNKNOWN", "UNKNOWN"

    parts = raw_state.split("|")
    status_code = parts[0].strip()
    status_text = parts[1].strip() if len(parts) > 1 else "UNKNOWN"

    return status_code, status_text


def get_state_attributes(state_code: int, german: bool = False) -> dict[str, str | int | bool]:
    """Generate extended state attributes for a given state code.

    Args:
        state_code: Numeric state code (0-6).
        german: Use German descriptions if True.

    Returns:
        Dictionary with state attributes.
    """
    definition = get_state_definition(state_code)
    if not definition:
        return {"state_code": state_code, "state_name": "Unknown"}

    return {
        "state_code": state_code,
        "state_name": definition.name_de if german else definition.name_en,
        "state_description": definition.description_de if german else definition.description_en,
        "is_active": definition.is_active,
        "priority_level": definition.priority_level,
        "control_source": definition.control_source,
    }


def interpret_state_as_bool(raw_state: Any, key: str = "") -> bool | None:
    """
    Interpret raw state value as boolean or None for unknown states.

    Args:
        raw_state: Raw state value from API.
        key: Entity key for logging.

    Returns:
        Boolean interpretation or None.
    """
    if raw_state is None:
        return None

    state_str = str(raw_state).upper().strip()
    if state_str in ("N/A", "NONE", "UNKNOWN", "NULL", "---", ""):
        return None

    # DOS_*_USE says whether a dosing channel is configured at all. It is a
    # flag, not one of the 0-6 output states, so STATE_MAP must not read a 2
    # as "blocked by a control rule". The dosing switch decides the same way
    # for its "dosing_configured" attribute.
    if key.startswith("DOS_") and key.endswith("_USE"):
        flag = convert_to_int(raw_state)
        return None if flag is None else flag != 0

    state_map = PV_SURPLUS_STATE_MAP if key == "PVSURPLUS" else STATE_MAP

    state_int = convert_to_int(raw_state)
    if state_int is not None:
        if state_int in state_map:
            return state_map[state_int]
        return state_int != 0

    if "|" in state_str:
        status_code, _status_text = parse_composite_state(state_str)
        state_int = convert_to_int(status_code)
        if state_int is not None:
            if state_int in state_map:
                return state_map[state_int]
            return state_int != 0

    # Fast boolean string checks using pre-compiled patterns
    if TRUE_PATTERN.match(state_str):
        return True
    if FALSE_PATTERN.match(state_str):
        return False

    # Fast numeric check
    if NUMERIC_PATTERN.match(state_str):
        return int(state_str) != 0

    # Unrecognized strings (e.g. "STOPPED", "MAINTENANCE") must not be
    # guessed as ON - report unknown instead
    return None


def parse_state_code(raw_state: Any) -> int | None:
    """Return the numeric state code of a raw controller value.

    Outputs report their state either as a plain code (``1``, ``"1"``) or as a
    composite string that appends the operational mode
    (``"3|PUMP_ANTI_FREEZE"``). Both describe the same 0-6 state, so the
    leading part is what callers need.

    Args:
        raw_state: Raw value as reported by the controller.

    Returns:
        The state code, or ``None`` when the value carries none. Values that
        are not numbers or strings (lists, dicts, ``None``) return ``None``
        instead of raising.
    """
    if isinstance(raw_state, bool):
        return int(raw_state)
    if isinstance(raw_state, (int, float)):
        return int(raw_state)
    if not isinstance(raw_state, str):
        return None

    leading = raw_state.split("|", 1)[0].strip()
    if not leading:
        return None
    return convert_to_int(leading)


def strip_redundant_device_prefix(
    name: Any, *device_names: str | None
) -> str | UndefinedType | None:
    """Strip repeated device/controller prefixes from an entity name.

    Home Assistant already prepends the device name when ``has_entity_name`` is
    true. If a controller-provided output label also starts with the same device
    name (for example ``Violet Pool Controller Beleuchtung``), the generated
    entity id becomes duplicated. Return only the entity-specific suffix.

    ``None`` and the "no name set" sentinel are passed through untouched. The
    sentinel is the default of ``EntityDescription.name``; stringifying it
    would name the entity after the sentinel (``UndefinedType._singleton`` on
    HA Core 2026.11) instead of letting Home Assistant fall back to the
    device name.
    """
    if name is None or name is Undefined:
        return name

    cleaned = str(name).strip()
    if not cleaned:
        return cleaned

    prefixes = {
        "Violet Pool Controller",
        "violet_pool_controller",
        "violet pool controller",
    }
    prefixes.update(str(device_name).strip() for device_name in device_names if device_name)

    changed = True
    while changed:
        changed = False
        for prefix in sorted(prefixes, key=len, reverse=True):
            if not prefix:
                continue
            pattern = rf"^{re.escape(prefix)}(?:[\s_\-:•]+)+"
            stripped = re.sub(pattern, "", cleaned, count=1, flags=re.IGNORECASE).strip()
            if stripped and stripped != cleaned:
                cleaned = stripped
                changed = True
                break

    return cleaned


# =============================================================================
# BASE ENTITY CLASS
# =============================================================================


class VioletPoolControllerEntity(_VioletCoordinatorEntity):
    """Base entity class for all Violet Pool Controller entities."""

    coordinator: VioletPoolDataUpdateCoordinator

    def __init__(
        self,
        coordinator: VioletPoolDataUpdateCoordinator,
        config_entry: ConfigEntry,
        entity_description,
    ) -> None:
        """
        Initialize entity with intelligent caching.

        Args:
            coordinator: The update coordinator.
            config_entry: The config entry.
            entity_description: The entity description.
        """
        super().__init__(coordinator)

        self.config_entry = config_entry
        self.entity_description = entity_description

        # Entity attributes
        self._attr_has_entity_name = True
        translation_key = getattr(entity_description, "translation_key", None)
        sanitized_name = strip_redundant_device_prefix(
            getattr(entity_description, "name", None),
            getattr(coordinator.device, "device_name", None),
            getattr(coordinator.device, "controller_name", None),
        )
        # The sentinel means the description carries no name. Leaving
        # _attr_name unset then lets Home Assistant resolve the name normally
        # (translation, device class, device name) instead of pinning it to
        # the sentinel.
        if sanitized_name is Undefined:
            if translation_key:
                self._attr_translation_key = translation_key
        elif translation_key:
            self._attr_translation_key = translation_key
            if sanitized_name != getattr(entity_description, "name", None):
                self._attr_name = sanitized_name
        else:
            self._attr_name = sanitized_name

        self._attr_unique_id = f"{config_entry.entry_id}_{entity_description.key}"
        self._attr_device_info = cast(DeviceInfo, coordinator.device.device_info)
        # Replaced with the sub-device in add_to_platform_start(), where hass is
        # available; the controller device is the correct fallback until then.

        _LOGGER.debug(
            "Entity initialized: %s (Key: %s, ID: %s)",
            entity_description.name or entity_description.translation_key,
            entity_description.key,
            self._attr_unique_id,
        )

    @callback
    def add_to_platform_start(self, hass, platform, parallel_updates) -> None:
        """Attach the entity to its sub-device and pin its entity id.

        Runs before Home Assistant reads ``device_info`` and before it derives
        the entity id, which is the only point where both the platform domain
        and ``hass`` are available.

        Two things happen here:

        * The entity is moved onto the sub-device that matches its key, so the
          device page groups a few hundred values into functional blocks.
        * The entity id is pinned to the *controller* name. Home Assistant
          composes entity ids from the owning device, so grouping alone would
          rename new entities to ``sensor.filter_pump_pump_runtime``. Pinning
          keeps them at ``sensor.violet_pool_controller_pump_runtime`` on every
          installation, which is what shared dashboards reference. Existing
          entities are unaffected either way — the registry keeps their id.
        """
        super().add_to_platform_start(hass, platform, parallel_updates)

        try:
            self._attr_device_info = build_device_info(
                hass,
                self.config_entry,
                self.coordinator,
                self.entity_description.key,
            )
        except Exception:  # noqa: BLE001 - grouping must never break setup
            _LOGGER.exception(
                "Could not resolve the sub-device for %s; using the controller device",
                self.entity_description.key,
            )

        try:
            self._rename_relabelled_entity(hass, platform)
        except Exception:  # noqa: BLE001 - a stale id must never break setup
            _LOGGER.exception(
                "Could not rename the entity id for %s; keeping the existing one",
                self.entity_description.key,
            )

        if self.entity_id is None:
            self.entity_id = self._pinned_entity_id(platform)

    @callback
    def _rename_relabelled_entity(self, hass, platform) -> None:
        """Move an entity id that still spells out a label we corrected.

        Home Assistant derives an entity id once and never rewrites it, so an
        installation that registered these entities before their label was
        fixed keeps an id naming something the value is not. Only the keys in
        ``RELABELLED_ENTITY_IDS`` are considered, and only while their id still
        contains the wrong word - an entity the user renamed themselves is left
        alone, as is one that already sits at the corrected id.
        """
        wrong_words = RELABELLED_ENTITY_IDS.get(self.entity_description.key)
        if not wrong_words or not self._attr_unique_id:
            return

        registry = er.async_get(hass)
        current = registry.async_get_entity_id(
            platform.domain, platform.platform_name, self._attr_unique_id
        )
        if current is None:
            # Never registered: this is a first run, so the id is built from
            # the corrected name anyway.
            return

        object_id = current.partition(".")[2]
        if not any(word in object_id for word in wrong_words):
            return

        target = self._pinned_entity_id(platform)
        if not target or target == current or registry.async_get(target) is not None:
            return

        registry.async_update_entity(current, new_entity_id=target)
        _LOGGER.warning(
            "Renamed %s to %s because the old entity id named the value wrongly. "
            "Dashboards and automations referencing the old id need updating",
            current,
            target,
        )

    def _pinned_entity_id(self, platform) -> str | None:
        """Return the controller-based entity id, or None to let HA decide."""
        object_name = self.suggested_object_id
        if not object_name:
            return None

        controller_name = getattr(self.coordinator.device, "controller_name", None)
        if not controller_name:
            return None

        return f"{platform.domain}.{slugify(f'{controller_name} {object_name}')}"

    @property
    def suggested_object_id(self) -> str | None:
        """Return an English, language-independent suggestion for the entity_id.

        Home Assistant derives the entity_id from the *translated* entity name
        for every language listed in ``NATIVE_ENTITY_IDS`` (German among them).
        A German installation therefore ends up with
        ``sensor.violet_pool_controller_wassertemperatur`` while an English one
        gets ``sensor.violet_pool_controller_water_temperature`` — for the very
        same entity. That makes every shared dashboard, blueprint and automation
        snippet language-specific.

        Deriving the object id from the English name instead keeps entity_ids
        identical on all installations. The displayed name is unaffected and
        stays translated, and existing entities keep their registered
        entity_id — only newly created entities are affected.

        Home Assistant prefixes the returned value with the device name, so the
        ``violet_pool_controller_`` prefix is preserved either way.
        """
        # Home Assistant 2026.x exposes the platform translations via
        # ``platform_data``; older releases use ``platform``.
        platform_data = getattr(self, "platform_data", None) or getattr(self, "platform", None)
        translations = getattr(platform_data, "default_language_platform_translations", None)

        if translations is None:
            # Entity not added to a platform yet, or a Home Assistant release
            # without default-language translations: use the English name from
            # the entity description.
            return self._english_fallback_object_id()

        try:
            name = self._name_internal(self._object_id_device_class_name, translations)
        except AttributeError:  # pragma: no cover - defensive across HA versions
            return self._english_fallback_object_id()

        return None if name is Undefined else name

    def _english_fallback_object_id(self) -> str | None:
        """Return the untranslated name defined in the entity description.

        The "no name set" sentinel means the entity has no name of its own,
        so it maps to ``None`` rather than being stringified into the object
        id.
        """
        name = getattr(self, "_attr_name", None) or getattr(self.entity_description, "name", None)
        return None if name is Undefined else name

    @property
    def device(self) -> Any:
        """Return device instance."""
        return self.coordinator.device

    @property
    def available(self) -> bool:
        """
        Return whether entity is available.

        Entity is available if:
            - The last coordinator update was successful AND
            - The device itself is available.

        Returns:
            True if available, False otherwise.
        """
        return bool(self.coordinator.last_update_success and self.device.available)

    def get_value(self, key: str, default: Any = None) -> Any:
        """
        Get value directly from coordinator data.

        Always reads fresh data from the coordinator to ensure entities
        reflect the latest controller state without caching delays.

        Args:
            key: The data key.
            default: Default value if key does not exist.

        Returns:
            The value or default.
        """
        if not self.coordinator.data:
            return default
        return self.coordinator.data.get(key, default)

    def get_float_value(self, key: str, default: Any = None) -> float | None:
        """
        Get float value from coordinator data.

        Args:
            key: The data key.
            default: Default value if key does not exist or conversion fails.

        Returns:
            Float value or None.
        """
        value = self.get_value(key, default)

        if value is None:
            return float(default) if default is not None else None

        try:
            return float(value)
        except (ValueError, TypeError):
            _LOGGER.debug("Float conversion failed for key '%s': %s", key, value)
            return float(default) if default is not None else None

    def get_state_code(self, key: str) -> int | None:
        """
        Get the numeric state code (0-6) reported for a controller key.

        Composite values such as ``"3|PUMP_ANTI_FREEZE"`` carry the state code
        in their leading part; plain values such as ``"1"`` are the code
        itself. Both forms resolve to the same integer here.

        Args:
            key: The data key.

        Returns:
            The state code, or None when the key is missing or carries no code.
        """
        return parse_state_code(self.get_value(key))

    def get_str_value(self, key: str, default: str | None = None) -> str | None:
        """
        Get string value from coordinator data.

        Args:
            key: The data key.
            default: Default value if key does not exist.

        Returns:
            String value or None.
        """
        value = self.get_value(key, default)

        if value is None:
            return None
        return str(value)

    def get_int_value(self, key: str, default: int | None = None) -> int | None:
        """
        Get integer value from coordinator data.

        Args:
            key: The data key.
            default: Default value if key does not exist or conversion fails.

        Returns:
            Integer value or None.
        """
        value = self.get_value(key, default)
        return convert_to_int(value) if value is not None else default

    def get_active_pump_speed(self) -> int | None:
        """
        Return the pump speed level (0-3) whose output is currently on.

        ``PUMP_RPM_n`` carries a state code, not an RPM value: codes 2, 5 and 6
        all mean the output is off. Treating "greater than zero" as running
        reported a speed for a pump that was blocked or manually switched off.

        Returns:
            The active level, or None when no speed output reports an on state.
        """
        for level in range(4):
            code = self.get_state_code(f"PUMP_RPM_{level}")
            if code is not None and code in ON_STATES:
                return level
        return None

    async def _request_coordinator_refresh(
        self, delay: float = 2.0, log_context: str | None = None
    ) -> bool:
        """
        Request a delayed coordinator refresh with error handling.

        This is a shared utility method for entities that need to refresh
        coordinator data after state changes.  It handles the delay, refresh,
        and error logging consistently.

        The refresh uses ``async_refresh`` (direct) rather than
        ``async_request_refresh`` (debounced): the debouncer batches requests
        for up to ``REQUEST_REFRESH_DEFAULT_COOLDOWN`` (10 s), which would
        delay the confirmation of a just-sent command by up to that cooldown.

        Args:
            delay: Delay in seconds before requesting refresh (default 2.0)
            log_context: Optional context string for logging (e.g., entity name)

        Returns:
            True if refresh was successful, False otherwise.

        ✅ SHARED CODE: Reduces duplication across switch, climate, and select entities.
        """
        try:
            await asyncio.sleep(delay)
            await self.coordinator.async_refresh()
            return bool(self.coordinator.last_update_success)
        except asyncio.CancelledError:
            raise  # Never swallow CancelledError - propagate task cancellation
        except Exception as err:
            if log_context:
                _LOGGER.debug("Delayed refresh error for %s: %s", log_context, err)
            else:
                _LOGGER.debug("Delayed refresh error: %s", err)
            return False

    def _handle_refresh_error(self, task: asyncio.Task) -> None:
        """
        Handle errors in async refresh tasks.

        Safe to use as a done callback for asyncio.Task. Logs exceptions
        but does not re-raise, allowing task cleanup without propagating errors.

        Args:
            task: The completed/failed task.
        """
        try:
            if not task.cancelled():
                exc = task.exception()
                if exc is not None:
                    _LOGGER.debug(
                        "Refresh task failed (%s): %s",
                        getattr(self, "entity_id", "unknown") or "unknown",
                        exc,
                    )
        except (asyncio.CancelledError, asyncio.InvalidStateError):
            pass  # Normal during HA reload, no logging needed
