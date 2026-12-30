# Changelog

## 1.2.11
- **Fix (ESP): the *Generator* and *Inverter output* switches always showed off.** Since multi-inverter support was added, the ESP cleared its readings just before updating these switches, so they never followed the unit. They now show the unit's own state again. On a multi-inverter system they follow the first inverter in the list, normally the manager. ESP-component-only; **reflash the ESP to apply**. The app, add-on and integration are unchanged — version bumped in lockstep only.

## 1.2.10
- **Fix: a failed configuration write could leave the SP PRO "busy".** If the link dropped (or the write was refused) part-way through a write, selpi stopped relocking at the first failed step, which could leave the unit in download mode — after that every write failed with *SP PRO busy or already unlocked*. Every relock step is now attempted on its own (retried on a fresh connection), and if any still fails, the next write finishes the relock first. A new `selpi config relock --yes` command clears it by hand. App-only; the integration and ESP are unchanged — version bumped in lockstep. Rebuild the add-on to apply.

## 1.2.9
- **ESP: builds on ESPHome 2026.12.** The ESP component failed to compile on ESPHome 2026.12 (a socket API change in the proxy listener); it now builds on both 2026.11 and 2026.12. The energy totals (lifetime kWh counters) are now stored under ESPHome's new per-entity preference key; on the first boot after updating, each total is copied over from the old key automatically (the log shows *Energy total … moved*), so no counter restarts. Note: ESPHome 2026.12 erases stored preferences if you later flash an older ESPHome version, so treat the update as one-way.
- **ESP: display driver.** The example LCD config (`esphome/includes/display.yaml`) moves from the deprecated `st7789v` platform (removed in ESPHome 2027.5) to `mipi_spi`, with the same colour, inversion, SPI speed and rotation.
- **Note on 1.2.8:** the signed-read change in 1.2.8 is correct but did not stop the occasional ~30 kW AC solar power spikes; they come from a different cause, still being investigated.
- ESP-component-only; **reflash the ESP to apply**. The app, add-on and integration are unchanged — version bumped in lockstep only.

## 1.2.8
- **Fix: AC solar power spikes (~30 kW).** The AC-coupled solar power fields (total and per-inverter Now/Tech Data power, peaks) read their register as unsigned. When the unit briefly reports a tiny negative value, that read as a ~30 kW spike — visible in history and long-term statistics (max). They now read as signed and take the magnitude, so those moments read ~0 kW. Affects the app, the integration and the ESP: rebuild the add-on and reflash the ESP.

