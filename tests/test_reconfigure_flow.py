"""Tests for Violet Pool Controller reconfiguration flow (Gold Level)."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.violet_pool_controller.const import (
    CONF_API_URL,
    CONF_PASSWORD,
    CONF_USE_SSL,
    CONF_USERNAME,
)
from custom_components.violet_pool_controller.validation import vol


class TestReconfigureFlow:
    """Test the reconfiguration flow."""

    @pytest.fixture
    def mock_config_entry(self):
        """Create a mock config entry."""
        entry = MagicMock(spec=ConfigEntry)
        entry.entry_id = "test_entry_id"
        entry.data = {
            CONF_API_URL: "192.168.178.55",
            CONF_USE_SSL: True,
            "device_name": "Test Pool Controller",
            "controller_name": "Violet",
            CONF_USERNAME: "admin",
            CONF_PASSWORD: "password",
            "device_id": 1,
            "polling_interval": 10,
            "timeout_duration": 30,
            "retry_attempts": 3,
        }
        # Set by ConfigEntry.__init__, so a spec'd MagicMock does not have it;
        # Config flow helpers may inspect it.
        entry.update_listeners = []
        return entry

    @pytest.fixture
    def config_flow(self, hass: HomeAssistant):
        """Create a ConfigFlow instance for testing."""
        from custom_components.violet_pool_controller.config_flow import ConfigFlow

        flow = ConfigFlow()
        flow.hass = hass
        return flow

    @pytest.mark.asyncio
    async def test_async_step_reconfigure_show_form(
        self, hass: HomeAssistant, config_flow, mock_config_entry
    ):
        """Test that reconfigure step shows the form with current values."""
        # Mock the config entries to return our mock entry
        hass.config_entries.async_get_entry = MagicMock(return_value=mock_config_entry)

        # Set context for reconfigure
        config_flow.context = {"entry_id": mock_config_entry.entry_id}

        # Call reconfigure step
        result = await config_flow.async_step_reconfigure(user_input=None)

        # Verify form is shown
        assert result["type"] == FlowResultType.FORM
        assert result["step_id"] == "reconfigure"

        # Verify form has current values
        data_schema = result["data_schema"]
        assert data_schema is not None

    @pytest.mark.asyncio
    async def test_reconfigure_description_gets_controller_name(
        self, hass: HomeAssistant, config_flow, mock_config_entry
    ):
        """Regression: {controller_name} placeholder must be provided.

        The step description references {controller_name}; without the
        placeholder Home Assistant renders a formatjs MISSING_VALUE error
        instead of the text.
        """
        hass.config_entries.async_get_entry = MagicMock(return_value=mock_config_entry)
        config_flow.context = {"entry_id": mock_config_entry.entry_id}

        result = await config_flow.async_step_reconfigure(user_input=None)

        assert result["description_placeholders"]["controller_name"] == "Violet"

    @pytest.mark.asyncio
    async def test_async_step_reconfigure_with_valid_input(
        self, hass: HomeAssistant, config_flow, mock_config_entry
    ):
        """Test reconfigure with valid input updates the entry."""
        # Mock dependencies
        hass.config_entries.async_get_entry = MagicMock(return_value=mock_config_entry)
        hass.config_entries.async_update_entry = MagicMock()
        hass.config_entries.async_schedule_reload = MagicMock()

        # Mock API test to succeed
        with patch(
            "custom_components.violet_pool_controller.config_flow.VioletPoolAPI"
        ) as mock_api_class:
            mock_api = MagicMock()
            mock_api.get_readings = AsyncMock(return_value={"status": "ok"})
            mock_api_class.return_value = mock_api

            # Set context
            config_flow.context = {"entry_id": mock_config_entry.entry_id}

            # New configuration values
            user_input = {
                CONF_API_URL: "192.168.178.100",  # Changed IP
                CONF_USERNAME: "newuser",
                CONF_PASSWORD: "newpassword",
                CONF_USE_SSL: False,  # Changed to False
                "polling_interval": 20,  # Changed from 10
                "timeout_duration": 60,  # Changed from 30
                "retry_attempts": 5,  # Changed from 3
            }

            # Call reconfigure with input
            result = await config_flow.async_step_reconfigure_connection(user_input=user_input)

            # Verify entry was updated
            hass.config_entries.async_update_entry.assert_called_once()
            call_args = hass.config_entries.async_update_entry.call_args
            updated_data = call_args[1]["data"]

            # Verify new values
            assert updated_data[CONF_API_URL] == "192.168.178.100"
            assert updated_data[CONF_USE_SSL] is False
            assert updated_data["polling_interval"] == 20
            assert updated_data["timeout_duration"] == 60
            assert updated_data["retry_attempts"] == 5

            # The flow leaves reloading to the registered update listener.
            # This mocked entry has no listener, so the helper must not reload.
            hass.config_entries.async_schedule_reload.assert_not_called()

            # Verify flow is aborted with success
            assert result["type"] == FlowResultType.ABORT
            assert result["reason"] == "reconfigure_successful"

    @pytest.mark.asyncio
    async def test_async_step_reconfigure_invalid_ip(
        self, hass: HomeAssistant, config_flow, mock_config_entry
    ):
        """Test reconfigure with invalid IP address shows error."""
        hass.config_entries.async_get_entry = MagicMock(return_value=mock_config_entry)
        config_flow.context = {"entry_id": mock_config_entry.entry_id}

        # Invalid IP
        user_input = {
            CONF_API_URL: "invalid-ip-address",
            CONF_USE_SSL: True,
            "polling_interval": 10,
            "timeout_duration": 30,
            "retry_attempts": 3,
        }

        result = await config_flow.async_step_reconfigure_connection(user_input=user_input)

        # Verify form is shown with errors
        assert result["type"] == FlowResultType.FORM
        assert result["step_id"] == "reconfigure_connection"
        assert "errors" in result

        # Invalid host input should be mapped to the API URL field.
        # Must be the key strings.json defines, not a raw string.
        assert result["errors"] == {CONF_API_URL: "invalid_ip_address"}

    def test_build_unique_id_is_stable(self, config_flow):
        """Manual and zeroconf setup must share the same unique ID format."""
        assert config_flow._build_unique_id("192.168.178.55", 1) == "192.168.178.55-1"

    @pytest.mark.asyncio
    async def test_async_step_reconfigure_connection_fails(
        self, hass: HomeAssistant, config_flow, mock_config_entry
    ):
        """Test reconfigure when connection test fails."""
        hass.config_entries.async_get_entry = MagicMock(return_value=mock_config_entry)
        config_flow.context = {"entry_id": mock_config_entry.entry_id}

        # Mock API test to fail
        with patch(
            "custom_components.violet_pool_controller.config_flow.VioletPoolAPI"
        ) as mock_api_class:
            mock_api = MagicMock()
            mock_api.get_readings = AsyncMock(side_effect=Exception("Connection failed"))
            mock_api_class.return_value = mock_api

            # New values that won't connect
            user_input = {
                CONF_API_URL: "192.168.178.999",  # Non-existent IP
                CONF_USE_SSL: True,
                "polling_interval": 10,
                "timeout_duration": 30,
                "retry_attempts": 3,
            }

            result = await config_flow.async_step_reconfigure_connection(user_input=user_input)

            # Verify form is shown with connection error
            assert result["type"] == FlowResultType.FORM
            assert result["step_id"] == "reconfigure_connection"
            assert "errors" in result
            assert "base" in result["errors"]
            assert result["errors"]["base"] == "cannot_connect"

    @pytest.mark.asyncio
    async def test_async_step_reconfigure_partial_update(
        self, hass: HomeAssistant, config_flow, mock_config_entry
    ):
        """Test reconfigure with only some fields changed."""
        hass.config_entries.async_get_entry = MagicMock(return_value=mock_config_entry)
        hass.config_entries.async_update_entry = MagicMock()
        hass.config_entries.async_schedule_reload = MagicMock()

        # Mock API test to succeed
        with patch(
            "custom_components.violet_pool_controller.config_flow.VioletPoolAPI"
        ) as mock_api_class:
            mock_api = MagicMock()
            mock_api.get_readings = AsyncMock(return_value={"status": "ok"})
            mock_api_class.return_value = mock_api

            config_flow.context = {"entry_id": mock_config_entry.entry_id}

            # Only change polling interval
            user_input = {
                CONF_API_URL: "192.168.178.55",  # Same as before
                CONF_USE_SSL: True,  # Same as before
                "polling_interval": 30,  # Changed
                "timeout_duration": 30,  # Same
                "retry_attempts": 3,  # Same
            }

            result = await config_flow.async_step_reconfigure_connection(user_input=user_input)

            # Verify entry was updated
            hass.config_entries.async_update_entry.assert_called_once()
            call_args = hass.config_entries.async_update_entry.call_args
            updated_data = call_args[1]["data"]

            # Verify only polling interval changed
            assert updated_data[CONF_API_URL] == "192.168.178.55"
            assert updated_data["polling_interval"] == 30
            assert updated_data["timeout_duration"] == 30
            assert updated_data["retry_attempts"] == 3

            assert result["type"] == FlowResultType.ABORT
            assert result["reason"] == "reconfigure_successful"

    @pytest.mark.asyncio
    async def test_async_step_reconfigure_missing_entry(self, hass: HomeAssistant, config_flow):
        """Test reconfigure when entry doesn't exist."""
        # Mock that entry doesn't exist
        hass.config_entries.async_get_entry = MagicMock(return_value=None)

        config_flow.context = {"entry_id": "non_existent_entry"}

        result = await config_flow.async_step_reconfigure_connection(user_input=None)

        # Should abort with error
        assert result["type"] == FlowResultType.ABORT
        assert result["reason"] == "reconfigure_failed"

    @pytest.mark.asyncio
    async def test_async_step_reconfigure_preserves_credentials(
        self, hass: HomeAssistant, config_flow, mock_config_entry
    ):
        """Test that reconfigure can update credentials."""
        hass.config_entries.async_get_entry = MagicMock(return_value=mock_config_entry)
        hass.config_entries.async_update_entry = MagicMock()
        hass.config_entries.async_schedule_reload = MagicMock()

        # Mock API test to succeed
        with patch(
            "custom_components.violet_pool_controller.config_flow.VioletPoolAPI"
        ) as mock_api_class:
            mock_api = MagicMock()
            mock_api.get_readings = AsyncMock(return_value={"status": "ok"})
            mock_api_class.return_value = mock_api

            config_flow.context = {"entry_id": mock_config_entry.entry_id}

            # Update only credentials
            user_input = {
                CONF_API_URL: "192.168.178.55",
                CONF_USERNAME: "newusername",  # Changed
                CONF_PASSWORD: "newpassword",  # Changed
                CONF_USE_SSL: True,
                "polling_interval": 10,
                "timeout_duration": 30,
                "retry_attempts": 3,
            }

            result = await config_flow.async_step_reconfigure_connection(user_input=user_input)

            # Verify credentials were updated
            call_args = hass.config_entries.async_update_entry.call_args
            updated_data = call_args[1]["data"]

            assert updated_data[CONF_USERNAME] == "newusername"
            assert updated_data[CONF_PASSWORD] == "newpassword"

            assert result["type"] == FlowResultType.ABORT
            assert result["reason"] == "reconfigure_successful"

    @pytest.mark.asyncio
    async def test_async_step_reconfigure_ssl_toggle(
        self, hass: HomeAssistant, config_flow, mock_config_entry
    ):
        """Test reconfigure SSL toggle between HTTP and HTTPS."""
        hass.config_entries.async_get_entry = MagicMock(return_value=mock_config_entry)
        hass.config_entries.async_update_entry = MagicMock()
        hass.config_entries.async_schedule_reload = MagicMock()

        # Mock API test to succeed for both HTTP and HTTPS
        with patch(
            "custom_components.violet_pool_controller.config_flow.VioletPoolAPI"
        ) as mock_api_class:
            mock_api = MagicMock()
            mock_api.get_readings = AsyncMock(return_value={"status": "ok"})
            mock_api_class.return_value = mock_api

            config_flow.context = {"entry_id": mock_config_entry.entry_id}

            # Test 1: SSL True to False
            user_input_http = {
                CONF_API_URL: "192.168.178.55",
                CONF_USE_SSL: False,
                "polling_interval": 10,
                "timeout_duration": 30,
                "retry_attempts": 3,
            }

            await config_flow.async_step_reconfigure_connection(user_input=user_input_http)

            call_args = hass.config_entries.async_update_entry.call_args
            updated_data = call_args[1]["data"]
            assert updated_data[CONF_USE_SSL] is False

            # Test 2: SSL False to True
            hass.config_entries.async_update_entry.reset_mock()

            user_input_https = {
                CONF_API_URL: "192.168.178.55",
                CONF_USE_SSL: True,
                "polling_interval": 10,
                "timeout_duration": 30,
                "retry_attempts": 3,
            }

            await config_flow.async_step_reconfigure_connection(user_input=user_input_https)

            call_args = hass.config_entries.async_update_entry.call_args
            updated_data = call_args[1]["data"]
            assert updated_data[CONF_USE_SSL] is True


