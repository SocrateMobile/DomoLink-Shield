"""Config flow for DomoLink Shield."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.config_entries import ConfigFlowResult
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .const import (
    CONF_ALLOW_LOCKOUT_RISK,
    CONF_AUTO_RESPONSE,
    CONF_BAN_ON_PERIMETER,
    CONF_BOX_ENTRY_ID,
    CONF_CROWDSEC_BOUNCER_KEY,
    CONF_CROWDSEC_MACHINE_ID,
    CONF_CROWDSEC_MACHINE_PASSWORD,
    CONF_CROWDSEC_URL,
    CONF_DISTINCT_IP_THRESHOLD,
    CONF_EXTERNAL_URL,
    CONF_HAS_VPN_FALLBACK,
    CONF_LOCKDOWN_DURATION_MIN,
    CONF_LOCKDOWN_ON_DISTRIBUTED,
    CONF_PER_IP_THRESHOLD,
    CONF_PROBE_INTERVAL,
    CONF_SHOW_SIDEBAR_PANEL,
    CONF_TRUSTED_PROXY_IPS,
    DEFAULT_DISTINCT_IP_THRESHOLD,
    DEFAULT_LOCKDOWN_DURATION_MIN,
    DEFAULT_PER_IP_THRESHOLD,
    DEFAULT_PROBE_INTERVAL,
    DEFAULT_SHOW_SIDEBAR_PANEL,
    DOMAIN,
    NAME,
)

_SECRET_SELECTOR = TextSelector(
    TextSelectorConfig(type=TextSelectorType.PASSWORD, autocomplete="off")
)


class DomoLinkShieldConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle multi-step configuration flow for DomoLink Shield."""

    VERSION = 1

    def __init__(self) -> None:
        self._data: dict[str, Any] = {}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Step 1: External URL and watchdog interval."""
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")

        default_url = str(getattr(self.hass.config, "external_url", None) or "")
        if user_input is not None:
            self._data[CONF_EXTERNAL_URL] = str(user_input.get(CONF_EXTERNAL_URL) or "").strip()
            self._data[CONF_PROBE_INTERVAL] = int(
                user_input.get(CONF_PROBE_INTERVAL, DEFAULT_PROBE_INTERVAL)
            )
            self._data[CONF_TRUSTED_PROXY_IPS] = str(
                user_input.get(CONF_TRUSTED_PROXY_IPS) or ""
            ).strip()
            return await self.async_step_perimeter()

        schema = vol.Schema(
            {
                vol.Optional(CONF_EXTERNAL_URL, default=default_url): str,
                vol.Optional(CONF_PROBE_INTERVAL, default=DEFAULT_PROBE_INTERVAL): vol.All(
                    vol.Coerce(int), vol.Range(min=60, max=3600)
                ),
                vol.Optional(CONF_TRUSTED_PROXY_IPS, default=""): str,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_perimeter(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Step 2: Optional CrowdSec LAPI & DomoLink-Box bridge."""
        if user_input is not None:
            self._data[CONF_CROWDSEC_URL] = str(user_input.get(CONF_CROWDSEC_URL) or "").strip()
            self._data[CONF_CROWDSEC_BOUNCER_KEY] = str(
                user_input.get(CONF_CROWDSEC_BOUNCER_KEY) or ""
            ).strip()
            self._data[CONF_CROWDSEC_MACHINE_ID] = str(
                user_input.get(CONF_CROWDSEC_MACHINE_ID) or ""
            ).strip()
            self._data[CONF_CROWDSEC_MACHINE_PASSWORD] = str(
                user_input.get(CONF_CROWDSEC_MACHINE_PASSWORD) or ""
            ).strip()
            self._data[CONF_BOX_ENTRY_ID] = str(user_input.get(CONF_BOX_ENTRY_ID) or "").strip()
            return await self.async_step_policy()

        schema = vol.Schema(
            {
                vol.Optional(CONF_CROWDSEC_URL, default=""): str,
                vol.Optional(CONF_CROWDSEC_BOUNCER_KEY, default=""): _SECRET_SELECTOR,
                vol.Optional(CONF_CROWDSEC_MACHINE_ID, default=""): str,
                vol.Optional(CONF_CROWDSEC_MACHINE_PASSWORD, default=""): _SECRET_SELECTOR,
                vol.Optional(CONF_BOX_ENTRY_ID, default=""): str,
            }
        )
        return self.async_show_form(step_id="perimeter", data_schema=schema)

    async def async_step_policy(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Step 3: Response policy and anti-lockout confirmation."""
        errors: dict[str, str] = {}
        if user_input is not None:
            has_vpn = bool(user_input.get(CONF_HAS_VPN_FALLBACK, False))
            allow_risk = bool(user_input.get(CONF_ALLOW_LOCKOUT_RISK, False))
            lockdown_auto = bool(user_input.get(CONF_LOCKDOWN_ON_DISTRIBUTED, True))
            if lockdown_auto and not has_vpn and not allow_risk:
                errors["base"] = "lockout_escape_required"
            else:
                self._data.update(user_input)
                return self.async_create_entry(title=NAME, data=self._data)

        schema = vol.Schema(
            {
                vol.Optional(CONF_HAS_VPN_FALLBACK, default=True): bool,
                vol.Optional(CONF_ALLOW_LOCKOUT_RISK, default=False): bool,
                vol.Optional(CONF_AUTO_RESPONSE, default=True): bool,
                vol.Optional(CONF_BAN_ON_PERIMETER, default=True): bool,
                vol.Optional(CONF_LOCKDOWN_ON_DISTRIBUTED, default=True): bool,
                vol.Optional(
                    CONF_LOCKDOWN_DURATION_MIN, default=DEFAULT_LOCKDOWN_DURATION_MIN
                ): vol.All(vol.Coerce(int), vol.Range(min=0, max=1440)),
                vol.Optional(CONF_PER_IP_THRESHOLD, default=DEFAULT_PER_IP_THRESHOLD): vol.All(
                    vol.Coerce(int), vol.Range(min=2, max=50)
                ),
                vol.Optional(
                    CONF_DISTINCT_IP_THRESHOLD, default=DEFAULT_DISTINCT_IP_THRESHOLD
                ): vol.All(vol.Coerce(int), vol.Range(min=2, max=50)),
            }
        )
        return self.async_show_form(step_id="policy", data_schema=schema, errors=errors)

    @staticmethod
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        return DomoLinkShieldOptionsFlowHandler()


class DomoLinkShieldOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle DomoLink Shield options."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        opts = {**(self.config_entry.data or {}), **(self.config_entry.options or {})}
        schema = vol.Schema(
            {
                vol.Optional(
                    CONF_EXTERNAL_URL, default=str(opts.get(CONF_EXTERNAL_URL) or "")
                ): str,
                vol.Optional(
                    CONF_PROBE_INTERVAL,
                    default=int(opts.get(CONF_PROBE_INTERVAL, DEFAULT_PROBE_INTERVAL)),
                ): vol.All(vol.Coerce(int), vol.Range(min=60, max=3600)),
                vol.Optional(
                    CONF_AUTO_RESPONSE, default=bool(opts.get(CONF_AUTO_RESPONSE, True))
                ): bool,
                vol.Optional(
                    CONF_LOCKDOWN_DURATION_MIN,
                    default=int(
                        opts.get(CONF_LOCKDOWN_DURATION_MIN, DEFAULT_LOCKDOWN_DURATION_MIN)
                    ),
                ): vol.All(vol.Coerce(int), vol.Range(min=0, max=1440)),
                vol.Optional(
                    CONF_PER_IP_THRESHOLD,
                    default=int(opts.get(CONF_PER_IP_THRESHOLD, DEFAULT_PER_IP_THRESHOLD)),
                ): vol.All(vol.Coerce(int), vol.Range(min=2, max=50)),
                vol.Optional(
                    CONF_DISTINCT_IP_THRESHOLD,
                    default=int(
                        opts.get(CONF_DISTINCT_IP_THRESHOLD, DEFAULT_DISTINCT_IP_THRESHOLD)
                    ),
                ): vol.All(vol.Coerce(int), vol.Range(min=2, max=50)),
                vol.Optional(
                    CONF_SHOW_SIDEBAR_PANEL,
                    default=bool(opts.get(CONF_SHOW_SIDEBAR_PANEL, DEFAULT_SHOW_SIDEBAR_PANEL)),
                ): bool,
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
