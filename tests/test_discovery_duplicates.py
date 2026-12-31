"""A controller that is already set up must not be offered again.

Reported on the forum: even with the current version installed,
Home Assistant keeps discovering "new" Violet Pool Controllers and offering to
set them up again.

The config flow aborts a zeroconf discovery through
``_abort_if_unique_id_configured()`` and ``_host_already_configured()``.
These checks handle:
- missing or legacy unique_ids
- url schemes (http://, https://) and ports
- hostnames vs IP addresses
- ZeroconfServiceInfo objects with hostname, name, and ip_addresses

A third guard aborts a discovery flow that kept waiting while its controller
was set up by hand: Home Assistant starts no second flow for a service while
one is still in progress, so a flow waiting at ``zeroconf_confirm`` never
reaches the checks above once the entry exists.
"""

from __future__ import annotations

import ipaddress
from collections.abc import Awaitable
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo
from pytest_homeassistant.common import MockConfigEntry

import custom_components.violet_pool_controller as integration
from custom_components.violet_pool_controller import (
    _backfill_unique_id,
    _dismiss_stale_discoveries,
    async_setup_entry,
)
from custom_components.violet_pool_controller.config_flow import ConfigFlow
from custom_components.violet_pool_controller.const import (
    CONF_API_URL,
    CONF_DEVICE_ID,
    DOMAIN,
)


def _entry(data: dict, unique_id: str | None = None) -> MagicMock:
    """A config entry stub carrying just what the code under test reads."""
    entry = MagicMock()
    entry.data = data
    entry.unique_id = unique_id
    return entry


class TestBackfillUniqueId:
    """Entries without a unique id are what discovery could not match."""

    def test_an_entry_without_one_gets_it(self) -> None:
        hass = MagicMock()
        entry = _entry({CONF_API_URL: "192.168.1.50", CONF_DEVICE_ID: 1})

        _backfill_unique_id(hass, entry)

        hass.config_entries.async_update_entry.assert_called_once_with(
            entry, unique_id="192.168.1.50-1"
        )

    def test_an_entry_with_url_gets_normalized_id(self) -> None:
        hass = MagicMock()
        entry = _entry({CONF_API_URL: "http://192.168.1.50:80", CONF_DEVICE_ID: 1})

        _backfill_unique_id(hass, entry)

        hass.config_entries.async_update_entry.assert_called_once_with(
            entry, unique_id="192.168.1.50-1"
        )

    def test_an_entry_that_has_one_is_left_alone(self) -> None:
        hass = MagicMock()
        entry = _entry({CONF_API_URL: "192.168.1.50"}, unique_id="192.168.1.50-1")

        _backfill_unique_id(hass, entry)

        hass.config_entries.async_update_entry.assert_not_called()

    def test_the_device_id_is_part_of_it(self) -> None:
        """Two controllers on one host differ only by device id."""
        hass = MagicMock()

        _backfill_unique_id(hass, _entry({CONF_API_URL: "192.168.1.50", CONF_DEVICE_ID: 2}))

        hass.config_entries.async_update_entry.assert_called_once()
        assert hass.config_entries.async_update_entry.call_args.kwargs["unique_id"] == (
            "192.168.1.50-2"
        )

    def test_the_legacy_host_key_is_understood(self) -> None:
        """Entries predating the current key store the address under `base_ip`."""
        hass = MagicMock()

        _backfill_unique_id(hass, _entry({"base_ip": "10.0.0.5"}))

        assert hass.config_entries.async_update_entry.call_args.kwargs[
            "unique_id"
        ] == "10.0.0.5-1"

    def test_an_entry_naming_no_host_is_skipped(self) -> None:
        """Nothing to build an id from - and it must not raise."""
        hass = MagicMock()

        _backfill_unique_id(hass, _entry({CONF_DEVICE_ID: 1}))

        hass.config_entries.async_update_entry.assert_not_called()

    def test_a_broken_device_id_falls_back_to_one(self) -> None:
        hass = MagicMock()

        _backfill_unique_id(hass, _entry({CONF_API_URL: "192.168.1.50", CONF_DEVICE_ID: "x"}))

        assert hass.config_entries.async_update_entry.call_args.kwargs["unique_id"] == (
            "192.168.1.50-1"
        )

    def test_an_id_another_entry_already_has_is_not_assigned(self) -> None:
        """Home Assistant 2027.1 removes an entry that shares a unique id.

        The discovery flow kept offering a controller whose entry had no unique
        id, so a second entry can exist for it - carrying exactly the id the
        backfill would build here.
        """
        hass = MagicMock()
        entry = _entry({CONF_API_URL: "192.168.1.50", CONF_DEVICE_ID: 1})
        entry.entry_id = "legacy"
        second = _entry({CONF_API_URL: "192.168.1.50"}, unique_id="192.168.1.50-1")
        second.entry_id = "discovered"
        hass.config_entries.async_entries.return_value = [second, entry]

        _backfill_unique_id(hass, entry)

        hass.config_entries.async_update_entry.assert_not_called()

    def test_another_entry_with_a_different_id_does_not_block(self) -> None:
        hass = MagicMock()
        entry = _entry({CONF_API_URL: "192.168.1.50", CONF_DEVICE_ID: 1})
        entry.entry_id = "legacy"
        other_controller = _entry({}, unique_id="192.168.1.51-1")
        other_controller.entry_id = "other"
        hass.config_entries.async_entries.return_value = [other_controller, entry]

        _backfill_unique_id(hass, entry)

        hass.config_entries.async_update_entry.assert_called_once_with(
            entry, unique_id="192.168.1.50-1"
        )

    def test_the_entry_itself_is_not_mistaken_for_a_collision(self) -> None:
        """It is part of the entry list too, so identity decides, not the id."""
        hass = MagicMock()
        entry = _entry({CONF_API_URL: "192.168.1.50"})
        hass.config_entries.async_entries.return_value = [entry]

        _backfill_unique_id(hass, entry)

        hass.config_entries.async_update_entry.assert_called_once()


