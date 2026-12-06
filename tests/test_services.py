from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import Unauthorized
from homeassistant.helpers import device_registry as dr
from pytest_homeassistant.common import MockConfigEntry, MockUser

from custom_components.violet_pool_controller.const import DOMAIN
from custom_components.violet_pool_controller.runtime_data import VioletRuntimeData
from custom_components.violet_pool_controller.services import (
    VioletServiceHandlers,
    VioletServiceManager,
    async_register_services,
)


@pytest.mark.asyncio
async def test_export_diagnostic_logs_failure(
    hass: HomeAssistant, device_registry: dr.DeviceRegistry
):
    """Test to reproduce the issue where device_id from registry is not found."""

    # 1. Setup Config Entry
    config_entry = MockConfigEntry(domain=DOMAIN, entry_id="config_entry_123")
    config_entry.add_to_hass(hass)

    # 2. Setup Device in Registry linked to Config Entry
    device = device_registry.async_get_or_create(
        config_entry_id=config_entry.entry_id,
        identifiers={(DOMAIN, "unique_device_id")},
        name="Test Device",
    )

    # 3. Mock Coordinator and attach to hass.data
    mock_coordinator = MagicMock()
    mock_coordinator.config_entry = config_entry
    # Setup mock device inside coordinator
    mock_coordinator.device = MagicMock()
    mock_coordinator.device.device_name = "Test Device"
    mock_coordinator.device.available = True
    mock_coordinator.device.controller_name = "Violet Pool Controller"
    mock_coordinator.device.api_url = "http://192.168.1.100"
    mock_coordinator.device.device_id = "1"
    mock_coordinator.device.firmware_version = "1.0.0"
    mock_coordinator.device.last_event_age = 10.0
    mock_coordinator.device.connection_latency = 50.0
    mock_coordinator.device.system_health = 100.0
    mock_coordinator.device._update_counter = 100
    mock_coordinator.device.consecutive_failures = 0

    config_entry.runtime_data = VioletRuntimeData(coordinator=mock_coordinator)

    # 4. Register Services
    await async_register_services(hass)

    # 5. Call Service with Device Registry ID
    # This is what the UI sends when you select a device.
    # With the fix, this should now succeed.

    response = await hass.services.async_call(
        DOMAIN,
        "export_diagnostic_logs",
        {"device_id": device.id},  # device.id is the registry ID
        blocking=True,
        return_response=True,
    )

    # Assert success
    assert response["success"] is True
    assert "lines_exported" in response


# Mock Config class to simulate real behavior (no .version attribute)
class RealConfig:
    def __init__(self):
        self.components = {"http", "websocket_api"}
        self.time_zone = "UTC"
        # Explicitly do NOT set version

    def path(self, *args):
        return "/config/home-assistant.log"


@pytest.mark.asyncio
async def test_reproduce_config_version_error(hass):
    # Setup hass with a restricted Config object
    real_config = RealConfig()
    hass.config = real_config

    # Mock manager
    manager = VioletServiceManager(hass)
    handlers = VioletServiceHandlers(manager)

    # Mock call data
    call = MagicMock()
    call.data = {"device_id": ["test_device"]}

    # Mock manager.get_coordinator_for_device to return a coordinator
    mock_coordinator = MagicMock()
    mock_coordinator.device.device_name = "Test Device"
    # ... set other attributes to avoid other errors
    mock_coordinator.device.controller_name = "Violet"
    mock_coordinator.device.api_url = "http://localhost"
    mock_coordinator.device.device_id = "1"
    mock_coordinator.device.available = True
    mock_coordinator.device.firmware_version = "1.0"
    mock_coordinator.device.last_event_age = 1
    mock_coordinator.device.connection_latency = 10
    mock_coordinator.device.system_health = 100
    mock_coordinator.device._update_counter = 1
    mock_coordinator.device.consecutive_failures = 0
    mock_coordinator.config_entry = MagicMock()
    mock_coordinator.config_entry.data = {}

    # Make get_coordinator_for_device awaitable
    async def get_coordinator(*args, **kwargs):
        return mock_coordinator

    manager.get_coordinator_for_device = MagicMock(side_effect=get_coordinator)

    # Execute
    result = await handlers.handle_export_diagnostic_logs(call)

    # Check if error message is in logs
    logs = result["logs"]
    # Error should be gone
    assert "Error retrieving system info" not in logs
    # HA Version should be present
    from homeassistant.const import __version__ as HA_VERSION

    assert f"Home Assistant: {HA_VERSION}" in logs


