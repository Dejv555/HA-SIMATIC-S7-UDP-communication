import ipaddress

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig

from .const import DOMAIN, format_signals, parse_signals


def _bad_host(host):
    try:
        ipaddress.ip_address(host)
        return False
    except ValueError:
        return True


class S7ConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None and _bad_host(user_input["host"]):
            errors["host"] = "bad_host"
        elif user_input is not None:
            self._async_abort_entries_match({"host": user_input["host"]})
            return self.async_create_entry(
                title=f"Simatic S7 ({user_input['host']})",
                data=user_input, options={"signals": []})
        schema = vol.Schema({
            vol.Required("host"): str,
            vol.Required("port", default=2000): int,
            vol.Required("listen_port", default=2001): int,
            vol.Required("timeout", default=150): int,
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    async def async_step_reconfigure(self, user_input=None):
        entry = self._get_reconfigure_entry()
        errors = {}
        if user_input is not None and _bad_host(user_input["host"]):
            errors["host"] = "bad_host"
        elif user_input is not None:
            if user_input["host"] != entry.data["host"]:
                self._async_abort_entries_match({"host": user_input["host"]})
            return self.async_update_reload_and_abort(
                entry, title=f"Simatic S7 ({user_input['host']})",
                data_updates=user_input)
        d = entry.data
        schema = vol.Schema({
            vol.Required("host", default=d["host"]): str,
            vol.Required("port", default=d["port"]): int,
            vol.Required("listen_port", default=d["listen_port"]): int,
            vol.Required("timeout", default=d["timeout"]): int,
        })
        return self.async_show_form(step_id="reconfigure", data_schema=schema, errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return S7OptionsFlow()


class S7OptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input=None):
        errors, detail = {}, ""
        text = format_signals(self.config_entry.options.get("signals", []))
        if user_input is not None:
            text = user_input.get("signals", "")
            signals, detail = parse_signals(text)
            if detail:
                errors["base"] = "bad_line"
            else:
                return self.async_create_entry(data={"signals": signals})
        schema = vol.Schema({
            vol.Optional("signals", description={"suggested_value": text}):
                TextSelector(TextSelectorConfig(multiline=True)),
        })
        return self.async_show_form(
            step_id="init", data_schema=schema, errors=errors,
            description_placeholders={"detail": detail})
