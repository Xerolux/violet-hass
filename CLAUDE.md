# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains the Home Assistant custom integration for the Violet Pool Controller.
It depends on a separate API client package.

1. **`violet-poolController-api`** - Standalone Python API client (external dependency, [PyPI](https://pypi.org/project/violet-poolController-api/), [GitHub](https://github.com/Xerolux/violet-poolController-api))
   - Async HTTP client for Violet Pool Controller hardware
   - Rate limiting, circuit breaker, input sanitization
   - No HA dependencies, usable standalone
   - **Home Assistant installs it from `manifest.json`'s `requirements` list**
     (`violet-poolController-api>=0.0.41`); `requirements.txt` is the
     development mirror of that list, not what HA reads

2. **`custom_components/violet_pool_controller/`** - Home Assistant custom integration (published through the Home Assistant Marketplace)
   - Exposes pool sensors, switches, climate, covers, etc. to HA
   - Depends on `violet-poolController-api` for hardware communication

See [ARCHITECTURE.md](./ARCHITECTURE.md) for full structure overview.
**🔒 Security Model**: See [SECURITY.md](./SECURITY.md) for detailed security architecture and compliance.

**Current Integration Version**: `2.8.6` (defined in `manifest.json`, `const.py`, `pyproject.toml` and `custom_components/violet_pool_controller/.version`)
**Current API Version**: `0.0.41` (defined in the [`violet-poolController-api`](https://github.com/Xerolux/violet-poolController-api) repository; pinned in `manifest.json`, mirrored in `requirements.txt`)
**Minimum Home Assistant Version**: `2027.1.0b0` (defined in `hacs.json`)
**Marketplace catalog metadata**: `categories` (`water.pools_spas`) and `connectivity` (`network`) in `manifest.json`, validated by Hassfest and the HACS action; `hacs.json` is still required
**Minimum Python Version**: Home Assistant runtime is managed by HA 2027.1.0+; standalone API package supports `>=3.12`

## Development Commands

### Setup

```bash
# One venv name for the whole project: .venv (CLAUDE.md, CONTRIBUTING.md,
# .devcontainer and scripts/ all agree on it).
python3.14 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# requirements-dev.txt is THE single source of truth for dev-tool version
# floors. It includes requirements.txt, so this one line is the whole setup.
pip install -r requirements-dev.txt
```

Or let the script do it (this is what the devcontainer runs on create):

```bash
./scripts/setup-test-env.sh              # creates or reuses .venv
./scripts/setup-test-env.sh --recreate   # rebuild from scratch
```

### Code Quality & Linting

```bash
# Run ruff linter (HA integration)
python -m ruff check custom_components/violet_pool_controller/

# Auto-fix all ruff issues (preferred method)
python -m ruff check custom_components/violet_pool_controller/ --fix

# Type checking with mypy (also enforced by CI via tox -e py314)
python -m mypy custom_components/violet_pool_controller/
```

> **Note:** The API package (`violet-poolController-api`) is linted/tested in its own
> repository, [Xerolux/violet-poolController-api](https://github.com/Xerolux/violet-poolController-api).

### Running Tests

```bash
# Run HA integration tests (the API package is imported from the installed wheel)
pytest tests/ -v

# Run all tests
pytest -v

# Run specific test file
pytest tests/test_api.py -v
pytest tests/test_config_flow.py -v
pytest tests/test_device.py -v
pytest tests/test_sanitizer.py -v
pytest tests/test_discovery.py -v
pytest tests/test_error_handler.py -v

# Run with coverage
pytest --cov=custom_components/violet_pool_controller --cov-report=html

# Run single test function
pytest tests/test_api.py::test_function_name -v
```

> **Note:** `pytest` needs Linux or WSL. The official harness
> (`pytest-homeassistant`) imports `fcntl`, which Windows does not provide, so
> a native Windows run fails at collection with
> `ModuleNotFoundError: No module named 'fcntl'`. `ruff` and `mypy` work on
> Windows because they do not import Home Assistant at runtime.

**Test Configuration** (`pytest.ini`):
- `asyncio_mode = auto` - Automatic async/await handling
- `asyncio_default_fixture_loop_scope = function` - Isolated event loops per test

**Important**: `tests/conftest.py` is deliberately small. Home Assistant and
`violet-poolController-api` are **hard requirements**: if either is missing the
run stops with `pytest.exit("... pip install -r requirements-dev.txt")` rather
than falling back to stubs. The ~750-line stub Home Assistant that used to sit
behind that fallback produced green runs that tested the stubs and nothing
else, so it was deleted.

The old `threading.enumerate()` patch (which hid *all* leaked threads from the
harness's leak check, not only Home Assistant's) and the `dt_util.get_time_zone`
remap of `US/Pacific` are gone as well - neither is needed on the pinned
harness. What remains is a Windows-only `pytest_socket` workaround, because
Home Assistant's harness disables sockets there and asyncio's
`ProactorEventLoop` needs `socket.socketpair()` to exist.

**Live hardware scripts** live in `scripts/live/` (`live_readonly_check.py`,
`live_phm_check.py`, `live_dosstart_check.py`, `live_dosstop_check.py`). They
are *not* tests and are not collected by pytest. Each reads `VIOLET_HOST`,
`VIOLET_USER` and `VIOLET_PASS` inside `main()` and talks to a real controller;
`live_readonly_check.py` is the only one that performs no writes.

## Architecture

### Core Module Structure (`custom_components/violet_pool_controller/`)

#### Main Components

- **`__init__.py`** - Integration entry point. Handles setup, config entry migration, platform loading, and service registration. Loads these 10 platforms: `sensor`, `binary_sensor`, `switch`, `climate`, `cover`, `number`, `select`, `light`, `update`, `button`.

- **API package** (`violet-poolController-api>=0.0.41` on PyPI) - The HTTP client and low-level utilities live in the standalone repo [`violet-poolController-api`](https://github.com/Xerolux/violet-poolController-api) and are published to PyPI. **Home Assistant installs it from the `requirements` list in `manifest.json`**; `requirements.txt` is the development mirror. Provides:
  - `VioletPoolAPI` class - rate-limited HTTP client with retry/backoff
  - `VioletPoolAPIError` exception hierarchy
  - `InputSanitizer` - XSS/injection/path-traversal protection
  - `VioletState` - device state constants
  - `const_api` module - endpoint paths, action constants, rate-limit params
  - `const_devices` module - switch definitions, control parameters, `DEVICE_STATE_MAPPING`

- **`device.py`** - Contains two main classes:
  - `VioletPoolControllerDevice`: Device representation with auto-recovery
  - `VioletPoolDataUpdateCoordinator`: Home Assistant's data update coordinator pattern
  - Smart failure logging with throttling (5-minute intervals)
  - **Thread Safety**: exactly **one** lock, `_api_lock`, which serialises the
    coordinator's polling. There is no `_recovery_lock` and no lock-ordering
    rule to observe. Service handlers call the API directly; command
    serialisation is the API package's rate limiter.
  - **No recovery loop.** Retries live in the API package; a failed setup is
    retried by Home Assistant's own `ConfigEntryNotReady` handling.

- **`entity.py`** - Base entity class `VioletPoolControllerEntity` extending `CoordinatorEntity`. Provides helper methods:
  - `get_value()` - Safe data access with fallback
  - `get_float_value()` - Float conversion with error handling
  - `get_bool_value()` - Boolean conversion
  - `interpret_state_as_bool()` - Smart state interpretation

- **`config_flow.py`** - UI-based configuration flow supporting:
  - Initial setup wizard
  - Feature selection
  - Dynamic sensor discovery
  - Duplicate detection
  - Multi-controller support

#### Utility & Support Modules

- **`compat.py`** - Resolves Home Assistant names the supported floor does not
  have yet: the "no name set" sentinel (`Undefined` on HA Core 2026.12+,
  `UNDEFINED` on older cores, which do not warn - no deprecated alias is ever
  touched on a core that warns) and `UpdateFailedUnreachable` for polls that
  cannot reach the controller (falls back to plain `UpdateFailed` on older
  cores, which is what was raised before). Same pattern as `validation.py`:
  a small module for Home Assistant API transitions the minimum supported
  release has not reached.

- **`error_codes.py`** - Comprehensive error code mappings:
  - Maps controller error codes to human-readable messages
  - Severity classification (info, warning, critical)
  - Error type categorization (MESSAGE, ALERT, ERROR)

- **`error_handler.py`** - Centralized error handling with `VioletErrorCodes` class:
  - Network errors (TIMEOUT, CONNECTION, DNS, SSL)
  - API errors (TIMEOUT, RATE_LIMITED, INVALID_RESPONSE, JSON_DECODE)
  - Auth errors (INVALID_CREDENTIALS, WEAK_PASSWORD, SESSION_EXPIRED)
  - Config errors and circuit breaker errors

- **`diagnostics.py`** - Home Assistant diagnostics support:
  - `async_get_config_entry_diagnostics()` — exposes poll history, connection metrics (latency, request rate, system health)
  - Automatically redacts sensitive fields (username, password)

- **`discovery.py`** - ZeroConf/mDNS auto-discovery:
  - `VioletPoolControllerDiscovery` class
  - Service types: `_http._tcp.local.` and `_violet-controller._tcp.local.`
  - Triggers config flow when a controller is found on the network

- **`config_flow_support.py`** - Support mixins for the config/options flow:
  - `ConfigFlowTextMixin` - disclaimer/help text helpers
  - `ConfigFlowSchemaMixin` - shared Voluptuous schemas
  - `OptionsFlowHandler` - reconfiguration/options flow logic

- **`config_entry_helpers.py`** - Config entry utility helpers for API URL extraction and migration.

- **`runtime_data.py`** - Per-config-entry runtime state (`entry.runtime_data`):
  - `VioletRuntimeData` - coordinator, applied structural options, pre-created
    device ids, unique ids reported per platform, manual calculator inputs
  - `get_runtime_data()`, `async_get_coordinator()`, `async_all_coordinators()`,
    `async_loaded_entries()` - lookups across config entries
  - Only the integration-wide service manager stays in `hass.data[DOMAIN]`
    (`SERVICE_MANAGER_KEY`); everything per entry lives on the entry itself.

- **`service_manager.py`** - Central service manager:
  - `VioletServiceManager` - resolves coordinators and devices for service calls

- **`service_mixins/`** - **Where the service handlers actually live**, one
  mixin per subject area, composed by `VioletServiceHandlers`:
  - `pump.py`, `dosing.py`, `climate.py`, `cover.py`, `extension.py`,
    `rules.py`, `system.py`
  - `_validation.py` - shared argument validation
  - `__init__.py` - re-exports the mixins

- **`service_control.py`** - Thin composition layer
  (`VioletControlServiceHandlers`) that pulls the mixins together for the
  action services (`control_pump`, `smart_dosing`, `manage_pv_surplus`,
  `control_dmx_scenes`, `set_light_color_pulse`, `manage_digital_rules`,
  `test_output`)

- **`service_diagnostics.py`** - Diagnostic service handlers (`VioletDiagnosticServiceHandlers`):
  - `export_diagnostic_logs`, `get_connection_status`, `get_error_summary`,
    `clear_error_history`, `test_connection`

- **`service_helpers.py`** - Shared service utilities:
  - `as_device_id_list()` - normalizes device ID payloads
  - dosing mappings and log/file helpers

- **`service_schemas.py`** - Voluptuous schemas for all services.

- **`refill_overflow_service.py`** - Refill & overflow protection service handlers (`VioletRefillOverflowServiceHandlers`):
  - `configure_refill`, `configure_overflow`, `get_refill_status`, `get_overflow_status`

- **`refill_overflow_schemas.py`** - Voluptuous schemas for the refill/overflow services.

- **`http_control.py`** - Direct HTTP control layer (`VioletControlClient`) wrapping the API's `setFunctionManually` endpoint for the `*_http` service family (`control_pump_http`, `control_heater_http`, `manual_dosing_http`, etc.).

- **`safety_guard.py`** - `SafetyGuard`: the gate every dosing, backwash and
  refill command passes through. Cooldowns per `(entry_id, device_key)`,
  restart-safe auto-stop timers persisted in `hass.storage` and re-armed on
  setup, and stop-target validation at arm time. See SECURITY.md.

- **`auth_guard.py`** - `AuthReportingAPI`: transparent proxy that turns a
  silently-rejected control command into the `controller_requires_auth` repair
  issue, and clears it on the first command that succeeds. Reads are left
  alone (their auth failures already route to re-auth).

- **`device_hierarchy.py`** - Sub-device layout in the device registry (the
  controller device plus child devices per module).

- **`entity_cleanup.py`** - Removes registry entries for entities the current
  options no longer produce.

- **`entity_selection.py`** - Decides which entities a given feature/option
  combination should create.

- **`hardware_config.py`** - Hardware configuration discovery/caching (digital inputs, extension relays, dosing-standalone detection).

- **`calibration_helper.py`** - Sensor calibration history parsing and date-format handling.

- **`digital_input_helper.py`** - Digital input rule/state interpretation helpers.

- **`entity_names.py`** - Centralized entity naming/label resolution.

- **`sensor_organization.py`** - Sensor grouping and organization helpers.

- **`update_helper.py`** - Firmware info parsing for the update entity (`parse_firmware_info`).

- **`state_constants.py`** - Internal state interpretation constants.

- **`feature_keys.py`** - Resolves which configurable feature a raw controller key belongs to (`SENSOR_FEATURE_MAP` plus prefix patterns). Used to gate sensor creation and to hide keys of disabled features in the sensor selection step.

- **`dosing_channel.py`** - Detects which dosing channel owns the ORP/chlorine setpoints (`DOSAGE_chlorine_*` vs. `DOSAGE_electrolysis_*`), based on the `DOSAGE_*_use` / `DOS_*_USE` flags.

- **`services.py`** - Service registration and composition:
  - `VioletServiceHandlers` composes control + diagnostic + refill/overflow handlers
  - Registers all services with Home Assistant

#### Constants Organization (Modular)

- **`const.py`** - Central hub re-exporting all constants plus integration-level config:
  - `DOMAIN`, `INTEGRATION_VERSION`, `MANUFACTURER`
  - Configuration keys including `CONF_VERIFY_SSL` for SSL certificate verification
  - Default values for all settings
  - Pool configuration (types, disinfection methods)
  - Re-exports constants from `const_api` and `const_devices` (external package)

- **`const_sensors.py`** - Sensor definitions (local):
  - Sensor key mappings
  - Unit of measurement mappings
  - Feature-to-sensor mappings
  - Device class assignments

- **`const_features.py`** - Feature flags and feature groups (local):
  - Available features (pump, heater, solar, dosing, etc.)
  - Feature groupings for UI
  - Feature dependencies

**Note**: `const_api.py` and `const_devices.py` belong to the external `violet-poolController-api` package ([GitHub](https://github.com/Xerolux/violet-poolController-api)). Import from `violet_poolcontroller_api.*` (Home Assistant installs it from `manifest.json`; `requirements.txt` mirrors that for development).

#### Subdirectories

- **`config_flow_utils/`** - Config flow helper modules:
  - `constants.py` - Config flow constants
  - `validators.py` - Input validation (IP address, credential strength, sensor labels)
  - `sensor_helper.py` - Sensor grouping helpers
  - `__init__.py` - Re-exports all utilities

- **`sensor_modules/`** - Modular sensor implementations:
  - `base.py` - Base sensor functionality
  - `generic.py` - `VioletSensor` and `VioletStatusSensor` classes
  - `monitoring.py` - Monitoring sensors (latency, system health, request rate)
  - `specialized.py` - Specialized sensors (dosing, error codes, flow rate)
  - `energy.py` - Energy/runtime-derived sensors
  - `__init__.py` - Module exports

- **`brand/`** - Integration icon and logo assets (light/dark, 1x/2x). The
  Pages build copies `brand/icon.png` into the published site.

#### Entity Platforms (10 Platforms)

- **`sensor.py`** - Sensor entities (40+ sensors):
  - Temperature sensors (pool, solar, ambient)
  - Water chemistry (pH, ORP, chlorine, conductivity)
  - Analog inputs (AI1-AI8)
  - System diagnostics (runtime, error codes)
  - Calibration history

- **`binary_sensor.py`** - Binary sensor entities (20+ sensors):
  - Digital input states (`INPUT1`-`INPUT12`, plus `INPUT_CE1`-`INPUT_CE4`)
  - System alarms
  - Connection status

- **`switch.py`** - Switch entities with multi-state support (30+ switches):
  - Pump control (speed levels 0-3)
  - Heater control
  - Solar control
  - Dosing systems (pH-, pH+, Chlorine, Flocculant) - these are in
    `UNSAFE_SWITCH_KEYS` and are created **disabled** unless
    `CONF_ALLOW_UNSAFE_SWITCHES` is set
  - Extension relays (1-8)
  - Multi-state support (0-6) with automatic mode detection

  **DMX scenes are not switches** - they are `light` entities. See the light
  platform below.

- **`climate.py`** - Thermostat entities (2 thermostats):
  - Pool heater control with temperature setpoints
  - Solar heater control
  - HVAC mode support (off, heat, auto)

- **`cover.py`** - Cover entities (pool covers):
  - Pool cover control with string-state handling
  - `OPEN | CLOSE | STOP` only - **no position support**. The controller does
    not report a position, so there is no `current_cover_position`.

- **`number.py`** - Number input entities (10+ inputs):
  - Temperature setpoints (pool, solar)
  - pH target values
  - ORP target values
  - Dosing parameters

- **`select.py`** - Select entities for mode selection (5+ modes):
  - Dropdown controls using `SELECT_CONTROLS` constant
  - Mode selection for devices that expose enumerated options

- **`light.py`** - Light entities for the DMX scenes:
  - `_attr_color_mode = ColorMode.ONOFF`, `supported_color_modes = {ONOFF}`
  - **No RGB, no brightness.** A scene is on or off; the colours belong to the
    scene as configured on the controller.
  - Composite states such as `"4|DMX_SCENE_MANUAL"` are parsed for the state
    code

- **`update.py`** - Firmware update entity (1 entity):
  - Firmware version tracking
  - Update availability detection
  - Update installation trigger
  - Update history (release notes)

- **`button.py`** - Action button entity (**one** button):
  - `reset_blocking` - clears the controller's fault blocking

#### Services

Services defined in `services.yaml` and registered in `services.py`:

- **`control_pump`** - Advanced pump control:
  - Speed control (0-3) - Controller supports 4 speed levels: PUMP_RPM_0 to PUMP_RPM_3
  - Force off mode
  - Eco mode
  - Boost mode
  - Auto mode
  - Duration settings

- **`smart_dosing`** - Chemical dosing control:
  - Manual dosing (pH-, pH+, Chlorine, Flocculant)
  - Automatic mode
  - Duration control

- **`manage_pv_surplus`** - PV surplus mode control:
  - Enable/disable photovoltaic surplus usage
  - Integration with solar systems

- **`control_dmx_scenes`** - DMX lighting control:
  - Scene selection (1-12)
  - Scene activation/deactivation

- **`set_light_color_pulse`** - Pool light control:
  - Color pulse commands

- **`manage_digital_rules`** - Digital input rule management:
  - Configure automation rules based on digital inputs

- **`test_output`** - Diagnostics:
  - Output test mode for troubleshooting

- **`export_diagnostic_logs`** - Export recent integration logs for troubleshooting and support.

- **`get_connection_status`** - Get detailed connection status and health metrics for troubleshooting.

- **`get_error_summary`** - Retrieve error summary and recovery suggestions per device.

- **`clear_error_history`** - Clear the integration error history.

**These are 11 of 44 registered services.** The authoritative list is
`services.yaml` plus the `hass.services.async_register` calls in `services.py`
- do not treat the sample above as complete. To see the current list:

```bash
grep -c 'hass.services.async_register' custom_components/violet_pool_controller/services.py
grep -oE '^[a-z_]+:' custom_components/violet_pool_controller/services.yaml
```

The families are: 7 action services, 7 `*_http` direct-control services,
5 dosing-configuration services, 5 rule-management services, 2 system
configuration services, 2 refill/overflow services, and 16 response-returning
diagnostic/maintenance services.

### Key Design Patterns

1. **Coordinator Pattern**: All entities use `VioletPoolDataUpdateCoordinator` for synchronized data updates, reducing API calls and improving efficiency.

2. **Rate Limiting**: API requests go through a global rate limiter (provided by the external `violet-poolController-api` package) using token bucket algorithm to protect the controller from overload.

3. **Multi-State Switches**: Pool devices support multiple states (0-6), per the
   getReadings spec and `DEVICE_STATE_MAPPING` in the external API package:
   - `0` = Auto - Standby (off)
   - `1` = Auto - Active/Scheduled (on)
   - `2` = Auto - Priority OFF, blocked by control rule (off)
   - `3` = Auto - Priority ON by emergency rule (on)
   - `4` = Manual ON, forced (on)
   - `5` = OFF by emergency rule (off)
   - `6` = Manual OFF (off)

   Exception: `PVSURPLUS` uses its own scheme (0 = off, 1 = on via digital
   input, 2 = on via HTTP request).

   **Important**: States may include descriptive suffixes (e.g., `"3|PUMP_ANTI_FREEZE"`) parsed as operational modes like frost protection.

4. **Multi-Controller Support**:
   - **Device identifier**: `(DOMAIN, config_entry.entry_id)` - deliberately
     not the host, so a reconfigure that moves the controller to a new IP
     keeps the same device, name and area
   - **Entity unique id**: `f"{config_entry.entry_id}_{entity_description.key}"`
     (see `entity.py`)
   - Dynamic device info generation, sub-devices via `device_hierarchy.py`
   - Separate data coordinators per controller

5. **Failure handling** (there is no bespoke recovery loop):
   - **Read retries** happen inside the API package: exponential backoff
     capped at 30 s, attempt count from `CONF_RETRY_ATTEMPTS` (1-10,
     default 3)
   - **Commands are never retried.** Since API 0.0.39 a state-changing call is
     sent exactly once - a retried dosing command doses twice - and the rate
     limiter is applied to retries too, instead of being bypassed on timeout
   - **Setup failures** are retried by Home Assistant itself
     (`ConfigEntryNotReady`); the integration keeps no attempt counter, no
     backoff schedule and no "max attempts" limit
   - Smart error logging with throttling (5-minute intervals) in `device.py`

6. **Input Sanitization**:
   - All user inputs validated through `InputSanitizer`
   - Protection against injection attacks
   - Safe handling of API parameters

7. **SSL/TLS Security**:
   - `const.py` has `DEFAULT_USE_SSL = False` and `DEFAULT_VERIFY_SSL = False`
     - **both are off by default.** Violet controllers ship with a self-signed
     certificate on a local network, and defaulting to verification would make
     first setup fail for nearly everyone.
   - Both are per-config-entry options (`CONF_USE_SSL`, `CONF_VERIFY_SSL`) and
     should be switched on wherever the certificate is trusted - the traffic
     carries the controller password.
   - Proper SSL context handling in API requests

## API Communication

The Violet Pool Controller exposes a JSON-based HTTP API:

### Endpoints

- **`GET /getReadings?ALL`** - Retrieve all sensor data
- **`GET /setFunctionManually?{payload}`** - Control outputs (pump, heater, solar, dosing, etc.)
- **`POST /setConfig`** - Update configuration values
- **`GET /getConfig?{keys}`** - Fetch specific configuration values

### Request Patterns

- All requests are rate-limited using a token bucket algorithm - retries
  included; a timed-out request no longer bypasses the limiter
- Retry logic with exponential backoff capped at 30 s, **reads only**
  (`CONF_RETRY_ATTEMPTS`, 1-10, default 3). Commands are sent exactly once.
- Timeout: `CONF_TIMEOUT_DURATION`, 1-60 s, default 10 s
- Polling interval: `CONF_POLLING_INTERVAL`, 10-3600 s, default 10 s
- SSL and certificate verification: **off by default**, both configurable
- Responses are JSON-formatted
- All user inputs are sanitized through `InputSanitizer` before API calls

## Testing Infrastructure

### Test Suite Organization

Located in `tests/`:

There are ~50 test modules; the list below names the ones worth knowing about
rather than all of them. `ls tests/test_*.py` is the current answer.

**Core Tests:**
- **`conftest.py`** - Hard dependency check plus a Windows-only socket
  workaround. No mocks, no monkey-patching of the harness.
- **`test_api.py`** - API communication tests (rate limiting, timeout, error handling)
- **`test_config_flow.py`** - Configuration flow tests (duplicate detection, validation)
- **`test_device.py`** - Device and coordinator tests
- **`test_entity_state.py`** - Entity state interpretation tests
- **`test_integration.py`** - Full integration tests
- **`test_sanitizer.py`** - Input sanitization tests

**Platform & Feature Tests:**
- **`test_cover.py`** - Cover platform tests
- **`test_services.py`** - Service handler tests
- **`test_diagnostic_services.py`** - Diagnostic service tests
- **`test_translations.py`** - Translation file validation
- **`test_type_hints.py`** - Type annotation validation
- **`test_sensor_generic.py`** - Generic sensor module tests

**Advanced Scenario Tests:**
- **`test_discovery.py`** - ZeroConf discovery tests
- **`test_reconfigure_flow.py`** - Reconfiguration flow tests
- **`test_error_handler.py`** - Error handler and `VioletErrorCodes` tests
- **`test_platform_errors.py`** - Platform-level error handling
- **`test_security_fixes.py`** - Security-related regression tests
- **`test_offline_scenarios.py`** - Offline/connectivity loss scenarios
- **`test_security_principles.py`** - The SECURITY.md model, asserted
- **`test_safety_guard.py`** - Cooldowns and restart-safe auto-stop timers
- **`test_auth_guard.py`** - `AuthReportingAPI` repair issue lifecycle
- **`test_language_policy.py`** - The Language Policy below, enforced
- **`test_blueprints.py`** - Blueprints parsed against Home Assistant's schema

**Test Data:**
- **`getReadings_spec.json`** - Sample API response for mock fixtures

### Test Configuration

**`pytest.ini`** settings:
```ini
[pytest]
asyncio_mode = auto
asyncio_default_fixture_loop_scope = function
addopts = -p no:socket -p no:respx
```

### CI/CD Testing

GitHub workflow `.github/workflows/validate.yml` runs:
- Version consistency across the five version sources plus CLAUDE.md
- Ruff linting on Python 3.12, 3.13 and 3.14 (the 3.12/3.13 legs are
  lint-only - they cannot install Home Assistant, which needs 3.14)
- Mypy type checking and the full pytest suite on Python 3.14
- Fixed Home Assistant lane: 2027.1.0b0 (harness `pytest-homeassistant`
  2027.1.0b0, lint/types/tests); which is also the supported floor,
  constrained by `requirements-ha-current.txt`.
- `tox -e py314` runs it; there is no separate floor lane.
- Schema imports go through `.validation.vol`, which imports probatio
  directly - the schema engine Home Assistant has used since 2026.9. Static
  types follow the current stable lane.
- Hassfest and HACS validation, which also check the Marketplace catalog keys
  (`categories`, `connectivity`) in `manifest.json`

**Coverage**: the floor is `[tool.coverage.report] fail_under` in
`pyproject.toml`. Raise it as tests are added; never lower it to make a build
pass.

`ruff format --check` is **not** enabled: the ruff 0.15.x bug that motivated
disabling it is fixed as of 0.16, but the tree has never been formatted, so
turning the check on today fails on dozens of files. That needs its own
formatting commit.

## Translation Files

Located in `custom_components/violet_pool_controller/translations/`:

- **Primary languages**: `de.json` (German), `en.json` (English)
- **Additional languages**: `es.json`, `fr.json`, `it.json`, `nl.json`, `pl.json`, `pt.json`, `ru.json`, `zh.json`

Translation files cover:
- Configuration flow UI
- Entity names and descriptions
- Service descriptions
- Error messages

## Project Structure

```
violet-hass/
├── custom_components/
│   └── violet_pool_controller/      # Main integration code
│       ├── __init__.py               # Entry point (loads the 10 platforms)
│       ├── device.py                 # Device & coordinator
│       ├── entity.py                 # Base entity class
│       ├── config_flow.py            # Config flow
│       ├── const.py                  # Constants hub (re-exports external pkg constants)
│       ├── const_sensors.py          # Sensor definitions (local)
│       ├── const_features.py         # Feature flags (local)
│       ├── sensor.py                 # Sensor platform
│       ├── binary_sensor.py          # Binary sensor platform
│       ├── switch.py                 # Switch platform
│       ├── climate.py                # Climate platform
│       ├── cover.py                  # Cover platform
│       ├── number.py                 # Number platform
│       ├── select.py                 # Select platform
│       ├── services.py               # Service registration & composition
│       ├── services.yaml             # Service definitions
│       ├── service_mixins/            # Service handlers, one mixin per area
│       ├── service_control.py        # Composition layer for action services
│       ├── service_diagnostics.py    # Diagnostic service handlers
│       ├── service_helpers.py        # Shared service utilities
│       ├── service_manager.py        # Service manager
│       ├── service_schemas.py        # Service Voluptuous schemas
│       ├── refill_overflow_service.py # Refill/overflow service handlers
│       ├── refill_overflow_schemas.py # Refill/overflow schemas
│       ├── http_control.py           # Direct setFunctionManually HTTP layer
│       ├── hardware_config.py        # Hardware config discovery/caching
│       ├── calibration_helper.py     # Calibration history parsing
│       ├── digital_input_helper.py   # Digital input rule helpers
│       ├── entity_names.py           # Entity naming/label resolution
│       ├── sensor_organization.py    # Sensor grouping helpers
│       ├── update_helper.py          # Firmware info parsing
│       ├── state_constants.py        # State interpretation constants
│       ├── feature_keys.py           # Controller key → feature resolution
│       ├── dosing_channel.py         # Active dosing channel for setpoints
│       ├── config_flow_support.py    # Config/options flow mixins
│       ├── config_entry_helpers.py   # Config entry URL/migration helpers
│       ├── compat.py                 # Cross-version HA name resolution
│       ├── runtime_data.py           # Per-entry runtime state (entry.runtime_data)
│       ├── repairs.py                # Repair flows for fixable issues
│       ├── safety_guard.py           # Cooldowns + restart-safe auto-stop
│       ├── auth_guard.py             # Silent auth rejects -> repair issue
│       ├── device_hierarchy.py       # Sub-devices in the device registry
│       ├── entity_cleanup.py         # Prunes entities options no longer make
│       ├── entity_selection.py       # Which entities a feature set produces
│       ├── error_codes.py            # Error code mappings
│       ├── error_handler.py          # VioletErrorCodes & error utilities
│       ├── diagnostics.py            # HA diagnostics support
│       ├── discovery.py              # ZeroConf/mDNS discovery
│       ├── manifest.json             # Integration manifest
│       ├── strings.json              # UI strings
│       ├── icons.json                # Icon mappings
│       ├── quality_scale.yaml        # Quality scale metadata
│       ├── config_flow_utils/        # Config flow helpers (NEW)
│       │   ├── __init__.py
│       │   ├── constants.py
│       │   ├── validators.py
│       │   └── sensor_helper.py
│       ├── sensor_modules/           # Modular sensor implementations (NEW)
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── generic.py
│       │   ├── monitoring.py
│       │   ├── specialized.py
│       │   └── energy.py
│       ├── brand/                    # Icon and logo assets
│       └── translations/             # Translations (10 languages)
├── tests/                            # Test suite
│   ├── conftest.py                   # Pytest configuration
│   ├── test_api.py                   # API tests
│   ├── test_config_flow.py           # Config flow tests
│   ├── test_device.py                # Device tests
│   ├── test_entity_state.py          # Entity tests
│   ├── test_integration.py           # Integration tests
│   ├── test_sanitizer.py             # Sanitizer tests
│   ├── test_cover.py                 # Cover platform tests
│   ├── test_services.py              # Service tests
│   ├── test_diagnostic_services.py   # Diagnostic tests
│   ├── test_discovery.py             # Discovery tests
│   ├── test_error_handler.py         # Error handler tests
│   ├── test_reconfigure_flow.py      # Reconfiguration tests
│   ├── test_platform_errors.py       # Platform error tests
│   ├── test_security_fixes.py        # Security regression tests
│   ├── test_offline_scenarios.py     # Offline scenario tests
│   ├── test_security_principles.py   # SECURITY.md model, asserted
│   ├── test_safety_guard.py          # SafetyGuard cooldowns/auto-stop
│   ├── test_auth_guard.py            # AuthReportingAPI repair issue
│   ├── test_language_policy.py       # Language Policy, enforced
│   ├── test_blueprints.py            # Blueprint schema validation
│   ├── test_sensor_generic.py        # Generic sensor tests
│   ├── test_translations.py          # Translation validation
│   ├── test_type_hints.py            # Type hint tests
│   └── getReadings_spec.json         # Sample API response fixture
├── scripts/                          # Development scripts
│   ├── setup-test-env.sh             # Creates/reuses .venv
│   ├── run-tests.sh                  # Test runner
│   ├── start-ha-test.sh              # HA test instance launcher
│   ├── check-ha-logs.sh              # Log checker
│   ├── build_release.py              # Builds the release zip for the Marketplace
│   ├── quick-import-test.py          # Imports every module, reports failures
│   └── live/                         # Live hardware checks (NOT tests)
├── blueprints/                       # Home Assistant blueprints
│   └── automation/                   # Automation templates
├── Dashboard/                        # Dashboard YAML examples
├── docs/                             # Documentation + wiki sources
├── .github/                          # GitHub config
│   └── workflows/                    # 5 CI/CD pipelines
├── .devcontainer/                    # VS Code dev container
├── CLAUDE.md                         # This file
├── README.md                         # Project README
├── CONTRIBUTING.md                   # Contribution guidelines
├── hacs.json                         # Marketplace metadata (still named hacs.json)
├── requirements.txt                  # Runtime dependencies
├── requirements-dev.txt              # Development dependencies
└── pytest.ini                        # Pytest configuration
```

## Language Policy

**Everything written into this repository is English.** This is binding, not a
preference — it applies to anything a contributor or a reader of the project
sees:

| Artifact | Language |
|---|---|
| `CHANGELOG.md` — including the section that becomes the release page | **English** |
| Release notes and any text the release workflows emit | **English** |
| Commit messages, branch names, PR titles and PR bodies | **English** |
| Code comments, docstrings, log messages, exception text | **English** |
| `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `ARCHITECTURE.md` | **English** |
| Workflow files, issue and PR templates | **English** |
| Test names and test docstrings | **English** |

**The two deliberate exceptions:**

1. **`translations/*.json`** — these *are* the localisation. Each file carries
   its own language; `de.json` is German by definition.
2. **`docs/wiki/*.de.md`** and **`README.de.md`** — the documentation is
   published bilingually. A page exists twice: `Automations.md` (English) and
   `Automations.de.md` (German). The German file is a translation of the
   English one, never the other way round; write the English page first.

`tests/test_language_policy.py` enforces this: it scans every Python source
for German prose and fails on anything outside the exemption list. That file
also carries a `PENDING_TRANSLATION` list of sources that still contain German
and have not been translated yet — **every entry on it is a debt to be paid,
not a decision.** Remove an entry as you translate its file; never add one.

Anything not on that exception list is English, including files that used to be
German. The changelog entries up to and including **2.5.7** were written in
German before this policy existed and are left as historical record; every
entry from 2.5.8 onwards is English.

**Why it is written down:** the project is published in the Home Assistant
Marketplace and read by
people who do not speak German. A German changelog turns straight into a
German release page — `release.yml` lifts the version's changelog section
verbatim — so the language choice in `CHANGELOG.md` is not an internal detail,
it is what every user sees on the release. Mixing languages also makes the
repository hard to review for anyone outside the maintainer.

## Development Best Practices

### Release Workflow (PRs, not local merges)

**Policy:** Every change that should appear in a release must land on `main`
via a **GitHub Pull Request**, not a local `git merge --no-ff` and push.

**Why:** The release workflow (`/.github/workflows/release.yml`) uses
GitHub's `generate_release_notes: true`, which builds the release body from
**merged PRs** (with `@author` attribution). Local merge commits without a
PR number are invisible to that generator, so the resulting release notes
silently omit the work. This happened on v2.3.1: the entire session
(server-load reduction, repo cleanup, API migration) was merged locally and
showed up as "no changes" — only an old PR from the previous beta cycle
appeared.

**Procedure for any change destined for a release:**

1. Branch off `main` (`feat/...`, `fix/...`, `chore/...`, `docs/...`).
2. Commit your work in small, reviewable units.
3. Open a PR: `gh pr create --base main --head <branch> --title "<conventional commit>" --body "<description>"`.
4. Let CI (validate.yml) run green; merge the PR via the GitHub UI or
   `gh pr merge --squash`/`--merge`.
5. Only then is the change eligible for the next release tag.

**Direct `git merge` + `git push origin main` is reserved for** trivial doc
fixes that are explicitly *not* meant to show up in release notes (typo
fixes, internal-agent memory files, etc.). When in doubt, use a PR.

**Versioning & release tagging** is then driven by the maintainer: bump
`manifest.json` / `const.py` / `pyproject.toml` / `.version` / `CLAUDE.md`
consistently (the CI's `Compare all version sources` step enforces this),
push to `main`, then `git tag -a vX.Y.Z` and `git push origin vX.Y.Z`. The
`release.yml` workflow builds the ZIP and publishes the GitHub release with
auto-generated notes from the merged PRs.

### Dependency Management

**pytest-homeassistant**
- **Repository:** https://github.com/home-assistant/core/tree/dev/packages/pytest-homeassistant (published on PyPI as `pytest-homeassistant`)
- **Policy:** Always use the version matching the Home Assistant release under test; upgrade them together
- **Reason:** Home Assistant core publishes this test harness itself. It replaced the third-party `pytest-homeassistant-custom-component` (MatthewFlamm), whose last release covers HA 2026.10.4 and whose README declares it broken; it must never be installed alongside this package because the two supply overlapping fixtures
- **Update frequency:** Check for updates when:
  - New Home Assistant version is released
  - New Python version is released
  - CI/CD pipeline fails due to compatibility issues
- **CI versions:** `2027.1.0b0` (HA 2027.1.0b0), pinned in the HA constraint file
- **Update command:** `pip install --upgrade pytest-homeassistant`

### Code Style

1. **Follow PEP 8**: Use ruff for linting and auto-formatting
2. **Type Hints**: Use type hints throughout (checked with mypy)
3. **Docstrings**: Document all public classes and methods
4. **Constants**: Use the modular const_*.py files for new constants

### Error Handling

1. **Never fail silently**: Log all errors appropriately
2. **Use try-except**: Wrap API calls and data parsing in try-except blocks
3. **Graceful degradation**: Continue operation even if some features fail
4. **User feedback**: Provide clear error messages in the UI

### Testing

1. **Write tests first**: Follow TDD where possible
2. **Test coverage**: The enforced floor is
   `[tool.coverage.report] fail_under` in `pyproject.toml`; check the file for
   the current number rather than quoting one here. Raise it as you add
   tests - never lower it to make a build pass.
3. **Mock external calls**: Use fixtures to mock API responses. Do **not**
   stub Home Assistant or the API package itself - `conftest.py` requires both
   to be installed, because a suite that passes against stubs proves nothing.
4. **Test edge cases**: Include error conditions and boundary values

### Security

1. **Sanitize inputs**: Use `InputSanitizer` for all user inputs
2. **Validate data**: Check API responses before processing
3. **No hardcoded secrets**: Use configuration for credentials
4. **Rate limiting**: Respect API rate limits to prevent abuse

### Performance

1. **Batch requests**: Use coordinator pattern to batch data updates
2. **Cache wisely**: Cache configuration data, refresh sensor data
3. **Async operations**: Use asyncio for all I/O operations
4. **Minimize logging**: Use appropriate log levels

## GitHub Workflows

Located in `.github/workflows/` (5 workflows):

**Validation & CI:**
- **`validate.yml`** - Reusable, **read-only** quality gate: version
  consistency, tox on Python 3.12-3.14 (ruff everywhere, mypy + pytest on
  3.14), Hassfest and HACS. Its `concurrency.cancel-in-progress` is disabled
  for `workflow_call`, so a re-run cannot cancel a release's own validation.

**Release:**
- **`dev-release.yml`** - Publishes one rolling dev pre-release, triggered by
  `workflow_run` after a green validation of a push to main. It lives outside
  `validate.yml` on purpose: it is the only job needing `contents: write`, and
  GitHub forces a caller to grant at least what a reusable workflow declares.
- **`release.yml`** - Runs the quality gate, **verifies** (never writes) the
  tag/version consistency and the changelog section, then publishes the
  package

**Security & Docs:**
- **`security.yml`** - CodeQL, TruffleHog and Trivy on relevant changes plus
  a weekly scan. Every third-party action is pinned to a commit SHA.
- **`docs.yml`** - Deploys GitHub Pages and synchronizes changed `docs/wiki/` pages to the GitHub Wiki

## Common Tasks for AI Assistants

### Adding a New Sensor

1. Add sensor definition to `const_sensors.py`
2. Update `sensor.py` to create the entity
3. Add translation strings to `strings.json` and translation files
4. Write tests in `tests/test_integration.py`

### Adding a New Service

1. Define service in `services.yaml`
2. Add schema in `service_schemas.py`
3. Implement the handler in the matching `service_mixins/*.py` (pump, dosing,
   climate, cover, extension, rules, system), or in `service_diagnostics.py`
   for a diagnostic service
4. Register in `services.py` via `VioletServiceHandlers`
5. Add translation strings
6. Write service tests

### Fixing API Issues

1. API client source is in the external [`violet-poolController-api`](https://github.com/Xerolux/violet-poolController-api) repository (not in this repo). API-side fixes belong there and ship as a new PyPI release; then bump the pin in **`manifest.json`** (what HA installs) and in `requirements.txt` (the development mirror).
2. Local error handling is in `error_handler.py` (`VioletErrorCodes`)
3. Test with `tests/test_api.py` for HA-integration-side API tests
4. Retry/backoff logic is in the API package, **not** in `device.py` -
   `device.py` only polls and logs

### Updating Constants

1. Identify correct const_*.py file based on category
2. Add constant with clear naming
3. Update imports in `const.py` if needed
4. Document usage in docstrings

## Dependencies

**What Home Assistant installs** (from `custom_components/violet_pool_controller/manifest.json`,
`requirements`):
- `violet-poolController-api>=0.0.41` - the API client, from PyPI. `aiohttp`
  and `voluptuous` come from Home Assistant itself and are not declared here.

**Development mirror** (`requirements.txt`, two lines - this is *not* what HA
reads):
- `homeassistant>=2027.1.0b0`
- `violet-poolController-api>=0.0.41`

**Development tools** (`requirements-dev.txt` - **the single source of truth
for these floors**; `tox.ini` installs this file rather than repeating them,
and `pyproject.toml` has no `dev` extra):
- `ruff>=0.15.16` - Linter and formatter
- `mypy>=2.1.0` - Static type checker
- `pytest>=9.0.3` - Test framework
- `pytest-cov>=7.1.0` - Coverage plugin
- `pytest-asyncio>=1.3.0` - Async test support
- `pytest-homeassistant>=2027.1.0b0` - HA test helpers (Home Assistant's own harness)
- `zeroconf` - imported directly by the discovery tests

## Important Notes

1. **Thread Safety**: The coordinator serializes polling with a single `_api_lock` (see device.py). Service handlers call the API directly; command serialization is handled by the external package's rate limiter.

2. **State Handling**: Switches support states 0-6 with specific meanings:
   - States 0, 2, 5, 6 = Device OFF (standby, rule-blocked, emergency rule, manual off)
   - States 1, 3, 4 = Device ON (scheduled, emergency-rule priority, manual forced)
   - Composite states like `"3|PUMP_ANTI_FREEZE"` provide additional context about operational modes
   - All states are defined in `DEVICE_STATE_MAPPING` in the `violet_poolcontroller_api` package (`const_devices.py`)

3. **Multi-Controller**: The integration supports multiple pool controllers on
   the same Home Assistant instance. Devices are keyed on the config entry id
   (`(DOMAIN, entry_id)`), and entity unique ids are `{entry_id}_{key}` - not
   on the API URL, so moving a controller to a new IP keeps its entities.

4. **SSL/TLS Security**: `DEFAULT_USE_SSL` and `DEFAULT_VERIFY_SSL` are both
   `False`. Turn them on wherever the certificate is trusted; the traffic
   carries the controller password.

5. **Fault Tolerance**: DMX scene updates and other non-critical operations are fault-tolerant and won't crash the integration if they fail.

6. **Calibration History**: The integration parses calibration history from the controller API, handling various date formats and edge cases.

7. **Version Consistency**: Keep version numbers in sync across **five**
   places - `manifest.json`, `const.py`, `custom_components/violet_pool_controller/.version`,
   `pyproject.toml` and the "Current Integration Version" line in this file.
   The `versions` job in `validate.yml` compares all five; releases
   additionally require the tag to match and a
   `## Version X.Y.Z (YYYY-MM-DD)` section in `CHANGELOG.md` (that section
   becomes the release page).

8. **Code Quality**: Always run `ruff check --fix` before committing. The integration maintains 0 ruff errors and 0 mypy errors; both are enforced by CI.

9. **Home Assistant Compatibility**: Integration requires HA 2027.1.0b0+. That floor is what lets the code target one API instead of branching: 2026.12 introduced `Undefined` and `UpdateFailedUnreachable`, which the code imports directly, 2026.8 scoped device identifiers to the config entry and gave a device a single `config_entry_id`, 2026.9 introduced child devices (the sub-devices in `device_hierarchy.py` register through `async_get_or_create_child` and `ChildDeviceInfo`), and 2026.11 brought native climate temperatures and made probatio the schema engine. Installations set up before 2026.9 migrate to child devices in place on the next setup. The HA runtime Python version is managed by Home Assistant; the standalone API package supports Python 3.12+. Use modern type annotations (`X | None` not `Optional[X]`) and `collections.abc` imports.

10. **Recovery Behavior**: There is no recovery loop in this repository. Read
    retries (exponential backoff capped at 30 s, `CONF_RETRY_ATTEMPTS`
    attempts) happen in the API package; commands are sent exactly once; a
    failed setup is retried by Home Assistant's `ConfigEntryNotReady`
    handling. Do not document a backoff schedule or attempt limit here that
    the code does not implement - the previous "10s → 300s, max 10 attempts"
    was entirely fictional.

11. **API Package (external dependency)**: `api.py`, `utils_rate_limiter.py`, `utils_sanitizer.py`, `const_api.py`, and `const_devices.py` live in the standalone [`violet-poolController-api`](https://github.com/Xerolux/violet-poolController-api) repository and are published to PyPI as `violet-poolController-api`. Import from `violet_poolcontroller_api.*`. **Do not install it editable** while working on this repo: mypy cannot follow an editable install's import hook and will report every API import as missing. `pip install -r requirements-dev.txt` installs the wheel, which ships `py.typed`.

12. **Diagnostics**: The integration supports Home Assistant's built-in diagnostics download (`diagnostics.py`). Sensitive fields are redacted automatically. Access via HA UI → Devices → Download diagnostics.

13. **ZeroConf Discovery**: Controllers are auto-discovered on the local network via `discovery.py`. Manually adding a controller via the config flow remains supported.

14. **🔒 Security Architecture** (CRITICAL): This integration follows a **strict passive-first, read-only security model**:
    - **Never assumes device state** — always reads actual state from controller
    - **Never restores state on startup** — no "device was on, turn it back on" logic
    - **Only acts on explicit user commands** — all state changes require conscious user action
    - **All inputs validated** — XSS, injection, path-traversal protection via `InputSanitizer`
    - **Rate limited** — token bucket algorithm prevents API flooding
    - **Unsafe outputs are opt-in** — dosing, backwash and refill
      (`UNSAFE_SWITCH_KEYS`) are created disabled unless
      `CONF_ALLOW_UNSAFE_SWITCHES` is set, and go through `SafetyGuard`
      (cooldowns + restart-safe auto-stop timers, scoped per config entry)
    - **Silent auth failures are surfaced** — `AuthReportingAPI` raises the
      `controller_requires_auth` repair issue on the first rejected command
    - See [SECURITY.md](./SECURITY.md) for full architecture documentation and security checklist
    - Run security tests: `pytest tests/test_security_principles.py -v`
