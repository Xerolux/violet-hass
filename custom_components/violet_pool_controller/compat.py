"""Resolve Home Assistant's "no name set" sentinel without deprecated aliases.

Home Assistant 2026.12 introduced ``homeassistant.helpers.typing.Undefined``
and deprecated the ``UNDEFINED`` and ``UndefinedType`` aliases this
integration used until then; both are scheduled for removal in HA Core
2027.12. The minimum supported release, 2026.11, predates the new name, so
the sentinel is resolved once at import time: the new name when the
installed core has it, the old one otherwise. On cores that have both they
spell the same object, and the deprecated aliases are only accessed on
cores old enough not to warn about them.

Annotations keep using ``UndefinedType``, imported under ``TYPE_CHECKING``
wherever it is needed: that import is invisible at runtime and is resolved
by static checkers against the minimum supported release.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from homeassistant.helpers import typing as ha_typing

if TYPE_CHECKING:
    # Static type of the sentinel on the minimum supported release. The cast
    # below quotes it, so this import is never executed at runtime.
    from homeassistant.helpers.typing import UndefinedType

# The sentinel used in ``is`` comparisons, e.g. against
# ``EntityDescription.name`` or the result of ``Entity._name_internal``.
# Absence must be detected with ``is None``: the 2026.12 sentinel is falsy,
# so a truthiness check would always take the fallback. The cast only pins
# the static type of the minimum supported release; at runtime the value is
# whatever the installed core resolves to.
Undefined = cast("UndefinedType", getattr(ha_typing, "Undefined", None))
if Undefined is None:  # HA Core 2026.11 and older
    Undefined = ha_typing.UNDEFINED

__all__ = ["Undefined"]
