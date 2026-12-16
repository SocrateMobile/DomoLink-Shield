# Barricade logicielle sur Freebox Ultra (WireGuard + VM Caddy/CrowdSec)

## 1. Prérequis : accès de secours WireGuard (obligatoire avant verrouillage NAT)
1. Ouvrez **Freebox OS > Paramètres > VPN > Serveur VPN > WireGuard**.
2. Activez le serveur WireGuard et créez un profil par téléphone.
3. Scannez le QR code dans l'application WireGuard sur vos téléphones et testez l'accès local à Home Assistant en 4G/5G.

## 2. Créer la VM Bastion sur le NVMe de la Freebox Ultra
1. Dans **Freebox OS > VMs > Ajouter une VM** :
   - OS : Debian 12 (ARM64), 2 vCPU, 1–2 Go RAM, disque 10–20 Go sur le NVMe.
   - Passez `cloud-init.yaml` lors de la création (ou exécutez `apt install docker.io docker-compose-plugin` après le premier boot).
2. Fixez un bail DHCP statique pour la VM sur la Freebox (ex. `192.168.1.50`).
3. Copiez `docker-compose.yml`, `Caddyfile` et `crowdsec/` dans `/opt/barricade/` sur la VM.
4. Adaptez `Caddyfile` avec votre domaine (`enghien.ddns.net`) et l'IP LAN de Home Assistant (`192.168.1.x:8123`).
5. Démarrez la stack :
   ```bash
   cd /opt/barricade
   docker compose up -d
   docker exec crowdsec cscli bouncers add caddy-bouncer
   docker exec crowdsec cscli bouncers add domolink-shield
   docker exec crowdsec cscli machines add domolink-shield -p "<MOT_DE_PASSE>"
   ```
6. Renseignez la clé bouncer Caddy dans `.env` (`CROWDSEC_API_KEY=...`) puis `docker compose up -d`.

## 3. Redirection NAT & configuration Home Assistant
1. Dans Freebox OS, **supprimez** l'ancienne redirection directe vers le port `8123` de HA.
2. Créez une redirection **port WAN `443` (ou `6969`) → IP VM `:443`**, commentaire `Barricade HA [shield]`.
   *(Le tag `[shield]` permet à `DomoLink-Box` et `DomoLink-Shield` de couper/rouvrir cette règle automatiquement sans toucher vos autres règles NAT.)*
3. Dans Home Assistant (`configuration.yaml`) :
   ```yaml
   http:
     ip_ban_enabled: true
     login_attempts_threshold: 5
     use_x_forwarded_for: true
     trusted_proxies:
       - 192.168.1.50 # IP de la VM Barricade
   ```
4. La VM ne doit **jamais** avoir de jeton d'accès à Freebox OS : seul `DomoLink-Box` dans HA pilote le NAT.
