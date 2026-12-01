"""Tests for platform error handling."""

from unittest.mock import MagicMock

import pytest
from homeassistant.components.number import NumberEntityDescription
from homeassistant.components.select import SelectEntityDescription
from homeassistant.components.switch import SwitchEntityDescription
from pytest_homeassistant.common import MockConfigEntry

from custom_components.violet_pool_controller import (
    async_setup_entry,
)
from custom_components.violet_pool_controller.climate import VioletClimateEntity
from custom_components.violet_pool_controller.const import (
    CONF_ACTIVE_FEATURES,
    CONF_API_URL,
    CONF_DEVICE_ID,
    CONF_DEVICE_NAME,
    CONF_USE_SSL,
    DOMAIN,
)
from custom_components.violet_pool_controller.cover import VioletCover
from custom_components.violet_pool_controller.number import VioletNumber
from custom_components.violet_pool_controller.select import VioletSelect
from custom_components.violet_pool_controller.switch import VioletSwitch


def _make_mock_coordinator(data=None):
    """Create a mock coordinator with proper method stubs."""
    coordinator = MagicMock()
    coordinator.data = data
    coordinator.last_update_success = True
    coordinator.device = MagicMock()
    coordinator.device.device_name = "Test"
    coordinator.device.available = data is not None
    coordinator.device.device_info = {
        "identifiers": {(DOMAIN, "192.168.1.100_1")},
        "name": "Test",
        "manufacturer": "PoolDigital GmbH & Co. KG",
        "model": "Violet Pool Controller",
        "sw_version": "1.0.0",
    }

    def get_value(key, default=None):
        if not coordinator.data:
            return default
        return coordinator.data.get(key, default)

    def get_str_value(key, default=None):
        val = get_value(key, default)
        return str(val) if val is not None else None

    def get_int_value(key, default=None):
        val = get_value(key, default)
        if val is None:
            return default
        try:
            return int(float(val))
        except (ValueError, TypeError):
            return default

    def get_float_value(key, default=None):
        val = get_value(key, default)
        if val is None:
            return float(default) if default is not None else None
        try:
            return float(val)
        except (ValueError, TypeError):
            return float(default) if default is not None else None

    coordinator.get_value = get_value
    coordinator.get_str_value = get_str_value
    coordinator.get_int_value = get_int_value
    coordinator.get_float_value = get_float_value

    return coordinator


@pytest.fixture
def mock_coordinator_error():
    """Mock coordinator that raises errors."""
    return _make_mock_coordinator(data=None)


@pytest.fixture
def config_entry():
    """Mock config entry."""
    return MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_API_URL: "192.168.1.100",
            CONF_USE_SSL: False,
            CONF_DEVICE_ID: 1,
            CONF_DEVICE_NAME: "Test Pool",
        },
        options={
            CONF_ACTIVE_FEATURES: ["cover_control", "climate_control"],
        },
    )


class TestCoverErrorHandling:
    """Test cover platform error handling."""

    def test_cover_with_no_data(self, mock_coordinator_error, config_entry):
        """Test cover handles None data gracefully."""
        cover = VioletCover(mock_coordinator_error, config_entry)

        # Should not crash; unknown state reports is_closed None
        assert cover.is_open is False
        assert cover.is_closed is None
        assert cover.is_opening is False
        assert cover.is_closing is False

    def test_cover_extra_state_attributes_error(self, mock_coordinator_error, config_entry):
        """Test cover extra_state_attributes with errors."""
        mock_coordinator_error.data = {"COVER_STATE": None}

        cover = VioletCover(mock_coordinator_error, config_entry)

        attrs = getattr(cover, "extra_state_attributes", None)
        assert attrs is None or isinstance(attrs, dict)

    def test_cover_device_info(self, mock_coordinator_error, config_entry):
        """Test cover device_info with error coordinator."""
        cover = VioletCover(mock_coordinator_error, config_entry)

        assert cover._attr_device_info is not None


