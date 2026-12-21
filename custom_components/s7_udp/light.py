from homeassistant.components.light import ColorMode, LightEntity

from .entity import S7Entity, make_setup


class S7Light(S7Entity, LightEntity):
    _attr_color_mode = ColorMode.ONOFF
    _attr_supported_color_modes = {ColorMode.ONOFF}

    async def async_turn_on(self, **kwargs):
        self._hub.command(self._bit, True)

    async def async_turn_off(self, **kwargs):
        self._hub.command(self._bit, False)


async_setup_entry = make_setup("light", S7Light)
