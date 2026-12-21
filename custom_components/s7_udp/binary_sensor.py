from homeassistant.components.binary_sensor import BinarySensorEntity

from .entity import S7Entity, make_setup


class S7Binary(S7Entity, BinarySensorEntity):
    def __init__(self, hub, entry, conf):
        super().__init__(hub, entry, conf)
        self._attr_device_class = conf.get("device_class")


async_setup_entry = make_setup("binary_sensor", S7Binary)
