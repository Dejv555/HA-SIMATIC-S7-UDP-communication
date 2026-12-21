from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN


class S7Entity:
    _attr_should_poll = False

    def __init__(self, hub, entry, conf):
        self._hub = hub
        self._bit = conf["bit"]
        self._attr_name = conf["name"]
        self._attr_unique_id = f"{entry.entry_id}_{conf['type']}_{self._bit}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Simatic S7", manufacturer="Siemens")

    async def async_added_to_hass(self):
        self.async_on_remove(self._hub.add_listener(self.async_write_ha_state))

    @property
    def available(self):
        return self._hub.available

    @property
    def is_on(self):
        return self._hub.get(self._bit)


def make_setup(kind, cls):
    async def async_setup_entry(hass, entry, async_add_entities):
        hub = hass.data[DOMAIN][entry.entry_id]
        async_add_entities(
            cls(hub, entry, c) for c in entry.options.get("signals", [])
            if c["type"] == kind)
    return async_setup_entry