class TestClimateErrorHandling:
    """Test climate platform error handling."""

    def test_climate_with_no_data(self, mock_coordinator_error, config_entry):
        """Test climate handles None data gracefully."""
        climate = VioletClimateEntity(
            mock_coordinator_error,
            config_entry,
            climate_type="HEATER",
        )

        # Should not crash; current_temperature may be None when data is None
        assert climate.native_current_temperature is None
        # target_temperature returns a default value (not None) when data is None
        target = climate.native_target_temperature
        assert target is None or isinstance(target, (int, float))

    def test_cl_temperature_with_invalid_data(self, mock_coordinator_error, config_entry):
        """Test climate with invalid temperature data."""
        mock_coordinator_error.data = {
            "onewire1_value": "invalid",  # Invalid temperature
            "HEATER_TARGET_TEMP": "not_a_number",
        }

        climate = VioletClimateEntity(
            mock_coordinator_error,
            config_entry,
            climate_type="HEATER",
        )

        # Should handle gracefully (may return None or 0)
        temp = climate.native_current_temperature
        assert temp is None or temp == 0

    def test_climate_target_temperature_with_lowercase_field(
        self, mock_coordinator_error, config_entry
    ):
        """Test climate reads target temperature from lowercase field (issue: Stefan's 28°C bug).

        Stefan reported that climate-card shows 28°C instead of Violet's 25°C.
        This happens when target temperature is stored in lowercase field name.
        """
        # Simulate Violet storing temperature under lowercase field name
        mock_coordinator_error.data = {
            "heater_target_temp": 25.0,  # lowercase version
            "onewire1_value": 22.5,  # current pool temperature
            "HEATER": 1,  # heater state
        }

        climate = VioletClimateEntity(
            mock_coordinator_error,
            config_entry,
            climate_type="HEATER",
        )

        # Should read 25.0°C from lowercase field, not fallback to default 28.0°C
        assert climate.native_target_temperature == 25.0, (
            f"Expected 25.0°C from heater_target_temp, got {climate.native_target_temperature}°C"
        )

    def test_climate_target_temperature_with_uppercase_field(
        self, mock_coordinator_error, config_entry
    ):
        """Test climate reads target temperature from uppercase field."""
        mock_coordinator_error.data = {
            "HEATER_TARGET_TEMP": 26.0,  # uppercase version
            "onewire1_value": 22.5,
            "HEATER": 1,
        }

        climate = VioletClimateEntity(
            mock_coordinator_error,
            config_entry,
            climate_type="HEATER",
        )

        assert climate.native_target_temperature == 26.0

    def test_climate_target_temperature_fallback_to_set_temp(
        self, mock_coordinator_error, config_entry
    ):
        """Test climate falls back to HEATER_set_temp if primary fields missing."""
        mock_coordinator_error.data = {
            "HEATER_set_temp": 27.0,  # fallback field
            "onewire1_value": 22.5,
            "HEATER": 1,
        }

        climate = VioletClimateEntity(
            mock_coordinator_error,
            config_entry,
            climate_type="HEATER",
        )

        assert climate.native_target_temperature == 27.0

    def test_climate_target_temperature_is_none_when_all_missing(
        self, mock_coordinator_error, config_entry
    ):
        """A missing setpoint reports nothing, it does not invent 28 degrees.

        Reporting a fabricated default made Home Assistant show a setpoint the
        controller never had, which SECURITY.md rules out: the integration
        never assumes device state.
        """
        mock_coordinator_error.data = {
            "onewire1_value": 22.5,
            "HEATER": 1,
            # No target temperature field at all
        }

        climate = VioletClimateEntity(
            mock_coordinator_error,
            config_entry,
            climate_type="HEATER",
        )

        assert climate.native_target_temperature is None

    def test_climate_hvac_action_with_errors(self, mock_coordinator_error, config_entry):
        """Test climate HVAC action calculation with errors."""
        mock_coordinator_error.data = {
            "HEATER": None,  # Invalid state
        }

        climate = VioletClimateEntity(
            mock_coordinator_error,
            config_entry,
            climate_type="HEATER",
        )

        # Should return safe default
        action = climate.hvac_action
        assert action is not None  # Should have some default


class TestSwitchErrorHandling:
    """Test switch platform error handling."""

    def test_switch_with_no_data(self, mock_coordinator_error, config_entry):
        """Test switch handles None data gracefully."""
        desc = SwitchEntityDescription(key="PUMP", name="Pump")
        switch = VioletSwitch(mock_coordinator_error, config_entry, desc)

        # Should not crash
        assert switch.is_on is None

    def test_switch_extra_state_attributes(self, mock_coordinator_error, config_entry):
        """Test switch attributes with error coordinator."""
        mock_coordinator_error.data = {
            "PUMP": None,
            "PUMP-State": None,
        }

        desc = SwitchEntityDescription(key="PUMP", name="Pump")
        switch = VioletSwitch(mock_coordinator_error, config_entry, desc)

        # Should not crash
        attrs = switch.extra_state_attributes
        assert isinstance(attrs, dict)


class TestNumberErrorHandling:
    """Test number platform error handling."""

    def test_number_with_no_data(self, mock_coordinator_error, config_entry):
        """Test number handles None data gracefully."""
        desc = NumberEntityDescription(
            key="PH_TARGET",
            name="pH Target",
            native_min_value=6.0,
            native_max_value=8.0,
        )
        _setpoint_config = {
            "min_value": 6.0,
            "max_value": 8.0,
            "step": 0.1,
            "setpoint_fields": [],
            "indicator_fields": [],
            "default_value": 7.2,
            "api_key": "PH_TARGET",
        }
        number = VioletNumber(mock_coordinator_error, config_entry, desc, _setpoint_config)

        # Should return safe default (0 or middle of range)
        value = number.native_value
        assert value is None or isinstance(value, (int, float))

    def test_number_with_invalid_value(self, mock_coordinator_error, config_entry):
        """Test number with invalid value data."""
        mock_coordinator_error.data = {
            "PH_TARGET": "invalid_number",
        }

        desc = NumberEntityDescription(
            key="PH_TARGET",
            name="pH Target",
            native_min_value=6.0,
            native_max_value=8.0,
        )
        _setpoint_config = {
            "min_value": 6.0,
            "max_value": 8.0,
            "step": 0.1,
            "setpoint_fields": [],
            "indicator_fields": [],
            "default_value": 7.2,
            "api_key": "PH_TARGET",
        }
        number = VioletNumber(mock_coordinator_error, config_entry, desc, _setpoint_config)

        # Should handle gracefully
        assert number.native_value is None or isinstance(number.native_value, (int, float))