class TestReconfigureIntegrationScenarios:
    """Test real-world reconfiguration scenarios."""

    @pytest.fixture
    def mock_config_entry(self):
        """Create a mock config entry."""
        entry = MagicMock(spec=ConfigEntry)
        entry.entry_id = "test_entry_id"
        entry.data = {
            CONF_API_URL: "192.168.178.55",
            CONF_USE_SSL: True,
            "device_name": "Test Pool",
            "controller_name": "Violet",
            "device_id": 1,
        }
        entry.update_listeners = []
        return entry

    @pytest.mark.asyncio
    async def test_reconfigure_after_network_change(self, hass: HomeAssistant, mock_config_entry):
        """Test reconfiguring after router assigns new IP."""
        from custom_components.violet_pool_controller.config_flow import ConfigFlow

        flow = ConfigFlow()
        flow.hass = hass

        hass.config_entries.async_get_entry = MagicMock(return_value=mock_config_entry)
        hass.config_entries.async_update_entry = MagicMock()
        hass.config_entries.async_schedule_reload = MagicMock()

        # Mock successful connection with new IP
        with patch(
            "custom_components.violet_pool_controller.config_flow.VioletPoolAPI"
        ) as mock_api_class:
            mock_api = MagicMock()
            mock_api.get_readings = AsyncMock(return_value={"status": "ok"})
            mock_api_class.return_value = mock_api

            flow.context = {"entry_id": mock_config_entry.entry_id}

            # User's controller got new IP from router
            user_input = {
                CONF_API_URL: "192.168.178.60",  # New IP
                CONF_USE_SSL: True,
                "polling_interval": 10,
                "timeout_duration": 30,
                "retry_attempts": 3,
            }

            result = await flow.async_step_reconfigure_connection(user_input=user_input)

            # Should succeed
            assert result["reason"] == "reconfigure_successful"

            # New IP should be saved
            updated_data = hass.config_entries.async_update_entry.call_args[1]["data"]
            assert updated_data[CONF_API_URL] == "192.168.178.60"

    @pytest.mark.asyncio
    async def test_reconfigure_timeout_for_slow_network(
        self, hass: HomeAssistant, mock_config_entry
    ):
        """Test increasing timeout for slow/unreliable network."""
        from custom_components.violet_pool_controller.config_flow import ConfigFlow

        flow = ConfigFlow()
        flow.hass = hass

        hass.config_entries.async_get_entry = MagicMock(return_value=mock_config_entry)
        hass.config_entries.async_update_entry = MagicMock()
        hass.config_entries.async_schedule_reload = MagicMock()

        # Mock API with delay (slow network)
        async def slow_api_call():
            import asyncio

            await asyncio.sleep(0.1)  # Simulate slow network
            return {"status": "ok"}

        with patch(
            "custom_components.violet_pool_controller.config_flow.VioletPoolAPI"
        ) as mock_api_class:
            mock_api = MagicMock()
            mock_api.get_readings = slow_api_call
            mock_api_class.return_value = mock_api

            flow.context = {"entry_id": mock_config_entry.entry_id}

            # Increase timeout for slow network
            user_input = {
                CONF_API_URL: "192.168.178.55",
                CONF_USE_SSL: True,
                "polling_interval": 10,
                "timeout_duration": 60,  # Increased from 30 to 60
                "retry_attempts": 5,  # More retries for unreliable network
            }

            result = await flow.async_step_reconfigure_connection(user_input=user_input)

            assert result["reason"] == "reconfigure_successful"

            updated_data = hass.config_entries.async_update_entry.call_args[1]["data"]
            assert updated_data["timeout_duration"] == 60
            assert updated_data["retry_attempts"] == 5

    @pytest.mark.asyncio
    async def test_reconfigure_faster_polling(self, hass: HomeAssistant, mock_config_entry):
        """Test decreasing polling interval for faster updates."""
        from custom_components.violet_pool_controller.config_flow import ConfigFlow

        flow = ConfigFlow()
        flow.hass = hass

        hass.config_entries.async_get_entry = MagicMock(return_value=mock_config_entry)
        hass.config_entries.async_update_entry = MagicMock()
        hass.config_entries.async_schedule_reload = MagicMock()

        with patch(
            "custom_components.violet_pool_controller.config_flow.VioletPoolAPI"
        ) as mock_api_class:
            mock_api = MagicMock()
            mock_api.get_readings = AsyncMock(return_value={"status": "ok"})
            mock_api_class.return_value = mock_api

            flow.context = {"entry_id": mock_config_entry.entry_id}

            # Decrease polling for faster updates
            user_input = {
                CONF_API_URL: "192.168.178.55",
                CONF_USE_SSL: True,
                "polling_interval": 5,  # Faster polling (minimum)
                "timeout_duration": 30,
                "retry_attempts": 3,
            }

            result = await flow.async_step_reconfigure_connection(user_input=user_input)

            assert result["reason"] == "reconfigure_successful"

            updated_data = hass.config_entries.async_update_entry.call_args[1]["data"]
            assert updated_data["polling_interval"] == 5