## 1.2.7
- **Configuration page: shorter group help.** With help now on every field, the group **ⓘ** is kept only where a group benefits from a description (what it's for, rules spanning several fields, legacy / BMS-only / installer-only caveats), as one short line. Field help is unchanged. App-only; the integration and ESP are unchanged — version bumped in lockstep. Rebuild the add-on to apply.

## 1.2.6
- **Configuration page: help on every field.** Each setting now has its own **ⓘ** (click to open, or hover) explaining what it does, what a percentage is a percentage *of*, and any cautions — in addition to the group help added in 1.2.5. Numbered copies (Solar Hybrid priorities, schedules) share their text. The settings search also matches help text, so e.g. *export* finds every export-related field. App-only; the integration and ESP are unchanged — version bumped in lockstep. Rebuild the add-on to apply.

## 1.2.5
- **Configuration page: help for every settings group.** Each group on the add-on's Configuration page now has an **ⓘ** button that shows a short explanation of what the group does (e.g. how the charge stages hand over, what the Solar Hybrid priority limits override). Rows on the read-only Service Settings tab have per-setting help, including the AS/NZS 4777.2:2020 note on Anti Islanding Sensitivity. Groups the manual doesn't describe say so. App-only; the integration and ESP are unchanged — version bumped in lockstep. Rebuild the add-on to apply.

## 1.2.4
- **Backups page: revert to a stored backup.** Each saved backup gets a *revert…* action. selpi reads the unit, lists every setting whose live value differs from that backup, and stages them as pending edits on the **Configuration** page — so you see exactly what will change, then write with the passcode through the normal checks (rule / send checks, out-of-range confirmation, single unlock session, before/after backups). Only the differing settings are written. Settings selpi keeps read-only (installer-only / factory, two-word, not on this unit, or not exactly reproducible from SP LINK's display units) are listed as *not reverted* with the reason. Needs configuration writes on (`allow_config_writes`). App-only; the integration and ESP are unchanged — version bumped in lockstep. Rebuild the add-on to apply.

## 1.2.3
- **Fix (ESP): *Link errors* showed *unknown* after 1.2.2.** The counter was only published when an error was counted; with the 1.2.2 startup grace a clean boot counts none, so it was never published. It is now published as 0 at boot. ESP-component-only; **reflash the ESP to apply**. The app, add-on and integration are unchanged — version bumped in lockstep only.

## 1.2.2
- **ESP: no link error is counted during the first 30 s after boot.** The first exchanges after a restart can fail while the link is still coming up (USB enumeration / the comms board waking), which left the *Link errors* counter at 1 after every boot. Those startup errors are still logged but no longer counted, so the counter starts at 0 and only reflects faults on an established link. ESP-component-only; **reflash the ESP to apply**. The app, add-on and integration are unchanged — their version is bumped in lockstep only (the add-on's `SELPI_REF`, left at v1.2.0 in 1.2.1, is realigned).

## 1.2.1
- **Fix: the ESP link status no longer flaps, and routine session re-logins no longer count as link errors.** The SP PRO goes silent whenever the ESP's session lapses, which happens routinely — Select.Live grabbing the shared link, *and* the local USB serial session expiring periodically — so the ESP just logs in again. Previously every such refresh was counted as a link error and flipped the status **ok → logged in → ok**, inflating the *Link errors* counter and burying genuine faults. Now a routine re-login is treated as normal: it is not counted and *Link status* stays on **ok**. Genuine faults still surface and count — a garbled reply, a multiphase discovery timeout, or a login that times out (shown as *login failed: no reply*). ESP-component-only; **reflash the ESP to apply**. The app, add-on and integration are unchanged — their version is bumped in lockstep only.

## 1.2.0
- **Controls and buttons are classified from one shared source.** Each control's Home Assistant category (**Controls** vs **Configuration**) and its enabled-by-default state now come from the shared catalog (`field_meta` `category` / `enabled_default`), served over the add-on API and mirrored into the ESP firmware, through a `classify()` helper in the integration — so a control is classified identically whether it comes from the integration or the ESP.
- **Fix:** the ESP firmware showed the **Inverter output** switch and the **Inverter ON/IDLE** button under **Configuration** instead of Controls, and did not disable the generator *switch* by default (the integration already did). Both now match the integration. No entity-id change; reflash the ESP / rebuild the add-on to apply — the output switch then moves to Controls on reconnect, no device-YAML edit needed.
- **Docs:** field reference (FIELDS.md) regenerated (401 fields); the add-on/integration READMEs updated with current entity counts and the full control list; developing notes refreshed.

## 1.1.13
- **Shunt energy is now `total`, not `total_increasing`.** A shunt's energy direction depends on its configured purpose (a *Solar* shunt charges and counts *down*; a *Load* shunt discharges and counts *up*), so `total_increasing` wrongly flagged a Solar shunt's steady decrease as meter resets — spamming warnings and corrupting long-term statistics. The shunt kWh accumulators now use the bidirectional `total` state class (matching the `net` meters). Load/grid/inverter energy totals are unchanged. Reflash the ESP / rebuild the add-on to apply.

## 1.1.12
- **New field: AC Source Apparent Power (kVA).** Derived in the app from AC source real + reactive power (`√(P²+Q²)`, the same basis as *Inverter Apparent Power*), completing the AC source **real / reactive / apparent / power-factor** set. Off by default (enable per-config, like the power factors); unlike power factor it reads a valid `0` when there is no source rather than *unavailable*.
- **Shunt power & energy enabled by default.** *Shunt 2 Power*, *Shunt 1 Energy* and *Shunt 2 Energy* are now default-enabled (joining the already-default *Shunt 1 Power* and *Load Energy*). The shunt kWh totals are `total_increasing` lifetime meters. DC-coupled solar is read from the shunt(s) configured as *Solar* (the shunt power/energy), rather than a dedicated field — a shunt's purpose (Solar / Wind / Load / …) is site configuration, so the consumer applies the sign/label.
- **ESP reference `sppro.yaml`:** drops the legacy *DC Coupled Solar Power* (`multi_dc_solar_power_total`) extra — that is the multiphase powerchain aggregate, populated only on old memory maps (< 24) and low on modern firmware — and enables *AC Source Apparent Power* alongside the two power factors. The shunt power/energy fields now arrive via the default set.
- Reflash the ESP / rebuild the add-on to pick these up; no SP PRO behaviour change.

## 1.1.11
- **New field: AC Source Power Factor.** The power factor of the AC source (grid / generator) is now a first-class field, derived in the app from AC source real + reactive power (`abs(P)/√(P²+Q²)`, the same formula as the existing *Inverter Power Factor*), so it reads identically from the integration and the ESP. The SP PRO exposes no power-factor register of its own — only the inverter and AC source report reactive power, so those are the two power factors available: there is **no load power factor** (the unit reports load *real* power but no load reactive/apparent). It reads *unavailable* when there is no AC source (0/0). Reflash the ESP / rebuild the add-on to pick it up; no SP PRO behaviour change.
- **ESP reference `sppro.yaml`:** demonstrates the 1.1.10 `fields:` merge by enabling four extra fields on top of the defaults — *AC Coupled Solar Target*, *DC Coupled Solar Power*, *Inverter Power Factor* and *AC Source Power Factor* — and drops the (disabled-by-default) generator *switch* from the example, keeping the generator button.

## 1.1.10
- **Consistent control names across the integration and the ESP.** The generator / inverter-output / equalise controls, the front-panel buttons (Generator start-stop, Silence alarm, Inverter ON/IDLE) and Identify now take their display names from one shared source (`field_meta`, served over the add-on API and mirrored into the ESP firmware), so a given control is named identically whether it comes from the integration or the ESP. No entity-id change.
- **ESP: add or annotate fields without re-listing the defaults.** The ESPHome component's `fields:` now *merges onto* the default set by default (`default: true`): list a default field only to attach an `id:` (e.g. for the onboard LCD) or override it, and list new keys to add them as (disabled-by-default) extras. Set `default: false` to make `fields:` the whole set, as before.
- **ESP USB-host bridge working.** The ESP32-S3-USB-OTG bridge on the SP PRO's USB port now reads reliably — host-port power is latched at component setup (fixes "root port reset failed"), on IDF 5.5.6 with the USB-Serial-JTAG console freed and an over-current diagnostic on GPIO21.
- **Fix:** the **Solar Hybrid Priority** sensor now shows its solar-power icon (a stale icon key pointed at a non-existent field). No SP PRO behaviour change; reflash the ESP / rebuild the add-on to pick up the ESP/control changes.

## 1.1.9
- **Inverter ON/IDLE now offered as both a button and a switch.** The momentary **Inverter ON/IDLE (long press)** button is shown alongside the state-aware **Inverter output** switch (previously the button was hidden whenever the output switch existed). Both are **disabled by default** — enable whichever you prefer; switching to IDLE cuts AC output, so neither is on until you turn it on. Mirrors the generator button/switch pairing.
- **Docs:** documented that the generator soft start/stop — the `generator` button *and* switch — is a short press that **cancels the Pre-synchronised Warm Up** (confirmed on-unit), so it's a manual/emergency start, not the sequence-managed control; for routine on/off drive the SP PRO's GeneratorRemoteStart input (DI2) from a relay (see the ESPHome component README). Removed the unused `all_fields` option from the ESP component/docs.
- **Integration-only** — the add-on and the selpi app are unchanged (stay at 1.1.8).

## 1.1.8
- **Energy dashboard totals on by default.** Six lifetime kWh counters are now enabled by default so Home Assistant's **Energy dashboard** can run straight off selpi: **Export Energy Total** (grid export), **Battery Charge Total** / **Battery Discharge Total**, **AC Solar Energy Total**, **DC Energy In Total** and **Load Energy Total**. These are monotonic `total_increasing` counters — the form HA's long-term energy statistics want — and pair with the existing *…today* fields; grid import is the split *Grid Energy In* from 1.1.7. Existing installs keep whatever entities they already had; reflash the ESP / rebuild the add-on to get the new ones.
- **Cleanup:** removed the unused `all_fields` option from the ESPHome component (it was never wired up; an ESP can't hold the whole catalog as live sensors — list extra fields under `fields:`). FIELDS.md reference regenerated from the current catalog.

## 1.1.7
- **Grid vs generator energy (kWh).** Two new sensors — **Grid energy in** and **Generator energy in** — split the AC the SP PRO imports into what came from the **grid** vs a running **generator**, the same split as the existing *Grid/Generator Power In* but accumulated into lifetime kWh totals (Energy-dashboard friendly, `total_increasing`). It integrates the SP PRO's lifetime AC-input counter and attributes each increment to grid or generator by Generator Status + Output Mode (synchronised). Accumulated **statefully by the consumers** — the ESP firmware persists the totals to flash and the integration restores them across restarts (energy imported while down isn't mis-split); the add-on API stays stateless. Enabled by default, with distinct icons (grid-import tower / engine). Reflash the ESP and rebuild the add-on to pick up the new fields; no SP PRO behaviour change.

## 1.1.6
- **Icons for every SP PRO field.** Fields without an icon-bearing device class — reactive/apparent power, bare counts and percentages, the generator / charge / AC-status enums, digital-input status, model/ratings and the bitfield flag sets — now get an explicit Material Design icon instead of Home Assistant's generic fallback (127 fields covered; device-class fields like power/energy/voltage/current/temperature are unchanged). The icon is chosen in the shared `field_meta.hints()`, so the **ESP firmware sensors and the integration entities show the same icon for the same field**. `field_meta` now emits an `icon` (served over the add-on API); the integration (`sensor` `_attr_icon`) and the ESP component (`sensor`/`text_sensor` schema) apply it. Reflash the ESP and rebuild the add-on to pick it up; no SP PRO behaviour change.
- **Versioning:** app, add-on and integration are now kept in **lockstep** — all three move to the same version together (this is the first release where they realign; the integration had briefly run one ahead).

## 1.1.5
- **Fix: integration offline on Home Assistant 2026.12.** HA 2026.12 tightened the device registry — a device's `serial_number` must now be a **string** — but the integration passed the SP PRO serial as an **int**, so every entity was rejected at device‑add ("Device registry field serial_number must be a string, got int") and the integration showed offline. The serial is now cast to `str` (None‑safe) in both `DeviceInfo` builds. **Integration‑only fix** — the add‑on and the selpi app are unchanged (stay at 1.1.4).

## 1.1.4
- **Generator control: momentary button, preferred over the switch.** The generator is now exposed as a Button (a front-panel short press: start/stop the auto-start generator); the state-aware Generator *switch* is kept but **disabled by default**. A short press cancels the generator's *Pre-synchronised Warm Up*, so persistent on/off level control belongs on the remote-start input (DI2 / GeneratorRemoteStart), not this press. ESP `sppro.yaml`: generator moved to `buttons:`, the switch kept under `controls:` with `disabled_by_default`. (Existing installs keep whatever generator entities they already had enabled.)
- **Docs:** Modbus RTU register map (`docs/protocol.md`) rewritten against Selectronic's official partial list (8000–8028, 8084–8099), with the reverse-engineered gaps flagged; multi-phase clarified as multidrop RS485 (one slave per unit). No runtime change.

## 1.1.3
- **Fix: Select.Live single-record field shift.** A read reply that actually belonged to a *different* request — a late/stale reply read after a Select.Live stall — passed the length + CRC checks (chunked reads are all one length) and its data was decoded against the wrong fields, silently shifting one sample (e.g. a reading showed load voltage 49.8 V, AC-source voltage 2.4 V, AC-source status "code 15182" while Modbus stayed correct). Reads now verify the reply **echoes the request** they sent; a mismatch is rejected and the session resyncs. **Config writes were never affected** (they already verified the echo). Local serial / TCP / ESP links were effectively immune.

## 1.1.2
- **Config-write backups now appear in the Backups list.** A configuration write's automatic before/after backups were saved to a directory the Backups page never scanned, so they never showed up. They now save as proper Backups-list entries — a *before* and an *after* snapshot — visible, diffable, deletable, and exempt from the scheduled-only pruning.
- README refreshed (accurate overview + fork attribution); docs tidied and SP LINK references corrected to **16.11**. No SP PRO behaviour change.

## 1.1.1
- Service commands show **readable names** (Reset counter, Zero shunt, Set SoC, Fan test, Set clock, …) instead of internal snake_case.
- Number inputs use **unit suffixes** (% / rpm) and show their **min–max range**; redundant field-name prefixes removed; disabled buttons just prompt to enable the option on the add-on. No functional change.

## 1.1.0
- **Service-tab commands** (`selpi service …` + the add-on's Service page): momentary register writes, no unlock/passcode — energy/hours counter resets, Managed-AC-Solar (Kaco/Fronius) link-error reset, DC shunt zero (aborts if current is flowing), set-SoC (refused on a managed BMS), equalise, fan test, set-time. Operational commands **on by default** (`SELPI_ALLOW_SERVICE_COMMANDS=false` to disable); `set-passcode` / `commissioning` separately gated, off by default. Per-unit with `--unit N`; `selpi service list` shows every gate.
- **Multi-unit writes:** per-unit targeting (serial-verified re-address, link restored to the primary) + `write_all_units` (writes system config to every inverter, like SP LINK's ConfigureInverter — no reliance on primary→worker propagation).
- **Gated installer/factory writes** — `SELPI_ALLOW_INSTALLER_WRITES` (AS4777 / Volt-Var / AcSolar / grid) and `SELPI_ALLOW_FACTORY_WRITES` (calibration), both **OFF by default**; the default build keeps installer/factory read-only.
- Config writes behave as 1.0.0. `set-passcode` (`0xc200`), `commissioning` (`0xc0ee`) and set-SoC scaling are decoded from SP LINK but **not hardware-verified** (flagged in code).

## 1.0.0
- **Configuration writes enabled** — validated on hardware (every encoding round-tripped on a real SP PRO: time, day/month, numbers, enums, per-cell voltages; wrong-passcode and out-of-range writes refused). **Opt-in, off by default** (`allow_config_writes`; `selpi config set NAME VALUE --yes` on the CLI), asks for the SP LINK passcode each time.
- Each change is checked against SP LINK's own rules + ranges, backs up the full configuration first, writes in one unlock session, always relocks, then reads back every change.
- **Installer-only** (AS4777 grid-protection / Volt-Var / Volt-Watt / Region) and **factory-mode** (Selectronic calibration) settings are **always read-only** — refused whatever the options are set to. Multi-unit per-inverter and factory writes are not offered.
- ⚠️ Writes change how the inverter runs your power system — review each change before enabling them.

## 0.10.7
- **SP LINK 16.11 settings alignment.** Config-setting **units** now display on the Configuration page for 26 settings (generator Warm Up / Cool Down / Min Run Time, Start Delay / Wait, charge times, Inverter AC Volts, Analog Control levels, temperature coefficients, comp temps, …); `ExternalContactor` Pull-In/Release unit corrected to `ms`.
- `MpptNumber` is greyed when `MpptModel = Disabled` (matches SP LINK). **Bug fix:** the 48 V-only managed-BMS rule now exempts 16.11's `BMS - SelectCell River Gum` (was the retired `BMS - ZYC`) — could mis-validate on 144 V systems.
- All settings tables verified against SP LINK 16.11: config screens unchanged from 15.40, checks re-verified, no real range changes. Live reads, ESP and config writes unaffected (writes still gated).

## 0.10.6
- **Robust Select.Live polling** (the link could wedge overnight and need an add-on restart to recover). **Chunk large Select.Live reads** — the Now (85-word) and Technical (154-word) blocks are split into sub-second reads so a stall costs one chunk, not a whole screen (local serial/TCP/ESP links keep the full-block read). **Escalating circuit-breaker backoff** — a wedged session self-heals without a restart (the recovery-probe gap doubles per failed probe, up to 150 s, past Select.Live's ~60 s session-linger). **Fast poll floored to 15 s on Select.Live** (local links keep the 5 s minimum).

## 0.10.5
- **Configurable fast poll for live power/SoC.** A new **Fast poll interval** (integration → Configure; default
  15 s, min 5 s) polls just the live power / voltage / frequency / SoC readings on their own faster coordinator,
  while everything else (energy, history, diagnostics, identity) stays on the main interval. Covers the Modbus
  ~5 s set and live power-chart inputs.
- **Reliable Select.Live polling.** The add-on now reconnects pre-emptively when the Select.Live link has been
  idle long enough for Select.Live to drop it (~60 s), so the first read of each poll is no longer wasted on a
  dead socket (which, since 0.10.4's scale-cache, had landed on the live power block). A fast poll keeps the link
  warm, so this mainly helps the main 60 s poll.
- (Pulls selpi app v0.10.5.)

## 0.10.4
- **Faster, quieter polling: the calibration-scale block is now cached.** The scale block (0xa028) holds the
  unit's calibration factors, which are constant at runtime, but it was re-read on every poll. Over Select.Live
  that one block is flaky, and its retries dominated poll time and spammed the log. It's now read once and cached
  (per inverter, refreshed occasionally), so each poll is lighter and more reliable — and it clears the way for a
  faster cadence on the fast-changing readings.
- (Pulls selpi app v0.10.4.)

## 0.10.3
- **Select.Live server option.** A new `select_live_server` option lets you pick which Select.Live server to
  connect to: `select.live` (the original, default) or `select.live2` (the newer platform) — match your account.
- (Pulls selpi app v0.10.3.)

## 0.10.2
- **Fix: long values on the add-on's Live page no longer get cut off.** Long status text (module status, BMS
  alarms/warnings, string-inverter support) now wraps instead of being clipped. Display only.
- (Pulls selpi app v0.10.2.)

## 0.10.1
- **Fix: field names.** Several readings added in 0.10.0 showed their names unspaced (e.g. "Nowpercentkaco"); they
  now display properly (e.g. "AC Solar %", "Multi DC Solar Power Total", "Tech BMS SoH"). Display only.
- (Pulls selpi app v0.10.1.)

## 0.10.0
- **Every SP LINK reading is now available.** The field catalogue was expanded from a curated subset to the complete
  set SP LINK's data screens show, so you can enable any reading your system reports (most stay off by default).
- **Many more decoded readings.** Model number and rating, hardware revision, power factor, build date/time, serial
  numbers, software versions, BMS alarms/warnings, module status, string-inverter support and more now come through
  as proper values instead of raw numbers.
- **Readings are hidden when they don't apply.** BMS, AC-coupled solar (Kaco) and battery readings only appear on
  units that have them, and readings that need newer firmware than your unit's memory map are skipped — so you no
  longer see fields stuck at zero for hardware you don't have.
- **Device identity.** The device now shows the SP PRO model and rating (e.g. "SPMC482 (48V DC, 7.5kW, 240V AC)") and
  the hardware revision.
- **ESPHome:** new `features:` and `map_version:` options to trim the default field set to your hardware, and the HA
  device now reports manufacturer "Selectronic" / model "SP PRO" plus Model / Model Rating / Hardware Revision sensors.
- (Pulls selpi app v0.10.0.)

## 0.9.3
- **Identify button to locate an inverter.** A new *Identify (flash LEDs)* button flashes a unit's front panel
  LEDs so you can tell which physical box it is (the same thing SP LINK does when you double-click a serial). On a
  multi-inverter Powerchain there's one per unit (on each unit's sub-device); on a single inverter, one on the main
  device. It's a brief, harmless action — no installer passcode and it changes no settings — so it works now, ahead
  of general settings write support.
- **Fix: single-inverter ESPHome firmware now builds.** The ESP component's single-inverter path referenced helper
  code that was never defined, so a lone inverter's firmware failed to compile (a 0.9.0 regression). Fixed.
  Powerchain builds were unaffected.
- (Pulls selpi app v0.9.3.)

## 0.9.2
- **Select.Live reliability fix (fixes a 0.9.1 regression).** 0.9.1 made log downloads over Select.Live worse by
  re-asserting download mode with a full retry cycle on every reconnect, turning one stalled read into a
  multi-minute cascade; that is removed (download mode survives a Select.Live reconnect on its own).
- **No more spurious serial login over Select.Live.** A brief stall (a silent read) was mistaken for a login
  prompt and fired the SP PRO 0x1f0000 serial login that Select.Live doesn't use, producing "multiple logins"
  errors and extra traffic on an already-struggling link. A silent read over Select.Live is now treated as a
  transient stall, as SP LINK does.
- **Stalls ride out on the same connection** instead of reconnecting: a read timeout no longer drops the session
  and opens a new one (which left the device bound to the old, dying session), it retries on the existing one.
- (Pulls selpi app v0.9.2.)

## 0.9.1
- **Correct validation ranges on the Configuration page.** The DC-voltage settings (charge voltages, low-DC
  shutdowns, DC alerts, generator-start voltages, AC-coupled trip, and Initial Return Voltage) now show the real
  range for your unit — scaled by the model's cell count (24 / 48 / 120 V) and the configured Battery Type —
  instead of a fixed 48 V / Lead-Acid reference. e.g. "Battery 0% Load" on a 48 V lithium unit now reads
  [39.6 - 52.8 V], not [39.6 - 48.0 V].
- **More reliable log downloads over Select.Live.** Download mode is re-asserted on every reconnect, so a
  mid-download link drop no longer stalls the transfer; the time budget scales with the date range + number of
  logs instead of a flat limit that cut off large downloads.
- **Less Select.Live connection churn.** The logged-in session is kept across polls instead of reconnecting and
  re-authenticating about every minute; a failure still releases the session promptly so SP LINK can use the device.
- (Pulls selpi app v0.9.1.)

## 0.9.0
- **Powerchain (multi-inverter) support.** selpi discovers every inverter on a Powerchain system and presents each
  as its own device — "L1 Manager", "L2 Manager", … — nested under a **SP PRO System** device that shows
  whole-site roll-ups (powers and energies **summed**, voltages / SoC / frequency **averaged**). A single inverter
  is unchanged: still one "SP PRO" device. Phases and roles are read from the inverters (assigned in SP LINK);
  selpi reflects the topology read-only and never writes commissioning/assignment settings.
- **Web UI unit picker.** On a Powerchain the dashboard gains a unit selector (System first, then each inverter);
  a single inverter hides it. The System view aggregates live values across all units.
- **System aggregation rules.** Only whole-site-meaningful fields roll up. Per-inverter metrics (temperatures,
  fan speed, component-life, general-purpose inputs, per-unit diagnostics, peak powers, and the system-wide power
  limits that are replicated on every unit) stay per-inverter and are excluded from System.
- **ESPHome component.** The `sppro` external component gains the same multiphase model (per-unit + System),
  configured in YAML.
- **Field-name fix.** Corrected "Resetable" → "Resettable" in ~20 history field names (matches SP LINK's label).
- (Pulls selpi app v0.9.0.)

## 0.8.1
- **Fixes the 0.8.0 add-on build.** The image build copied `statistics.py`, which 0.8.0 removed, so the build failed
  with a missing-file error. Dropped it from the copy list. Add-on packaging only — same selpi app v0.8.0, no
  functional change.

## 0.8.0
- **Removed the legacy Select.Live statistics output.** The old `stat` / `stat-select` / `http` / `http-select`
  commands (and the `SELPI_HTTP_*` options) re-published a small, lossy subset of values in Select.Live's point-API
  shape. They are gone — the full ~300-field `/api/live` catalog supersedes them. If you fed that endpoint into
  **Grafana/InfluxDB**, see the new **Grafana / InfluxDB migration guide** for how to point your collector at
  `/api/live` instead.
- **Tightened non-ingress web access.** With `SELPI_WEB_ALLOW_ANY` set, a non-Home-Assistant client now gets
  **read-only** access to `/api/live` and `/api/status` only; all writes, controls, configuration reads and backup
  downloads/deletes remain Home Assistant ingress only. (Pulls selpi app v0.8.0.)

## 0.7.10
- **Recovers fast from a Select.Live stall.** When Select.Live stopped answering, the add-on could stay
  unresponsive for minutes (every request retried for ~25 s, and a reconnect left the old session held). Now a
  **circuit breaker** serves "unavailable" instantly after a few failures and probes for recovery every 20 s, and
  the dead link is torn down cleanly so Select.Live frees the device session sooner — so it heals within ~20 s of
  the link returning. The integration's **Link status** sensor shows **"reconnecting"** while this is happening.
  (Pulls selpi app v0.7.10.)

## 0.7.9
- **Tidier default entities; identity on the device.** Firmware, model and serial now appear on the SP PRO
  **device** record (not as separate sensors), and the ~15 identity / factory-info sensors (serials, comms-card
  versions, kaco mode, batteryless, etc.) are no longer enabled by default — they stay available to enable from
  the entity list if you want them. On upgrade, existing installs have those sensors disabled **once** (a
  one-time migration; anything you re-enable afterwards stays enabled). The real readings are unchanged. (Pulls
  selpi app v0.7.9.)

## 0.7.8
- **Delete a backup from the Backups page.** Each backup row now has a **delete** button (with a confirmation).
  Handy for the manual and pre-write backups, which — unlike the daily scheduled ones — are never pruned
  automatically. (Pulls selpi app v0.7.8.)

## 0.7.7
- **Full product name in the UI.** The Home Assistant sidebar entry and the add-on web page now read
  **"Selectronic SP PRO"** instead of just "SP PRO", and the add-on description no longer mentions external tools.
  No behaviour change. (Pulls selpi app v0.7.7.)

## 0.7.6
- **Clearer configuration-page wording.** The banners, field badges and validation messages on the
  Configuration page have been reworded to be clearer and product-neutral. Read-only fields now read
  **not applicable**, **requires installer code** or **requires factory code**, and the read-only notice is
  simply **"Configuration is read-only."** View-only (writes stay disabled); no behaviour change. (Pulls selpi
  app v0.7.6.)

## 0.7.5
- **Configuration page greys more fields to match SP LINK.** Three more dependent show/grey rules finish the
  parity audit against SP LINK's own field-gating: **Number of AC Solar units** is greyed unless the AC-solar
  port supports multiple units; **Number of Workers** and **3-Phase AC Source Balance** are greyed unless
  Advanced Multiphase is configured (so on a single-phase unit they now show greyed, as SP LINK does). View-only
  (writes stay disabled); no setup. (Pulls selpi app v0.7.5.)

## 0.7.4
- **Caching is now per-connection and configurable.** The caches that smooth over Select.Live's stalls were
  applied to every connection, so a direct serial/USB (or local TCP/ESP) link — which is fast and reliable —
  still served a stale Configuration page and kept last-known values for up to ~10 min after a dropout. Now the
  behaviour follows the connection by default (Select.Live caches; a direct link reads fresh and drops to
  unavailable quickly) and is overridable with two add-on options:
  - `cache_ttl` (s): how long the Configuration/Settings page is served from the last read before re-reading
    (`0` = always fresh; a page error still falls back to the last read).
  - `stale_grace` (s): how long the last live value is served after the link fails before entities can go
    unavailable (`0` = go "unknown" at once — useful on a reliable local link where a dropout is meaningful).
  Set both `> 0` for a TCP link that is actually remote/slow to get Select.Live-style resilience over it.
  The integration gains a matching **grace** option (Configure) that defaults from the add-on and controls how
  long before entities go unavailable; `0` = unavailable on the first failed poll. Defaults preserve today's
  Select.Live behaviour. (Pulls selpi app v0.7.4.)

## 0.7.3
- **Loading indicator on the web UI.** Switching the Live screen (e.g. Now + Today → Technical) or opening a
  tab used to give no sign anything was happening — the previous table just sat there until the new data
  arrived, which over Select.Live can take a few seconds. Now the live table dims with a spinner while it
  refreshes, the Configuration read shows a spinner next to its timer, and the Backups and Status tabs show a
  spinner instead of a blank card. No behaviour change, web UI only. (Pulls selpi app v0.7.3.)

## 0.7.2
- **Fix: three diagnostic sensors were "unavailable".** Battery-less, Factory export limit and Comms-card
  firmware update showed as unavailable because they were typed as numeric (measurement) sensors but their
  value is text ("No", "No factory limit", "None"), which HA rejects. They're now plain text sensors and show
  their value. The number-valued diagnostics were unaffected. Update + reload the integration to get them back.
  (Pulls selpi app v0.7.2; ESPHome component synced too.)

## 0.7.1
- **Configuration/Settings pages no longer hang over Select.Live.** Select.Live intermittently stalls (every
  read times out for ~20-60 s, then recovers); the settings/config read pulls 6 memory blocks, so it hit those
  stalls and used to hang ~54 s then 500. Now the Select.Live read timeout is shorter, the config read is
  partial-tolerant and cache-backed (a block it can't read keeps its last value; a cold stall shows a clear
  "link busy" message), and both pages are cache-first — instant after the first load, serving the last good
  read on a stall instead of hanging. (Pulls selpi app v0.7.1.)

## 0.7.0
- **Bounded, coalescing link serialization (fixes random Select.Live stalls).** Every SP PRO operation is now
  time-bounded, so nothing — not even the automatic hourly clock sync or daily config backup — can hold the
  link indefinitely and freeze polls/pages (the main cause of selpi "clagging up for no reason"). Reads now
  wait a bounded time for the link instead of failing the instant it's busy, and identical in-flight reads are
  coalesced (a duplicate waits for the first and reuses its result instead of running again over the slow
  link). (Pulls selpi app v0.7.0.)
- **Integration:** the poll request timeout is raised to outlast the add-on's worst case, so the integration
  never gives up (and flaps) before the add-on answers.

## 0.6.5
- **Integration self-heals a transient 401.** The add-on's API token is persistent, so a 401 while the add-on
  restarts/updates is temporary — but the integration used to latch into "unauthorized" (reauth) on the first
  one and need a manual reload. It now tolerates a few consecutive 401s (keeping the last values, marked stale)
  before declaring a real auth failure, so an add-on restart recovers on its own. (Integration only.)

## 0.6.4
- **One Configuration button.** 0.6.3 briefly added a second (refresh) button next to "Read configuration";
  since the tab already auto-loads the cached config on open, that was redundant. Back to a single
  "Read from SP PRO" button (always a fresh read); reopening the tab still serves the cached copy, no link read.

## 0.6.3
- **Configuration page is cached.** Opening/reopening the web UI's Configuration page no longer re-reads the
  whole config over the link every time — it serves the last read, so it's instant and doesn't starve the live
  poll or stall a slow Select.Live connection. A new ↻ (Refresh) button forces a fresh read; a successful write
  clears the cache so the next open re-reads the changed config. Live-data freshness is unchanged. (Pulls selpi
  app v0.6.3.)

## 0.6.2
- **Fix: non-default sensors no longer all enabled.** 0.6.0 introduced a bug where, with no ESP present, the
  integration re-enabled *every* sensor it had disabled — including the many infrequently-used (non-default)
  field sensors that are meant to be disabled by default — because Home Assistant marks both "disabled by
  default" and "disabled because the ESP is present" with the same `disabled_by=INTEGRATION`. The ESP
  show/hide now only touches the default (normally-enabled) sensors, and a one-time repair re-disables the
  non-default sensors the bug enabled (any you enable yourself afterwards stay enabled). (Integration only.)

## 0.6.1
- **Poll resilience over Select.Live.** Fixes the integration failing to load / the add-on sticking on
  "busy: HA poll" when the SP PRO is reached over a slow or flaky Select.Live link. The poll now reads each
  block independently and skips any that doesn't reply (reconnecting per block) instead of failing the whole
  poll, so a slow link returns partial/stale data rather than nothing; it's bounded by a 30 s deadline so a
  stuck block can't hold the link for minutes; and a field whose block was skipped keeps its last good value
  instead of being wiped. (Pulls selpi app v0.6.1.)
- Integration: the constant factory/firmware diagnostics are treated as static (fetched once, refreshed
  hourly) so they don't add their registers to every poll.

## 0.6.0
- **SP LINK 16.11 support.** Settings now match SP LINK 16.11: new managed-BMS battery types (AERL, XESS,
  SelectCell River Gum), the Fronius range rename (Verto), granular MPPT alert codes, and the CSIP fallback
  export-limit settings.
- **Fuller show/hide & read-only, like SP LINK.** Settings are gated on the SP PRO firmware / memory-map
  version, the Comms Card software version, and other settings' values (power factor, AC-coupling, SoC control,
  batteryless, Kaco port, external CT, shunt mode), and whole-group firmware hiding — so the web UI greys/hides
  the same fields SP LINK does. Installer/factory settings stay read-only.
- **Service Settings** are decoded and shown (read-only) in their own tab: AC-solar control gains, filters,
  anti-islanding, CSIP export limits, and more.
- **New diagnostics** (web Live page + HA Diagnostic): batteryless, factory export limit, Comms Card serial /
  software, Kaco mode / count, grid firmware, and a staged-firmware indicator — all pinned from the live link.
- **Connections:** Select.Live 2 is selectable (server presets: Select.Live / Select.Live 2 / nonprod, plus a
  manual host), alongside the existing Select.Live, serial and TCP (ESP proxy) options.
- **Integration — sensors no longer flap.** A brief add-on/link hiccup used to drop every sensor; the
  integration now keeps the last values through short failures and shows "retrying" on the Link status.
- **Integration — ESP aware.** Detects when the ESPHome component is the link (Connected via = ESP proxy) and
  hides the duplicate SP PRO data sensors, leaving the add-on's extras; warns if both the add-on and the ESP are
  set to sync the SP PRO clock. New "Connected via" sensor shows the transport.
- **ESP firmware:** an SP PRO status screen for the ESP32-S3-USB-OTG LCD.
- Still read-only: configuration writes remain disabled pending on-hardware validation.
- App: selpi v0.6.0.


## 0.5.4
- **Naming consistency.** The HACS/Marketplace listing now shows "Selectronic SP PRO" instead of
  "selpi (Selectronic SP PRO)" — that name came from hacs.json, not the manifest. Setup-dialog/error text that
  said "the selpi add-on" now says "the Selectronic SP PRO add-on". The domain and slug stay "selpi" (entity ids
  depend on them). No functional change.
- App: selpi v0.5.3 (unchanged).

## 0.5.3
- **Fixes the lockup/timeout when switching between Live and Configuration.** A stalled or flaky Select.Live
  link could hold the single SP PRO link for minutes (the configuration read retries across every block),
  leaving "configuration read…" stuck in the top-right and blocking the page and HA polls. Link operations now
  have a time budget and give up cleanly rather than wedging (live 25 s, settings 40 s, configuration 45 s).
- **Web UI:** requests time out after 90 s and show "try again" instead of spinning forever; a second
  configuration read no longer starts while one is in flight, so the double countdown-timer is gone.
- **Integration:** the constant identity values (model, serial, PCA/PM serials, firmware) are read once and
  refreshed occasionally instead of on every poll, trimming per-poll link load.
- Still read-only: configuration writes remain disabled pending on-hardware validation.
- App: selpi v0.5.3.

## 0.5.2
- **Consistent entity names and info.** Entity names are now Title Case and consistent across the app, the HA
  integration and the ESP firmware, driven by one shared source, so they no longer differ between them; a few
  names that showed an internal label or odd word order were fixed.
- **HA entity fixes.** kvar / kVA readings no longer get a device class HA rejects (they were logged as invalid);
  kWh averages and last-period snapshots are now plain measurements, so they stop appearing as Energy-dashboard
  meters (only real meters do).
- **Unit / factory info.** Model number, serial number, Control PCA and PM1/PM2 serials and firmware version are
  now shown as Diagnostic entities. (More factory values - batteryless, export limit, phase - come once their
  registers are confirmed on hardware.)
- **Inverter controls.** The Inverter ON/IDLE button and Inverter output switch now appear under Controls rather
  than Configuration; they are still disabled by default and still need a second press/toggle within 30 s to act.
- **Earlier UI fixes.** Detailed data-log interval reads "15 min" (not a code); schedule fields are grouped by
  schedule number; a valid setting value below SP LINK's editable minimum is shown without a false out-of-range flag.
- Still read-only: configuration writes remain disabled pending on-hardware validation.
- App: selpi v0.5.2.

## 0.5.1
- **Firmware-aware Configuration page:** each setting now knows the minimum SP PRO config-settings version SP LINK
  needs to show it; on older firmware the page shows those settings read-only with a "needs firmware vN" note
  (65 settings, e.g. the newer AC-scheduling, AC-coupling and Powerchain options). The page reads the unit's
  config version and adapts, so it's correct on any firmware, not just the one it was built against.
- **Powerchain (multi-phase):** the Powerchain Plan / Inverters per Phase / Balance 3 Phase settings are decoded
  and editable; they need config version 38, and a rule refuses a Powador string-inverter port with more than one
  inverter per phase. (Multi-unit structure/count checks that need the live detected-inverter list are not done.)
- Still read-only: configuration writes remain disabled pending on-hardware validation.
- App: selpi v0.5.1.

## 0.5.0
- **Configuration page (read-only):** a new "Configuration" tab in the web UI shows every setting the way SP LINK's
  Configuration Settings screens do — the same tabs, groups, units, pick-lists and ranges — with SP LINK's own
  validation shown live as you look. Replaces the old raw settings list (kept as a toggle).
- **Settings decoded from SP LINK (587):** meanings, units, ranges and SP LINK's rules, including per-battery-type DC
  voltage limits, power-factor settings, the Year-to-Date rollover date, the MPPT model list, and the AS4777 Region
  (previously mislabelled as a percent field).
- **Installer-only settings are read-only:** the 19 AS4777 grid-protection / Volt-Var / Volt-Watt / charge-voltage
  settings SP LINK keeps behind the installer code are shown but never written.
- **Faster Select.Live reads:** a lost reply is retried at once instead of after ~1 minute (a full configuration read
  is now a few seconds).
- `selpi config show` / `config set` show the value, unit, range and SP LINK screen location; dry-run previews.
- **Configuration writes are implemented but disabled in this release**, pending validation against a real SP PRO.
  The `allow_config_writes` option and `config set --yes` will enable them in a later release.
- App: selpi v0.5.0. Integration unchanged apart from the version.

## 0.4.10
- Grid / generator power: the generator now counts while the inverter is synchronised and the generator is in any
  generator state (Running, Starting: the two-stage start carries the loads before the charger, Stopping); the grid
  counts while synchronised in any other state. Before, the grid needed "AC Source Present", which units without a
  generator don't report. Same sensors, same history.
- selpi command line: `selpi config set NAME VALUE` (guarded one-setting writes; dry run without --yes).
- App: selpi v0.4.10. Integration unchanged apart from the version.

## 0.4.9
- Four new default sensors from selpi's field table: **AC source power in / out** and **Battery power in / out**,
  the SP PRO's signed powers split into >= 0 parts (the SP PRO reports import and charging as negative). Use these
  for charts and statistics: averaging the signed values nets the two directions out.
- **Grid power in / out** and **Generator power in**: the AC source split by what it is, counted only while the
  inverter is synchronised to it (Output Mode Sync) and Generator Status says grid (AC Source Present) or
  generator (Running); 0 otherwise. The original AC source sensors stay. The ESPHome component gets all of these
  too (same table; 49 default entities).
- App: selpi v0.4.9. Integration unchanged apart from the version.

## 0.4.8
- Integration fix: setup failed ("Unique id ..._days_to_equalise is already in use") when the app was updated
  before the integration, because the older integration had already made a second entity for the renamed key
  (e.g. sensor.sp_pro_days_to_equalise_2). That duplicate is now removed and the original entity takes the new
  key, keeping its entity id and history. App unchanged (selpi v0.4.7).

## 0.4.7
- State-aware controls (selpi `sppro/controls.py`, `/api/v1/control`): a **Generator** switch and an
  **Inverter output** switch whose state is the SP PRO's own (Generator Status / Output Mode), so they show
  starts and stops from anything (state of charge, schedule, remote input, front panel). Switching reads the
  unit's state first and presses the button only when that changes something; the generator is refused
  with the grid present, disabled, faulted or out of fuel. They replace the "Generator start/stop" and
  "Inverter ON/IDLE (long press)" buttons (delete those once they show as unavailable). Inverter output is
  disabled by default and turning it off (IDLE, no AC output) asks for a second turn-off within 30 s.
- **Request equalise** button: two long Generator presses (SP PRO manual); the unit equalises after the
  next full charge. New default sensors: Days to equalise, Days since equalise, Generator started by.
- Field keys `daysto_recharge` / `daysto_equalise` renamed `days_to_recharge` / `days_to_equalise`
  (existing entities are moved to the new keys; the old keys still work in the API and in ESPHome `fields:`).
- ESPHome component: the same as `controls:` (generator / output switches, equalise button).

## 0.4.6
- ESPHome component: front panel buttons (`buttons:` generator, silence, and the protected `on_idle`), so the
  ESP can run Home Assistant on its own; the app is then only needed for backups, log downloads and the
  settings browser. `tools/sync_fields.sh` keeps the ESP's field tables in step with the app's selpi.
- README: which parts you need (ESP only, app + integration, ESP + app). App and integration unchanged
  apart from the version (selpi v0.4.6: protocol docs only).

## 0.4.5
- "Inverter ON/IDLE (long press)" button: the SP PRO ON button's long press, which switches the inverter
  between ON and IDLE (IDLE = no AC output, an outage). Protected: disabled until you enable it, and the first
  press only asks you to press again within 30 s. The app refuses it without an explicit confirmation.
  (selpi v0.4.5)

## 0.4.4
- Front panel buttons: the integration gets "Generator start/stop" and "Silence alarm" buttons, pressed the
  way SP LINK's Quick View front panel does (short press; shows in the SP PRO event log as a front panel
  press). Generator: starts/stops the auto start generator when off grid (on grid the press is logged and
  ignored). The ON button (ON <-> IDLE) is not offered. (selpi v0.4.4)

## 0.4.3
- Log downloads show a progress bar: which log, records read of total, percent and elapsed time;
  "SP PRO is searching" and "waiting for the SP PRO link" while those take time; a note if the page
  loses contact with the app. (selpi v0.4.3)

## 0.4.2
- Announce the app to Home Assistant only once its API answers, so the integration picks up a new or
  moved install straight away (before, it could miss it until the next HA restart).

## 0.4.0
- Optional SP LINK proxy: SP LINK reaches the SP PRO through this app, sharing its connection
  (off by default, read-only unless allowed, LAN only, one client).
- Import of install id, API token and backups from an earlier install (`/share/selpi-migrate`).
- Icon and logo; fixed labels ("Days to Recharge/Equalise", "AC Solar kWh …").
- First release from GitHub (selpi itself comes from TesseractTimmee/selpi at the same version tag).
