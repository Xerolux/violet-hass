"""Resolve Home Assistant names the supported floor does not have yet.

Two transitions live here, both from after Home Assistant 2026.11, the
minimum this integration supports:

- ``homeassistant.helpers.typing.Undefined``, introduced in HA Core 2026.12
  together with the deprecation of the ``UNDEFINED`` and ``UndefinedType``
  aliases this integration used until then (removal announced for HA Core
  2027.12). The sentinel is resolved once at import time: the new name when
  the installed core has it, the old one otherwise. On cores that have both
  they spell the same object, and the deprecated aliases are only accessed
  on cores old enough not to warn about them.

- ``homeassistant.helpers.update_coordinator.UpdateFailedUnreachable``,
  introduced in HA Core 2026.12 for polls that fail because the device or
  service cannot be reached; the coordinator logs that subclass at info
  instead of error level. On cores without it the name resolves to plain
  ``UpdateFailed``, which is what the integration raised all along, so the
  fallback changes nothing on the floor.

Annotations keep using ``UndefinedType``, imported under ``TYPE_CHECKING``
wherever it is needed: that import is invisible at runtime and resolves to
whatever the checked release calls the type of the sentinel.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, cast

from homeassistant.helpers import typing as ha_typing
from homeassistant.helpers import update_coordinator as ha_coordinator

if TYPE_CHECKING:
    # Static type of the sentinel: the enum on HA Core 2026.11, an alias of
    # the sentinel on 2026.12. The cast below quotes it, so this import is
    # never executed at runtime.
    from homeassistant.helpers.typing import UndefinedType

# The sentinel used in ``is`` comparisons, e.g. against
# ``EntityDescription.name`` or the result of ``Entity._name_internal``.
# Both names are read with ``getattr`` into an untyped interim. On HA Core
# 2026.12 the sentinel and its alias are final to the type checker, and a
# checker treats a variable they are assigned to as final too - which it then
# rejects at the second assignment. ``None`` is the getattr default, so it
# marks the name the installed core lacks; the sentinel is a unique object
# that is never ``None``, so the marker cannot be mistaken for it. The cast
# only pins the static type; at runtime the value is whatever the installed
# core resolves to.
_resolved: Any = getattr(ha_typing, "Undefined", None)
if _resolved is None:  # HA Core 2026.11 and older
    _resolved = getattr(ha_typing, "UNDEFINED")
Undefined = cast("UndefinedType", _resolved)

# What a poll that cannot reach the controller raises. On HA Core 2026.11
# the class does not exist; raising UpdateFailed is exactly what the
# integration did before, so that is the fallback.
UpdateFailedUnreachable = getattr(
    ha_coordinator, "UpdateFailedUnreachable", ha_coordinator.UpdateFailed
)

__all__ = ["Undefined", "UpdateFailedUnreachable"]