class TestReconfigureConnectionHardening:
    """The reconfigure form must not lose input or leak the stored password."""

    @pytest.fixture
    def mock_config_entry(self):
        """Create a mock config entry."""
        entry = MagicMock(spec=ConfigEntry)
        entry.entry_id = "test_entry_id"
        entry.data = {
            CONF_API_URL: "192.168.178.55",
            CONF_USE_SSL: False,
            "device_name": "Test Pool Controller",
            "controller_name": "Violet",
            CONF_USERNAME: "admin",
            CONF_PASSWORD: "s3cret",
            "device_id": 1,
            "port": 80,
            "polling_interval": 10,
            "timeout_duration": 30,
            "retry_attempts": 3,
        }
        entry.update_listeners = []
        return entry

    @pytest.fixture
    def config_flow(self, hass: HomeAssistant):
        """Create a ConfigFlow instance for testing."""
        from custom_components.violet_pool_controller.config_flow import ConfigFlow

        flow = ConfigFlow()
        flow.hass = hass
        return flow

    @staticmethod
    def _schema_defaults(result):
        """Return {key: default} for the rendered schema."""
        return {
            str(marker.schema): marker.default()
            for marker in result["data_schema"].schema
            if marker.default is not vol.UNDEFINED
        }

    @staticmethod
    def _suggested_values(result):
        """Return {key: suggested_value} for the rendered schema."""
        return {
            str(marker.schema): (marker.description or {})["suggested_value"]
            for marker in result["data_schema"].schema
            if marker.description and "suggested_value" in marker.description
        }

    @pytest.mark.asyncio
    async def test_password_is_never_prefilled(
        self, hass: HomeAssistant, config_flow, mock_config_entry
    ):
        """The stored password must not be rendered back into the form."""
        hass.config_entries.async_get_entry = MagicMock(return_value=mock_config_entry)
        config_flow.context = {"entry_id": mock_config_entry.entry_id}

        result = await config_flow.async_step_reconfigure_connection(user_input=None)

        assert "s3cret" not in str(result["data_schema"].schema)
        assert CONF_PASSWORD not in self._schema_defaults(result)

    @pytest.mark.asyncio
    async def test_empty_password_keeps_the_stored_one(
        self, hass: HomeAssistant, config_flow, mock_config_entry
    ):
        """Submitting the form without a password does not wipe it."""
        hass.config_entries.async_get_entry = MagicMock(return_value=mock_config_entry)
        hass.config_entries.async_update_entry = MagicMock()
        hass.config_entries.async_schedule_reload = MagicMock()
        config_flow.context = {"entry_id": mock_config_entry.entry_id}

        with patch(
            "custom_components.violet_pool_controller.config_flow.VioletPoolAPI"
        ) as mock_api_class:
            mock_api_class.return_value.get_readings = AsyncMock(return_value={"ok": 1})

            await config_flow.async_step_reconfigure_connection(
                user_input={
                    CONF_API_URL: "192.168.178.56",
                    CONF_USERNAME: "admin",
                    CONF_USE_SSL: False,
                }
            )

        updated = hass.config_entries.async_update_entry.call_args[1]["data"]
        assert updated[CONF_PASSWORD] == "s3cret"

    @pytest.mark.asyncio
    async def test_unique_id_follows_the_new_host(
        self, hass: HomeAssistant, config_flow, mock_config_entry
    ):
        """Regression: the unique id kept pointing at the old IP.

        Zeroconf matches discoveries against the unique id, so leaving it on
        the old host made Home Assistant offer the very same controller as a
        new device after every IP change.
        """
        hass.config_entries.async_get_entry = MagicMock(return_value=mock_config_entry)
        hass.config_entries.async_update_entry = MagicMock()
        hass.config_entries.async_schedule_reload = MagicMock()
        config_flow.context = {"entry_id": mock_config_entry.entry_id}

        with patch(
            "custom_components.violet_pool_controller.config_flow.VioletPoolAPI"
        ) as mock_api_class:
            mock_api_class.return_value.get_readings = AsyncMock(return_value={"ok": 1})

            await config_flow.async_step_reconfigure_connection(
                user_input={
                    CONF_API_URL: "192.168.178.99",
                    CONF_USE_SSL: False,
                }
            )

        assert (
            hass.config_entries.async_update_entry.call_args[1]["unique_id"]
            == "192.168.178.99-1"
        )

    @pytest.mark.asyncio
    async def test_failed_connection_keeps_the_typed_values(
        self, hass: HomeAssistant, config_flow, mock_config_entry
    ):
        """Regression: a failed test re-rendered the form with stale defaults."""
        hass.config_entries.async_get_entry = MagicMock(return_value=mock_config_entry)
        config_flow.context = {"entry_id": mock_config_entry.entry_id}

        with patch(
            "custom_components.violet_pool_controller.config_flow.VioletPoolAPI"
        ) as mock_api_class:
            mock_api_class.return_value.get_readings = AsyncMock(
                side_effect=Exception("nope")
            )

            result = await config_flow.async_step_reconfigure_connection(
                user_input={
                    CONF_API_URL: "192.168.178.77",
                    CONF_USE_SSL: True,
                    "polling_interval": 42,
                }
            )

        assert result["type"] == FlowResultType.FORM
        suggested = self._suggested_values(result)
        assert suggested[CONF_API_URL] == "192.168.178.77"
        assert suggested["polling_interval"] == 42


