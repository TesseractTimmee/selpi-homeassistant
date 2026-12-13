"""Buttons: back up settings (read-only to the SP PRO), the SP PRO front panel buttons the app offers
(silence alarm; generator start/stop as a momentary short press — preferred over the state-aware Generator
switch in switch.py; the ON/IDLE long press, offered alongside the state-aware output switch), pressed the way SP LINK's Quick
View front panel does, and the equalise request."""
from __future__ import annotations

import time

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import SelpiError
from .coordinator import SelpiConfigEntry
from .entity import SelpiEntity, classify


async def async_setup_entry(hass: HomeAssistant, entry: SelpiConfigEntry,
                            async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    info = entry.runtime_data.info
    buttons = info.get("buttons") or {}
    controls = info.get("controls") or {}
    entities: list[ButtonEntity] = [SelpiBackupButton(entry)]
    # Generator is always a momentary button (a short press, as SP LINK's Quick View sends it); the
    # state-aware Generator switch (switch.py) is kept but disabled by default. Likewise the ON/IDLE long
    # press is always offered as a button (disabled by default), alongside the output switch when present.
    entities += [SelpiPanelButton(entry, b) for b in buttons if b != "on"]
    if "on" in buttons:
        entities.append(SelpiOnButton(entry))
    if "equalise" in controls:
        entities.append(SelpiEqualiseButton(entry))
    # Identify / flash front panel LEDs: per physical unit on a Powerchain (locate L1/L2/L3 boxes), one on the
    # main device for a single inverter. Benign momentary action (no passcode, no config change).
    if info.get("identify"):
        rt = entry.runtime_data
        real_units = [u for u in (rt.units or []) if u.get("index") != "system"]
        if rt.multi and real_units:
            entities += [SelpiIdentifyButton(entry, u["index"]) for u in real_units]
        else:
            entities.append(SelpiIdentifyButton(entry, None))
    async_add_entities(entities)


def meta(entry, section: str, key: str | None = None) -> dict:
    """Display name/icon from the app's /api/v1/info (single source in the selpi field_meta, shared with
    the ESP firmware). `section` is "buttons"/"controls" (then `key`) or "identify" (a dict itself)."""
    sec = entry.runtime_data.info.get(section) or {}
    if key is None:
        return sec if isinstance(sec, dict) else {}
    return (sec.get(key) if isinstance(sec, dict) else None) or {}


ON_CONFIRM_SECONDS = 30


class SelpiOnButton(SelpiEntity, ButtonEntity):
    """Long press of the SP PRO ON button: switches the inverter between ON and IDLE (IDLE = no AC output).

    Protected: disabled until you enable it, and the first press only asks for confirmation ("press again
    within 30 s"); the second press within 30 s acts. The app also refuses it without confirm=outage."""

    # A control, not device configuration: shown in the device's Controls (not Configuration). It stays safe by
    # being disabled by default (classification from the catalog) and needing a second press within 30 s to act.

    def __init__(self, entry: SelpiConfigEntry) -> None:
        super().__init__(entry, "panel_on")
        m = meta(entry, "buttons", "on")
        self._attr_name = m.get("name") or "On"
        classify(self, m, enabled_default=False)
        self._client = entry.runtime_data.client
        self._asked_at = 0.0

    async def async_press(self) -> None:
        now = time.monotonic()
        if now - self._asked_at > ON_CONFIRM_SECONDS:
            self._asked_at = now
            raise HomeAssistantError(
                f"Press again within {ON_CONFIRM_SECONDS} s to switch the inverter between ON and IDLE. "
                "IDLE cuts the AC output (an outage)."
            )
        self._asked_at = 0.0
        try:
            await self._client.press("on", confirm="outage")
        except SelpiError as err:
            raise HomeAssistantError(f"{self._attr_name}: {err}") from err
        await self.coordinator.async_request_refresh()


class SelpiPanelButton(SelpiEntity, ButtonEntity):
    """A short press of an SP PRO front panel button. Generator: starts or stops the auto start generator
    (off grid; on grid the SP PRO logs the press and does nothing)."""

    def __init__(self, entry: SelpiConfigEntry, button: str) -> None:
        super().__init__(entry, f"panel_{button}")
        self._button = button
        m = meta(entry, "buttons", button)
        self._attr_name = m.get("name") or button.replace("_", " ").title()
        classify(self, m)
        self._client = entry.runtime_data.client

    async def async_press(self) -> None:
        try:
            await self._client.press(self._button)
        except SelpiError as err:
            raise HomeAssistantError(f"{self._attr_name}: {err}") from err
        await self.coordinator.async_request_refresh()


class SelpiEqualiseButton(SelpiEntity, ButtonEntity):
    """Request an equalise charge: two long presses of the Generator button (SP PRO manual). The SP PRO
    equalises after the next full charge; Days to Equalise / Days Since Equalise show the outcome."""

    def __init__(self, entry: SelpiConfigEntry) -> None:
        super().__init__(entry, "control_equalise")
        m = meta(entry, "controls", "equalise")
        self._attr_name = m.get("name") or "Equalise"
        classify(self, m)
        self._client = entry.runtime_data.client

    async def async_press(self) -> None:
        try:
            await self._client.control("equalise")
        except SelpiError as err:
            raise HomeAssistantError(f"{self._attr_name}: {err}") from err
        await self.coordinator.async_request_refresh()


class SelpiIdentifyButton(SelpiEntity, ButtonEntity):
    """Flash this inverter's front panel LEDs to locate it physically (SP LINK's double-click identify). On a
    Powerchain it re-addresses to the unit, flashes, and restores the link. A benign momentary action: no
    installer passcode and it changes no configuration, so it works ahead of settings write-enablement."""

    def __init__(self, entry: SelpiConfigEntry, unit) -> None:
        super().__init__(entry, "identify", unit=unit)
        m = meta(entry, "identify")
        self._attr_name = m.get("name") or "Identify"
        classify(self, m)
        self._unit = unit
        self._client = entry.runtime_data.client

    async def async_press(self) -> None:
        try:
            await self._client.identify(self._unit)
        except SelpiError as err:
            raise HomeAssistantError(f"{self._attr_name}: {err}") from err


class SelpiBackupButton(SelpiEntity, ButtonEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:content-save-cog"

    def __init__(self, entry: SelpiConfigEntry) -> None:
        super().__init__(entry, "backup_now")
        self._attr_name = "Back up settings"
        self._client = entry.runtime_data.client

    @property
    def available(self) -> bool:
        return True

    async def async_press(self) -> None:
        try:
            result = await self._client.backup()
        except SelpiError as err:
            raise HomeAssistantError(str(err)) from err
        if not result.get("started"):
            raise HomeAssistantError(result.get("error") or "backup not started")
        await self.coordinator.async_request_refresh()
