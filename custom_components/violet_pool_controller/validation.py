"""Use Home Assistant's schema engine with matching static types.

Home Assistant 2026.9+ moved its schema validation to probatio, the successor
of voluptuous, and static checkers cannot see through the runtime alias it
keeps for backwards compatibility. The integration therefore imports probatio
directly; it is a direct Home Assistant dependency from 2026.11, the minimum
supported release, so the import is always satisfied.
"""

import probatio as vol

__all__ = ["vol"]