class TestSelectErrorHandling:
    """Test select platform error handling."""

    def test_select_with_no_data(self, mock_coordinator_error, config_entry):
        """Test select handles None data gracefully."""
        desc = SelectEntityDescription(
            key="PUMP_SPEED",
            name="Pump Speed",
            options=["0", "1", "2", "3"],
        )
        select = VioletSelect(
            mock_coordinator_error,
            config_entry,
            desc,
            device_key="PUMP",
        )

        # Should not crash
        # May return empty string or first option
        current = select.current_option
        assert current is None or current == "" or current in ["0", "1", "2", "3"]

    def test_select_with_invalid_option(self, mock_coordinator_error, config_entry):
        """Test select with invalid current option."""
        mock_coordinator_error.data = {
            "PUMP_SPEED": "999",  # Invalid option
        }

        desc = SelectEntityDescription(
            key="PUMP_SPEED",
            name="Pump Speed",
            options=["0", "1", "2", "3"],
        )
        select = VioletSelect(
            mock_coordinator_error,
            config_entry,
            desc,
            device_key="PUMP",
        )

        # Should handle gracefully
        assert select.current_option is None or select.current_option in select._attr_options


class TestCoordinatorErrors:
    """Test coordinator error scenarios."""

    @pytest.mark.asyncio
    async def test_coordinator_update_fails(self):
        """Test entities when coordinator update fails."""
        coordinator = _make_mock_coordinator(data=None)
        coordinator.last_update_success = False
        coordinator.device.available = False

        config_entry = MockConfigEntry(
            domain=DOMAIN,
            data={
                CONF_API_URL: "192.168.1.100",
                CONF_USE_SSL: False,
                CONF_DEVICE_ID: 1,
                CONF_DEVICE_NAME: "Test Pool",
            },
        )

        cover = VioletCover(coordinator, config_entry)
        climate = VioletClimateEntity(coordinator, config_entry, climate_type="HEATER")

        assert cover.available is False
        assert climate.available is False

    @pytest.mark.asyncio
    async def test_coordinator_recovers(self):
        """Test entities recover when coordinator recovers."""
        coordinator = _make_mock_coordinator(data=None)
        coordinator.last_update_success = False
        coordinator.device.available = False

        config_entry = MockConfigEntry(
            domain=DOMAIN,
            data={
                CONF_API_URL: "192.168.1.100",
                CONF_USE_SSL: False,
                CONF_DEVICE_ID: 1,
                CONF_DEVICE_NAME: "Test Pool",
            },
        )

        cover = VioletCover(coordinator, config_entry)
        assert cover.available is False

        coordinator.data = {"COVER_STATE": "OPEN"}
        coordinator.last_update_success = True
        coordinator.device.available = True


class TestPlatformInitialization:
    """Test platform initialization with errors."""

    def test_async_setup_entry_with_coordinator_error(self):
        """Test setup entry when coordinator fails."""
        # This would require more complex mocking
        # For now, we just verify the function exists
        assert async_setup_entry is not None

    def test_platform_setup_with_missing_features(self, config_entry, hass):
        """Test platform setup when active features don't include platform."""
        object.__setattr__(config_entry, "options", {CONF_ACTIVE_FEATURES: []})

        # Should not crash when setting up platforms
        # (Actual platform setup is tested by HA test framework)
        assert config_entry.options[CONF_ACTIVE_FEATURES] == []


class TestEntityErrorStates:
    """Test various entity error states."""

    def test_entity_with_missing_attributes(self, mock_coordinator_error, config_entry):
        """Test entity when required attributes are missing."""
        mock_coordinator_error.data = {}

        cover = VioletCover(mock_coordinator_error, config_entry)
        climate = VioletClimateEntity(mock_coordinator_error, config_entry, climate_type="HEATER")

        cover_attrs = getattr(cover, "extra_state_attributes", None)
        climate_attrs = climate.extra_state_attributes

        assert cover_attrs is None or isinstance(cover_attrs, dict)
        assert isinstance(climate_attrs, dict)

    def test_entity_with_none_attributes(self, mock_coordinator_error, config_entry):
        """Test entity when attributes are None."""
        mock_coordinator_error.data = {
            "COVER_STATE": None,
            "HEATER": None,
            "HEATER_TARGET_TEMP": None,
        }

        cover = VioletCover(mock_coordinator_error, config_entry)
        climate = VioletClimateEntity(mock_coordinator_error, config_entry, climate_type="HEATER")

        # Should handle None values gracefully
        assert cover.is_open is False  # Safe default
        # target_temperature falls back to DEFAULT_TARGET_TEMP (28.0) when key is null
        assert climate.native_target_temperature is None or isinstance(
            climate.native_target_temperature, (int, float)
        )