class TestHostAlreadyConfigured:
    """The second guard: match on the host, whatever the unique id says."""

    def _flow(self, entries: list) -> ConfigFlow:
        flow = ConfigFlow()
        flow._async_current_entries = lambda: entries  # type: ignore[method-assign]
        return flow

    def test_a_configured_host_is_recognised(self) -> None:
        flow = self._flow([_entry({CONF_API_URL: "192.168.1.50"})])

        assert flow._host_already_configured("192.168.1.50")

    def test_recognised_with_http_prefix(self) -> None:
        flow = self._flow([_entry({CONF_API_URL: "http://192.168.1.50:80/"})])

        assert flow._host_already_configured("192.168.1.50")

    def test_recognised_even_without_a_unique_id(self) -> None:
        """This is the case the unique id check cannot see."""
        flow = self._flow([_entry({CONF_API_URL: "192.168.1.50"}, unique_id=None)])

        assert flow._host_already_configured("192.168.1.50")

    def test_recognised_through_the_legacy_key(self) -> None:
        flow = self._flow([_entry({"base_ip": "192.168.1.50"})])

        assert flow._host_already_configured("192.168.1.50")

    def test_surrounding_whitespace_does_not_hide_it(self) -> None:
        flow = self._flow([_entry({CONF_API_URL: " 192.168.1.50 "})])

        assert flow._host_already_configured("192.168.1.50")

    def test_hostname_matching(self) -> None:
        flow = self._flow([_entry({CONF_API_URL: "violet.local"})])

        assert flow._host_already_configured("violet.local")
        assert flow._host_already_configured("violet")

    def test_zeroconf_service_info_matching_by_ip(self) -> None:
        flow = self._flow([_entry({CONF_API_URL: "192.168.1.50"})])

        info = ZeroconfServiceInfo(
            ip_address=ipaddress.ip_address("192.168.1.50"),
            ip_addresses=[ipaddress.ip_address("192.168.1.50")],
            port=80,
            hostname="violet.local.",
            name="violet ._http._tcp.local.",
            type="_http._tcp.local.",
            properties={},
        )
        assert flow._host_already_configured(info)

    def test_zeroconf_service_info_matching_by_hostname(self) -> None:
        flow = self._flow([_entry({CONF_API_URL: "violet.local"})])

        info = ZeroconfServiceInfo(
            ip_address=ipaddress.ip_address("192.168.1.99"),  # DHCP IP changed
            ip_addresses=[ipaddress.ip_address("192.168.1.99")],
            port=80,
            hostname="violet.local.",
            name="violet ._http._tcp.local.",
            type="_http._tcp.local.",
            properties={},
        )
        assert flow._host_already_configured(info)

    def test_zeroconf_service_info_matching_by_service_name(self) -> None:
        flow = self._flow([_entry({CONF_API_URL: "violet"})])

        info = ZeroconfServiceInfo(
            ip_address=ipaddress.ip_address("192.168.1.99"),
            ip_addresses=[ipaddress.ip_address("192.168.1.99")],
            port=80,
            hostname="poolcontroller.local.",
            name="violet ._http._tcp.local.",
            type="_http._tcp.local.",
            properties={},
        )
        assert flow._host_already_configured(info)

    def test_a_different_host_is_still_offered(self) -> None:
        """A genuinely new controller must still be discoverable."""
        flow = self._flow([_entry({CONF_API_URL: "192.168.1.50"})])

        assert not flow._host_already_configured("192.168.1.51")

    def test_no_entries_at_all(self) -> None:
        assert not self._flow([])._host_already_configured("192.168.1.50")


