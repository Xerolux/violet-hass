# Architecture Overview

**Violet Pool Controller** – Home Assistant Integration

> The API client is developed in its own repository
> [`violet-poolController-api`](https://github.com/Xerolux/violet-poolController-api)
> and published to PyPI. Home Assistant installs it from the `requirements`
> list in `manifest.json` (`violet-poolController-api>=0.0.39`);
> `requirements.txt` is the development mirror of that list, not what HA reads.

---

## High-Level Structure

```
violet-hass/
├── custom_components/violet_pool_controller/    # HA Integration
│   ├── __init__.py                     # Integration entry point
│   ├── device.py                       # Device + Coordinator
│   ├── entity.py                       # Base entity class
│   ├── config_flow.py                  # Config/options UI
│   ├── const.py                        # Constants hub
│   ├── const_sensors.py                # Sensor definitions
│   ├── const_features.py               # Feature flags
│   ├── [entity platforms]/             # sensor, binary_sensor, switch, climate, cover, number, select, light, update, button
│   ├── [services]/                     # service_*.py + service_schemas.py
│   ├── [helpers]/                      # error_handler, diagnostics, discovery, etc.
│   ├── [utilities]/                    # config_flow_utils/, sensor_modules/
│   ├── manifest.json                   # HA integration metadata
│   ├── strings.json                    # UI strings
│   └── translations/                   # Multi-language support (10 languages)
│
├── tests/                              # Test suite
│   ├── conftest.py                     # Pytest fixtures
│   ├── test_*.py                       # unit, platform and scenario tests
│   └── getReadings_spec.json           # API mock data
│
├── docs/                               # Documentation
│   ├── wiki/                          # Bilingual wiki pages
│   └── [other docs]
│
├── CLAUDE.md                           # Developer instructions
├── ARCHITECTURE.md                     # This file
├── CONTRIBUTING.md                     # Contribution guidelines
├── README.md                           # Project overview
└── [CI/CD, config files]
```

---

## Core Architecture Patterns

### 1. **Coordinator Pattern** (Data Updates)

```
VioletPoolDataUpdateCoordinator (HomeAssistant's DataUpdateCoordinator)
  ├── _async_update_data()              # Polls device every N seconds
  ├── data: VioletReadings              # Latest device state
  ├── _setpoint_cache: dict             # Optimistic write cache (invalidated on poll)
  └── async_update_listeners()          # Notifies all subscribed entities
```

- **Single source of truth** for device data
- **Reduces API calls** – all entities read from shared data
- **Smart caching** – setpoint writes show immediately, polls restore live data

### 2. **Device Class** (Hardware Abstraction)

```
VioletPoolControllerDevice
  ├── api: VioletPoolAPI                # HTTP client (public)
  ├── async_update()                    # Fetch readings from controller
  ├── available: bool                   # Connection status
  ├── device_info: dict                 # HA device metadata
  └── diagnostics                       # Health metrics, latency, request rate
```

- **Encapsulates hardware communication**
- **Recovery is not implemented here.** Retries live in the API package
  (exponential backoff capped at 30 s, `max_retries` from
  `CONF_RETRY_ATTEMPTS`, reads only), and a failed setup is retried by Home
  Assistant's own `ConfigEntryNotReady` handling. The integration adds no
  recovery loop, attempt counter or backoff schedule of its own.
- **Single `_api_lock`** serialises polling
- **Smart logging** with throttling (5-minute intervals)

### 3. **Entity Architecture** (10 Platforms)

Each entity type extends `CoordinatorEntity` + `VioletPoolControllerEntity`:

| Platform | Purpose | Count |
|----------|---------|-------|
| **sensor** | Numeric readings (temp, pH, ORP, etc.) | 40+ |
| **binary_sensor** | Digital inputs, alarms, status | 20+ |
| **switch** | Multi-state device control (pump, heater, dosing) | 30+ |
| **climate** | Thermostat (pool heater) | 2 |
| **cover** | Pool cover control (open/close/stop; no position) | 1 |
| **number** | Setpoint inputs | 10+ |
| **select** | Mode selection | 5+ |
| **light** | DMX scenes - **on/off only**, no RGB or brightness | 5+ |
| **update** | Firmware updates | 1 |
| **button** | Manual actions | 1 |

**Key Features**:
- **Safe data access** via `get_value()`, `get_float_value()`, etc.
- **Optimistic updates** for user feedback
- **State interpretation** (multi-state switches → boolean conversion)

### 4. **Multi-State Switch Logic**

Pool devices support states 0-6:
- `0, 2, 5, 6` = OFF (standby, rule-blocked, emergency, manual)
- `1, 3, 4` = ON (scheduled, emergency, manual forced)
- **Composite states** like `"3|PUMP_ANTI_FREEZE"` provide context (operational modes)

All mappings in `DEVICE_STATE_MAPPING` (API package).

### 5. **Service Architecture** (Control & Diagnostics)

```
VioletServiceManager                       # resolves coordinators + devices
  └── VioletServiceHandlers                # services.py composes these
      ├── service_mixins/                  # one mixin per subject area
      │   ├── pump.py, dosing.py, climate.py, cover.py
      │   ├── extension.py, rules.py, system.py
      │   └── _validation.py               # shared argument checks
      ├── VioletControlServiceHandlers     # service_control.py
      ├── VioletDiagnosticServiceHandlers  # service_diagnostics.py
      ├── VioletRefillOverflowServiceHandlers  # refill_overflow_service.py
      └── VioletControlClient              # http_control.py, the *_http family

  Guards every command passes through:
      ├── SafetyGuard      (safety_guard.py)  cooldowns + restart-safe auto-stop
      ├── AuthReportingAPI (auth_guard.py)    turns silent auth rejects into a repair
      └── UNSAFE_SWITCH_KEYS (const.py)       dosing/backwash/refill are opt-in

  Schemas: service_schemas.py + refill_overflow_schemas.py (Voluptuous)
```

- **Rate-limited** API calls (respects controller limits)
- **Serialized** by rate limiter (no concurrent conflicts)
- **Error handling** with user-friendly messages
- **Device targeting** – single or multi-device operations

---

## Data Flow

### Polling Cycle
```
Timer (every 10s default)
  ↓
VioletPoolDataUpdateCoordinator._async_update_data()
  ↓
VioletPoolControllerDevice.async_update()
  ↓
VioletPoolAPI.get_readings()  [HTTP GET /getReadings?ALL]
  ↓
VioletReadings(data)  [Typed data class]
  ↓
[Cache invalidation for setpoint keys present in new data]
  ↓
coordinator.data = new_readings
  ↓
async_update_listeners()  [Notify all entities]
  ↓
Entities update state in HA
```

### Write Flow (Example: Set Temperature)
```
User sets pool heater to 28°C
  ↓
climate.async_set_target_temperature(28.0)
  ↓
VioletPoolAPI.set_device_temperature(...)  [HTTP GET /setFunctionManually?...]
  ↓
Response: {"success": true}
  ↓
coordinator.update_setpoint_cache(<the setpoint key present in the readings>, 28.0)
  ↓
async_update_listeners()  [Immediate feedback]
  ↓
User sees 28°C immediately (optimistic)
  ↓
[Delayed refresh triggered]
  ↓
Next poll returns 28°C (cache invalidated, live data wins)
```

---

## API Package (External Dependency)

### Design
- **Published to PyPI** as `violet-poolController-api`
- **Installed by HA** from PyPI (see `requirements.txt`)
- **Source**: standalone repository [`violet-poolController-api`](https://github.com/Xerolux/violet-poolController-api)
- **Development**: `pip install violet-poolController-api` (or clone the standalone repo)

### Key Components

**VioletPoolAPI** – HTTP Client
```python
api = VioletPoolAPI(
    host="192.168.1.100",
    use_ssl=False,       # DEFAULT_USE_SSL is False
    username="admin",
    password="password",
    verify_ssl=False,    # DEFAULT_VERIFY_SSL is False
    timeout=10,
    max_retries=3,       # reads only; commands are sent exactly once
)
readings = await api.get_readings()  # -> VioletReadings (dict-like, typed)
response = await api.set_switch_state("PUMP", "ON")  # {"success": bool}
```

**Rate Limiter** – Token Bucket Algorithm
- Prevents API flooding
- `API_RATE_LIMIT_REQUESTS = 10` per `API_RATE_LIMIT_WINDOW = 1.0 s`, burst 3
- Applied to retries as well: a timed-out request no longer bypasses it

**Circuit Breaker** – Fault Tolerance
- States: CLOSED (normal) → OPEN (failing) → HALF_OPEN (recovery) → CLOSED
- Prevents cascade failures
- Configurable thresholds

**Input Sanitizer** – Security
- XSS prevention
- Injection protection
- Path traversal blocking
- Safe parameter handling

---

## Configuration Flow

```
User triggers config flow
  ↓
config_flow.py (async_step_user, async_step_zeroconf)
  ↓
[Validation: IP, credentials, SSL, timeout, retry attempts]
  ↓
_test_connection()  [Verifies controller is reachable]
  ↓
get_grouped_sensors()  [Auto-discover available sensors]
  ↓
Auto-detect active features  [Which pool features are enabled]
  ↓
async_create_entry()  [Store config]
  ↓
__init__.py: async_setup_entry()  [Load coordinator + platforms]
```

### Features Detected
- Filter (pump, runtime)
- Heating (heater, solar, runtime)
- LED lighting (DMX, RGB)
- pH/chlorine dosing
- Flocculation
- Covers
- Backwash
- PV surplus
- Digital inputs/rules

---

## Error Handling

### Error Codes (`error_handler.py`)
```python
VioletErrorCodes
  ├── Network Errors (TIMEOUT, CONNECTION, DNS, SSL)
  ├── API Errors (TIMEOUT, RATE_LIMITED, INVALID_RESPONSE, JSON_DECODE)
  ├── Auth Errors (INVALID_CREDENTIALS, WEAK_PASSWORD, SESSION_EXPIRED)
  ├── Config Errors (INVALID_INPUT, DUPLICATE_ENTRY)
  └── Circuit Breaker (OPEN, HALF_OPEN)
```

### Recovery Strategy
- **Smart logging** with throttling (5-min intervals for repeated errors)
- **Read retries** in the API package: exponential backoff capped at 30 s,
  `max_retries` from `CONF_RETRY_ATTEMPTS` (1-10, default 3)
- **Commands are never retried** - a retried dosing command doses twice
- **Failed setup** is retried by Home Assistant itself
  (`ConfigEntryNotReady`); the integration keeps no attempt counter
- **User-friendly messages** in UI (translated)

---

## Security Model

See [SECURITY.md](./SECURITY.md) for full architecture.

**Key Principles**:
1. **Passive-first** – Never assume device state, always read actual state
2. **No state restoration** – Don't restore "on" state after restart
3. **Explicit user actions only** – No automations that change state without user command
4. **Input validation** – All user inputs sanitized
5. **Rate limiting** – Prevent API abuse
6. **SSL/TLS** – Off by default (`DEFAULT_USE_SSL`/`DEFAULT_VERIFY_SSL` are
   `False`, because controllers ship self-signed on a local network);
   switch both on in the config flow where the certificate is trusted

---

## Testing Infrastructure

### Test Suites
- **Unit tests** – Device, API, config flow, services
- **Integration tests** – Full setup + entity creation
- **Platform tests** – Individual entity types
- **Security tests** – Input sanitization, state handling

### Test Configuration
- `asyncio_mode = auto` (automatic async handling)
- `asyncio_default_fixture_loop_scope = function` (isolated event loops)
- **Mock data** – `getReadings_spec.json` (real API response example)

### Continuous Integration
- Python 3.12-3.14 matrix: ruff on all three, mypy + pytest + coverage on 3.14
- Home Assistant: the harness pin (currently 2026.11.3), floor 2026.11.0
- Security scanning (CodeQL, TruffleHog, Trivy)

---

## Diagnostics & Observability

### Built-in Sensors
- **Connection latency** (ms)
- **System health** (0-100%)
- **API request rate** (req/min)
- **Error codes** (controller-reported issues)
- **Calibration history** (sensor calibration timestamps)

### Diagnostic Export
- HA → Download diagnostics
- Includes: poll history, connection metrics, error logs
- Automatically redacts: passwords, usernames

### Debug Logging
Home Assistant's own per-integration debug logging, or in `configuration.yaml`:

```yaml
logger:
  logs:
    custom_components.violet_pool_controller: debug
```

The `get_live_trace_snapshot` and `export_diagnostic_logs` services return
recent activity without touching the log configuration.

---

## Performance Considerations

### Polling Interval
- Default: 10 seconds (`DEFAULT_POLLING_INTERVAL`)
- Configurable: 10-3600 seconds (`MIN_POLLING_INTERVAL`/`MAX_POLLING_INTERVAL`
  in `config_flow_utils/constants.py`)
- Trades off freshness vs. API load

### Data Structures
- **Poll history**: Fixed-size deque (maxlen=1000)
- **Latency tracking**: Deque (maxlen=360) for 1-hour rolling average
- **Cache**: Setpoint cache (invalidated per poll)

### Concurrency
- **API lock** (`_api_lock`) – the coordinator's single lock; serialises polling
- **No race conditions** – coordinator ensures a single update at a time
- Service handlers call the API directly; command serialisation is the API
  package's rate limiter, not a second lock here

---

## Deployment

### Home Assistant Integration
- **Minimum HA**: 2026.11.0 (declared in `hacs.json`; Python is whatever that
  release manages)
- **Distribution**: built-in Marketplace (HA 2026.11+) + GitHub releases
- **Installation**: Marketplace → search "Violet Pool Controller" → Install

### API Package
- **Published to PyPI**: `violet-poolController-api`
- **Versioned independently** from integration
- **Supports**: Python 3.12+

### Updates
- **Release workflow** (`.github/workflows/release.yml`)
  - Tag `v*.*.*` → runs the quality gate, then creates the GitHub release
  - **Verifies** that `manifest.json`, `const.py`, `pyproject.toml`,
    `.version` and CLAUDE.md all carry the tag's version. It does not write
    them - bump them yourself before tagging, or the release fails.
  - Requires a `## Version X.Y.Z (YYYY-MM-DD)` section in `CHANGELOG.md`;
    that section becomes the release page
- **Dev releases** (`v*-dev.<sha>`) from `.github/workflows/dev-release.yml`,
  after a green validation of a push to main
- **API releases** happen in the
  [`violet-poolController-api`](https://github.com/Xerolux/violet-poolController-api)
  repository, from a `workflow_dispatch` run and plain `v*` tags

---

## Key Files Reference

| File | Purpose |
|------|---------|
| `device.py` | Device + Coordinator (core) |
| `entity.py` | Base entity class |
| `compat.py` | Cross-version resolution of HA's "no name set" sentinel |
| `config_flow.py` | UI configuration |
| `error_handler.py` | Error code mappings |
| `service_*.py`, `service_mixins/` | Service implementations |
| `safety_guard.py` | Cooldowns + restart-safe auto-stop for unsafe outputs |
| `auth_guard.py` | Reports silent auth rejections as a repair issue |
| `device_hierarchy.py` | Child-device layout in the device registry |
| `entity_cleanup.py`, `entity_selection.py` | Entity pruning and feature gating |
| `runtime_data.py` | Per-config-entry runtime state |
| `sensor.py`, `switch.py`, etc. | Entity platforms |
| `manifest.json` | HA metadata + dependencies |
| `CLAUDE.md` | Developer instructions |
| `SECURITY.md` | Security architecture |

---

## Development Workflow

### Setup
```bash
python3.14 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

### Quality Assurance
```bash
python -m ruff check custom_components/ --fix
python -m mypy custom_components/
pytest -v
```

### Before Commit
- Ruff: 0 errors
- Mypy: type checking passes
- Tests: all green
- Git: conventional commits

---

> This file carries no version footer on purpose. The previous one said
> "Version 2.0.0 + 0.0.33, Last Updated 2026-06-16" while the integration was
> at 2.6.x - a hand-maintained stamp that nothing checked. The authoritative
> versions live in `custom_components/violet_pool_controller/manifest.json`
> and in `manifest.json`'s `requirements` list; CI compares them on every run.
