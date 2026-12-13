# selpi for Home Assistant (Selectronic SP PRO)

Home Assistant app, integration and ESPHome component for the **Selectronic SP PRO** inverter, using its
own protocol (the one SP LINK uses). Built on [selpi](https://github.com/TesseractTimmee/selpi)
(fork of [neerolyte/selpi](https://github.com/neerolyte/selpi)).

| Part | Folder | What it does |
|---|---|---|
| **App** (Settings → Apps) | `selpi/` | Talks to the SP PRO via Select.Live, a TCP serial bridge / the ESPHome link, or USB/serial on the HA machine. Web page with every live value and setting, daily config backups, log downloads, clock sync, optional SP LINK proxy. API for the integration. |
| **Integration** (Marketplace) | `custom_components/selpi` | The SP PRO as an HA device: sensors for the live values (64 on by default, ~337 available), link status, clock drift, last backup, a backup button, and guarded controls (generator start/stop, inverter output, equalise, identify — most disabled by default). Found automatically when the app runs. |
| **ESPHome component** | `esphome/` | ESP32-S3 on the SP PRO's USB port: local link without Select.Live, frame proxy for the app and SP LINK, clock sync. |

**Powerchain (multiple inverters):** each inverter appears as its own HA device ("L1 Manager", …) under a
**SP PRO System** roll-up device; the web dashboard gets a unit picker. Topology is read from the inverters
(assigned in SP LINK), read-only. See [the app docs](selpi/DOCS.md#powerchain-multiple-inverters) and the full
[field reference](selpi/FIELDS.md).

## Which parts you need

| Setup | Live sensors and buttons in HA | The app adds |
|---|---|---|
| **ESP only** | ESPHome device (sensors, front panel buttons, clock sync) | - |
| **App + integration** (Select.Live, serial on the HA machine, or a TCP serial bridge) | the integration | backups, log downloads, settings browser, clock sync, SP LINK proxy |
| **ESP + app** | ESPHome device | backups, log downloads, settings browser (the app connects through the ESP's proxy) |

With the ESP, skip the integration (or leave its entities disabled), or HA gets every sensor and button twice.

## Install
1. **App:** Settings → Apps → App store → ⋮ → Repositories → add
   `https://github.com/TesseractTimmee/selpi-homeassistant`, then install **selpi**, set the connection and
   the SP PRO password in its Configuration, start it. See the app's Documentation tab.
2. **Integration:** Marketplace → ⋮ → Custom repositories → add the same URL, type **Integration**,
   download **selpi**, restart Home Assistant. Then accept "SP PRO discovered" in Settings → Devices & services.
3. **ESPHome (optional hardware):** see [`esphome/README.md`](esphome/README.md).

Safe by default: live sensors are read-only, and the control entities that change inverter operation
(generator start/stop, inverter output, equalise) ship **disabled** — enable the ones you want, and the
output / ON-IDLE controls need a confirming second action. Configuration and service-setting writes live in
the **app** and are opt-in (`allow_config_writes`); clock sync is the only on-by-default write to the inverter.

## Development
- Integration tests: `python -m venv .venv && . .venv/bin/activate && pip install -r requirements-test.txt && pytest`.
  The pins in `requirements-test.txt` matter: an unpinned fresh venv pulls the latest Home Assistant, which
  drifts from what the tests target and fails ~3 control/button tests (a test-env issue, not a product bug).
- `tools/deploy_dev.sh`: copy the integration straight to a test HA over ssh (`HA=user@host`).
- `tools/sync_fields.sh`: refresh the ESPHome component's field tables from the selpi fork at `SELPI_REF`.
- **Releases move in lockstep:** the app tag, `SELPI_REF` in `selpi/Dockerfile`, `selpi/config.yaml`
  and `custom_components/selpi/manifest.json` always carry the **same version** — bump them together,
  even for an integration-only or app-only change.

MIT licence (see `LICENSE.md`).
