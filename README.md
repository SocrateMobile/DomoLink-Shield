# DomoLink Shield

Intégration Home Assistant dédiée à la fiabilisation et à la sécurisation de l'accès externe :

- **Audit continu de posture** (`sensor.shield_score`, réparations HA) : `ip_ban_enabled`, `trusted_proxies`, HTTPS, MFA administrateurs, jetons longue durée, exposition box.
- **Watchdog externe** (`binary_sensor.shield_external_ok`, `sensor.shield_cert_days_left`, `sensor.shield_external_latency`) : sonde HTTPS non authentifiée + surveillance d'expiration TLS.
- **Détection & réponse graduée** : fenêtre glissante d'échecs de login, bannissement sur périmètre CrowdSec LAPI, et escalade vers le **Mode Forteresse** via `DomoLink-Box` (`domolink_box.shield_lockdown`) avec garde-fou anti-auto-blocage (VPN WireGuard requis).
- **Barricade Freebox Ultra** : voir [barricade/README.md](barricade/README.md) pour le déploiement de la VM Caddy + CrowdSec sur le NVMe de la Freebox Ultra.