@pytest.mark.asyncio
async def test_no_hacs_version_display(hass):
    # Setup hass with a restricted Config object
    real_config = RealConfig()
    hass.config = real_config

    # Something left behind under the key the retired HACS integration used
    mock_hacs = MagicMock()
    mock_hacs.version = "1.2.3"
    hass.data["hacs"] = mock_hacs

    # Mock manager
    manager = VioletServiceManager(hass)
    handlers = VioletServiceHandlers(manager)

    # Mock call data
    call = MagicMock()
    call.data = {"device_id": ["test_device"]}

    # Mock manager.get_coordinator_for_device to return a coordinator
    mock_coordinator = MagicMock()
    mock_coordinator.device.device_name = "Test Device"
    mock_coordinator.device.controller_name = "Violet"
    mock_coordinator.device.api_url = "http://localhost"
    mock_coordinator.device.device_id = "1"
    mock_coordinator.device.available = True
    mock_coordinator.device.firmware_version = "1.0"
    mock_coordinator.device.last_event_age = 1
    mock_coordinator.device.connection_latency = 10
    mock_coordinator.device.system_health = 100
    mock_coordinator.device._update_counter = 1
    mock_coordinator.device.consecutive_failures = 0
    mock_coordinator.config_entry = MagicMock()
    mock_coordinator.config_entry.data = {}

    # Make get_coordinator_for_device awaitable
    async def get_coordinator(*args, **kwargs):
        return mock_coordinator

    manager.get_coordinator_for_device = MagicMock(side_effect=get_coordinator)

    # Execute
    result = await handlers.handle_export_diagnostic_logs(call)

    # The system info must not report HACS: the Marketplace that replaced it
    # keeps nothing under hass.data["hacs"], so such a line could only be
    # a leftover of a component that no longer exists.
    logs = result["logs"]
    assert "HACS" not in logs


@pytest.mark.asyncio
async def test_export_diagnostic_logs_uses_executor_for_file_io(hass):
    """Diagnostic log export should use the executor for file I/O."""
    manager = VioletServiceManager(hass)
    handlers = VioletServiceHandlers(manager)

    mock_coordinator = MagicMock()
    mock_coordinator.device.device_name = "Test Device"
    mock_coordinator.device.controller_name = "Violet"
    mock_coordinator.device.api_url = "http://localhost"
    mock_coordinator.device.device_id = "1"
    mock_coordinator.device.available = True
    mock_coordinator.device.firmware_version = "1.0"
    mock_coordinator.device.last_event_age = 1
    mock_coordinator.device.connection_latency = 10
    mock_coordinator.device.system_health = 100
    mock_coordinator.device._update_counter = 1
    mock_coordinator.device.consecutive_failures = 0
    mock_coordinator.config_entry = MagicMock()
    mock_coordinator.config_entry.data = {}

    async def get_coordinator(*args, **kwargs):
        return mock_coordinator

    manager.get_coordinator_for_device = MagicMock(side_effect=get_coordinator)

    executor_calls = []

    async def async_add_executor_job(func, *args):
        executor_calls.append(func.__name__)
        return func(*args)

    hass.async_add_executor_job = async_add_executor_job

    class RealConfig:
        def path(self, *args):
            return "/config/home-assistant.log"

    hass.config = RealConfig()

    call = MagicMock()
    call.data = {"device_id": ["test_device"], "save_to_file": False}

    result = await handlers.handle_export_diagnostic_logs(call)

    assert result["success"] is True
    assert "_read_recent_violet_log_lines" in executor_calls


