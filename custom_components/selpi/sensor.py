"""SP PRO sensors: every field selpi knows (the add-on's catalog), the default set enabled."""
from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    RestoreSensor, SensorDeviceClass, SensorEntity, SensorStateClass)
from homeassistant.const import EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .coordinator import SelpiConfigEntry
from .entity import SelpiEntity
from .esp import esp_active

# selpi's units -> HA's spelling where they differ
UNITS = {"h": UnitOfTime.HOURS}


async def async_setup_entry(hass: HomeAssistant, entry: SelpiConfigEntry,
                            async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    rt = entry.runtime_data
    # gate: skip fields whose feature group (bms / ac_solar / battery) is absent, or that need a newer memory-map
    # version than this unit's (None = not probed -> keep). Mirrors sppro.live.field_available on the add-on.
    _feats = rt.info.get("features")
    _mapv = rt.info.get("map_version")

    def _avail(f: dict[str, Any]) -> bool:
        if f.get("feature") and _feats is not None and f["feature"] not in _feats:
            return False
        if f.get("needs_map_version") and _mapv is not None and _mapv < f["needs_map_version"]:
            return False
        return True

    rt_fields = [f for f in rt.fields if _avail(f)]
    entities: list[SensorEntity] = []
    if rt.multi:
        # a Powerchain: field sensors per unit (on each unit's sub-device), and the roll-up fields on the System
        # device. (The ESP-duplicate hiding is single-inverter only for now, so esp_present isn't applied here.)
        for u in rt.units:
            idx = u["index"]
            if idx == "system":
                # stateful accumulators can't be summed per-cycle like a plain roll-up: keep them per-unit only
                entities += [SelpiFieldSensor(entry, f, unit="system")
                             for f in rt_fields if f.get("aggregatable") and not f.get("accumulate")]
            else:
                for f in rt_fields:
                    cls = SelpiEnergyAccumulatorSensor if f.get("accumulate") else SelpiFieldSensor
                    entities.append(cls(entry, f, unit=idx))
    else:
        # When the ESPHome component also runs it publishes the same SP PRO data, so hide these by default and
        # keep only the add-on-specific sensors (link, connection, backup) enabled; the user can still enable any.
        esp = esp_active(entry, rt.info)
        for f in rt_fields:
            cls = SelpiEnergyAccumulatorSensor if f.get("accumulate") else SelpiFieldSensor
            entities.append(cls(entry, f, esp_present=esp))
    # diagnostics live on the main device (single) / System device (multi), on the primary (diag) coordinator
    entities += [SelpiLinkSensor(entry), SelpiConnectionSensor(entry),
                 SelpiClockDriftSensor(entry), SelpiLastBackupSensor(entry)]
    async_add_entities(entities)


class SelpiFieldSensor(SelpiEntity, SensorEntity):
    def __init__(self, entry: SelpiConfigEntry, f: dict[str, Any], esp_present: bool = False,
                 unit: Any = None) -> None:
        rt = entry.runtime_data
        # a "fast" field (live power/volt/freq/SoC block) rides the fast coordinator; everything else the slow one
        coordinator = (rt.fast_coordinators.get(unit) if f.get("fast") else rt.coordinators.get(unit))
        super().__init__(entry, f["key"], unit=unit, coordinator=coordinator)
        self._key = f["key"]
        self._attr_name = f["name"]
        self._attr_entity_registry_enabled_default = bool(f.get("default")) and not esp_present
        if f.get("device_class"):
            self._attr_device_class = SensorDeviceClass(f["device_class"])
        if f.get("state_class"):
            self._attr_state_class = SensorStateClass(f["state_class"])
        if f.get("unit"):
            self._attr_native_unit_of_measurement = UNITS.get(f["unit"], f["unit"])
        if f.get("precision") is not None:
            self._attr_suggested_display_precision = f["precision"]
        if f.get("icon"):                       # explicit icon for fields without an icon-bearing device_class
            self._attr_icon = f["icon"]
        if f.get("category") == "diagnostic":
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        self._options = list(f.get("options") or [])
        self._note = f.get("note") or ""

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if self.coordinator.add_key(self._key):
            await self.coordinator.async_request_refresh()

    async def async_will_remove_from_hass(self) -> None:
        self.coordinator.remove_key(self._key)
        await super().async_will_remove_from_hass()

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.data is not None \
            and self._key in self.coordinator.data.values

    @property
    def options(self) -> list[str] | None:
        if self.device_class != SensorDeviceClass.ENUM:
            return None
        value = self.native_value
        # a code SP LINK's tables don't know comes through as "code N": accept it rather than fail
        return self._options + [value] if isinstance(value, str) and value not in self._options else self._options

    @property
    def native_value(self) -> Any:
        data = self.coordinator.data
        return data.values.get(self._key) if data else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        attrs: dict[str, Any] = {}
        if self._note:
            attrs["note"] = self._note
        if self.coordinator.data and self.coordinator.data.stale:
            attrs["stale"] = True
        return attrs or None


class SelpiEnergyAccumulatorSensor(SelpiEntity, RestoreSensor):
    """grid_energy_in / generator_energy_in: the add-on can't give a value (it's integrated over time), so this
    accumulates the per-poll increase of a lifetime counter while a gate field says the import is this share's
    (grid vs generator). The running total is the sensor's own state, so RestoreSensor brings it back across
    restarts; `prev` re-seeds on the first poll after a (re)start, so energy imported while HA was down isn't
    split (the raw counter still has it). One consistent poll stream = the coordinator. See selpi-field-pipeline
    + the field's `accumulate` spec."""

    def __init__(self, entry: SelpiConfigEntry, f: dict[str, Any], esp_present: bool = False,
                 unit: Any = None) -> None:
        rt = entry.runtime_data
        acc = f["accumulate"]
        # the counter + gate are history/status fields -> the slow coordinator (one read gives both, coherently)
        super().__init__(entry, f["key"], unit=unit, coordinator=rt.coordinators.get(unit))
        self._of = acc["of"]
        self._gate = acc["gate"]
        self._want_generator = acc["sense"] == "generator"
        self._attr_name = f["name"]
        self._attr_entity_registry_enabled_default = bool(f.get("default")) and not esp_present
        self._attr_device_class = SensorDeviceClass.ENERGY
        self._attr_state_class = SensorStateClass.TOTAL_INCREASING
        self._attr_native_unit_of_measurement = f.get("unit") or "kWh"
        if f.get("precision") is not None:
            self._attr_suggested_display_precision = f["precision"]
        if f.get("icon"):
            self._attr_icon = f["icon"]
        self._total = 0.0
        self._prev: float | None = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_sensor_data()
        if last is not None and last.native_value is not None:
            try:
                self._total = float(last.native_value)
            except (TypeError, ValueError):
                self._total = 0.0
        refresh = self.coordinator.add_key(self._of)
        refresh = self.coordinator.add_key(self._gate) or refresh   # poll both (don't short-circuit the 2nd)
        self._handle_coordinator_update()          # show the restored total before the first poll
        if refresh:
            await self.coordinator.async_request_refresh()

    async def async_will_remove_from_hass(self) -> None:
        self.coordinator.remove_key(self._of)
        self.coordinator.remove_key(self._gate)
        await super().async_will_remove_from_hass()

    @callback
    def _handle_coordinator_update(self) -> None:
        data = self.coordinator.data
        if data is not None and not data.stale:    # only a fresh read advances the counter (cached = unchanged)
            raw, gate = data.values.get(self._of), data.values.get(self._gate)
            if raw is not None and gate is not None:
                try:
                    raw = float(raw)
                except (TypeError, ValueError):
                    raw = None
                if raw is not None:
                    if self._prev is None:
                        self._prev = raw
                    else:
                        delta = raw - self._prev
                        self._prev = raw
                        # ignore a counter reset (< 0) or an implausible jump (a bad read)
                        if 0 < delta < 1000.0 and bool(gate) == self._want_generator:
                            self._total += delta
        self._attr_native_value = round(self._total, 3)
        super()._handle_coordinator_update()

    @property
    def available(self) -> bool:
        # the total is meaningful even during a brief stale/grace window; follow the coordinator's liveness only
        return super().available and self.coordinator.data is not None


class _Diag(SelpiEntity, SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, entry: SelpiConfigEntry, key: str, name: str) -> None:
        super().__init__(entry, key)
        self._attr_name = name

    @property
    def _diag(self) -> dict[str, Any]:
        return (self.coordinator.data.diagnostics if self.coordinator.data else None) or {}


class SelpiLinkSensor(_Diag):
    """OK, busy (what holds the link), or the last error."""

    def __init__(self, entry: SelpiConfigEntry) -> None:
        super().__init__(entry, "link_status", "Link status")
        self._attr_icon = "mdi:lan-connect"

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> str:
        if not self.coordinator.last_update_success:
            err = str(self.coordinator.last_exception or "add-on not reachable")
            return err[:255]
        data = self.coordinator.data
        d = self._diag
        if d.get("link_down"):           # breaker tripped: repeated reconnect failures (e.g. Select.Live session held)
            return f"reconnecting: {d.get('last_error') or 'link down'}"[:255]
        if data and data.error:          # a poll failed but the last values are being kept (grace period)
            return f"retrying: {data.error}"[:255]
        if d.get("last_error"):
            return str(d["last_error"])[:255]
        if data and data.stale:
            return f"busy: {d.get('busy') or 'link in use'}"[:255]
        return "OK"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        d = self._diag
        return {"connection": self.coordinator.config_entry.runtime_data.info.get("connection"),
                "last_ok": d.get("last_ok"),
                "versions": self.coordinator.config_entry.runtime_data.info.get("versions")}


class SelpiConnectionSensor(_Diag):
    """How the add-on reaches the SP PRO: Serial, TCP, Select.Live or Select.Live 2."""

    _attr_icon = "mdi:transit-connection-variant"

    def __init__(self, entry: SelpiConfigEntry) -> None:
        super().__init__(entry, "connected_via", "Connected via")

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> str | None:
        info = self.coordinator.config_entry.runtime_data.info
        return info.get("connection_label") or info.get("connection") or None


class SelpiClockDriftSensor(_Diag):
    _attr_native_unit_of_measurement = UnitOfTime.SECONDS
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:clock-alert-outline"

    def __init__(self, entry: SelpiConfigEntry) -> None:
        super().__init__(entry, "clock_drift", "Clock drift")

    @property
    def available(self) -> bool:
        return super().available and self._diag.get("clock", {}).get("drift") is not None

    @property
    def native_value(self) -> int | None:
        return self._diag.get("clock", {}).get("drift")


class SelpiLastBackupSensor(_Diag):
    _attr_device_class = SensorDeviceClass.TIMESTAMP

    def __init__(self, entry: SelpiConfigEntry) -> None:
        super().__init__(entry, "last_backup", "Last config backup")

    @property
    def native_value(self):
        at = (self._diag.get("last_backup") or {}).get("at")
        return dt_util.parse_datetime(at) if at else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        last = self._diag.get("last_backup")
        return {"name": last.get("name"), "reason": last.get("reason")} if last else None
