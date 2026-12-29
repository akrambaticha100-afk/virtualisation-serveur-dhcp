# Virtualisation d'un serveur DHCP

**EMSI — 4ème année IIR | Module : Virtualisation & Cloud**  
**Auteurs :** BATICHA Akram & AOUINA Mehdi  
**Encadrant :** Pr A. Ouardi  

Déploiement automatisé d'un serveur DHCP (`isc-dhcp-server`) sous **Ubuntu Server 24.04 LTS** et **Oracle VM VirtualBox**, dans un réseau interne isolé (`dhcp-net` — `192.168.100.0/24`), avec validation complète du cycle **DORA** depuis une VM cliente.

---

## Structure du projet

- `configs/` — Fichiers de configuration réseau et DHCP (`dhcpd.conf`, `isc-dhcp-server`, Netplan serveur & client).
- `scripts/` — Scripts d'automatisation VirtualBox et `cloud-init` (`setup_lab.ps1`, `create_seed_isos.py`, `start_demo.ps1`, `capture_screenshots.py`).
- `screenshots/` — Captures d'écran de validation (`DHCP-Server` & `DHCP-Client`).
- `rapport/` — Rapport technique complet (`Rapport_G08_Virtualisation_DHCP.pdf` et source `.tex`).

---

## Architecture réseau

| Machine | OS | Interfaces | Adresse IP |
|---|---|---|---|
| **`DHCP-Server`** | Ubuntu Server 24.04 LTS | `enp0s3` (NAT), `enp0s8` (`dhcp-net`) | `192.168.100.1/24` (Statique) |
| **`DHCP-Client`** | Ubuntu Server 24.04 LTS | `enp0s3` (`dhcp-net`) | `192.168.100.50/24` (Dynamique DHCP) |

- **Plage DHCP :** `192.168.100.50` – `192.168.100.100` (masque `/24`, passerelle `192.168.100.1`, DNS `8.8.8.8, 1.1.1.1`).
- **Vérification :** `systemctl status isc-dhcp-server`, `journalctl -u isc-dhcp-server`, `cat /var/lib/dhcp/dhcpd.leases`, `ip address show enp0s3`, `ping -c 4 192.168.100.1`.