def _discovery(ip: str) -> ZeroconfServiceInfo:
    """What Home Assistant hands the flow for a controller calling itself violet-2."""
    return ZeroconfServiceInfo(
        ip_address=ipaddress.ip_address(ip),
        ip_addresses=[ipaddress.ip_address(ip)],
        port=80,
        hostname="violet-2.local.",
        name="violet-2._http._tcp.local.",
        type="_http._tcp.local.",
        properties={},
    )


async def _pending_discovery(hass, discovery: ZeroconfServiceInfo) -> str:
    """Start a discovery before any entry exists, so that it waits for the user."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": config_entries.SOURCE_ZEROCONF},
        data=discovery,
    )
    assert result["type"] == FlowResultType.FORM
    assert result["step_id"] == "zeroconf_confirm"
    return result["flow_id"]


def _is_waiting(hass, flow_id: str) -> bool:
    return any(flow["flow_id"] == flow_id for flow in hass.config_entries.flow.async_progress())


def _configured(hass, host: str) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_API_URL: host, CONF_DEVICE_ID: 1})
    entry.add_to_hass(hass)
    return entry


class TestStaleDiscoveryFlows:
    """The third guard: waiting discoveries of controllers set up meanwhile."""

    async def test_the_waiting_discovery_is_dismissed(self, hass) -> None:
        """Reported on the forum: "violet-2._http._tcp.local" offered as a second controller."""
        flow_id = await _pending_discovery(hass, _discovery("192.168.1.50"))
        _configured(hass, "192.168.1.50")

        _dismiss_stale_discoveries(hass)

        assert not _is_waiting(hass, flow_id)

    async def test_one_for_another_controller_keeps_waiting(self, hass) -> None:
        """A genuinely new controller must still be offered."""
        flow_id = await _pending_discovery(hass, _discovery("192.168.1.51"))
        _configured(hass, "192.168.1.50")

        _dismiss_stale_discoveries(hass)

        assert _is_waiting(hass, flow_id)

    async def test_matched_by_hostname_when_the_address_differs(self, hass) -> None:
        flow_id = await _pending_discovery(hass, _discovery("192.168.1.99"))
        _configured(hass, "violet-2.local")

        _dismiss_stale_discoveries(hass)

        assert not _is_waiting(hass, flow_id)

    async def test_nothing_is_dismissed_without_an_entry(self, hass) -> None:
        flow_id = await _pending_discovery(hass, _discovery("192.168.1.50"))

        _dismiss_stale_discoveries(hass)

        assert _is_waiting(hass, flow_id)

    @pytest.mark.parametrize("controller_reachable", [True, False])
    async def test_setting_up_the_entry_runs_it(self, hass, controller_reachable) -> None:
        """The manual setup path ends here, so this is where the forum case is caught."""
        flow_id = await _pending_discovery(hass, _discovery("192.168.1.50"))
        entry = _configured(hass, "192.168.1.50")
        set_up_device: AsyncMock = AsyncMock(return_value=MagicMock())
        if not controller_reachable:
            set_up_device.side_effect = integration.ConfigEntryNotReady("offline")
        hass.config_entries.async_forward_entry_setups = AsyncMock()

        def _set_up() -> Awaitable[None]:
            return async_setup_entry(hass, entry)

        with (
            patch.object(integration, "async_setup_device", new=set_up_device),
            patch.object(integration, "VioletPoolAPI", autospec=True),
        ):
            if controller_reachable:
                await _set_up()
            else:
                # An unreachable controller must not keep the stale card alive
                with pytest.raises(integration.ConfigEntryNotReady):
                    await _set_up()

        assert not _is_waiting(hass, flow_id)
