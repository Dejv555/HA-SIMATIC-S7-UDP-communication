from homeassistant.components.switch import SwitchEntity

from .entity import S7Entity, make_setup


class S7Switch(S7Entity, SwitchEntity):
    async def async_turn_on(self, **kwargs):
        self._hub.command(self._bit, True)

    async def async_turn_off(self, **kwargs):
        self._hub.command(self._bit, False)


async_setup_entry = make_setup("switch", S7Switch)
