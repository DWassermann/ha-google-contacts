"""Sign in with Google, once per account."""

from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any

import voluptuous as vol
from aiohttp import ClientError
from homeassistant.config_entries import (
    SOURCE_REAUTH,
    ConfigEntry,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_ACCESS_TOKEN, CONF_TOKEN
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.config_entry_oauth2_flow import AbstractOAuth2FlowHandler
from homeassistant.helpers.selector import (
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
)

from .application_credentials import async_reuse_calendar_credentials
from .const import (
    CONF_ADDRESS_SEARCH,
    CONF_EDITORS,
    CONF_GEOCODE,
    CONF_PERSON,
    CONTACTS_SCOPE,
    DOMAIN,
    OAUTH2_SCOPES,
    PEOPLE_API,
    USERINFO_URL,
)

OPTIONS_SCHEMA = vol.Schema(
    {
        vol.Optional(CONF_PERSON): EntitySelector(
            EntitySelectorConfig(domain="person")
        ),
        vol.Optional(CONF_EDITORS): EntitySelector(
            EntitySelectorConfig(domain="person", multiple=True)
        ),
        vol.Required(CONF_GEOCODE, default=False): BooleanSelector(),
        vol.Required(CONF_ADDRESS_SEARCH, default=False): BooleanSelector(),
    }
)


class ConfigFlow(AbstractOAuth2FlowHandler, domain=DOMAIN):
    """Handle the sign-in."""

    DOMAIN = DOMAIN
    _title: str
    _data: dict[str, Any]

    @property
    def logger(self) -> logging.Logger:
        """Return the logger."""
        return logging.getLogger(__name__)

    @property
    def extra_authorize_data(self) -> dict[str, Any]:
        """Ask for the contacts, and for a refresh token."""
        return {
            "scope": " ".join(OAUTH2_SCOPES),
            "access_type": "offline",
            "prompt": "consent select_account",
        }

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Start the sign-in, with Google Calendar's OAuth client if there is one."""
        await async_reuse_calendar_credentials(self.hass)
        return await super().async_step_user(user_input)

    async def async_oauth_create_entry(self, data: dict[str, Any]) -> ConfigFlowResult:
        """Check the access and create the entry."""
        # Google lets people untick single permissions.
        if CONTACTS_SCOPE not in data[CONF_TOKEN].get("scope", "").split():
            return self.async_abort(reason="missing_contacts_permission")
        session = async_get_clientsession(self.hass)
        headers = {"Authorization": f"Bearer {data[CONF_TOKEN][CONF_ACCESS_TOKEN]}"}
        try:
            async with session.get(USERINFO_URL, headers=headers) as resp:
                resp.raise_for_status()
                user = await resp.json()
            async with session.get(
                f"{PEOPLE_API}/people/me/connections",
                params={"personFields": "metadata", "pageSize": "1"},
                headers=headers,
            ) as resp:
                if resp.status == 403:
                    return self.async_abort(reason="api_disabled")
                resp.raise_for_status()
        except ClientError, TimeoutError:
            self.logger.exception("Could not read the Google account")
            return self.async_abort(reason="cannot_connect")

        await self.async_set_unique_id(user["sub"])
        if self.source == SOURCE_REAUTH:
            self._abort_if_unique_id_mismatch(reason="wrong_account")
            return self.async_update_reload_and_abort(
                self._get_reauth_entry(), data=data
            )
        self._abort_if_unique_id_configured()
        self._title, self._data = user["email"], data
        return await self.async_step_account()

    async def async_step_account(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask whose account it is, so that the page can show a name and a face."""
        if user_input is None:
            return self.async_show_form(
                step_id="account",
                data_schema=OPTIONS_SCHEMA,
                description_placeholders={"account": self._title},
            )
        return self.async_create_entry(
            title=self._title, data=self._data, options=user_input
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Google no longer accepts the sign-in."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask before signing in again."""
        if user_input is None:
            return self.async_show_form(step_id="reauth_confirm")
        return await self.async_step_user()

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options."""
        return OptionsFlow()


class OptionsFlow(OptionsFlowWithReload):
    """Whose contacts these are, and whether to look up addresses."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show or save the options."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                OPTIONS_SCHEMA, self.config_entry.options
            ),
        )
