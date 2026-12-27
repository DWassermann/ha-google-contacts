"""Number of contacts per account."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import ContactsConfigEntry, ContactsCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ContactsConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the sensor."""
    async_add_entities([ContactsSensor(entry.runtime_data)])


class ContactsSensor(CoordinatorEntity[ContactsCoordinator], SensorEntity):
    """Number of contacts. The contacts themselves never become state attributes."""

    _attr_has_entity_name = True
    _attr_translation_key = "contacts"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: ContactsCoordinator) -> None:
        """Set up the sensor."""
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.unique_id}_contacts"
        self._attr_device_info = DeviceInfo(
            entry_type=DeviceEntryType.SERVICE,
            identifiers={(DOMAIN, str(entry.unique_id))},
            manufacturer="Google",
            name=entry.title,
        )

    @property
    def native_value(self) -> int:
        """Return the number of contacts."""
        return len(self.coordinator.data)