async def test_services_are_removed_with_the_last_entry(hass: HomeAssistant) -> None:
    """The services and the manager belong to the integration, not to an entry.

    Leaving them registered after the last controller went away kept the
    SafetyGuard's armed timers running, and made a later reload skip
    registration entirely -- ``async_register_services`` returns early when it
    finds ``control_pump`` already there -- so the new manager was never wired
    up and the switch entities' safety gate reached a manager with no
    controllers.
    """
    from custom_components.violet_pool_controller.runtime_data import SERVICE_MANAGER_KEY
    from custom_components.violet_pool_controller.services import async_unload_services

    await async_register_services(hass)
    assert hass.services.has_service(DOMAIN, "control_pump")
    assert hass.data[DOMAIN][SERVICE_MANAGER_KEY] is not None

    await async_unload_services(hass)

    assert not hass.services.has_service(DOMAIN, "control_pump")
    assert not hass.services.has_service(DOMAIN, "get_connection_status")
    assert SERVICE_MANAGER_KEY not in hass.data.get(DOMAIN, {})

    # Registering again must build a fresh manager rather than bail out.
    await async_register_services(hass)
    assert hass.services.has_service(DOMAIN, "control_pump")
    assert hass.data[DOMAIN][SERVICE_MANAGER_KEY] is not None


# ---------------------------------------------------------------------------
# set_system_service is an admin-only service
# ---------------------------------------------------------------------------


async def _setup_system_service_target(
    hass: HomeAssistant, device_registry: dr.DeviceRegistry
) -> tuple[str, MagicMock]:
    """Register a controller device whose API calls are recorded.

    Returns the registry device id and the mocked coordinator, so a test can
    assert what reached the (faked) controller API.
    """
    config_entry = MockConfigEntry(domain=DOMAIN, entry_id="config_entry_admin")
    config_entry.add_to_hass(hass)

    device = device_registry.async_get_or_create(
        config_entry_id=config_entry.entry_id,
        identifiers={(DOMAIN, "admin_test_device")},
        name="Admin Test Device",
    )

    mock_coordinator = MagicMock()
    mock_coordinator.config_entry = config_entry
    mock_coordinator.device.api.set_system_service = AsyncMock(return_value=True)

    config_entry.runtime_data = VioletRuntimeData(coordinator=mock_coordinator)

    await async_register_services(hass)
    return device.id, mock_coordinator


async def test_set_system_service_rejects_non_admin_user(
    hass: HomeAssistant, device_registry: dr.DeviceRegistry
) -> None:
    """A non-admin user must not toggle SSH/FTP/tunnels on the controller.

    ``set_system_service`` changes the security posture of a device in the
    user's network, so it is registered through
    ``homeassistant.helpers.service.async_register_admin_service``. A
    non-admin user's call has to be rejected before it reaches the handler.
    """
    device_id, mock_coordinator = await _setup_system_service_target(hass, device_registry)

    user = MockUser().add_to_hass(hass)
    assert user.is_admin is False

    with pytest.raises(Unauthorized):
        await hass.services.async_call(
            DOMAIN,
            "set_system_service",
            {"device_id": device_id, "service": "ssh", "enabled": False},
            context=Context(user_id=user.id),
            blocking=True,
            return_response=True,
        )

    # The handler never ran, so nothing reached the controller.
    mock_coordinator.device.api.set_system_service.assert_not_awaited()


async def test_set_system_service_allows_admin_user(
    hass: HomeAssistant, device_registry: dr.DeviceRegistry
) -> None:
    """An administrator can still call the service and gets its response."""
    device_id, mock_coordinator = await _setup_system_service_target(hass, device_registry)

    admin = MockUser(is_owner=True).add_to_hass(hass)
    assert admin.is_admin is True

    response = await hass.services.async_call(
        DOMAIN,
        "set_system_service",
        {"device_id": device_id, "service": "support_tunnel", "enabled": True},
        context=Context(user_id=admin.id),
        blocking=True,
        return_response=True,
    )

    assert response == {
        "success": True,
        "service": "support_tunnel",
        "enabled": True,
        "updated_count": 1,
    }
    mock_coordinator.device.api.set_system_service.assert_awaited_once_with(
        "support_tunnel", enabled=True
    )
