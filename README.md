# 🏊 Violet Pool Controller for Home Assistant

**English** | **[Deutsch](README.de.md)**

**[Project website](https://xerolux.github.io/violet-hass/)** · **[Documentation](https://xerolux.github.io/violet-hass/docs/#/home)** · **[Releases](https://github.com/Xerolux/violet-hass/releases)**

[![GitHub Release][releases-shield]][releases]
[![Downloads][downloads-shield]][releases]
[![GitHub Activity][commits-shield]][commits]
[![License][license-shield]](LICENSE)
[![Marketplace][marketplace-badge]][marketplace]

[![Discord][discord-shield]][discord]
[![Community Forum][forum-shield]][forum]

<p align="center">
  <strong>Your pool runs on a filter. I run on filter coffee. A GitHub star makes my day too! ☕</strong><br>
  <a href="https://github.com/Xerolux/violet-hass"><img src="https://img.shields.io/github/stars/Xerolux/violet-hass?style=for-the-badge&logo=github&logoColor=white&label=Leave%20a%20star&color=f7b52c" alt="Leave a star"></a>
  <a href="https://github.com/sponsors/xerolux"><img src="https://img.shields.io/badge/Sponsor%20on%20GitHub-ea4aaa?logo=githubsponsors&logoColor=white&style=for-the-badge" alt="Sponsor on GitHub"></a>
  <a href="https://www.patreon.com/c/Xerolux"><img src="https://img.shields.io/badge/Join%20on-Patreon-141518?logo=patreon&logoColor=white&style=for-the-badge" alt="Join on Patreon"></a>
  <a href="https://ko-fi.com/xerolux"><img src="https://img.shields.io/badge/Tip%20on-Ko--fi-ff5e5b?logo=ko-fi&logoColor=white&style=for-the-badge" alt="Tip on Ko-fi"></a>
  <a href="https://www.buymeacoffee.com/xerolux"><img src="https://img.shields.io/badge/Buy%20Me%20A%20Coffee-xerolux-ffdd00?logo=buy-me-a-coffee&logoColor=black&style=for-the-badge" alt="Buy Me A Coffee"></a>
  <a href="https://paypal.me/xerolux"><img src="https://img.shields.io/badge/PayPal-xerolux-0070ba?logo=paypal&logoColor=white&style=for-the-badge" alt="PayPal"></a>
  <a href="https://ts.la/sebastian564489"><img src="https://img.shields.io/badge/Tesla-Referral-cc0000?logo=tesla&logoColor=white&style=for-the-badge" alt="Tesla referral"></a>
</p>

[![Release Management](https://github.com/Xerolux/violet-hass/actions/workflows/release.yml/badge.svg)](https://github.com/Xerolux/violet-hass/actions/workflows/release.yml)

> **Turn your pool into a smart pool!** Complete local control and monitoring of your Violet Pool Controller – no cloud, no subscription.

![Violet Home Assistant Integration][logo]

---

## 🌟 Features

| Category | What's Included |
|----------|----------------|
| **🌡️ Climate Control** | Heater & solar with thermostat and scheduling |
| **🧪 Chemical Dosing** | Automatic pH & chlorine with safety limits (standalone dosing supported) |
| **💧 Filter & Pump** | Pump speed levels 0-3, automatic backwash |
| **🏊 Cover** | Weather-dependent cover automation |
| **💡 LED / DMX** | 12 controllable scenes (on/off per scene) |
| **📊 Monitoring** | pH, ORP, temperatures, pressure, flow rate, runtime |
| **⚡ Energy** | PV surplus mode for solar heating |
| **🔒 Security** | 100% local, SSL/TLS, rate limiting, input sanitization |
| **🔧 Multi-Controller** | Multiple pools in a single HA instance |

---

## ⚡ Quick Start

<!-- Finding and installing the repository is for readers on GitHub. The
     Marketplace shows this README below its own Install button and hides the
     block between the two HTML comment markers below it (HA 2026.12+). -->

<!-- ha-marketplace:exclude-start -->
**Add Integration – Marketplace (built into HA 2026.11+)**

<a href="https://my.home-assistant.io/redirect/marketplace_repository/?owner=Xerolux&repository=violet-hass&category=integration" target="_blank" rel="noopener noreferrer"><img src="https://my.home-assistant.io/badges/marketplace_repository.svg" alt="Open your Home Assistant instance and open this repository in the Marketplace." /></a>

> The **Marketplace** is built into Home Assistant 2026.11 and newer.
> Violet 2.8.6 requires Home Assistant 2027.1.0b0 or newer (the 2027.1 beta; the final release follows on 6 January 2027).
> If you are still on Home Assistant 2026.12 or older, stay on Violet 2.8.5 until you upgrade Home Assistant.

**Marketplace (built in, nothing to install):**
```
Settings → Marketplace → search "Violet Pool Controller" → Install
```
Fallback if it does not show up yet: **"Add from link"** (top right) →
`https://github.com/Xerolux/violet-hass` → **Add**
Afterwards, restart Home Assistant from the notice at the top of **Settings**.
<!-- ha-marketplace:exclude-end -->

**Set Up Integration**
```
Settings → Devices & Services → Add Integration → "Violet Pool Controller"
Enter host IP (and adjust port if different from 80) → Select features → Done!
```

**Ready!** 🎉 Your pool is now smart.

> Detailed guide → **[Installation & Setup][wiki-install]**

---

## 📖 Documentation (Wiki)

The full documentation is available in the **[Wiki][wiki]**:

| Section | Pages |
|---------|-------|
| 🚀 **Getting Started** | [Installation & Setup][wiki-install] · [Configuration][wiki-config] · [Multi-Controller][wiki-multi] |
| 📊 **Entities** | [Sensors][wiki-sensors] · [Switches][wiki-switches] · [Climate][wiki-climate] · [Device States][wiki-states] |
| 🎨 **Dashboards** | [Dashboards & Pool Cards][wiki-dashboards] |
| ⚙️ **Automation** | [Services Reference][wiki-services] · [Automation Examples][wiki-automations] |
| 🔧 **Operation** | [Troubleshooting][wiki-trouble] · [Diagnostics][wiki-diag] · [Error Codes][wiki-errors] · [FAQ][wiki-faq] |
| 🔐 **Security** | [Security & SSL][wiki-security] · [Advanced Logging][wiki-logging] |
| 👩‍💻 **Development** | [Contributing][wiki-contributing] · [API Reference][wiki-api] · [Changelog][wiki-changelog] |

---

## 🔑 Requirements

- Home Assistant **2027.1.0b0+** (tested against 2027.1.0b0)
- Installation via the built-in **Marketplace** (Home Assistant 2026.11+)
- Violet Pool Controller accessible on your local network
- Python runtime managed by Home Assistant 2027.1.0b0+
- Standalone API package supports Python 3.12+

---

## 🐍 Python API Package

[![PyPI](https://img.shields.io/pypi/v/violet-poolController-api?style=for-the-badge&logo=pypi)](https://pypi.org/project/violet-poolController-api/)
[![Python Versions](https://img.shields.io/pypi/pyversions/violet-poolController-api?style=for-the-badge&logo=python)](https://pypi.org/project/violet-poolController-api/)

The HTTP client powering this integration is developed in
[its own repository](https://github.com/Xerolux/violet-poolController-api) and published to PyPI as
[`violet-poolController-api`](https://pypi.org/project/violet-poolController-api/) — usable standalone,
without Home Assistant:

```bash
pip install violet-poolController-api
```

```python
import aiohttp
from violet_poolcontroller_api.api import VioletPoolAPI

async with aiohttp.ClientSession() as session:
    api = VioletPoolAPI(host="192.168.1.50", session=session,
                        username="user", password="secret")
    readings = await api.get_readings()          # all ~400 values
    print(readings["pH_value"], readings["orp_value"])
    await api.manual_dosing("Chlor", 60)         # 60s manual dosing run
```

**Built-in safety & robustness:** token-bucket rate limiting, circuit breaker, retry with backoff,
input sanitization, SSL/TLS verification, standalone-dosing mode.

📦 Full API docs: [API Reference](https://github.com/Xerolux/violet-poolController-api/blob/main/docs/API_REFERENCE.md) ·
[Package README](https://github.com/Xerolux/violet-poolController-api/blob/main/README.md) ·
[Changelog](https://github.com/Xerolux/violet-poolController-api/blob/main/CHANGELOG.md)

---

## Repository Structure

This repository contains the Home Assistant integration. The API client lives in
its own repository ([`violet-poolController-api`](https://github.com/Xerolux/violet-poolController-api),
published to [PyPI](https://pypi.org/project/violet-poolController-api/)) and is installed as a dependency.

| Directory | Description |
|-----------|-------------|
| `custom_components/violet_pool_controller/` | Home Assistant integration ([Marketplace][marketplace]) |
| `tests/` | HA integration tests |
| `docs/` | Documentation & wiki sources |
| `Dashboard/` | Ready-made Lovelace dashboards & cards ([guide][wiki-dashboards]) |

**Development setup:**

```bash
pip install -r requirements-dev.txt   # installs HA + the violet-poolController-api package
pytest tests/                         # HA integration test suite (needs Linux or WSL)
```

**Releases:** every `v*` tag of the HA integration becomes a release that the Marketplace offers as an update. The API package is released
independently in its own repository via `v*` tags (automatic PyPI publish + GitHub release).

See [ARCHITECTURE.md](./ARCHITECTURE.md) for detailed structure and development guide.

---

## 💝 Support

This integration is developed in my spare time:

<p align="center">
  <a href="https://github.com/Xerolux/violet-hass"><img src="https://img.shields.io/github/stars/Xerolux/violet-hass?style=for-the-badge&logo=github&logoColor=white&label=Leave%20a%20star&color=f7b52c" alt="Leave a star"></a>
  <a href="https://github.com/sponsors/xerolux"><img src="https://img.shields.io/badge/Sponsor%20on%20GitHub-ea4aaa?logo=githubsponsors&logoColor=white&style=for-the-badge" alt="Sponsor on GitHub"></a>
  <a href="https://www.patreon.com/c/Xerolux"><img src="https://img.shields.io/badge/Join%20on-Patreon-141518?logo=patreon&logoColor=white&style=for-the-badge" alt="Join on Patreon"></a>
  <a href="https://ko-fi.com/xerolux"><img src="https://img.shields.io/badge/Tip%20on-Ko--fi-ff5e5b?logo=ko-fi&logoColor=white&style=for-the-badge" alt="Tip on Ko-fi"></a>
  <a href="https://www.buymeacoffee.com/xerolux"><img src="https://img.shields.io/badge/Buy%20Me%20A%20Coffee-xerolux-ffdd00?logo=buy-me-a-coffee&logoColor=black&style=for-the-badge" alt="Buy Me A Coffee"></a>
  <a href="https://paypal.me/xerolux"><img src="https://img.shields.io/badge/PayPal-xerolux-0070ba?logo=paypal&logoColor=white&style=for-the-badge" alt="PayPal"></a>
</p>

- ⭐ Star the repository on GitHub
- 🐛 [Report bugs][issues]
- 📢 Share with other pool owners
- 💬 Help others in the [Community][forum] & [Discord][discord]

---

## 🏊 About the Violet Pool Controller

![Violet Pool Controller][pbuy]

The **VIOLET Pool Controller** by [PoolDigital GmbH & Co. KG](https://www.pooldigital.de/) is a premium smart pool automation system developed in Germany – with a JSON API for seamless Home Assistant integration.

- **Official Shop:** [pooldigital.de](https://www.pooldigital.de/poolsteuerungen/violet-poolsteuerung/74/violet-basis-modul-poolsteuerung-smart)
- **Community:** [PoolDigital Forum](http://forum.pooldigital.de/)
- **API Package:** [violet-poolController-api](https://github.com/Xerolux/violet-poolController-api) on PyPI (separate repository, installed as a dependency)



## **Disclaimer:**
*This is an unofficial, community-driven project. It is not affiliated with, endorsed by, or associated with PoolDigital GmbH & Co. KG in any way. "VIOLET" and any related trademarks are the property of their respective owners.*

⚠️ **WARNING - USE AT YOUR OWN RISK:**
*This software interacts with physical hardware and automation systems that control water chemistry (pH, Chlorine/ORP) and electrical equipment (pumps, heaters). A bug, network issue, or incorrect configuration could result in hardware damage, unsafe water conditions, or other hazards. By using this software, you acknowledge and agree that you are solely responsible for any damage, injury, or loss of property that may occur. Please always monitor your pool's chemistry and hardware independently.*

---

<div align="center">

**Made with ❤️ for the Home Assistant & Pool Community**

[![GitHub][github-shield]][github] [![Discord][discord-shield]][discord] [![Email](https://img.shields.io/badge/email-git%40xerolux.de-blue?style=for-the-badge&logo=gmail)](mailto:git@xerolux.de)

</div>

---

<!-- Wiki Links -->
[wiki]: https://xerolux.github.io/violet-hass/docs/#/home
[wiki-install]: https://xerolux.github.io/violet-hass/docs/#/installation
[wiki-config]: https://xerolux.github.io/violet-hass/docs/#/configuration
[wiki-multi]: https://xerolux.github.io/violet-hass/docs/#/multi-controller
[wiki-dashboards]: https://xerolux.github.io/violet-hass/docs/#/dashboards
[wiki-sensors]: https://xerolux.github.io/violet-hass/docs/#/sensors
[wiki-switches]: https://xerolux.github.io/violet-hass/docs/#/switches
[wiki-climate]: https://xerolux.github.io/violet-hass/docs/#/climate
[wiki-states]: https://xerolux.github.io/violet-hass/docs/#/states
[wiki-services]: https://xerolux.github.io/violet-hass/docs/#/services
[wiki-automations]: https://xerolux.github.io/violet-hass/docs/#/automations
[wiki-trouble]: https://xerolux.github.io/violet-hass/docs/#/troubleshooting
[wiki-diag]: https://xerolux.github.io/violet-hass/docs/#/diagnostics
[wiki-errors]: https://xerolux.github.io/violet-hass/docs/#/error-codes
[wiki-faq]: https://xerolux.github.io/violet-hass/docs/#/faq
[wiki-security]: https://xerolux.github.io/violet-hass/docs/#/security
[wiki-logging]: https://xerolux.github.io/violet-hass/docs/#/logging
[wiki-contributing]: https://xerolux.github.io/violet-hass/docs/#/contributing
[wiki-api]: https://xerolux.github.io/violet-hass/docs/#/api
[wiki-changelog]: https://xerolux.github.io/violet-hass/docs/#/changelog

<!-- Badge Links -->
[releases-shield]: https://img.shields.io/github/release/xerolux/violet-hass.svg?style=for-the-badge
[releases]: https://github.com/xerolux/violet-hass/releases
[downloads-shield]: https://img.shields.io/github/downloads/xerolux/violet-hass/latest/total.svg?style=for-the-badge
[commits-shield]: https://img.shields.io/github/commit-activity/y/xerolux/violet-hass.svg?style=for-the-badge
[commits]: https://github.com/xerolux/violet-hass/commits/main
[license-shield]: https://img.shields.io/github/license/xerolux/violet-hass.svg?style=for-the-badge
[marketplace]: https://www.home-assistant.io/integrations/marketplace/
[marketplace-badge]: https://img.shields.io/badge/Marketplace-Violet%20Pool%20Controller-18BCF2?style=for-the-badge
[discord]: https://discord.gg/Qa5fW2R
[discord-shield]: https://img.shields.io/discord/330944238910963714.svg?style=for-the-badge
[forum-shield]: https://img.shields.io/badge/community-forum-brightgreen.svg?style=for-the-badge
[forum]: https://community.home-assistant.io/
[logo]: https://github.com/xerolux/violet-hass/raw/main/custom_components/violet_pool_controller/brand/logo.png
[pbuy]: https://github.com/xerolux/violet-hass/raw/main/screenshots/violetbm.jpg
[github]: https://github.com/xerolux/violet-hass
[github-shield]: https://img.shields.io/badge/GitHub-xerolux/violet--hass-blue?style=for-the-badge&logo=github
[issues]: https://github.com/xerolux/violet-hass/issues
