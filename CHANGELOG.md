# Changelog - Violet Pool Controller

> **This integration is built in my spare time — and it is completely free.**
> If it makes life with your pool easier and you would like to support the
> development, I would be delighted. No obligation, but hugely motivating! 😊☕

[![Sponsor on GitHub](https://img.shields.io/badge/Sponsor%20on%20GitHub-ea4aaa?logo=githubsponsors&logoColor=white&style=for-the-badge)](https://github.com/sponsors/xerolux)
[![Join on Patreon](https://img.shields.io/badge/Join%20on-Patreon-141518?logo=patreon&logoColor=white&style=for-the-badge)](https://www.patreon.com/c/Xerolux)
[![Tip on Ko-fi](https://img.shields.io/badge/Tip%20on%20Ko--fi-ff5e5b?logo=ko-fi&logoColor=white&style=for-the-badge)](https://ko-fi.com/xerolux)
[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-xerolux-ffdd00?logo=buy-me-a-coffee&logoColor=black&style=for-the-badge)](https://www.buymeacoffee.com/xerolux)
[![PayPal](https://img.shields.io/badge/PayPal-xerolux-0070ba?logo=paypal&logoColor=white&style=for-the-badge)](https://paypal.me/xerolux)
[![Tesla Referral](https://img.shields.io/badge/Tesla-Referral-cc0000?logo=tesla&logoColor=white&style=for-the-badge)](https://ts.la/sebastian564489)

⭐ **[Leave a star on GitHub](https://github.com/Xerolux/violet-hass/stargazers)**

---

This changelog is written in English (see the language policy in
[CLAUDE.md](./CLAUDE.md)). The section for a version becomes the text of its
GitHub release page automatically — what is not written here is not told to
anyone there either.

Each entry leads with its upgrade notes: what changes on update, whether
rolling back is safe, and what is worth switching on.

> **Historical note:** entries up to and including 2.5.7 were written in German,
> before the language policy existed. They are kept as they were published.

## Version 2.8.6 (2026-12-31)

2.8.6 makes the integration ready for Home Assistant 2027.1 and makes that the minimum: the action editor now hides service fields that do not apply, and no entry is lost to Home Assistant's new cleanup of duplicate unique IDs.

### ⚠️ Upgrade notes

- **⚠️ Breaking: Home Assistant 2027.1 or newer is required.** Do not update to 2.8.6 on Home Assistant 2026.12 or older: the integration declares 2027.1.0b0 and the service descriptions use `visible` conditions, which Home Assistant introduced in 2027.1. Update Home Assistant first, or stay on 2.8.5. Home Assistant 2027.1.0 is released on 6 January 2027; until then only the beta carries it, so the Marketplace offers 2.8.6 to nobody on the stable channel.
- **Rolling back to 2.8.5 restores support for Home Assistant 2026.12.** No entry, option or setting is migrated by this release, so a rollback changes nothing else.
- **A second entry for one controller now stays as it is.** Home Assistant 2027.1 removes a config entry whose unique ID another entry already has, devices and entities included. Such a pair could arise from the old discovery behaviour (see 2.8.5). The integration no longer hands that ID to an entry that has none, so nothing is removed on this update. Remove a duplicate entry yourself if you have one; the log names it.

### ✨ New

- **The action editor shows only the fields that apply.** Thirteen fields in nine services appear only while they matter: pump speed only for `speed_control`, the pump duration only for the timed pump actions, the dosing duration only for `manual_dose`, the PV pump speed only for `activate`, the sequence delay only for `sequence`, the target temperature for heater and solar only for `on`, the duration and safety override for backwash and refill only for `run` and `fill`, and speed and action of `control_pump_http` only while `force_off` is off. Actions written in YAML keep accepting the fields as before.

### 🐛 Bugfixes

- **No entry is sacrificed to Home Assistant's duplicate cleanup.** Since 2.8.5 an entry without a unique ID receives one on setup. When a second entry for the same controller already carries that ID, both ended up with the same ID: Home Assistant showed a repair, and from 2027.1 on it removes the lower-ranked entry with its devices and entities at start. The ID is now only assigned when no other entry of the integration has it, and a warning names the entry that holds it. Discovery still recognises the controller by its host address, so it is not offered as a new device.

### 💼 Maintenance

- **Home Assistant 2027.1.0b0 is now the minimum.** `hacs.json` and the requirements declare the beta, so only the beta channel carries the integration until the final release; the five automation blueprints declare 2027.1.0, the release that beta leads up to, because a blueprint cannot name a pre-release. The complete suite passes against Home Assistant 2027.1.0b0 (1624 tests) as well as against 2026.12.0. The documentation now describes the restart after a Marketplace update as the notice at the top of Settings, which replaces the repair in 2027.1.

## Version 2.8.5 (2026-12-22)

2.8.5 stops Home Assistant from offering a controller that is already set up as a second, discovered device, and raises the minimum to Home Assistant 2026.12.

### ⚠️ Upgrade notes

- **⚠️ Breaking: Home Assistant 2026.12 or newer is required.** Do not update to 2.8.5 on Home Assistant 2026.11 or older: the integration imports `Undefined` and `UpdateFailedUnreachable`, which Home Assistant introduced in 2026.12, so it no longer loads there. Update Home Assistant first, or stay on 2.8.4.
- **Rolling back to 2.8.4 restores support for Home Assistant 2026.11.** No entry, option or setting is migrated by this release, so a rollback changes nothing else — it can only bring back the stray discovery card described below.
- **A stray "discovered" card goes away on its own.** After the update, reload the integration once (Settings → Devices & services → your Violet → ⋮ → Reload) or restart Home Assistant. The setup now dismisses a discovery that is still waiting for a controller any entry already points at. No setting or entry changes.

### 🐛 Bugfixes

- **A controller set up by hand is no longer offered as a second device.** Home Assistant starts a discovery flow as soon as a controller announces itself, and it keeps that flow waiting under "Discovered" — shown as `violet-2._http._tcp.local` — until someone answers it. Whoever set the controller up through "Add Integration" instead left that flow behind: Home Assistant starts no second flow for the same service while one is waiting, so the flow's own "already configured" check never ran again and the card stayed for good. Setting up an entry now aborts such waiting discoveries of that controller, by IP address or hostname alike. A discovery of a controller that is not set up is still offered.

### 💼 Maintenance

- **Home Assistant 2026.12 is now the minimum.** `hacs.json`, the requirements and the five automation blueprints declare 2026.12.0, so Home Assistant no longer imports a blueprint into an installation the integration does not run on. The compatibility shims that resolved `Undefined` and `UpdateFailedUnreachable` on 2026.11 are gone; both are imported from Home Assistant directly. CI runs one Home Assistant lane, 2026.12.0, and the separate floor lane is removed.

### ❤️ Thanks

- **H-R reported the second discovered controller on the poolsteuerung.de forum**, with a screenshot of the card under "Discovered" (22 December 2026).

## Version 2.8.4 (2026-12-15)

### Bug Fixes

- **Multi-controller DMX sequence closure bug fixed.** The background task
  running a DMX scene sequence now binds its target controller API, scene list,
  and device ID per iteration instead of capturing loop variables by late
  binding, so multi-device service calls execute on every targeted controller.
- **Empty dosing daytime updates are skipped.** Calling
  `handle_set_dosing_daytime` without `day_start` or `day_end` now logs a
  warning and returns early instead of sending an empty `set_config({})`
  request.

### Improvements & Cleanup

- **Preserved exception chains in service handlers.** Cover, dosing, and pump
  service error handlers now use `raise HomeAssistantError(...) from err` so
  original tracebacks are retained for diagnostics.
- **Code quality and typing polish.** Removed a redundant key-suffix check in
  `VioletControlClient.set_config`, added explicit `strict=False` to the
  diagnostics snapshot `zip()`, and added the missing `HomeAssistant` type
  annotation on `VioletServiceManager.__init__`.

## Version 2.8.3 (2026-12-06)

### Improvements

- **Polls against an unreachable controller log at info instead of error.**
  Home Assistant 2026.12 introduced `UpdateFailedUnreachable` for polls that
  fail because the device or service cannot be reached, and the coordinator
  logs that subclass at info instead of error level. Polls that fail at the
  network level - a refused connection, a DNS failure, a timeout, including
  the exceptions the API client wraps around them - raise it now. Failures
  where the controller did answer (authentication, SSL, server and
  rate-limit errors) keep the error level they had, and so do the repair
  issue and the one error line that mark a controller unavailable after the
  configured number of consecutive failures. On Home Assistant 2026.11,
  which does not have the class, the shim resolves to plain `UpdateFailed`
  and nothing changes.

### Cleanup

- **Two dead code paths from the time `DeviceInfo` could be a dict are
  gone.** Reading the controller device's identifiers and writing the
  controller's serial number still went through branches for a dict-shaped
  `DeviceInfo`; on every supported release it is a dataclass, so those
  branches could never run.

## Version 2.8.2 (2026-12-06)

Home Assistant 2026.12 compatibility, and documentation that matches the
Marketplace which replaced HACS.

### Fixes

- **Type checking passes on Home Assistant 2026.12.** The `Undefined` sentinel
  2026.12 introduced is final to `mypy`, and the resolver in `compat.py`
  assigned it to a name twice: two type errors as soon as type checking runs
  against that release, which the current CI lane does now. The sentinel is
  resolved through an untyped interim instead, and the 2026.11 fallback is
  read with `getattr` as well. Runtime behaviour is unchanged on 2026.11 and
  2026.12; the deprecated aliases are still never touched on 2026.12.
- **Device info tests use the dataclass API.** Home Assistant 2026.12
  deprecates every dict-style use of `DeviceInfo` and `ChildDeviceInfo`
  (removal announced for HA Core 2027.12) and rejects it in test code on the
  spot: four tests in `test_device_hierarchy.py` failed on 2026.12.0 for that
  reason, and nine reads in `test_device.py` still used the deprecated
  access. All of them read attributes now, and the device hierarchy tests
  build on a real `DeviceInfo` instead of a plain dict.

### Marketplace

- **Listed under Water → Pools & spas.** The manifest declares the
  Marketplace category `water.pools_spas` and the connectivity `network`
  (local network). The HACS validation in CI had been warning about the
  missing category.
- **README and wiki use the Marketplace links.** The "My Home Assistant"
  button opens the repository through `marketplace_repository`, the
  successor of the `hacs_repository` redirect. The steps to find and install
  the repository are hidden on the Marketplace's repository page, where they
  only repeated what the Install button does.
- **Installation instructions follow the Marketplace.** They no longer tell
  you to restart after installing: Home Assistant says so itself through a
  repair when a restart is needed, for example after an update.
- **The dashboard guide is Marketplace-only.** The HACS path it still
  described was for Home Assistant 2026.8–2026.10, below the supported
  minimum. Custom cards only need a browser reload, and every search term
  in the card table opens your own Marketplace.
- **Diagnostics no longer report a HACS version.** The exported diagnostic
  log had a `HACS:` line that read `hass.data["hacs"]`; the Marketplace keeps
  nothing there, so the lookup is gone.

### Validation

- CI runs the complete suite against fixed HA **2026.11.0** and **2026.12.0**
  environments (harness `pytest-homeassistant` 2026.11.0 and 2026.12.0) and
  checks the installed HA version explicitly. Type checking runs against
  2026.12.0.
- The minimum required HA version remains **2026.11.0**.

## Version 2.8.1 (2026-12-01)

### Fixes

- **No more deprecation warnings for the undefined sentinel on Home Assistant
  2026.12.** Home Assistant 2026.12 renamed its "no name set" sentinel to
  `homeassistant.helpers.typing.Undefined` and deprecated the `UNDEFINED` and
  `UndefinedType` aliases the integration imported, logging a warning per
  restart on affected cores (removal announced for HA Core 2027.12). The
  sentinel is now resolved once by the new `compat.py` module: the new name
  when the installed core has it, the old one on Home Assistant 2026.11 and
  older, where no deprecation exists. Identity semantics are unchanged —
  entity names still fall back to the device name exactly as before.

## Version 2.8.0 (2026-12-01)

The minimum supported Home Assistant version is now **2026.11.0**, and the
cover finally moves again.

### Breaking

- **Home Assistant 2026.11.0 or newer is required.** The integration now
  targets the 2026.11 APIs directly: sub-devices register as child devices
  through `async_get_or_create_child`/`ChildDeviceInfo` (installations set up
  before 2026.9 migrate in place on the next setup), the climate entities use
  the native temperature API, and schemas are built with probatio, the schema
  engine Home Assistant has shipped since 2026.9. All runtime compatibility
  branches for Home Assistant 2026.8–2026.10 have been removed. On 2026.11
  every supported installation installs through the built-in Marketplace; the
  separate HACS instructions only applied to releases below the new floor and
  have been retired from the documentation.

### Fixes

- **Cover commands are sent in the firmware's own grammar and work again.**
  The cover entity's OPEN/CLOSE/STOP commands were rejected by the controller
  with `ERROR I DON'T KNOW THIS OUTPUT WRONG SPELLING OR NOT SUPPORTED` (the
  log showed "Cover command 'OPEN'/'CLOSE' may have failed"): the generic
  four-field form `COVER_OPEN,PUSH,0,0` was sent where the controller expects
  the bare function name `COVER_OPEN`. Fixed in the API package
  ([violet-poolController-api 0.0.41](https://github.com/Xerolux/violet-poolController-api/releases/tag/v0.0.41)),
  which this release pins.

### Development

- **The test harness moved from `pytest-homeassistant-custom-component` to
  Home Assistant's own `pytest-homeassistant`.** The third-party harness's
  last release covers Home Assistant 2026.10.4 and its README declares the
  package broken; Home Assistant core now publishes the replacement itself.
  The 62 test modules were moved over, the CI lanes now test 2026.11.3
  (current) and 2026.11.0 (floor), and `pytest.ini` disables the respx plugin
  as the new harness requires. A local checkout must uninstall the old
  harness first — the two packages supply overlapping fixtures.

## Version 2.7.7 (2026-11-04)

Review feedback from the HACS submission.

### Security

- **`set_system_service` now requires a Home Assistant administrator.** The
  service enables and disables system services on the controller itself
  (SSH, FTP, Samba, cloud tunnel, support tunnel) and therefore changes the
  security posture of a device in the network — it is not a pool operation.
  It is now registered through
  `homeassistant.helpers.service.async_register_admin_service`, so Home
  Assistant rejects calls from non-admin users with `Unauthorized` before
  the handler runs. The schema, the response and the admin experience are
  unchanged; `get_system_services_status` remains readable for everyone.

### Docs

- **Installation instructions cover the new Marketplace.** From Home
  Assistant 2026.11, HACS is built into Home Assistant as the Marketplace
  (Settings → Marketplace) and HACS itself can no longer be installed. The
  README and the wiki now describe the Marketplace path first and keep the
  HACS path for Home Assistant 2026.8–2026.10. Nothing changes for updates:
  the Marketplace uses the same catalog (`hacs/default`) and the same
  `hacs.json`.

## Version 2.7.6 (2026-10-29)

A small Home Assistant warning fix.

### Fixes

- **pH number entities no longer warn about their unit.** The pH setpoint and
  the LSI/CSI pH input numbers declared the device class `ph` together with
  the unit `pH`, which Home Assistant rejects — that device class carries no
  unit. Home Assistant logged a warning for each of the three entities and
  would stop accepting them in 2027.5. The redundant unit is removed; the
  device class stays, and the entities behave exactly as before.

## Version 2.7.5 (2026-10-18)

Home Assistant 2026.10 compatibility and reproducible release validation.

### Fixes

- **Schema type checking works with Probatio.** Home Assistant changed its
  schema engine while preserving the `voluptuous` runtime import. Static
  checking could not follow that alias and reported 130 errors, stopping CI
  before the tests ran. Integration schemas now consistently use the same
  engine, with a voluptuous fallback for older supported HA releases.
- **Reconfiguring a controller has one reload owner.** Connection changes
  reload through the existing update listener; the config flow no longer
  schedules a second reload. Polling-only changes remain dynamic. Zeroconf
  updates also leave reloading to that listener. This removes use of a
  deprecated helper/listener combination which HA rejects from 2026.12.

### Compatibility preparation

- Climate entities provide native temperature properties, with legacy aliases
  only on HA releases that require them. This prepares for HA 2026.11's API
  change while preserving the supported 2026.8-2026.10 behavior.
- Grouped entities construct Home Assistant's actual `ChildDeviceInfo` type;
  controller identifiers and optional device-info fields also support the
  dataclass representation announced for HA 2026.11. These changes prepare for
  that release; they do not claim a complete test run against unreleased HA.

### Validation

- CI now runs the complete suite against fixed HA **2026.8.3** and
  **2026.10.2** environments, and checks the installed HA version explicitly.
  Type checking runs against current stable HA. Regression tests cover
  reconfiguration reload ownership, native temperatures and typed child devices.
- The minimum required HA version remains **2026.8.0**.

## Version 2.7.4 (2026-10-06)

Follow-up to the forum report behind 2.7.3: the daily dosing values were
present again in the controller's API response, but Home Assistant never
showed them. Root cause in the integration: data-dependent sensor entities
(daily dosing totals, dosing states, runtimes, composite states, extra
diagnostics) were only created when their key was part of the **first**
coordinator poll. When that poll ran inside a controller restart window —
exactly when key groups go missing — the entities simply never existed, and
no later poll could bring them back without a manual reload.

### Fixes

- **fix: sensors for keys that appear after the first poll now get their
  entities.** The data-dependent sensor creation was split into an idempotent
  helper that records handled keys, and a coordinator listener re-runs it on
  every update: keys missing at setup (controller restart window, firmware
  dropping a computed group) get their entity as soon as the controller
  returns the key — without a config reload. Late entities are merged into
  the registry-cleanup tracking so they survive the orphan sweep.
- **fix: re-running sensor creation no longer duplicates entities.** The
  standard-sensor loop now records the keys it created; previously a second
  run would have re-created every standard sensor.

## Version 2.7.3 (2026-10-02)

One report from the poolsteuerung.de forum, fixed at the root: after a
controller restart/timeout the daily Chlor/pH-Minus dosing sensors turned
`unknown` and stayed that way, because the poll request asked for
`getReadings?ALL` and the controller only returns the computed field groups —
daily dosing totals (`DOS_*_DAILY_DOSING_AMOUNT_ML`), canister amounts,
remaining range — when the request explicitly carries the `DOSAGE`
feature-flag token (the `getReadings.js` query language treats these tokens
as feature flags, not filters; the same applies to `RUNTIMES`,
`PUMPPRIOSTATE`, `BACKWASH` and `SYSTEM` for their respective fields).

### Fixes

- **fix: daily dosing sensors stay `unknown` after a controller restart.**
  The API package now requests `ALL,DOSAGE,RUNTIMES,PUMPPRIOSTATE,BACKWASH,SYSTEM`
  in every poll (`violet-poolController-api` 0.0.40, pinned in `manifest.json`),
  so all computed fields come back on every firmware state. Verified against a
  live controller on firmware 1.2.5: the extended query returns exactly the
  same 419-key payload as plain `ALL`, so nothing changes where plain `ALL`
  already worked. The user-facing workaround from the forum (a `rest_command`
  plus re-query automation) is no longer needed.

### Dependencies

- `violet-poolController-api` >= 0.0.40 (was >= 0.0.39)
- Dependabot refreshes: github/codeql-action 4.38.2, trufflesecurity/trufflehog
  3.97.9, home-assistant/actions/hassfest pin, ruff >= 0.16.9, mypy >= 2.3.1,
  pytest-asyncio >= 1.4.0. The pytest >= 9.1.1 bump was rejected: the Home
  Assistant test harness (`pytest-homeassistant-custom-component` up to
  0.13.368) pins `pytest==9.0.3` exactly, so 9.1.x cannot be installed.

## Version 2.7.2 (2026-09-09)

Three findings from a live session against a running controller: switching the
pool light off took up to a minute to *confirm*, DMX scene toggles had the same
weakness, and the pool-health sensor reported an error for a module that was
never installed.

### ⚡ Commands confirm immediately - in both directions

Switching something **on** reflected within a second, while switching it **off**
could show the old state for 30-60 seconds. Two causes, both fixed:

- The controller sometimes serves a **stale readings snapshot** for a few
  seconds after it applies a command. The switch used to do one refresh 0.3 s
  after the command and then unconditionally drop its optimistic state - so a
  stale "still on" reading overwrote the just-confirmed OFF and the entity
  flipped back until the next poll (which adaptive idle back-off had stretched
  to 30-60 s). The optimistic state is now kept and the refresh repeated (up
  to three attempts, 2 s apart) until the controller data **confirms** the
  command; only then, or when the attempts run out, does the reported state
  win. A generation counter stops a superseded refresh task from clobbering a
  newer command.
- Command confirmations now use a **direct coordinator refresh** instead of
  the debounced one, which batches requests for up to 10 seconds. This
  benefits every entity that refreshes after a command: switches, climate,
  select, covers.

**DMX scene lights** get the same treatment: they previously had no optimistic
state at all and even waited for the debounced refresh inside the service
call. Scene toggles now respond immediately and confirm against fresh data.

### 🩺 Pool health: not-installed modules are not faults

`pool_health` reported **error** with "Extension Module 2 missing" on any
controller without a second relay extension - a valid configuration, not a
fault. Module detection latches once a module has been seen, so a False
presence flag can only ever mean "never installed" (the same applies to the
base module on standalone dosing units). Never-installed modules now surface
as **informational** ("Extension Module 2 not installed") instead of an error;
genuine problems (circulation, pressure, controller error codes, OmniTronic
valve) still flag the pool as unhealthy as before.

## Version 2.7.1 (2026-09-09)

Two things a running 2.7.0 installation reported: a German setup wizard that
had lost its safety warning, and 41 repair issues. Plus the eight non-German
language files, which turn out never to have been finished.

### 🚨 Safety

- **The German setup wizard showed no safety warning and no disclaimer.** Five
  descriptions in `de.json` had lost the `{placeholder}` carrying their text -
  `{warning}`, `{disclaimer_text}`, `{docs_de}`. Home Assistant compares a
  translated string's placeholders against English and, on any difference,
  **deletes the string**, so the German user did not get a damaged warning:
  they got no warning at all, silently, on the step that asks them to enable
  the unsafe switches. All five are restored, and a test now fails on any
  language whose placeholders diverge from English.

### 🧹 41 repair issues, and the sensors behind them

2.7.0 stopped declaring `state_class: measurement` on readings that are state
codes rather than measurements - the mean of DMX scene 3 and scene 7 is scene
5. Home Assistant had long-term statistics for all of them, so it raised one
repair issue per entity: 41 on a fully equipped controller.

Those entities are now gone entirely, because every one of them duplicated an
entity of the right type that already existed:

| Reading | Was | Is |
|---|---|---|
| `INPUT1`-`INPUT12`, `INPUT_CE1`-`INPUT_CE4` | 16 numeric sensors | `binary_sensor.*`, now enabled by default |
| `DMX_SCENE1`-`DMX_SCENE12` | 12 numeric sensors | `light.*` |
| `DIGITALINPUTRULE_STATE_..._1`-`_8` | 8 numeric sensors | `switch.dirule_1`-`_8`, now enabled by default |
| `DOS_*_USE` (5 channels) | 5 numeric sensors | `binary_sensor.*` - a 0/1 flag was never a measurement |

Dismissing the repair issues is not necessary: Home Assistant raises them for
entities that still exist, so they clear themselves once the entities are gone.
The old registry entries are removed automatically on the first start.

**What this changes for you:** the entity ids move from `sensor.` to
`binary_sensor.`, `light.` and `switch.`, so dashboards and automations that
named one of these 41 need updating. Their recorded history stays under the old
statistic id and can be deleted under **Developer tools → Statistics**.

Sensors that measure something were not touched. The canister contents and the
daily dosing amounts keep their statistics.

- **Digital inputs now follow the "Digital Inputs" option.** They were the one
  key space that ignored it, because the numeric sensors were never gated. If
  your digital inputs disappear after the update, switch the option on in the
  integration's settings.
- **Added the two names that were never written:** the switching rule 8
  stopwatch had no translation key at all and rendered as its raw key.

### 🌍 Translations

- **Seven language files were partly German.** They were originally filled by
  copying `de.json`, and every key never revisited since then still showed
  German. Dutch was the worst at 817 of 1301 keys - a Dutch user saw this
  integration mostly in German. Also fixed: Russian 235, Chinese 327, French
  246, Italian 183, Polish 118, Spanish 93.
- **And partly English.** Portuguese was missing 898 translations, Chinese 468,
  Polish and Russian 466 each, Dutch 325, Spanish 323.
- **Half-translated strings**, which no check could see because they are neither
  fully German nor fully English: `Расширение 1.1 Zuletzt Aus`,
  `扩展 1.1 Modus`, `Hardware: Extensiónsmodul 1`, 26 sensors per language
  ending in "Maximum"/"Minimum", and the controller-unreachable repair text -
  a whole German paragraph with only its last line translated.
- **Two Portuguese sensors named the wrong device**: the pH- dosing state read
  "Status de Retrolavagem" (backwash) and pH+ read "Status de Reabastecimento"
  (refill).
- Settled terms that each file used two ways at once, among them Dutch
  *terugspoeling* for backwash and Italian *controlavaggio*.
- **Stale translations — strings that still described what the integration used
  to do.** They were translated once and never revisited, so nothing noticed:
  the key is there, the placeholders match, the string renders. 173 of them
  across eight languages, German the worst affected with 24. Two are worth
  naming:
  - The datapoint selection still promised to choose "which sensors are
    displayed" in six languages, long after that step had come to decide
    switches, lights and controls as well.
  - `smart_dosing` named three chemicals where the controller has four, and
    never got the paragraph explaining that H₂O₂ is not offered — added when
    2.7.0 removed H₂O₂ for dosing the wrong chemical. **In German and Spanish
    the manual-dosing field still listed H₂O₂ as a choice**, so the text
    invited a user to pick an option that would have dosed chlorine.
  Also restored: bold headings and tip labels that had been dropped, the
  missing 🚨 safety line in the options menu, and the whole caution about the
  mandatory backwash duration, which German never had.
- **The text next to the unsafe-switches option named the wrong outputs.** In
  German it listed backwash, refill and *cover* — the cover is not one of them,
  dosing is — and it dropped the clause saying these switches require mandatory
  time limits through the services. Polish and Russian turned the same
  requirement into a passing remark. This is the one option in the integration
  that hands direct control of dosing to a dashboard, so its description is now
  identical in meaning across all nine languages.
- Option lists that had lost entries a third check found by counting the items
  inside them: `smart_dosing` offered four chemicals instead of five in Russian,
  Polish and Chinese; German named all five but left three of them in English;
  `set_can_amount` and `set_system_service` had dropped their German option
  lists entirely; and two German port hints had been swapped with each other.
- **Sixteen German strings still addressed the reader as "Sie"** where the rest
  of the file says "du" — among them the critical safety warning on the
  reconfigure step. The safety step had also lost the emoji that makes it
  stand out in the options menu.
- **`pt.json` is European Portuguese throughout now.** It was a mix: older
  strings said *Conexão*, *Configurações*, *Status*, *usuário*, *senha*, newer
  ones *Ligação*, *Definições*, *Estado*, *utilizador*, *palavra-passe*. The
  visible result was sibling entities in different registers — "Status da
  Bomba" next to "Estado da Bomba". 100 strings normalised, orthography
  included.
- Errors that carried the wrong heading (three languages gave "Login failed"
  the heading of the *next* error), a Polish "pool" that meant a pool of money,
  and an Italian "setup cancelled" that said the installation had been aborted.
- Two new tests hold this: one compares the markdown shape of every translated
  string against English, the other its placeholders.

### 🔧 Under the hood

- `device_registry.async_get_device` was deprecated by Home Assistant and stops
  working in 2027.8; replaced with `async_get_device_by_identifier`.
- Services are unregistered when the last config entry is unloaded.

## Version 2.7.0 (2026-09-08)

A full audit of the integration and of the API package it depends on. Two of
the findings could act on the pool without anyone asking, so read the first
section even if you skip the rest.

### 🚨 Safety

- **The auto-stop for water refill and backwash never ran.** Both armed a stop
  command naming `set_function_manually`, a method that exists on the
  integration's HTTP helper but **not** on the controller API object the timer
  resolves against. When the timer fired it found nothing to call, logged an
  error and gave up - at the far end of a refill, which is the one moment the
  timer exists for. The tests missed it because they used a mock that accepts
  any method name. Three things changed: the start command now carries the
  duration **to the controller**, so the valve closes on its own even if Home
  Assistant dies; the stop target is checked when it is armed, not when it
  fires; and the tests use a mock bound to the real API, so a wrong name fails
  the suite.
- **With two controllers, a stop could go to the wrong one.** Cooldowns and
  auto-stop timers were keyed by device key alone, and the stop was dispatched
  to whichever controller happened to load first. A refill started on the
  second controller could be stopped on the first, and a dosing cooldown on
  one blocked the same channel on the other. Everything is now keyed by
  `(config entry, device key)` and dispatched to the controller that started
  the operation.
- **`smart_dosing` with `action: stop` was blocked by its own cooldown.**
  Starting a dose armed a five-minute safety interval, and the interval was
  enforced for the whole service - including the `stop` that was meant to
  interrupt the dose. Stopping now always goes through.
- **`smart_dosing` with `dosing_type: H2O2` could dose the wrong chemical.**
  `stop` mapped H2O2 onto the chlorine channel and stopped **chlorine**, while
  `manual_dose` failed outright. H2O2 is removed from the dosing paths until
  the firmware mapping is confirmed; the H2O2 *configuration* services are
  unaffected.
- **`control_extension_relay` addressed relays that do not exist.** It built
  the key as `EXT<relay>_1`, so relay 3 became `EXT3_1`; the controller only
  has `EXT1_1`-`EXT1_8` and `EXT2_1`-`EXT2_8`. It also sent the numbers `4`,
  `6` and `0` - which are *states* the controller reports - where the command
  grammar expects `ON`, `OFF` and `AUTO`. The service now takes `bank` (1-2)
  and `relay` (1-8). **This is a breaking change to the service's fields.**

### 🐛 Fixes

- **A wrong password never reached the re-authentication dialog.** It was
  retried three times, turned into "not ready" and retried forever, so the
  integration sat there permanently instead of asking for the password.
- **Stale readings were presented as fresh.** The first four failed polls
  returned the previous data as a *successful* update, so entities kept showing
  old values as current - about five minutes' worth with adaptive polling.
  Every failed poll now marks the update as failed and the entities go
  unavailable, which is what Home Assistant expects.
- **Setting a value could snap back for up to a minute.** Setpoints and dosing
  modes are served from a configuration cache that is only re-read every 60
  seconds, and only the thermostats forced a re-read. Number and select
  entities now do too.
- **Services could not be called from the user interface.** Seventeen services
  demanded a target their definition never offered, so every call failed
  validation, and nine more were registered without any definition at all, so
  they appeared with no description and no fields. Calls that target an **area,
  floor or label** now work as well - previously they matched nothing and
  reported success anyway.
- **The thermostats invented a setpoint.** A controller value outside 20-35 °C
  (heater) or 20-40 °C (solar) was replaced by a fabricated 28 °C, and a write
  outside that range was silently dropped. Both ranges came from the
  integration, not from the controller, which accepts far more. A whirlpool at
  38 °C showed 28 °C and could not be changed.
- **The DMX lights were tied to the wrong feature.** Turning off "DMX Scenes"
  kept them; turning off "LED Lighting" removed them. The digital inputs
  ignored their feature switch entirely.
- Sensors could pick a different unit and device class depending on the value
  that happened to be present at startup, which corrupts long-term statistics.
- Status sensors reported German text to everyone, and PV surplus was decoded
  with the wrong scheme. They are proper enumerations now.
- Setup crashed out of all controller-provided names if a single hardware flag
  was non-numeric; the pump reported a speed and a power draw while it was in
  manual OFF; the diagnostics download exposed IP, MAC and serial numbers
  unredacted; a resolved-again controller kept a stale repair notice after a
  restart; and moving a controller to a new IP created a second device and left
  the old one behind with your name and area on it.
- Services and their manager were never removed when the last controller was
  unloaded, which left safety timers running and made a later reload skip
  registration.

### 🔒 The API package moves to 0.0.39

The pin is now `violet-poolController-api>=0.0.39`, which fixes two problems of
its own: a command that timed out could be **sent twice** (for the push-style
commands - the cover and the digital-rule trigger - that undid the change or
moved the cover again), and a request that waited out the rate limiter was sent
**without a token**, so every caller that had been waiting hit the controller at
once. Its `aiohttp<3.15` cap is also gone, which would have blocked
installation inside Home Assistant as soon as core moved past that version.

### 🧪 Tests

**475 tests were never actually running.** Home Assistant's test harness
re-installs its socket guard by subclassing `socket.socket` on every test, and
with the socket plugin disabled nothing ever put the original back - so the
subclass chain grew one level per test until everything after roughly the 950th
failed to even start. Splitting the suite in half hid it completely, because
each half passed. The suite now runs end to end: **1423 tests, all passing**,
with coverage measured at 64 % and the enforced floor raised from 40 % to 60 %.

### 📚 Documentation, CI and packaging cleanup

The documentation had drifted far enough from the code to be actively
misleading, and this release brings it back in line. Nothing here changes how
the integration behaves at runtime; what changes is that the written claims
about it are now true.

**Documentation corrected against the code:**

- `CLAUDE.md` claimed a `_recovery_lock`, an auto-recovery loop with a 10 s to
  300 s backoff and a 10-attempt limit, and SSL verification "enabled by
  default". None of those exist: there is one `_api_lock`, retries live in the
  API package, and `DEFAULT_USE_SSL`/`DEFAULT_VERIFY_SSL` are both `False`.
  It also listed 7 platforms in one place and 10 in another, and omitted
  `service_mixins/`, `safety_guard.py`, `auth_guard.py`, `device_hierarchy.py`,
  `entity_cleanup.py`, `entity_selection.py` and `sensor_modules/energy.py`.
- `ARCHITECTURE.md` pinned the API at 0.0.35, Home Assistant at 2026.1.0, and
  carried a hand-maintained "Version 2.0.0 + 0.0.33" footer. It documented a
  `POOL_TEMP_SETPOINT` constant and a `CONF_ENABLE_DIAGNOSTIC_LOGGING` option
  that do not exist, and a polling range of 5-300 s where the real range is
  10-3600 s.
- `SECURITY.md` named a reporting address on a domain the project does not
  own, cited line numbers that had moved, described a "Command Queue"
  component that was never built, and showed a test marked "(hypothetical)".
  It now points at `tests/test_security_principles.py` and documents the
  mechanisms that actually protect the pool: `UNSAFE_SWITCH_KEYS`,
  `SafetyGuard` (cooldowns plus restart-safe auto-stop timers, scoped per
  config entry) and `AuthReportingAPI`.
- `CONTRIBUTING.md` claimed Bronze while `manifest.json` declares platinum,
  listed an `api.py` that moved to the external package, and asked for a
  commit format that contradicted the project's conventional commits.
- The wiki called the integration an "add-on" on ten pages (a Home Assistant
  add-on is a supervisor container, a different thing), documented a
  `log_export` service whose real name is `export_diagnostic_logs`, and had
  version strings frozen at 2.3.0-beta.1 across nine files.

**Supply chain:**

- Every floating GitHub Action is pinned to a commit SHA: `hassfest`,
  `hacs/action`, `trufflehog` (three call sites) and `trivy-action`.
- `.zcode/plans/` and `.claude/settings.local.json` were tracked in git and
  are now removed and ignored.

**CI and packaging:**

- `requirements-dev.txt` is the single source of truth for dev-tool version
  floors. `tox.ini` installs it instead of repeating the list, and the unused
  `dev` extra is gone from `pyproject.toml`.
- `mypy_path` no longer points at a sibling checkout, so CI and a local run
  type-check the same installed package.
- The dev pre-release moved out of `validate.yml` into its own
  `dev-release.yml`, so `release.yml` no longer has to grant `contents: write`
  to the whole quality gate.
- `validate.yml` no longer cancels an in-flight release validation, and its
  lint-only Python 3.12/3.13 legs are labelled as lint rather than "Tests".
- The Pages build copies the whole `docs/` tree, so a new asset cannot
  silently 404.

**Tests:**

- The ~750-line stub Home Assistant layer (`conftest_ha_mock.py`,
  `conftest_api_mock.py`) is gone. A missing Home Assistant or API package now
  stops the run with an actionable message instead of producing a green run
  that tested the stubs. The obsolete `threading.enumerate` and timezone
  monkey-patches were removed with it.
- `tests/docker/` issued real pump ON/OFF commands against production hardware
  from a script called "test", and referenced a compose file that does not
  exist in this repository. Removed.
- The live hardware check scripts moved to `scripts/live/` and read their
  credentials inside `main()` rather than at import time.
- **475 of 1421 tests never actually ran.** `pytest.ini` disables the
  pytest-socket plugin, but the Home Assistant harness still calls
  `disable_socket()` in its own per-test setup hook - and that installs its
  guard by subclassing whatever `socket.socket` currently is. With nothing
  left to call `enable_socket()`, the subclass chain grew one level per test
  until, from roughly the 950th test on, every remaining test errored at setup
  with `RecursionError`. Running the suite in halves hid it. `conftest.py` now
  restores the socket in `pytest_runtest_teardown`, and the full suite is
  green: **1421 passed, 0 failed, 0 errors**.
- With the suite actually running, measured coverage is **64.48%**. The
  `fail_under` floor moves from 40 to 60; the ">80%" claim in CLAUDE.md is
  replaced by a pointer to the enforced number.
- `tests/test_language_policy.py` now scans Python sources for German prose
  and checks that the published documentation names the current version.

**Also:**

- The API client pin moves to `violet-poolController-api>=0.0.39`, which drops
  the `aiohttp<3.15` upper bound, stops retrying state-changing commands, and
  no longer bypasses the rate limiter on a timeout.
- All `Dashboard/*.yaml` headers and labels, `.gitattributes` and the badge
  alt texts in this file are English, per the language policy.

## Version 2.6.1 (2026-09-06)

### 🔌 Only the modules that are really there

The firmware reports every relay of both extension slots - with stale
values for modules that are not connected - so the controller device
claimed an "Ext2" that was never installed. Module presence now follows
the `SYSTEM_ext*module_alive_count` keys, the same signal the API
package already filters `getReadings` by; zombie relay keys that the
output-runtimes merge re-imports no longer register a module.

The module list also uses the names PoolDigital sells:

- `Ext1`/`Ext2` → **Relais-Erweiterung** (numbered only when two are attached)
- `Dosing` → **Dosier-Modul**; dosing integrated in the base module reads **Dosier-Funktion**
- `DMX` → **DMX-Modul**

The "Extension Modules" sub-device is renamed to **Relay Extension** in
all ten languages, and six new regression tests replay the live payload
that reported the phantom module.

## Version 2.6.0 (2026-09-06)

Two structural changes that spent a release cycle as 2.6.0-beta.1 and have
been verified against a live controller on Home Assistant 2026.9: the minimum
Home Assistant version moves up, and the sub-devices become child devices.
This release adds the discovery, translation and authentication repairs on
top.

### ⚠️ Home Assistant 2026.8 is now the minimum

`hacs.json` declared 2026.1.0 while the test suite has run against 2026.8 for
some time, and the device registry code carried a second code path purely to
keep 2026.1 - 2026.7 working. **The floor is now 2026.8.0.** If you run an older
Home Assistant, HACS will keep you on 2.5.x until you upgrade.

What this buys: 2026.8 scoped device identifiers to the owning config entry,
replaced `via_device` with `via_device_id`, and gave a device a single
`config_entry_id`. All three fallbacks are gone, so the registry code now
targets one API instead of guessing at runtime which one it is talking to.

### 🧩 Sub-devices are child devices on Home Assistant 2026.9

Home Assistant 2026.9 introduced **child devices**: a device that models a
logical part of one physical product. That is exactly what the twelve
sub-devices (Filter Pump, Heating, Dosing, …) are — while `via_device_id`, which
they used until now, has come to mean the opposite: connectivity between two
*separate* products, such as a hub and the devices behind it.

From 2026.9 the sub-devices are therefore registered as child devices of the
controller. On 2026.8 they stay as they were.

**Nothing is renumbered.** Registering a sub-device with the identifiers it
already has converts it in place and keeps its registry id, so entities stay
attached and every device-targeted automation keeps working. Home Assistant also
expands a parent device to its children when it resolves an action target, so an
automation aimed at the controller still reaches every entity below it.

What changes visibly: a child device carries no hardware identity of its own —
no manufacturer, model or firmware version — because those belong to the
controller it is part of. A child also inherits the controller's area unless you
give it one, which makes assigning a single sub-device to a room work properly.

### 🔍 Discovered controllers ask for their login

The zeroconf flow confirmed a discovered controller with a bare form that had
**no fields at all**: the entry was created with empty username and password,
and a controller that required authentication left you in a
"cannot connect" loop with no way to type credentials. The confirm step now
shows username and password fields (leave them empty if the controller runs
without a login), keeps the username when the test fails, and reports rejected
credentials as an authentication error instead of hinting at a network problem.

### 🚨 Rejected commands now explain themselves

A controller that asks for a login while its readings stay open - the exact
combination a discovery-created entry produces - failed every switch and
service call with a generic API error, and the first support request about
"cannot switch, auth?" has already arrived. Control commands now run through
an auth guard:

- the first rejected command raises a persistent, fixable **repair issue**
  ("Controller requires a login") instead of failing silently,
- its *Fix it* form asks for username and password, stores them and reloads
  the entry,
- the first command that goes through clears the issue on its own, so fixing
  the credentials any other way (reconfigure, options) heals it too,
- read failures stay on the coordinator path and keep triggering Home
  Assistant's native re-authentication prompt.

### 🌍 The setup dialogs follow your language again

Two things leaked English (or raw errors) into a German — or Spanish, French,
… — installation:

- The reconfigure menu showed **`Translation [formatjs Error:
  MISSING_VALUE] … controller_name`** instead of its description, and its radio
  labels ("Connection settings") were hardcoded English. The placeholder is now
  provided and the labels translate via `selector` entries.
- Main menu, options menu, pool type, disinfection method and the feature list
  used inline English labels; the pool type and disinfection translations even
  existed in the files but were never wired up. All of them now use
  `translation_key` with translations in all ten languages, and the English
  flow no longer references a missing `{docs_de}` link variable.

### 🧪 Tests & Quality

- The suite runs against **both** supported models: Home Assistant 2026.9.0b0
  (child devices) and 2026.8.3 (`via_device_id`), with `mypy` and `ruff` clean
  on each.
- A dedicated regression test covers the in-place migration: a sub-device
  registered the old way keeps its registry id and its entities when it becomes
  a child device.
- Twenty new tests cover the credential prompt in the discovery flow, the
  auth guard (issue raised on a rejected command, cleared on the next success,
  reads left to the coordinator), the credential repair flow and the
  translation wiring.

## Version 2.5.14-beta.1 (2026-08-27)

> **Pre-release.** This build exists to try the Home Assistant 2026.9 changes
> before 2026.9 is out. Please report anything odd — the stable 2.5.14 follows
> once the feedback is in.

### 🏠 Home Assistant 2026.9

Home Assistant 2026.9 continues the device registry rework that started in
2026.8. Nothing in the integration breaks on 2026.9 — every affected call keeps
working until Core 2027.8 — but three of them were still on the old API, and one
of them logs a warning on every use. All three are migrated:

- **Device lookups are scoped to the config entry.** The sub-device hierarchy
  resolved the controller device with `DeviceRegistry.async_get_device()`, which
  2026.9 reports as deprecated on every call. It now uses
  `async_get_device_by_identifier()`, matching the 2026.8 rule that identifiers
  are unique per config entry rather than globally.
- **Service targets read the owning config entry directly.** Resolving a
  coordinator from a `device_id` went through the `DeviceEntry.config_entries`
  compatibility shim; it now reads `DeviceEntry.config_entry_id`, the single
  owner a device has since 2026.8. The lookup also accepts the child device
  entries that 2026.9 can return.
- **The parent link type-checks again.** 2026.9 removed the deprecated
  `via_device` key from the `DeviceInfo` type, which the pre-2026.8 fallback
  branch still set.

Both migrated call sites keep their fallback for Home Assistant 2026.1 - 2026.7,
which remains the supported floor, so older releases behave exactly as before.

Nothing else in 2026.9 affects this integration: the removed `battery_level`
vacuum property, the domain-prefixed LLM tool names and the changed
`persistent_notification` event type are all unused here. Firmware updates now
require an administrator account to install or skip — that is a Home Assistant
permission change, the update entity itself is unaffected.

### 🧪 Tests & Quality

- The full suite (865 tests) and `mypy` were run against **Home Assistant
  2026.9.0b0** as well as 2026.8.3; both are clean, and the suite produces no
  deprecation warnings on 2026.9.
- The device hierarchy tests use the same config-entry-scoped lookup as the
  integration, so they stay warning-free too.
- The test harness floor moved to `pytest-homeassistant-custom-component`
  0.13.357 (Home Assistant 2026.8.3) and stays open-ended, so CI picks up the
  first harness release built against 2026.9 on its own.
- The changelog policy check understands pre-release versions. It accepted
  three numbers only, so a beta looked like a version with no changelog section
  — and a release page is built from exactly that section.

## Version 2.5.13 (2026-08-24)

### 🐛 Fixed

- **Dosing timestamps no longer appear in the future.** Violet firmware can
  encode local wall-clock time in Unix-shaped fields, which made Home Assistant
  apply the timezone offset a second time. The integration now detects the
  controller's timestamp convention from `CURRENT_TIME_UNIX`, converts local
  wall-clock epochs with the Home Assistant timezone (including daylight-saving
  time), and keeps compatibility with controllers that report real Unix epochs.
- **Uninitialised “last canister reset” values no longer show dates centuries
  ahead.** Invalid future sentinels in completed-event fields are now exposed as
  unknown, matching their actual “never occurred” meaning.
- **Chlorine canister volume is offered on standalone dosing modules.** Each
  canister control now uses its own reported volume as a presence indicator, so
  it remains available even when the standalone payload omits the corresponding
  output-state fields.

### 🧪 Tests & Quality

- Added regression coverage for local wall-clock epochs, real Unix epochs,
  millisecond future sentinels, and standalone canister presence detection.

## Version 2.5.12 (2026-08-22)

### 🐛 Fixed

- **Firmware updates were reported as failed even though they had succeeded.**
  Some controllers never return to `STANDBY` after rebooting into the new
  firmware and keep serving the final contents of `/home/violet/log/update.log`.
  Progress tracking then ran until the ten-minute safety net expired and logged
  an error for an update that had actually completed.
  The update entity now records the installed and target firmware version when
  tracking starts and re-reads them every 30 seconds while polling. A changed
  installed version — or one that reached the target — ends tracking as a
  success no matter what the state string still reports, and the safety net
  performs one final version check before declaring failure.
- **A leftover update log no longer starts pointless progress tracking.**
  When the controller advertises an available version that already matches the
  installed one, there is nothing left to install, so a lingering non-`STANDBY`
  state is treated as leftover output: neither the startup probe nor
  `async_install` begins tracking for it. An empty available version is
  deliberately *not* treated as stale, so a genuine update on a controller that
  has not yet reached the update server is still tracked.

### 🔧 Maintenance

- Updated the GitHub Actions used by the workflows: `actions/setup-python` 6 → 7,
  `actions/configure-pages` 5 → 6, `actions/deploy-pages` 4 → 5,
  `actions/upload-pages-artifact` 4 → 5, and `github/codeql-action` 4 → 4.37.4.

## Version 2.5.11 (2026-08-22)

### 🐛 Fixed

- **Persistent Zeroconf rediscovery for configured controllers:**
  The duplicate discovery check has been improved with canonical host/URL normalization (`normalize_host`) and multi-attribute discovery matching. Entries configured with URL schemes (`http://`, `https://`), explicit ports (`:80`), hostnames (`violet.local`, `violet`), or secondary/IPv6 addresses are now reliably recognized across all Zeroconf announcements, preventing repeated "New device discovered" notifications.
- **`VioletHealthSensor` notification counter confusion:**
  `last_error_id` in `/getReadings` is an incrementing notification log sequence ID (e.g. `904`), not a 4-digit error code. The health sensor now inspects actual active error keys (`ERROR`, `ERROR_1`..`ERROR_9`, `LAST_ERROR`) rather than misreporting harmless update notices as `Unknown code: 0904`.
- **Error code zero-padding resolution:**
  `error_codes.py` now resolves both zero-padded (`0002`, `0010`, `0120`) and unpadded (`2`, `10`, `120`) error codes consistently.

### 🧪 Tests & Quality

- Added comprehensive tests for zeroconf discovery duplicate matching (`ZeroconfServiceInfo`, URL formats, hostnames, and IP changes).
- Added unit tests for error code lookups and `VioletHealthSensor` problem collection.
- Configured mypy path mapping in `pyproject.toml` for seamless static type checking across the integration.

## Version 2.5.10 (2026-08-21)

### 🐛 Fixed

- **Home Assistant kept offering an already configured controller as a new
  discovery.** Reported on the forum: *"Home Assistant still keeps finding new
  Violet Pool Controllers and offering to install them"*. The config flow aborts
  a zeroconf discovery by comparing unique ids - but an entry created before the
  flow assigned one carries `None`, so nothing ever matched and the same
  controller came back on every announcement. Entries without a unique id are
  given one at setup, and zeroconf now also aborts when any entry already points
  at that host, whichever key it is stored under (`host`, or the legacy
  `base_ip`) and whatever device id it uses. A genuinely new controller is still
  discovered.

### 🧪 Tests

- 12 new tests: the backfill assigns the id, leaves an existing one alone,
  understands the legacy key, keeps the device id part of the id, and does not
  raise on an entry that names no host; the host check recognises a configured
  controller even without a unique id and still lets a different address
  through.

## Version 2.5.9 (2026-08-20)

### 🔧 Changed

- **The API client requirement moves to `>=0.0.38`.** The manifest is what
  Home Assistant installs from, so the fixes in that release only reach users
  through this bump. 0.0.38 turns two exception messages the library raised in
  German into English - `sanitize_device_key()` and `sanitize_api_parameter()`
  reported `"Device-Key darf nicht leer sein"` and `"API-Parameter darf nicht
  leer sein"` to their callers - and translates the comments, docstrings and
  log messages of the sanitizer and rate limiter. The controller's own error
  strings stay German on purpose: they reproduce what the hardware reports,
  and a test now asserts they are not "cleaned up".

## Version 2.5.8 (2026-08-20)

The first release written under the language policy: English, because this
section becomes the release page every HACS user reads.

### 📖 Documentation

- **English is now binding for everything written into this repository.**
  `release.yml` lifts a version's changelog section verbatim onto the GitHub
  release page, so the language of `CHANGELOG.md` was never an internal
  detail - every release page this project had published was German, on an
  integration distributed through HACS and read by people who do not speak it.
  `CLAUDE.md` now states the rule as a table covering the changelog, release
  notes, commit messages, branch names, pull request titles and bodies, code
  comments, docstrings, log and exception text, the top-level documents,
  workflow files and test names.
- **Two exceptions, both language by definition:** `translations/*.json` - that
  *is* the localisation - and the `.de.md` half of the bilingual wiki, where
  the English page is written first and the German one translates it.
- The changelog header, which declared itself German, and the installation and
  support blocks `release.yml` appends to every release page are now English.
  Entries up to and including 2.5.7 stay German: they are already published as
  release pages, and rewriting them would change the record without changing
  what anyone saw.

### 🧪 Tests

- 8 new tests: the current version must have a changelog section, no entry
  after 2.5.7 may use a German section heading, the header must not declare
  itself German again, the workflow boilerplate must stay English, and
  `CLAUDE.md` must actually carry the policy.

## Version 2.5.7 (2026-08-19)

Patch-Release: Wer Elektrolyse **und** Chlordosierung gleichzeitig betreibt, kam
an einen seiner beiden Sollwerte gar nicht heran.

### 🐛 Behoben

- **Bei zwei aktiven Dosierkanälen war ein Sollwert unerreichbar.** Die
  Steuerung führt Redox- und Chlor-Sollwert **pro Kanal** — die Chlordosierung
  unter `DOSAGE_chlorine_*`, die Elektrolyse unter `DOSAGE_electrolysis_*`. Seit
  2.5.4 liest die Integration den Kanal, der regelt, statt immer den
  Chlor-Kanal. Dabei blieb aber offen, dass **beide Kanäle gleichzeitig** laufen
  können: eine Elektrolysezelle neben einer Chlorpumpe. In dem Fall entschied
  sich die Integration für den Chlor-Kanal — der Elektrolyse-Sollwert war dann
  in Home Assistant weder sichtbar noch änderbar, obwohl die Steuerung ihn
  aktiv regelt.

  Sind beide Kanäle eingeschaltet, entsteht jetzt für jeden Sollwert eine
  **zweite Entität**: „Redox-Sollwert (Elektrolyse)" und „Chlor-Sollwert
  (Elektrolyse)". Sie liest und schreibt ausschließlich den Elektrolyse-Kanal,
  die bestehende Entität bleibt unverändert beim Chlor-Kanal. Anlagen mit nur
  einem Kanal ändern sich nicht — weder in der Anzahl der Entitäten noch in
  ihren IDs.

### 🧪 Tests

- 15 neue Tests: beide Kanäle aktiv, jeder für sich, keiner gesetzt und
  fehlende Daten; dass die zweite Entität eine eigene Unique-ID bekommt und
  ihren Schreibzugriff auf dem Elektrolyse-Schlüssel landet statt über den
  ORP-Helfer der API; und dass beide neuen Namen auf Deutsch und Englisch
  übersetzt sind.

## Version 2.5.6 (2026-08-19)

Patch-Release: der Wärmepumpen-Blueprint schrieb eine Freigabetemperatur, die
der Controller gar nicht annimmt — und die Anleitung ließ den einen Schritt
offen, den ein Blueprint nicht selbst erledigen kann.

### 🐛 Behoben

- **Freigabetemperatur lag außerhalb dessen, was der Heizer annimmt.** Die
  optionale Funktion hält den Violet-Heizsollwert hoch, damit der Controller
  das Ventil offen lässt und die Wärmepumpe Durchfluss sieht. Voreingestellt
  waren **40 °C**, die Climate-Entität des Heizers nimmt aber nur **20–35 °C**:
  Sie verwirft den Wert mit einer Log-Warnung, statt einen Fehler zu werfen —
  die Freigabe lief also bei jedem Durchlauf ins Leere, ohne dass es auffiel.
  Der Regler geht jetzt bis 35 °C und ist auf 35 voreingestellt. Wer die
  Funktion bisher mit dem Standardwert genutzt hat, muss die Automatisierung
  einmal neu speichern (oder den Wert auf 35 ziehen), damit sie wirkt.

### 📖 Dokumentation

- **Der Helper wird jetzt Schritt für Schritt erklärt.** Ein Blueprint kann
  keine Helfer anlegen — das ist der eine Schritt, der von Hand passieren muss,
  und ohne ihn hat die Automatisierung nichts, wogegen sie regeln könnte. Wiki
  (DE/EN) und Blueprint-Beschreibung nennen jetzt den Klickpfad und die
  konkreten Werte (Zahl-Helper, 20–32 °C, Schrittweite 0,5, Einheit °C).
- **„Die Temperatur nur am Helper einstellen"** steht jetzt dort, wo es zählt:
  Der Blueprint schreibt den Helper auf die Wärmepumpe durch, ein direkt an
  deren Karte eingetippter Wert wird beim nächsten Lauf überschrieben.
- Die Beispielkarte nennt die heutige Entity-ID des Poolwasser-Sensors
  (`..._pool_water`) und weist auf die ältere deutsche Schreibweise hin.
- Blueprint-`VERSION` auf 1.2.0.

### 🧪 Tests

- 2 neue Tests (799 → 801): Die Freigabetemperatur des Blueprints muss
  innerhalb der Grenzen liegen, die `climate.py` für den Heizer setzt — der
  Test liest beide Seiten und schlägt an, wenn eine davon wandert. Dazu ein
  Test, dass die Blueprint-Beschreibung die Helper-Anleitung wirklich enthält.

## Version 2.5.5 (2026-08-19)

Patch-Release: drei Punkte aus dem Forum. Der OneWire-ROM-Code stand doppelt in
der Liste, einmal davon als Temperatur, und ein Teil der Entitätsnamen blieb
bei deutschem Home Assistant englisch.

### 🐛 Behoben

- **OneWire-ROM-Code doppelt, einmal als 0,0 °C.** Die Steuerung meldet
  denselben ROM-Code unter mehreren Schreibweisen (`onewire1_rcode`,
  `onewire1_romcode`, `onewire1romcode`). Erkannt wurde nur die dokumentierte;
  jede andere landete in der Regel „alles mit *onewire* im Schlüssel ist eine
  Temperatur" und erschien als zweite Entität mit 0,0 °C neben der richtigen.
  ROM-Codes werden jetzt anhand ihrer Form erkannt — unabhängig von der
  Schreibweise, immer als Text, nie mit Einheit — und pro Fühler wird nur noch
  **eine** Entität angelegt. Welche das ist, entscheidet der Wert: die
  Schreibweise mit echtem ROM-Code gewinnt. Die überzähligen Entitäten
  verschwinden beim Neustart von selbst; die richtige behält ihre Entity-ID.
- **Entitätsnamen teilweise englisch.** 63 Werte hatten keinen Übersetzungs-
  eintrag und fielen damit auf einen aus dem Schlüssel gebauten Namen zurück —
  aus `MEMORY_USED` wurde „Memory Used", aus `onewire1romcode`
  „Onewire1Romcode". Sie heißen jetzt auf Deutsch und Englisch, was sie sind
  (u. a. Speicher, Konfigurationsstand, Trägerplatinen-Infos, Lebenszeichen der
  Module, Lichtszenen, Pumpenstufen, Abdeckungs-Kontakte, Fehlercodes).
- **Hardware-Erkennung doppelt angelegt.** Die intern erzeugten `HW_*`-Marker
  („Basismodul erkannt" & Co.) gibt es als diagnostische Binärsensoren. Zu
  jedem davon entstand zusätzlich ein Textsensor mit englischem Namen
  („Hw Base Module"); dieser Doppelgänger entfällt.

### 📖 Dokumentation

- **Was die „Bade-KI" ist**, steht jetzt im Wiki (Entities): Es ist die
  Badebetriebs-Erkennung über den Überlaufbehälter — steigt dessen Füllstand
  innerhalb der eingestellten Zeit um den eingestellten Betrag, war jemand im
  Becken, und die Steuerung schaltet die Filterpumpe ein. Die deutschen Namen
  der fünf Entitäten sagen das jetzt auch: statt „Bade-KI Letzter Füllstand"
  heißt es „Bade-KI: Füllstand Überlaufbehälter". **Entity-IDs ändern sich
  dadurch nicht** — die werden aus den englischen Namen gebildet.

### 🧪 Tests

- 29 neue Tests (770 → 799): Erkennung aller ROM-Code-Schreibweisen, genau eine
  Entität pro Fühler samt Auswahl-Logik, kein Temperatur-Fallback mehr, keine
  Doppelung der Hardware-Marker — sowie eine Übersetzungsabdeckung, die für
  jeden dokumentierten Controller-Wert einen deutschen **und** englischen Namen
  verlangt.

## Version 2.5.4 (2026-08-19)

Patch-Release: zwei Meldungen aus dem Forum. Der ORP-Sollwert zeigte auf
Elektrolyse-Pools einen fremden Wert an, und abgewählte Features boten ihre
Sensoren in der Sensor-Auswahl weiterhin an.

### 🐛 Behoben

- **ORP- und Chlor-Sollwert kamen vom falschen Dosierkanal.** Der Controller
  führt die Sollwerte pro Kanal: die Chlordosierung unter
  `DOSAGE_chlorine_*`, die Salzelektrolyse unter `DOSAGE_electrolysis_*`.
  Beide Schlüssel existieren immer, gelesen wurde aber nur der Chlor-Kanal —
  auf einem Pool, der über Elektrolyse dosiert, also ein Wert, den niemand
  pflegt. Aus 710 mV am Gerät wurden so 770 mV in Home Assistant, beim
  Chlor-Sollwert dasselbe Bild. Läuft die Elektrolyse ohne Chlordosierung,
  liest und schreibt die Integration jetzt den Elektrolyse-Kanal; Pools mit
  Chlorpumpe bleiben unverändert. Fehlen die Elektrolyse-Schlüssel (ältere
  Firmware), gilt weiterhin der Chlor-Kanal.
- **Abgewählte Features boten ihre Sensoren weiter zur Auswahl an.** Wer unter
  „Features aktivieren/deaktivieren" Solar abwählte, fand sämtliche
  `SOLAR*`-Werte anschließend trotzdem unter „Sensoren auswählen" und musste
  sie dort ein zweites Mal abwählen. Grund: nur die rund 60 kuratierten
  Schlüssel trugen eine Feature-Zuordnung, der Rest des Schlüsselraums galt als
  feature-unabhängig. Präfix-Regeln schließen die Lücke jetzt für alle
  Features — allgemeine Eingänge (`ADC*`, `IMP*`, `INPUT*`) bleiben bewusst
  ungebunden, weil sie unabhängig von Features nützlich sind. Wird ein Feature
  später wieder aktiviert, kommen die vorher ausgewählten Sensoren von selbst
  zurück: die Auswahl bleibt gespeichert, auch solange sie ausgeblendet ist.

### 🧪 Tests

- 42 neue Tests (728 → 770): Kanal-Erkennung aus den `DOSAGE_*_use`- und
  `DOS_*_USE`-Flags, Lesen und Schreiben beider Sollwerte je Kanal inklusive
  Fallback auf den Chlor-Kanal, sowie die Feature-Zuordnung des Schlüsselraums
  und die gefilterte Sensor-Auswahl.

## Version 2.5.3 (2026-08-18)

Patch-Release: die beiden pH-Kanäle stritten sich um dieselbe Entity-ID.
**Bestehende Entity-IDs bleiben, wie sie sind** — die Korrektur wirkt auf neu
angelegte Entitäten. Keine Migration nötig.

### 🐛 Behoben

- **pH- und pH+ beanspruchten dieselbe Entity-ID.** `slugify` macht aus beidem
  `ph`, also blieb von `Dosing pH-` und `Dosing pH+` nur ein
  `switch.violet_pool_controller_dosing_ph` übrig; der zweite bekam von Home
  Assistant ein `_2` angehängt — und welcher der beiden das war, hing an der
  Reihenfolge, in der die Plattform sie gerade anlegte. Betroffen waren 16
  Paare: der Dosierschalter, die Modus-Auswahl, der Kanister-Sollwert und 13
  Sensoren (Status, Laufzeit, Tagesmenge, Kanisterinhalt, Reichweite,
  Dosiertyp, Zeitstempel, Kanister-Reset). Die englischen Namen schreiben das
  Vorzeichen jetzt aus („pH Minus" / „pH Plus"), damit jede Entität ihre eigene
  ID bekommt. **Die deutschen Anzeigenamen bleiben unverändert** bei „pH-" und
  „pH+".
- **Zehn tote Übersetzungsschlüssel entfernt.** Zu jedem
  Dosierstatistik-Sensor gab es eine zweite Schreibweise
  (`dos_1_cl_total_can_amount_ml` neben `dos_1_cl_total_can`), die nie
  angezeigt wurde, aber dieselbe ID beanspruchte und beim Aufräumen jedes Mal
  als Konflikt auftauchte.

### 🔧 Technisch

- **Automatisches Forum-Posting aus dem Release-Workflow entfernt.** Die Option
  wurde nie benutzt; damit entfallen auch die vier Forum-Zugangsdaten als
  Secrets im Release-Pfad. Releases werden weiterhin wie bisher gebaut und
  veröffentlicht.

### 🧪 Tests

- 5 neue Tests (723 → 728): keine zwei englischen Entitätsnamen dürfen
  innerhalb einer Plattform auf dieselbe Object-ID verschleifen — das prüft
  `strings.json` und `en.json` vollständig, nicht nur die pH-Paare. Dazu ein
  Test, der die einzige verbleibende Doppelung dokumentiert: `onewireN_rcode`
  und `onewireN_romcode` sind zwei Schreibweisen derselben Firmware-Angabe, von
  denen ein Controller immer nur eine liefert.

## Version 2.5.2 (2026-08-18)

Patch-Release: neun Entity-IDs, die noch die in 2.5.0/2.5.1 korrigierte falsche
Bezeichnung im Namen tragen, werden einmalig umbenannt. **Achtung: Entity-IDs
ändern sich** — Dashboards und Automationen, die genau diese neun IDs
referenzieren, müssen angepasst werden. Alle anderen Entitäten bleiben
unangetastet.

### 🐛 Behoben

- **Die Entity-ID blieb auf der falschen Bezeichnung stehen.** Home Assistant
  bildet eine Entity-ID einmalig bei der Registrierung und schreibt sie danach
  nie wieder um. Ein korrigierter Anzeigename half also nichts: die
  Elektrolyse-Restlaufzeit hing weiter unter
  `sensor.violet_pool_controller_elektrolyse_kanisterinhalt_ml` — eine Laufzeit
  in Stunden, deren ID einen Kanisterfüllstand in Millilitern behauptet.
  Betroffen sind genau die neun Entitäten, deren Bezeichnung in 2.5.0/2.5.1
  falsch war: die drei Elektrolyse-Sensoren, die fünf `DOS_*_USE`-Flags und
  `CPU_TEMP_CARRIER`. Sie wandern jetzt beim nächsten Start auf die ID, die
  eine Neuinstallation ohnehin vergeben würde, und jede Umbenennung steht als
  Warnung im Log.
- **Umbenannt wird nur, was die falsche Bezeichnung wirklich enthält.** Wer
  eine dieser Entitäten selbst umbenannt hat, behält seine ID. Ist die
  Ziel-ID schon belegt, passiert ebenfalls nichts — zwei kaputte Entitäten
  wären schlimmer als eine unschöne ID. Beim ersten Start einer neuen
  Installation gibt es nichts umzubenennen.

### 🔧 Technisch

- **Die beiden pH-Kanäle bekommen unterscheidbare IDs.** „pH-" und „pH+"
  werden beide zu `ph` verschliffen, die zwei `_USE`-Sensoren hätten sich also
  dieselbe ID geteilt. Die englischen Namen heißen deshalb „pH Minus Dosing
  Configured" und „pH Plus Dosing Configured"; die deutschen Anzeigenamen
  bleiben wie sie sind.

### 🧪 Tests

- 10 neue Tests (713 → 723): die gemeldete Umbenennung selbst, Idempotenz über
  mehrere Starts, eine vom Nutzer gewählte ID bleibt stehen, eine belegte
  Ziel-ID wird nicht überschrieben, Entitäten außerhalb der Tabelle werden nie
  angefasst, und eine korrigierte Bezeichnung darf nie wieder auf ihre eigene
  Wortliste passen — sonst würde die ID bei jedem Start weiterwandern.

## Version 2.5.1 (2026-08-18)

Patch-Release direkt hinter 2.5.0: die Elektrolyse-Tagesproduktion bekommt die
Einheit, die 2.5.0 offengelassen hat. **Keine Migration nötig**, Entity-IDs,
Unique IDs und die API-Paarung bleiben unverändert.

### 🐛 Behoben

- **Elektrolyse-Tagesproduktion zählt Chlor, jetzt auch mit Einheit.** In 2.5.0
  hatte der Sensor keine Einheit mehr, weil Milliliter für eine Zelle sicher
  falsch sind — was er stattdessen zählt, war offen. Geklärt: eine
  Salzwasser-Elektrolyse wird in **Gramm Chlor pro Stunde** ausgelegt (Faustregel
  Pool-Volumen in m³ ÷ 4, ein 50-m³-Pool also rund 12 g/h), der Controller
  zählt in **Milligramm**. Der Sensor trägt jetzt `mg` und ist als Gewicht
  gekennzeichnet — damit bietet Home Assistant die Umrechnung auf Gramm direkt
  in den Entitätseinstellungen an, ohne Template-Sensor.
  *Hinweis:* Wer 2.5.0 schon installiert hat, bekommt für diesen Sensor noch
  einmal den Hinweis auf einen Einheitenwechsel.

### 🧪 Tests

- Der Test zur Tagesproduktion prüft jetzt Milligramm und die Gewichts-Device-Class
  statt „keine Einheit"; die Zuordnung Masse-Einheit → Device Class deckt
  `mg`, `g` und `kg` ab.

## Version 2.5.0 (2026-08-18)

Minor-Release mit zwei Schwerpunkten: die Datenpunkt-Auswahl gilt jetzt für
**alle** Plattformen statt nur für Sensoren, und eine Reihe von Entitäten trägt
endlich den Namen, der zu ihrem Messwert passt — angefangen bei der
Elektrolyse, die nie einen Kanister hatte. **Kein Entitätsverlust durch das
Update** — eine Migration auf Config-Entry-Version 3 friert den heutigen Stand
ein; das Ausmisten bleibt danach deine Entscheidung. Entity-IDs, Unique IDs und
die API-Paarung bleiben unverändert.

### 🐛 Behoben

- **Elektrolyse: „Kanisterinhalt (ml)" war die falsche Bezeichnung.** Aus dem
  Forum gemeldet: der Wert hinter diesem Sensor ist die **Restlaufzeit der
  Elektrolysezelle in Stunden**, nicht der Füllstand eines Kanisters — die
  Elektrolyse hat gar keinen. Der Controller belegt bei `DOS_2_ELO` dieselben
  zwei Felder des Dosiercontrollers mit Zellenwerten; die Firmware überwacht
  genau diese Zahl mit den Fehlercodes 133 („Elektrolyse Restlaufzeit") und 134
  („max. Betriebszeit Elektrolyse-Zelle"). Der Sensor heißt jetzt
  **Elektrolysezelle Restlaufzeit**, zählt in Stunden und ist als Dauer
  gekennzeichnet. Aus demselben Grund heißt der Tageswert jetzt
  **Elektrolyse-Tagesproduktion** und trägt keine Milliliter-Einheit mehr, und
  der Kanister-Reset wurde zum **Zellen-Reset**. Die Milliliter bleiben dort,
  wo tatsächlich aus einem Kanister dosiert wird: Chlor, pH-, pH+ und Flockung.
  *Hinweis:* Home Assistant meldet für die beiden Elektrolyse-Sensoren einen
  Einheitenwechsel und bietet an, die Langzeitstatistik anzupassen oder zu
  verwerfen — die alten Werte waren in der falschen Einheit erfasst.
- **`DOS_*_USE` hieß „Verbrauch", ist aber ein Konfigurations-Flag.** Der Wert
  ist 0/1 und sagt nur, ob der Dosierkanal in der Anlagenkonfiguration
  aktiviert ist — mit Verbrauch hat er nichts zu tun. Heißt jetzt
  „… konfiguriert" (alle fünf Kanäle, alle zehn Sprachen).
- **`CPU_TEMP_CARRIER` hieß „Träger-Platine".** Der Sensor liefert deren
  CPU-Temperatur und heißt jetzt auch so.
- **27 Entitäten zeigten allen Nutzern den deutschen Namen.** Die zwölf
  DMX-Szenen, die sechs OMNI-DC-Ausgänge samt Modus-Auswahl, der
  Elektrolyse-Schalter, ECO und die Wassernachfüllung hatten in keiner Sprache
  eine Übersetzung — Home Assistant fällt in dem Fall auf den fest im Code
  hinterlegten deutschen Namen zurück. Dazu kamen 30 Sensoren im selben
  Zustand (Analog- und Temperaturregeln, OMNI-Laufzeiten, Elektrolyse-Polarität
  und -Umkehrlaufzeit, letzte Fehler-ID). Alle sind jetzt in allen zehn
  Sprachen benannt; die neuen Auswahl-Entitäten haben zusätzlich übersetzte
  Optionen statt roher `off`/`on`/`auto`-Werte.
- **Die fünf „verbleibende Reichweite"-Sensoren fanden ihre Übersetzung nie.**
  Der Schlüssel wurde als `1_cl_remaining_range` erzeugt, hinterlegt war
  `dos_1_cl_remaining_range` — ein fehlendes Präfix, das die vorhandene
  Übersetzung für alle Kanäle unerreichbar machte.

### ✨ Neu

- **Die Auswahl gilt für Schalter, Binärsensoren, Auswahl-Entitäten und
  Lichter.** Bis 2.4.1 wurde `selected_sensors` ausschließlich von der
  Sensor-Plattform gelesen, obwohl der Auswahlschritt die rohen Controller-Keys
  auflistet (`ECO`, `PUMP`, `DMX_SCENE1`, …). Wer `ECO` abwählte, verlor den
  ECO-Sensor und behielt Schalter, Binärsensor und Auswahl — der in 2.4.1
  gemeldete Fehler. Jede Entität, die aus einem Controller-Key entsteht, folgt
  jetzt derselben Auswahl. Entitäten **ohne** Controller-Key bleiben bewusst
  außen vor: Systemzustand, Verbindungslatenz, Firmware-Update und die
  Sättigungsindex-Rechner tauchen in `getReadings` gar nicht auf, können also
  auch nicht in der Liste stehen.
- **Ohne gespeicherte Auswahl bleibt alles.** Eine Config Entry, die den
  Auswahlschritt nie durchlaufen hat, verliert nichts — „nichts gespeichert“
  heißt weiterhin „alles anzeigen“. Eine *leere* Auswahl ist dagegen eine
  bewusste Entscheidung und wird als solche behandelt.

### 🔧 Technisch

- **Migration auf Config-Entry-Version 3.** Bestehende Auswahlen wurden
  getroffen, als sie nur über Sensoren entschieden: wer `PUMP` abwählte, um den
  rohen Messwert loszuwerden, wollte damit nicht seinen Pumpen-Schalter
  verlieren. Die Migration ergänzt deshalb einmalig die Keys aller
  Nicht-Sensor-Entitäten. Hinzufügen kann eine Entität nur erhalten, nie
  entfernen — Feature-Gates und die Prüfung „Key ist in der Controller-Antwort
  vorhanden“ greifen unverändert darüber.
- **Migrationskette repariert.** Die 2.4.1-Migration setzte die Version direkt
  auf den Endstand statt auf ihr eigenes Ziel. Bei einem Sprung von Version 1
  auf 3 wäre der zweite Schritt dadurch übersprungen worden. Jeder Schritt
  zählt jetzt einzeln hoch; ein Test deckt genau diesen Sprung ab.
- **Auswahlschritt-Text wieder angeglichen** (alle zehn Sprachen): der in 2.4.1
  ergänzte Hinweis „betrifft nur Sensor-Entitäten“ stimmt nicht mehr und ist
  entfernt. Dort steht jetzt, dass jede aus einem Datenpunkt entstehende
  Entität der Auswahl folgt.

### 🧪 Tests

- 48 neue Tests (665 → 713). 16 zur Auswahl-Semantik (nichts gespeichert, leere
  Auswahl, Optionen schlagen Daten, synthetische Entitäten), Abdeckung aller
  vier Steuer-Plattformen und sechs Migrationsfälle — darunter der Sprung von
  Version 1 direkt auf 3.
- 32 zu den Bezeichnungen: jeder Übersetzungsschlüssel jeder Entitätsdefinition
  muss in `de.json` und `en.json` auflösbar sein — genau das war die Ursache
  der deutschen Namen und der ins Leere laufenden Reichweiten-Schlüssel. Dazu
  Prüfungen, dass auf dem Elektrolyse-Kanal nirgends mehr „Kanister" steht, die
  Milliliter auf den Flüssigkeits-Kanälen bleiben und kein `_USE`-Sensor als
  Verbrauch auftritt.

## Version 2.4.1 (2026-08-17)

Patch-Release: ein aus dem Forum gemeldeter Fehler, bei dem abgewählte
Entitäten sichtbar blieben, dazu ein neuer Blueprint für kühlfähige
Wärmepumpen. **Vollständig abwärtskompatibel** — eine Migration der Config
Entry auf Version 2 sorgt dafür, dass keine bestehende Installation durch das
Update eine Entität verliert. Entity-IDs, Unique IDs und die API-Paarung
(`violet-poolController-api>=0.0.36`) bleiben unverändert.

### 🐛 Behoben

- **Abgewählte ECO- und DMX-Entitäten blieben sichtbar.** Gemeldet im
  [poolsteuerung.de-Forum](https://www.poolsteuerung.de/viewtopic.php?t=2227):
  bei der Einrichtung alles rund um ECO und DMX abgewählt, nach dem
  HA-Neustart trotzdem alles da. Ursache ist, dass die **Sensorauswahl
  ausschließlich von der Sensor-Plattform gelesen wird** — die übrigen neun
  Plattformen (Schalter, Binärsensoren, Auswahl, Licht, Zahl, Klima,
  Abdeckung, Knopf, Update) richten sich allein nach der Feature-Liste. Der
  Auswahlschritt zeigt aber die rohen Controller-Keys (`ECO`, `DMX_SCENE1`,
  …), liest sich also wie „welche Datenpunkte will ich haben“, und deckte
  davon nur die Sensoren ab. Was in 2.3.4 behoben wurde, war etwas
  Benachbartes: dass die Auswahl überhaupt *wirksam* wird (Reload und
  Entfernen verwaister Registry-Einträge). Die Reichweite der Auswahl blieb
  unverändert.
- **ECO ließ sich überhaupt nicht entfernen.** Schalter, Binärsensor und
  Auswahl hatten kein Feature hinterlegt, und in der Feature-Liste gab es
  keinen ECO-Eintrag — es existierte also keine Einstellung, die diese drei
  Entitäten hätte abschalten können. Abwählen im Sensorschritt entfernte nur
  `ECO` und `ECO_RUNTIME`, die zwei Sensoren. Es gibt jetzt das Feature **„ECO
  Mode“**, das alle vier Entitäten gemeinsam schaltet. Eine Auswertung
  sämtlicher Entitätsdefinitionen bestätigt: ECO war die einzige
  standardmäßig aktive Entität ohne Feature. Die übrigen 16 ungegateten
  Definitionen sind durchweg Diagnose-Entitäten, die deaktiviert ausgeliefert
  werden und deshalb niemandem ungefragt erscheinen.
- **Die zwölf DMX-Szenen hingen am Poollicht.** Sie waren dem Feature „LED
  Lighting“ zugeordnet, weshalb das Abwählen der DMX-*Sensoren* sie nicht
  berührte. Die Szenen sind jetzt das eigene Feature **„DMX Scenes“** —
  Poollicht behalten und trotzdem zwölf Szenen-Entitäten loswerden ist damit
  möglich. Die DMX-Sensoren folgen dem neuen Feature, das einfache `LIGHT`
  bleibt bei „LED Lighting“.
- **Sicherheits-Cooldown griff bei Schaltern nicht** *(bereits in 2.4.0
  enthalten, hier nachgetragen)* — `_get_safety_guard()` suchte den
  Service-Manager mit `getattr()` in einem Dictionary, was einen Schlüssel
  niemals findet.

### ✨ Neu

- **Blueprint „Heat Pump Heating & Cooling“.** Der Violet-Controller kann nicht
  kühlen: seine API kennt genau zwei Wärme-Ausgänge, `HEATER` und `SOLAR`,
  beide heizend, und `setFunctionManually` hat keinen Kühlbefehl. Ein
  `cool`-Modus an den Climate-Entitäten wäre eine Fähigkeit, die die Hardware
  nicht ausführen kann. Wer kühlt, tut das mit einer Wärmepumpe über deren
  eigene Integration — der neue Blueprint
  (`blueprints/automation/pool_heatpump_cooling.yaml`) verbindet beides an der
  Stelle, an die diese Kopplung gehört, in einer Automation: ein
  `input_number`-Helper hält die Solltemperatur und wird auf die Wärmepumpe
  durchgeschrieben, sodass der in Home Assistant angezeigte Wert auch der
  geregelte ist. Pool über Soll + Hysterese → `cool`, unter Soll − Hysterese →
  `heat`, dazwischen ein konfigurierbarer Ruhemodus. Optional wird der
  Violet-Heizsollwert auf einer Freigabetemperatur gehalten, damit der
  Controller das Ventil offen lässt — der verbreitete Workaround, aber
  explizit und dokumentiert statt als stille Falle in der Oberfläche. Ein
  Modus wird nur gesendet, wenn die Wärmepumpe ihn in `hvac_modes` meldet, und
  solange ein Messwert `unavailable` ist, wird gar nichts geschrieben.

### 🔧 Technisch

- **Migration auf Config-Entry-Version 2.** Bestehende Konfigurationen kennen
  die neuen Feature-IDs nicht, und eine unbekannte ID zählt als „aus“ — ohne
  Migration wären ECO und die DMX-Szenen beim Update bei *allen* Nutzern still
  verschwunden. `eco_mode` wird deshalb aktiviert (war immer an), `dmx_scenes`
  übernimmt die bisherige Einstellung von `led_lighting`. Wer die Beleuchtung
  abgeschaltet hatte, bekommt also nicht plötzlich zwölf Szenen dazu.
- **Klarerer Text im Sensorschritt** (alle zehn Sprachen): dort steht jetzt,
  dass die Auswahl nur Sensor-Entitäten betrifft und Schalter, Lichter sowie
  übrige Bedienelemente zu den Features gehören. Die vollständige Ausweitung
  der Auswahl auf alle Plattformen ist für 2.5.0 vorgesehen; sie braucht eine
  eigene Migration, weil bestehende Auswahlen im Sensor-Kontext getroffen
  wurden.
- **Der Changelog ist jetzt der Release-Text.** Bis 2.4.0 enthielt die
  GitHub-Release-Seite nur die automatisch erzeugte PR-Liste. Der Release-Job
  liest jetzt den Abschnitt zur jeweiligen Version aus dieser Datei und bricht
  ab, wenn es keinen gibt.

### 🧪 Tests

- **Regel gegen die Wiederkehr der Lücke:** jede standardmäßig aktive Entität
  muss ein Feature nennen, und jedes genannte Feature muss im Config-Flow
  existieren — für Schalter, Binärsensoren, Auswahl, Licht und die
  Sensor-Zuordnung. Dazu sieben Migrationstests, die unter anderem absichern,
  dass DMX bei abgeschalteter Beleuchtung *nicht* hinzukommt.
- **Blueprints werden erstmals überhaupt geprüft.** Sie waren reines YAML, das
  im Build nie jemand geladen hat — ein Tippfehler wäre erst beim Import durch
  einen Nutzer aufgefallen. Alle fünf werden jetzt mit Home Assistants eigenem
  `AUTOMATION_BLUEPRINT_SCHEMA` geparst; beim neuen werden zusätzlich die
  eingesetzten Trigger, Bedingungen und Aktionen validiert, einmal mit
  vollständigen und einmal ohne die optionalen Eingaben.

## Version 2.4.0 (2026-08-17)

### 🐛 Fehlerbehebungen

- **Abfragen schlugen bei textuellen Zuständen komplett fehl** - die dynamische
  Intervallanpassung verglich `PUMP` und die `DOS_*`-Ausgänge direkt mit `0`.
  Liefert der Controller diese Werte als Text (`"1"`) oder als zusammengesetzten
  Zustand (`"3|PUMP_ANTI_FREEZE"`), warf der Vergleich einen `TypeError` — jeder
  Abrufzyklus endete in `UpdateFailed` und die Integration blieb dauerhaft nicht
  verfügbar. Die Zustände werden jetzt mit demselben Helfer interpretiert wie in
  den Switch-Entitäten.
- **Abrufintervall aus den Optionen wurde ignoriert** - das Intervall wurde bei
  jedem Poll erneut aus `config_entry.data` gelesen. Ein über *Konfigurieren →
  Einstellungen* gesetzter Wert galt damit nur bis zum ersten Abruf und fiel
  danach still auf den Wert der Ersteinrichtung zurück.
- **Nie schneller als konfiguriert** - lief die Pumpe, wurde das Intervall
  halbiert (mindestens 5 s). Der eingestellte Wert ist jetzt die schnellste
  Rate und wird nicht mehr unterschritten.
- **Gültige Einstellungen konnten die Einrichtung blockieren** - Config-Flow und
  Setup-Validierung waren sich über die erlaubten Bereiche uneinig (Intervall
  10-3600 s vs. 5-300 s, Timeout 1-60 s vs. 5-60 s). Ein in der Oberfläche
  angebotener Wert wie 600 s ließ die Integration beim nächsten Start mit
  „Invalid configuration" scheitern. Werte werden jetzt in den unterstützten
  Bereich geklemmt statt die Einrichtung abzubrechen.
- **„Reparieren"-Schaltfläche ohne Funktion** - das Problem „Pool-Controller
  nicht erreichbar" ist als behebbar gemeldet, es gab aber keinen zugehörigen
  Reparatur-Flow. Der Flow lädt die Integration jetzt neu und meldet zurück, ob
  der Controller wieder antwortet.
- **Sicherheits-Cooldown griff bei Schaltern nicht** - `_get_safety_guard()`
  suchte den Service-Manager mit `getattr()` in einem Dictionary, was einen
  Schlüssel niemals findet. Die SafetyGuard-Sperre war beim Schalten der
  Dosier-, Rückspül- und Nachfüll-Schalter damit immer wirkungslos.

### ✨ Neu

- **Abfrage im Ruhezustand reduzieren** (*Konfigurieren → Einstellungen ändern*,
  standardmäßig aktiv) - solange Pumpe, Heizung, Solar, Dosierung, Rückspülung
  und Nachfüllung aus sind, wird das Intervall verdreifacht (maximal 60 s). Das
  entlastet den Webserver des Controllers in den Stunden ohne Aktivität; sobald
  ein Ausgang läuft, gilt wieder das konfigurierte Intervall.

### 🔧 Technisch

- **Setpoints werden nicht mehr bei jedem Poll geholt** - die Werte hinter
  `getConfig` (Heiz-/Solar-Sollwerte, Dosier-Sollwerte, Firmware-Version)
  kosten eine zweite HTTP-Anfrage pro Zyklus, ändern sich aber nur beim
  Schreiben. Sie werden jetzt höchstens alle 60 s neu gelesen — beim
  Standardintervall von 10 s entfallen damit fünf von sechs Anfragen. Ein
  Schreibvorgang aus Home Assistant erzwingt das Nachlesen im nächsten Poll,
  eine fehlgeschlagene Abfrage behält die letzten bekannten Werte.
- **Laufzeitdaten liegen am Config-Entry** - Coordinator, Options-Snapshot,
  vorab angelegte Geräte-IDs, gemeldete Unique-IDs und die manuellen
  Sättigungsindex-Eingaben liegen jetzt in `entry.runtime_data` statt unter
  String-Schlüsseln in `hass.data[DOMAIN]`. Home Assistant räumt sie beim
  Entladen selbst weg, und per-Entry-Daten können nicht mehr mit
  integrationsweiten Objekten wie dem Service-Manager verwechselt werden.
- **mypy ist jetzt Teil der CI** - die zehn bestehenden Typfehler sind behoben
  (tote Zeroconf-Import-Fallbacks entfernt, Definitionslisten annotiert,
  `state_class` auf das Enum eingegrenzt); `tox -e py314` führt mypy aus.
- **Doppelter Registry-Durchlauf entfernt** - `_disable_unsafe_switches` lief
  pro Setup zweimal über die gesamte Entity-Registry. Der zweite Durchlauf war
  überflüssig, weil die Switch-Plattform `entity_registry_enabled_default` aus
  derselben Option ableitet. Die Liste der unsicheren Schalter stand zudem an
  zwei Stellen und liegt jetzt zentral in `const.py`.

## Version 2.3.5 (2026-08-16)

### 🗂️ Entitäten sind jetzt in Untergeräte gruppiert

Ein Controller liefert mehrere hundert Werte, die bisher alle unter einem
einzigen Gerät hingen — die Geräteseite war damit praktisch unbenutzbar. Die
Entitäten verteilen sich jetzt auf **12 Untergeräte**, die unterhalb des
Controllers hängen: Filterpumpe, Heizung, Solarabsorber, Dosierung &
Wasserchemie, Beleuchtung & DMX, Abdeckung, Rückspülung, Wassernachfüllung,
PV-Überschuss, Digitale Eingänge & Regeln, Erweiterungsmodule sowie System &
Diagnose.

Die Gruppen entsprechen den Features, die im Config-Flow an- und abgewählt
werden — die Geräteseite bildet also die gewählte Konfiguration ab. Untergeräte,
die leer bleiben (Hardware-Modul nicht vorhanden oder Feature deaktiviert),
werden automatisch entfernt. Gerätenamen sind auf Deutsch und Englisch übersetzt.

> **Entity-IDs bleiben unverändert.** Home Assistant leitet die Entity-ID aus dem
> Gerät ab, zu dem eine Entität gehört — die Gruppierung allein hätte neu
> angelegte Entitäten zu `sensor.filterpumpe_...` umbenannt und damit erneut die
> Dashboards zerschossen, deren Sprachabhängigkeit in 2.3.4 gerade beseitigt
> wurde. Die Entity-IDs sind deshalb fest an den Controller-Namen gebunden;
> `sensor.violet_pool_controller_pump_runtime` bleibt gültig.

Abschaltbar über **Konfigurieren → Einstellungen ändern → Entitäten in
Untergeräte gruppieren**; dann landen alle Entitäten wieder auf einem Gerät.

### 🐛 Fehlerbehebungen

- **`UNDEFINED`-Sentinel wird nicht mehr zu Text** - `strip_redundant_device_prefix()` prüfte nur auf `None`. `EntityDescription.name` hat als Standardwert aber `UNDEFINED` ("diese Entität hat keinen eigenen Namen"), was durch `str()` zu `"UndefinedType._singleton"` wurde und als Entitätsname gelandet wäre. In keiner veröffentlichten Version erreichbar, da jede Description einen Namen setzt — aber ein vergessenes `name=` davon entfernt.

### 🔧 Technisch

- **Eltern-Verknüpfung versionsabhängig** - `DeviceInfo.via_device` ist seit Home Assistant 2026.8 zugunsten von `via_device_id` deprecated (Entfernung angekündigt für 2027.8), beide gleichzeitig zu übergeben wirft einen Fehler. Da die Integration ab 2026.1 unterstützt wird, wo `via_device_id` noch nicht existiert, wird das passende Feld zur Laufzeit gewählt.
- **Geräte werden vorab angelegt** - Plattformen werden in unbestimmter Reihenfolge geladen; ohne vorab erzeugte Geräte fände die erste Entität ihr Elterngerät unter Umständen nicht. Haupt- und Untergeräte werden deshalb vor dem Laden der Plattformen erzeugt und ihre Registry-IDs zwischengespeichert.

## Version 2.3.4 (2026-08-16)

Diese Version behebt drei Punkte aus dem Nutzer-Feedback im
[poolsteuerung.de-Forum](https://www.poolsteuerung.de/viewtopic.php?t=2227):
die Feature-Auswahl blieb wirkungslos, die mitgelieferten Dashboards
funktionierten auf deutschen Installationen nicht, und die Pool-Karte war
nicht auffindbar.

### 🎛️ Feature- und Sensorauswahl wirkt jetzt wirklich

Wer bei der Einrichtung Features abwählte (z. B. sämtliche DMX-/LED-Beleuchtung),
sah trotzdem alle zugehörigen Entitäten. Dahinter steckten drei unabhängige
Fehler, alle behoben:

- **Kein Reload nach Änderung der Auswahl.** Die Entitätsliste entsteht beim
  Start der Plattformen aus der Auswahl — ohne Reload lief die Integration also
  unverändert weiter, bis Home Assistant das nächste Mal neu startete. Änderungen
  an Features, Sensorauswahl und unsicheren Schaltern starten die Integration
  jetzt automatisch neu. Alle übrigen Einstellungen (Polling-Intervall, Timeout,
  Zugangsdaten) werden weiterhin im laufenden Betrieb übernommen, ohne Reload.
- **Alte Entitäten blieben stehen.** Nicht mehr erzeugte Entitäten verharrten als
  dauerhaft nicht verfügbare "wiederhergestellte" Einträge im Entitätsregister.
  Jede Plattform meldet jetzt, welche Entitäten sie tatsächlich anlegt; alles
  andere wird beim Setup entfernt. Vom Benutzer deaktivierte und standardmäßig
  deaktivierte Entitäten bleiben dabei ausdrücklich erhalten.
- **DMX-Sensoren ignorierten das Feature.** Die rohen `DMX_SCENE*`-Messwerte
  hatten keine Feature-Zuordnung und wurden deshalb auch bei abgeschalteter
  Beleuchtung als Sensoren angelegt. Gleiches galt für `LIGHT_*`, Abdeckung,
  Rückspülung und PV-Überschuss. Alle sind jetzt korrekt zugeordnet.

### 🔤 Dashboards funktionieren jetzt auch auf Deutsch

Home Assistant bildet Entity-IDs aus dem **übersetzten** Namen der Entität — für
Deutsch und einige weitere Sprachen. Auf einer deutschen Installation entstand
dadurch `sensor.violet_pool_controller_wassertemperatur`, auf einer englischen
`sensor.violet_pool_controller_pool_temperature` — für dieselbe Entität. Jedes
geteilte Dashboard, jeder Forenschnipsel und alle Beispiele im `Dashboard/`-Ordner
waren damit sprachgebunden.

Neue Entitäten bekommen jetzt **immer die englische Entity-ID**, unabhängig von
der Sprache von Home Assistant. Die angezeigten Namen bleiben übersetzt — nur die
technische ID ist überall gleich.

**Bestehende Entitäten behalten ihre ID.** Ein automatisches Umbenennen würde
vorhandene Automationen, Skripte und Dashboards zerstören. Die
Migrationsmöglichkeiten stehen in der neuen
[Dashboards-Wiki-Seite](https://xerolux.github.io/violet-hass/docs/#/dashboards).

### 📖 Dokumentation

- **Neue Wiki-Seite "Dashboards & Pool-Karten"** (DE/EN) — welche Karte aus dem
  `Dashboard/`-Ordner wofür geeignet ist, wie man sie einbindet, welche
  HACS-Karten sie benötigt und wie man die Entity-IDs anpasst. Verlinkt aus
  README, Wiki-Sidebar und Doku-Navigation; zusätzlich liegt jetzt eine
  `Dashboard/README.md` direkt im Ordner.
- **Violet Pool Card dokumentiert** — die
  [Violet Pool Card](https://github.com/Xerolux/violet-pool-card) ist ein
  eigenständiges Projekt und wird **nicht** zusammen mit der Integration
  installiert. Das stand bisher nirgends. Die Wiki-Seite erklärt jetzt die
  Installation über HACS → Eigene Repositories. `VIOLET_CARD_EXAMPLES.yaml`
  bezeichnete die Karte fälschlich als "hypothetisch" und verweist nun auf das
  echte Repository.

### 🔧 Technisch

- **Testumgebung auf Home Assistant 2026.8.2 aktualisiert.** Die Testmatrix lief
  bislang gegen **HA 2025.1.4** — `tox.ini` pinnte
  `pytest-homeassistant-custom-component<0.13.317`, weil neuere Releases Python
  3.14 voraussetzen. Validiert wurde damit gegen eine über ein Jahr alte
  Core-Version. Die Tests laufen jetzt unter Python 3.14 gegen HA 2026.8.2;
  Linting zusätzlich weiterhin auf Python 3.12 und 3.13.
- **Mindestversion auf Home Assistant 2026.1.0 gesenkt** (war 2026.5.0). Der
  bisherige Wert stammte aus der Annahme, `ZeroconfServiceInfo` sei aus
  `homeassistant.components.zeroconf` entfernt worden — der Import hat aber
  längst einen `try`/`except`-Fallback auf
  `homeassistant.helpers.service_info.zeroconf`, sodass beide Varianten
  funktionieren. Die vollständige Testsuite läuft gegen HA 2026.1.3 durch.
- **`requirements.txt` beschreibt jetzt die Entwicklungs-/Testumgebung.** Die
  Datei wird ausschließlich von `tox` genutzt; die Laufzeitanforderungen der
  Integration stehen in `manifest.json`, die Mindestversion für Nutzer in
  `hacs.json`.
- **`test_validate_ph_value` an den echten Sollwertbereich angepasst.** Der Test
  erwartete eine obere pH-Grenze von 9.0; `violet-poolController-api` 0.0.37 hat
  sie bewusst auf 8.0 gesenkt, passend zu dem vom Controller akzeptierten
  Bereich. Der Test liest die Grenzen jetzt aus `SETPOINT_RANGES` des API-Pakets,
  statt sie fest zu verdrahten.

## Version 2.3.1 (2026-07-19)

### 🔧 Technische Verbesserungen

- **Reduzierte Server-Last beim Firmware-Update-Check** - Die Integration fragt `SYSTEM_updateavailable` (löste bisher alle 10 Sekunden einen Live-Server-Check aus, Wert wurde nicht verwendet) gar nicht mehr ab und holt `SYSTEM_availableversion` nur noch stündlich statt alle 10 Sekunden. Die Update-Verfügbarkeit wird weiterhin zuverlässig über Versionsvergleich ermittelt. Entlastet das Violet-Backend bei vielen Geräten deutlich.

### 📦 Dependencies

- **API-Client auf v0.0.36 angehoben** - `violet-poolController-api>=0.0.36` (war `>=0.0.35`). Die neue API-Version entfernt die fehlerhaften Duplikate `InputSanitizer.validate_speed` / `InputSanitizer.validate_duration` (clampeden still statt zu validieren). Die Integration nutzt jetzt die kanonische Modulfunktion `validate_duration` und eine eigene kleine `_validate_speed`-Hilfe. Ungültige Service-Eingaben (z.B. Duration außerhalb des erlaubten Bereichs) erzeugen nun eine saubere Home-Assistant-Fehlermeldung statt still korrigiert zu werden.

### 🧹 Repository-Aufräum

- **Verwaiste Dateien entfernt** - `BACKLOG_PROGRESS.md` (abgeschlossene Phase-1+2-Tracker), `CODEX_CONTEXT.md` (Agent-Memory eines nicht mehr genutzten Tools), `PHPBB_COMPLETE_CHANGELOG.txt` (statisches Forum-Artifact), `Dockerfile.test` (referenzierte ein nicht mehr existierendes Verzeichnis und war damit kaputt), `scripts/start-docker-test.ps1` (verwaist, Windows-only, hing von ignorierten Dateien ab) sowie 10 ungenutzte Screenshots wurden gelöscht.
- **CODEOWNERS konsolidiert** - Die redundante Root-Datei wurde entfernt; alle Regeln liegen nun kanonisch in `.github/CODEOWNERS`.

## Version 2.3.0 (2026-07-18)

### ✨ Neue Funktionen

- **Live-Status beim Firmware-Update** - Der "Aktualisieren"-Button wird während des 2–3 minütigen Updates sofort deaktiviert und zeigt den Live-Fortschritt der Steuerung an (via `getUpdateState`). Mehrfaches Klicken wird zuverlässig verhindert; der Status überlebt einen HA-Neustart oder Reload mitten im Update.

## ⚠️ BREAKING CHANGES - Version 2.0.0-beta.10

### 🚨 **SICHERHEIT: Automatische Deaktivierung kritischer Schalter**

**WICHTIG:** Ab dieser Version werden folgende Schalter **automatisch deaktiviert** für Sicherheit:

- **Dosierungsschalter** (Chlor, pH-, pH+, Flockmittel, Elektrolyse)
- **Rückspülung/Spülung** (Backwash/Rinse)
- **Wassernachfüllung** (Refill)

**Grund:** Diese Operationen können zu schweren Schäden führen, wenn sie ohne Zeitlimit laufen:
- ⚠️ **Chemische Überdosierung** → Wasserqualität beeinträchtigt, Gesundheitsrisiko
- ⚠️ **Ausrüstungsschaden** → Pumpen, Filter, Ventile zerstört
- ⚠️ **Überflutung** → Tank überläuft, Wasserschaden im Haus

**Neue Sicherheitslogik:**
1. ✅ Alle unsicheren Schalter sind **standardmäßig deaktiviert**
2. ✅ Services erfordern **Pflicht-Zeitangabe** für sichere Kontrolle
3. ✅ Benutzer können in Sicherheitseinstellungen manuell aktivieren (mit Warnung!)
4. ✅ Ausführliche Warnmeldungen im Log, wenn Schalter deaktiviert werden

**Was ändert sich für dich?**

| Vorher | Nachher |
|--------|---------|
| ❌ Schalter kann unbegrenzt laufen | ✅ Schalter deaktiviert (sicher) |
| ❌ Risiko von Schäden | ✅ Risiko minimiert |
| ❌ Manuelle Kontrolle ohne Limits | ✅ Services mit Pflicht-Zeitlimit |

**Wie nutze ich diese Schalter weiterhin?**

Nutze die **Services** stattdessen - sie erfordern eine Zeitangabe:
- `violet_pool_controller.smart_dosing` - für Dosierungen (pH-, pH+, Chlor, Flockmittel)
- `violet_pool_controller.control_pump` - für Pumpensteuerung
- `violet_pool_controller.manage_pv_surplus` - für PV-Überschuss-Steuerung
- Zusätzliche Services: `control_dmx_scenes`, `set_light_color_pulse`, `manage_digital_rules`, `test_output`

**Oder: Schalter manuell aktivieren (Experten)**

Wenn du die Risiken kennst und akzeptierst, kannst du die unsicheren Schalter aktivieren:
1. Gehe zu **Einstellungen → Geräte & Services → Violet Pool Controller**
2. Öffne **Optionen → 🚨 Sicherheitseinstellungen**
3. Aktiviere "Manuelle Steuerung kritischer Schalter erlauben"
4. ⚠️ Akzeptiere die Warnung und nutze Schalter mit Vorsicht!

---

## Version 2.0.0-beta.10

### ✨ Neue Funktionen

- **Sicherheitseinstellungen im Reconfigure-Flow** - Sicherheit kann jetzt ohne vollständige Neukonfiguration angepasst werden
- **Auto-Disable für unsichere Schalter** - Automatische Migration für bestehende Installationen

### 🐛 Bugfixes

- Behobener AttributeError bei `RegistryEntry.enabled` (sollte `disabled` sein)
- Korrekte Speicherung von Sicherheitseinstellungen in Config-Optionen
- Re-Enable-Logik für Schalter, wenn Sicherheitsüberschreibung aktiviert wird

### 🔧 Technische Verbesserungen

- Sicherheitseinstellungen jetzt in `options` statt `data` gespeichert
- Fallback-Prüfung (options → data) für Rückwärtskompatibilität
- Separate Reconfigure-Flows für Verbindung und Sicherheit
- SSL-Verifikation im Reconfigure-Flow konfigurierbar

---

## Version 2.0.0-beta.9

### ✨ Neue Funktionen

- OneWire-ROM-Code-Sensorunterstützung (zeigt Adresse statt °C)
- DI-Rule Verbleibzeit-Anzeige in lesbarem Format (1d 2h 30m 45s)
- Verbesserte Hardware-Modul-Erkennung (aktuell statt cached)

### 🐛 Bugfixes

- OneWire-ROM-Code zeigt jetzt korrekt Adresse statt Temperatur
- DI-Rule-Stoppuhr als Text-Sensor (nicht numerisch)
- Hardware-Module werden basierend auf aktuellen Daten erkannt

### 📦 Dependencies

- Aktualisiert auf violet-poolController-api 0.0.24

---

## Sicherheitsrichtlinie

Diese Integration kontrolliert kritische Poolausrüstung mit strikter Sicherheit:

**Siehe auch:** [⚠️ BREAKING CHANGES - Version 2.0.0-beta.10](#breaking-changes---version-200-0-beta10) für vollständige Informationen zur Sicherheitsimplementierung, automatischen Deaktivierung kritischer Schalter und erforderlichen Services mit Zeitlimits.

**Sicherheitsmerkmale:**
- ✅ Automatische Deaktivierung unsicherer Schalter (standardmäßig)
- ✅ Services erfordern obligatorische Zeitangaben
- ✅ Explizite Benutzer-Opt-in für manuelle Kontrolle (mit Warnungen)
- ✅ Umfassendes Logging bei kritischen Operationen

**Kontakt & Support:**
- GitHub Issues: https://github.com/Xerolux/violet-hass/issues
- E-Mail: git@xerolux.de