@pytest.mark.parametrize("new_host, expected_reloads", [("192.0.2.20", 1), ("192.0.2.10", 0)])
async def test_reconfigure_listener_owns_reload(hass, new_host, expected_reloads):
    """A loaded entry reloads once for a new connection, never for polling alone."""
    from pytest_homeassistant.common import MockConfigEntry

    from custom_components.violet_pool_controller import (
        _structural_options,
        async_update_listener,
    )
    from custom_components.violet_pool_controller.config_flow import ConfigFlow
    from custom_components.violet_pool_controller.const import DOMAIN
    from custom_components.violet_pool_controller.runtime_data import VioletRuntimeData

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Test Pool",
        unique_id="192.0.2.10_1",
        data={CONF_API_URL: "192.0.2.10", CONF_USE_SSL: False, "device_id": 1},
    )
    entry.add_to_hass(hass)
    coordinator = MagicMock()
    coordinator.apply_polling_options.return_value = True
    coordinator.async_request_refresh = AsyncMock()
    entry.runtime_data = VioletRuntimeData(
        coordinator=coordinator, structural_options=_structural_options(entry)
    )
    unsubscribe = entry.add_update_listener(async_update_listener)
    flow = ConfigFlow()
    flow.hass = hass
    flow.context = {"entry_id": entry.entry_id, "source": "reconfigure"}
    flow._test_connection = AsyncMock(return_value=True)

    try:
        with patch.object(hass.config_entries, "async_schedule_reload") as reload_entry:
            result = await flow.async_step_reconfigure_connection(
                {CONF_API_URL: new_host, CONF_USE_SSL: False, "polling_interval": 20}
            )
            await hass.async_block_till_done()
            assert result["reason"] == "reconfigure_successful"
            assert entry.data[CONF_API_URL] == new_host
            assert reload_entry.call_count == expected_reloads
            if expected_reloads:
                reload_entry.assert_called_once_with(entry.entry_id)
            else:
                coordinator.async_request_refresh.assert_awaited_once()
    finally:
        unsubscribe()
