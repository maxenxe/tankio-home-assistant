"""Configure Tankio with a private key issued by the Tankio app."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from .api import ApiError, InvalidKey, RateLimited, fetch_snapshot

FORM = vol.Schema({vol.Required("api_key"): TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))})


class TankioConfigFlow(config_entries.ConfigFlow, domain="tankio"):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        return await self._key_form("user", user_input)

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        return await self._key_form("reauth_confirm", user_input)

    async def _key_form(self, step_id, user_input):
        errors = {}
        if user_input is not None:
            key = user_input["api_key"].strip()
            try:
                account, _ = await fetch_snapshot(async_get_clientsession(self.hass), key)
            except InvalidKey:
                errors["base"] = "invalid_auth"
            except RateLimited:
                errors["base"] = "rate_limited"
            except ApiError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(account)
                if step_id == "reauth_confirm":
                    self._abort_if_unique_id_mismatch(reason="wrong_account")
                    return self.async_update_reload_and_abort(self._get_reauth_entry(), data_updates={"api_key": key})
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title="Tankio", data={"api_key": key})
        return self.async_show_form(step_id=step_id, data_schema=FORM, errors=errors)
