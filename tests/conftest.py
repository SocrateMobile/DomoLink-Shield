"""Standalone Home Assistant stubs for DomoLink Shield unit tests."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys
import types
from typing import Any
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _install_ha_stubs() -> None:
    if "homeassistant" in sys.modules:
        return

    ha = types.ModuleType("homeassistant")
    sys.modules["homeassistant"] = ha

    const_mod = types.ModuleType("homeassistant.const")
    const_mod.PERCENTAGE = "%"
    const_mod.UnitOfTime = types.SimpleNamespace(DAYS="d", MILLISECONDS="ms")
    const_mod.EntityCategory = types.SimpleNamespace(CONFIG="config", DIAGNOSTIC="diagnostic")
    sys.modules["homeassistant.const"] = const_mod

    core_mod = types.ModuleType("homeassistant.core")
    core_mod.HomeAssistant = MagicMock
    core_mod.ServiceCall = MagicMock
    core_mod.callback = lambda fn: fn
    sys.modules["homeassistant.core"] = core_mod

    ce_mod = types.ModuleType("homeassistant.config_entries")

    class ConfigFlow:
        def __init_subclass__(cls, **kwargs: Any) -> None:
            pass

        def _async_current_entries(self) -> list[Any]:
            return []

        def async_abort(self, *, reason: str) -> dict[str, Any]:
            return {"type": "abort", "reason": reason}

        def async_show_form(self, **kwargs: Any) -> dict[str, Any]:
            return {"type": "form", **kwargs}

        def async_create_entry(self, **kwargs: Any) -> dict[str, Any]:
            return {"type": "create_entry", **kwargs}

    class OptionsFlow:
        config_entry: Any = None

        def async_show_form(self, **kwargs: Any) -> dict[str, Any]:
            return {"type": "form", **kwargs}

        def async_create_entry(self, **kwargs: Any) -> dict[str, Any]:
            return {"type": "create_entry", **kwargs}

    ce_mod.ConfigEntry = MagicMock
    ce_mod.ConfigFlow = ConfigFlow
    ce_mod.OptionsFlow = OptionsFlow
    ce_mod.ConfigFlowResult = dict
    sys.modules["homeassistant.config_entries"] = ce_mod

    helpers_mod = types.ModuleType("homeassistant.helpers")
    sys.modules["homeassistant.helpers"] = helpers_mod

    aio_mod = types.ModuleType("homeassistant.helpers.aiohttp_client")
    aio_mod.async_get_clientsession = lambda hass, **kw: MagicMock()
    sys.modules["homeassistant.helpers.aiohttp_client"] = aio_mod

    dr_mod = types.ModuleType("homeassistant.helpers.device_registry")
    dr_mod.DeviceInfo = dict
    sys.modules["homeassistant.helpers.device_registry"] = dr_mod

    ep_mod = types.ModuleType("homeassistant.helpers.entity_platform")
    ep_mod.AddEntitiesCallback = Any
    sys.modules["homeassistant.helpers.entity_platform"] = ep_mod

    disp_mod = types.ModuleType("homeassistant.helpers.dispatcher")
    disp_mod.async_dispatcher_connect = lambda *a, **kw: (lambda: None)
    sys.modules["homeassistant.helpers.dispatcher"] = disp_mod

    svc_mod = types.ModuleType("homeassistant.helpers.service")
    svc_mod.async_register_admin_service = lambda hass, domain, service, handler, schema=None, **kw: (
        hass.services.async_register(domain, service, handler, schema=schema)
    )
    sys.modules["homeassistant.helpers.service"] = svc_mod

    sel_mod = types.ModuleType("homeassistant.helpers.selector")

    class TextSelectorType:
        PASSWORD = "password"

    class TextSelectorConfig:
        def __init__(self, **kwargs: Any) -> None:
            self.config = kwargs

    class TextSelector:
        def __init__(self, config: Any = None) -> None:
            self.config = config

    sel_mod.TextSelector = TextSelector
    sel_mod.TextSelectorConfig = TextSelectorConfig
    sel_mod.TextSelectorType = TextSelectorType
    sys.modules["homeassistant.helpers.selector"] = sel_mod

    ir_mod = types.ModuleType("homeassistant.helpers.issue_registry")
    ir_mod.IssueSeverity = types.SimpleNamespace(ERROR="error", WARNING="warning")
    ir_mod.async_create_issue = MagicMock()
    ir_mod.async_delete_issue = MagicMock()
    sys.modules["homeassistant.helpers.issue_registry"] = ir_mod

    uc_mod = types.ModuleType("homeassistant.helpers.update_coordinator")

    class DataUpdateCoordinator:
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            self.hass = args[0] if args else None
            self.data = None

        def __class_getitem__(cls, item: Any) -> Any:
            return cls

        def async_set_updated_data(self, data: Any) -> None:
            self.data = data

    class CoordinatorEntity:
        def __init__(self, coordinator: Any) -> None:
            self.coordinator = coordinator

        def __class_getitem__(cls, item: Any) -> Any:
            return cls

    uc_mod.DataUpdateCoordinator = DataUpdateCoordinator
    uc_mod.CoordinatorEntity = CoordinatorEntity
    sys.modules["homeassistant.helpers.update_coordinator"] = uc_mod

    comp_mod = types.ModuleType("homeassistant.components")
    sys.modules["homeassistant.components"] = comp_mod

    for plat in ("sensor", "binary_sensor", "switch", "button", "diagnostics", "frontend", "http", "persistent_notification"):
        m = types.ModuleType(f"homeassistant.components.{plat}")
        sys.modules[f"homeassistant.components.{plat}"] = m

    sens = sys.modules["homeassistant.components.sensor"]
    @dataclass(frozen=True, kw_only=True)
    class _SensorDesc:
        key: str
        name: str | None = None
        native_unit_of_measurement: str | None = None
        device_class: str | None = None
        state_class: str | None = None
        icon: str | None = None
        entity_category: str | None = None
    sens.SensorEntityDescription = _SensorDesc
    sens.SensorEntity = object
    sens.SensorDeviceClass = types.SimpleNamespace(DURATION="duration")
    sens.SensorStateClass = types.SimpleNamespace(MEASUREMENT="measurement")

    bs = sys.modules["homeassistant.components.binary_sensor"]
    @dataclass(frozen=True, kw_only=True)
    class _BinDesc:
        key: str
        name: str | None = None
        device_class: str | None = None
        entity_category: str | None = None
    bs.BinarySensorEntityDescription = _BinDesc
    bs.BinarySensorEntity = object
    bs.BinarySensorDeviceClass = types.SimpleNamespace(CONNECTIVITY="connectivity", SAFETY="safety")

    sys.modules["homeassistant.components.switch"].SwitchEntity = object
    sys.modules["homeassistant.components.button"].ButtonEntity = object
    sys.modules["homeassistant.components.diagnostics"].async_redact_data = lambda d, keys: {
        k: ("**REDACTED**" if k in keys else v) for k, v in d.items()
    }
    sys.modules["homeassistant.components.persistent_notification"].SIGNAL_PERSISTENT_NOTIFICATIONS_UPDATED = "pn_updated"

    ws_mod = types.ModuleType("homeassistant.components.websocket_api")
    ws_mod._commands = []
    ws_mod.ActiveConnection = MagicMock
    ws_mod.websocket_command = lambda schema: (lambda fn: (setattr(fn, "_ws_schema", schema) or fn))
    ws_mod.require_admin = lambda fn: (setattr(fn, "_require_admin", True) or fn)
    ws_mod.async_response = lambda fn: fn
    ws_mod.async_register_command = lambda hass, fn: ws_mod._commands.append(fn)
    sys.modules["homeassistant.components.websocket_api"] = ws_mod


_install_ha_stubs()
