"""Tests for the compatibility shims for names the HA floor lacks.

Home Assistant 2026.12 deprecated ``homeassistant.helpers.typing.UNDEFINED``
and ``UndefinedType`` in favour of ``Undefined`` (removal announced for HA
Core 2027.12), and introduced
``homeassistant.helpers.update_coordinator.UpdateFailedUnreachable``. The
minimum supported core, 2026.11, has neither. Both shims must resolve to
whichever name the installed core uses - without importing a deprecated
alias, which is what logs the warning on cores that have the replacement.
"""

import importlib

from homeassistant.helpers import typing as ha_typing
from homeassistant.helpers import update_coordinator as ha_coordinator
from homeassistant.helpers.entity import EntityDescription

import custom_components.violet_pool_controller.compat as compat


def test_shim_is_home_assistants_own_sentinel() -> None:
    """The shim must be HA's sentinel object, not a stand-in.

    Identity is what every consumer relies on: ``EntityDescription.name``
    defaults to this exact object, and ``Entity._name_internal`` returns it
    when no name resolves.
    """
    installed = getattr(ha_typing, "Undefined", None)
    if installed is None:  # HA Core 2026.11 and older
        installed = ha_typing.UNDEFINED
    assert compat.Undefined is installed


def test_shim_matches_entity_description_default() -> None:
    """A description without a name defaults to the shimmed sentinel."""
    assert EntityDescription(key="probe").name is compat.Undefined


def test_new_name_wins_when_the_core_has_it(monkeypatch) -> None:
    """HA Core 2026.12+ exports ``Undefined``; the shim must prefer it.

    Simulates such a core by adding the attribute to the installed typing
    module and re-importing the shim: the fallback must not run, so the
    deprecated ``UNDEFINED`` alias is never touched.
    """
    new_sentinel = object()
    monkeypatch.setattr(ha_typing, "Undefined", new_sentinel, raising=False)
    try:
        importlib.reload(compat)
        assert compat.Undefined is new_sentinel
    finally:
        monkeypatch.undo()
        importlib.reload(compat)

    # Restored to whatever sentinel the installed core actually uses.
    assert compat.Undefined is not new_sentinel


def test_unreachable_exception_is_home_assistants_own_class() -> None:
    """The shim must be the core's class, never a stand-in.

    On HA Core 2026.12 that is ``UpdateFailedUnreachable`` itself; on older
    cores the name does not exist and the shim must have fallen back to the
    plain ``UpdateFailed`` the integration raised all along.
    """
    installed = getattr(ha_coordinator, "UpdateFailedUnreachable", None)
    if installed is None:  # HA Core 2026.11 and older
        installed = ha_coordinator.UpdateFailed
    assert compat.UpdateFailedUnreachable is installed
    # Either way it must remain an UpdateFailed: the coordinator and the
    # tests catch that base class.
    assert issubclass(compat.UpdateFailedUnreachable, ha_coordinator.UpdateFailed)


def test_unreachable_exception_falls_back_on_an_old_core(monkeypatch) -> None:
    """Simulate a core without the class: the shim must become UpdateFailed.

    A 2026.11 core raises exactly what the integration raised before the
    class existed, so a fallback to anything but ``UpdateFailed`` itself
    would change behaviour on the supported floor.
    """
    monkeypatch.delattr(ha_coordinator, "UpdateFailedUnreachable", raising=False)
    try:
        importlib.reload(compat)
        assert compat.UpdateFailedUnreachable is ha_coordinator.UpdateFailed
    finally:
        monkeypatch.undo()
        importlib.reload(compat)

    # Restored to whatever class the installed core actually has.
    assert compat.UpdateFailedUnreachable is getattr(
        ha_coordinator, "UpdateFailedUnreachable", ha_coordinator.UpdateFailed
    )
