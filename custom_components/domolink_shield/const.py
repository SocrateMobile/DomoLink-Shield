"""Constants for DomoLink Shield."""
from __future__ import annotations

DOMAIN = "domolink_shield"
NAME = "DomoLink Shield"
VERSION = "0.5.2"

PLATFORMS: list[str] = ["sensor", "binary_sensor", "switch", "button"]

FRONTEND_URL_PATH = "/domolink_shield_panel"
PANEL_URL_PATH = "domolink-shield"
PANEL_NAME = "domolink-shield-panel"
PANEL_FILE_NAME = "domolink-shield-panel.js"
PANEL_TITLE = "DomoLink Shield"
PANEL_ICON = "mdi:shield-lock"

# Config keys
CONF_EXTERNAL_URL = "external_url"
CONF_PROBE_INTERVAL = "probe_interval"
CONF_CROWDSEC_URL = "crowdsec_url"
CONF_CROWDSEC_BOUNCER_KEY = "crowdsec_bouncer_key"
CONF_CROWDSEC_MACHINE_ID = "crowdsec_machine_id"
CONF_CROWDSEC_MACHINE_PASSWORD = "crowdsec_machine_password"
CONF_BOX_ENTRY_ID = "box_entry_id"
CONF_HAS_VPN_FALLBACK = "has_vpn_fallback"
CONF_ALLOW_LOCKOUT_RISK = "allow_lockout_risk"
CONF_AUTO_RESPONSE = "auto_response"
CONF_BAN_ON_PERIMETER = "ban_on_perimeter"
CONF_LOCKDOWN_ON_DISTRIBUTED = "lockdown_on_distributed"
CONF_LOCKDOWN_DURATION_MIN = "lockdown_duration_min"
CONF_FAIL_CLOSED_PERIMETER_DOWN = "fail_closed_if_perimeter_down"
CONF_PER_IP_THRESHOLD = "per_ip_threshold"
CONF_DISTINCT_IP_THRESHOLD = "distinct_ip_threshold"
CONF_WINDOW_SECONDS = "window_seconds"
CONF_SHOW_SIDEBAR_PANEL = "show_sidebar_panel"
CONF_TRUSTED_PROXY_IPS = "trusted_proxy_ips"
CONF_NOTIFY_SERVICE = "notify_service"
CONF_ADGUARD_URL = "adguard_url"
CONF_ADGUARD_USERNAME = "adguard_username"
CONF_ADGUARD_PASSWORD = "adguard_password"

DEFAULT_PROBE_INTERVAL = 300
DEFAULT_LOCKDOWN_DURATION_MIN = 60
DEFAULT_PER_IP_THRESHOLD = 5
DEFAULT_DISTINCT_IP_THRESHOLD = 3
DEFAULT_WINDOW_SECONDS = 600
DEFAULT_SHOW_SIDEBAR_PANEL = True

# Services & WS
SERVICE_RUN_AUDIT = "run_audit"
SERVICE_LOCKDOWN_NOW = "lockdown_now"
SERVICE_RELEASE_NOW = "release_now"
SERVICE_BAN_IP = "ban_ip"
SERVICE_UNBAN_IP = "unban_ip"

WS_GET_SNAPSHOT = f"{DOMAIN}/get_snapshot"
WS_RUN_AUDIT = f"{DOMAIN}/run_audit"
WS_LOCKDOWN = f"{DOMAIN}/lockdown"
WS_RELEASE = f"{DOMAIN}/release"
WS_BAN_IP = f"{DOMAIN}/ban_ip"
WS_UNBAN_IP = f"{DOMAIN}/unban_ip"
WS_UPDATE_SETTINGS = f"{DOMAIN}/update_settings"

TO_REDACT: set[str] = {
    "crowdsec_bouncer_key",
    "crowdsec_machine_password",
    "adguard_password",
    "password",
    "token",
    "ip",
    "banned_ips",
    "ha_banned_ips",
    "value",
    "external_url",
    "crowdsec_url",
    "adguard_url",
    "trusted_proxy_ips",
    "crowdsec_machine_id",
    "adguard_username",
    "box_entry_id",
    "notify_service",
}
