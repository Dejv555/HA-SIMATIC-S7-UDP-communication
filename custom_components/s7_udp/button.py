from homeassistant.components.button import ButtonEntity

from .entity import S7Entity, make_setup


class S7Button(S7Entity, ButtonEntity):
    async def async_press(self):
        self._hub.pulse(self._bit)


async_setup_entry = make_setup("button", S7Button)
