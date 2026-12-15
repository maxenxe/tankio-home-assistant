"""Tankio measurements and diagnostics."""
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.const import EntityCategory, PERCENTAGE, UnitOfVolume
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

SENSORS = (
    SensorEntityDescription(key="level_percent", translation_key="level", native_unit_of_measurement=PERCENTAGE,
                            state_class=SensorStateClass.MEASUREMENT),
    SensorEntityDescription(key="level_liters", translation_key="volume", device_class=SensorDeviceClass.VOLUME_STORAGE,
                            native_unit_of_measurement=UnitOfVolume.LITERS, state_class=SensorStateClass.MEASUREMENT),
    SensorEntityDescription(key="battery_percent", translation_key="battery", device_class=SensorDeviceClass.BATTERY,
                            native_unit_of_measurement=PERCENTAGE, state_class=SensorStateClass.MEASUREMENT,
                            entity_category=EntityCategory.DIAGNOSTIC),
    SensorEntityDescription(key="sensor_status", translation_key="status", entity_category=EntityCategory.DIAGNOSTIC),
    SensorEntityDescription(key="measured_at", translation_key="sample", device_class=SensorDeviceClass.TIMESTAMP),
    SensorEntityDescription(key="diagnostic_at", translation_key="diagnostic", device_class=SensorDeviceClass.TIMESTAMP,
                            entity_category=EntityCategory.DIAGNOSTIC),
)


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = entry.runtime_data
    names = {}
    registry = dr.async_get(hass)

    @callback
    def sync_tanks():
        entities = []
        for tank_id, tank in coordinator.data.items():
            identifiers = {("tankio", f"{entry.unique_id}_{tank_id}")}
            name = tank.get("name") or tank_id
            if tank_id not in names:
                info = dr.DeviceInfo(identifiers=identifiers, name=name, manufacturer="Tankio")
                entities.extend(TankSensor(coordinator, entry.unique_id, tank_id, info, desc) for desc in SENSORS)
            elif names[tank_id] != name:
                device = registry.async_get_device(identifiers=identifiers)
                if device:
                    registry.async_update_device(device.id, name=name)
            names[tank_id] = name
        if entities:
            async_add_entities(entities)

    sync_tanks()
    entry.async_on_unload(coordinator.async_add_listener(sync_tanks))


class TankSensor(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, account, tank_id, info, description):
        super().__init__(coordinator)
        self.tank_id = tank_id
        self.entity_description = description
        self._attr_unique_id = f"{account}_{tank_id}_{description.key}"
        self._attr_device_info = info

    @property
    def available(self):
        return super().available and self.tank_id in self.coordinator.data

    @property
    def native_value(self):
        value = self.coordinator.data.get(self.tank_id, {}).get(self.entity_description.key)
        if self.device_class == SensorDeviceClass.TIMESTAMP and isinstance(value, str):
            return dt_util.parse_datetime(value)
        return value
