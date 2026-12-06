> 🇬🇧 **English** | 🇩🇪 **[Deutsch](Dashboards.de)**

---

# 🎨 Dashboards & Pool Cards

The repository ships ready-made Lovelace dashboards and cards in the
[`Dashboard/`](https://github.com/Xerolux/violet-hass/tree/main/Dashboard) folder.
They are **not** installed by the integration — you copy the YAML you want into
your own dashboard.

---

## 📋 Table of Contents

1. [The Violet Pool Card](#-the-violet-pool-card)
2. [Which card should I use?](#-which-card-should-i-use)
3. [How to install a card](#-how-to-install-a-card)
4. [How to import a full dashboard](#-how-to-import-a-full-dashboard)
5. [Required custom cards (Marketplace)](#-required-custom-cards-marketplace)
6. [Adapting the entity IDs](#-adapting-the-entity-ids)
7. [Troubleshooting](#-troubleshooting)

---

## 💎 The Violet Pool Card

Beyond the YAML examples in this repository there is a **purpose-built Lovelace
card** for this integration:

**➡️ [Xerolux/violet-pool-card](https://github.com/Xerolux/violet-pool-card)**

It offers 28 card types (pump, heater, solar, dosing, cover, light, filter,
chemistry, backwash, refill, flow rate, digital rules, diagnostics and more),
seven themes, a graphical editor and automatic entity detection.

> **Important:** the card is a **separate project** with its own repository and
> its own release cycle. It is **not** installed together with the integration —
> you have to add it in the Marketplace yourself.

### Installing it

1. Install and set up the Violet Pool Controller integration (this repository).
2. **Settings → Marketplace → "Add from link"** (upper-right corner) →
   enter `https://github.com/Xerolux/violet-pool-card` under **GitHub link** →
   **"Add"** (connect your GitHub account if prompted).
3. From then on it is treated like any catalog repository: search for
   **Violet Pool Card**, open the repository page and select **Install**.
4. Reload your browser (Ctrl/Cmd + Shift + R). A repair tells you if a Home
   Assistant restart is needed first.
5. Add a card to your dashboard and pick **Violet Pool Card**.

Or open the card's repository page directly from here:

<a href="https://my.home-assistant.io/redirect/marketplace_repository/?owner=Xerolux&repository=violet-pool-card" target="_blank" rel="noopener noreferrer"><img src="https://my.home-assistant.io/badges/marketplace_repository.svg" alt="Open your Home Assistant instance and open this repository in the Marketplace." /></a>

Configuration examples are in
[`Dashboard/VIOLET_CARD_EXAMPLES.yaml`](https://github.com/Xerolux/violet-hass/blob/main/Dashboard/VIOLET_CARD_EXAMPLES.yaml)
and in the card's own README.

> Prefer not to install anything extra? Every other file in `Dashboard/` works
> with the standard Home Assistant cards — see the table below.

---

## 🧭 Which card should I use?

| File | What it is | Custom cards needed |
|------|-----------|---------------------|
| [`pool_control_simple_blocks.yaml`](https://github.com/Xerolux/violet-hass/blob/main/Dashboard/pool_control_simple_blocks.yaml) | Plain entity blocks — the best starting point | ❌ None |
| [`pool_control_card.yaml`](https://github.com/Xerolux/violet-hass/blob/main/Dashboard/pool_control_card.yaml) | Single overview card with control and monitoring | ❌ None |
| [`pool_control_compact.yaml`](https://github.com/Xerolux/violet-hass/blob/main/Dashboard/pool_control_compact.yaml) | Compact card for phones and tablets | ❌ None |
| [`pool_control_status.yaml`](https://github.com/Xerolux/violet-hass/blob/main/Dashboard/pool_control_status.yaml) | Switches with mode, runtime and speed underneath | ⚠️ `secondaryinfo-entity-row` (optional) |
| [`pool_control_ultimate.yaml`](https://github.com/Xerolux/violet-hass/blob/main/Dashboard/pool_control_ultimate.yaml) | Every control for every device, in one place | ✅ Mushroom, Slider Entity Row, Card Mod |
| [`pool-dashboard.yaml`](https://github.com/Xerolux/violet-hass/blob/main/Dashboard/pool-dashboard.yaml) | A complete multi-view dashboard | ⚠️ See file header |
| [`VIOLET_CARD_EXAMPLES.yaml`](https://github.com/Xerolux/violet-hass/blob/main/Dashboard/VIOLET_CARD_EXAMPLES.yaml) | Configurations for the Violet Pool Card | ✅ [Violet Pool Card](#-the-violet-pool-card) |

> **New to this?** Start with `pool_control_simple_blocks.yaml`. It works on a
> plain Home Assistant installation with no extra downloads.

---

## 🃏 How to install a card

1. Open the raw YAML file on GitHub and copy its contents.
2. In Home Assistant, open your dashboard → **✏️ Edit dashboard**.
3. **➕ Add card** → scroll to the bottom → **Manual**.
4. Delete the placeholder content and paste the YAML.
5. Check the preview, then **Save**.

If the preview shows `Entity not available`, see
[Adapting the entity IDs](#-adapting-the-entity-ids).

---

## 🗂️ How to import a full dashboard

For `pool-dashboard.yaml`, which contains several views:

1. **Settings → Dashboards → ➕ Add dashboard → New dashboard from scratch.**
2. Open the new dashboard → **✏️ Edit dashboard**.
3. **⋮ (three dots) → Raw configuration editor.**
4. Paste the file contents, then **Save**.

---

## 📦 Required custom cards (Marketplace)

The richer cards use community cards from the **Marketplace**. Select the
search term to open your own Marketplace with that search, open the
repository and select **Install**, then reload your browser
(Ctrl/Cmd + Shift + R):

| Card | Marketplace search term | Used by |
|------|-------------------------|---------|
| Mushroom | [`Mushroom`](https://my.home-assistant.io/redirect/marketplace_browse/?search=mushroom) | `pool_control_ultimate.yaml` |
| Slider Entity Row | [`Slider Entity Row`](https://my.home-assistant.io/redirect/marketplace_browse/?search=Slider%20Entity%20Row) | `pool_control_ultimate.yaml` |
| Card Mod | [`card-mod`](https://my.home-assistant.io/redirect/marketplace_browse/?search=card-mod) | `pool_control_ultimate.yaml` |
| Secondary Info Entity Row | [`secondaryinfo-entity-row`](https://my.home-assistant.io/redirect/marketplace_browse/?search=secondaryinfo-entity-row) | `pool_control_status.yaml` (optional) |
| Violet Pool Card | custom repository, see [above](#-the-violet-pool-card) | `VIOLET_CARD_EXAMPLES.yaml` |

> **Not listed?** Add the card's GitHub repository once via **"Add from
> link"** (upper-right corner). From then on it is treated like any catalog
> repository.

A missing custom card shows up as a red
`Custom element doesn't exist: mushroom-template-card` box.

---

## 🔤 Adapting the entity IDs

All examples use the default prefix `violet_pool_controller`, for example
`sensor.violet_pool_controller_pool_temperature`.

Your entity IDs differ if:

- **you named the device differently during setup** — the device name becomes
  the entity ID prefix;
- **you run more than one controller** — see [Multi-Controller](Multi-Controller);
- **the integration was set up before v2.3.4 on a non-English Home Assistant** —
  see the note below.

Find your actual IDs under **Developer tools → States**, filter for `violet`.
Then use your editor's search-and-replace on the pasted YAML.

### ℹ️ Entity IDs and the Home Assistant language

Home Assistant builds an entity ID from the entity's *translated* name for a
number of languages, German among them. On a German installation the pool
temperature sensor therefore used to be created as
`sensor.violet_pool_controller_wassertemperatur`, while the examples in this
repository — and every dashboard shared by other users — reference the English
`sensor.violet_pool_controller_pool_temperature`.

**Since v2.3.4 the integration always derives entity IDs from the English
name**, no matter which language Home Assistant runs in. Displayed names stay
translated — only the technical ID is now identical everywhere.

Entities that already exist keep their registered entity ID, because renaming
them would break your existing automations, scripts and dashboards. You have
three options:

| Option | Effect |
|--------|--------|
| **Leave everything as is** | Adapt the entity IDs in the copied YAML (search & replace). Nothing else breaks. |
| **Rename individual entities** | ⚙️ Entity settings → change the entity ID. Fine for a handful of entities. |
| **Re-add the integration** | Delete the integration entry and set it up again — all entities are recreated with English IDs. ⚠️ This also removes their history, customisations and any automation references. |

---

## 🩺 Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `Entity not available` | Entity ID does not match your installation | [Adapt the entity IDs](#-adapting-the-entity-ids) |
| `Custom element doesn't exist: ...` | Custom card not installed | [Install it from the Marketplace](#-required-custom-cards-marketplace), then hard-refresh the browser |
| Card is empty | The feature is disabled in the integration options | Settings → Devices & Services → Violet Pool Controller → **Configure → Enable/disable features** |
| An entity you expected is missing | Feature disabled, sensor deselected, or the controller does not report it | See [Configuration](Configuration) and [Entities](Entities) |

---

## 🔗 Related pages

- [Entities](Entities) — every entity the integration can create
- [Configuration](Configuration) — features and sensor selection
- [Automation Examples](Automations)
- [Troubleshooting](Troubleshooting)
