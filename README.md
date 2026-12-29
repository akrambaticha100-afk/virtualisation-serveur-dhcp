# Mini-Projet G08 — Virtualisation d'un serveur DHCP

**EMSI — 4ème année IIR (Groupe 1) | Module : Virtualisation & Cloud**  
**Membres :** BATICHA Akram & AOUINA Mehdi  
**Encadrant :** Pr A. Ouardi  
**Année universitaire :** 2026–2027

---

## Contenu du dossier

- `rapport/Rapport_G08_Virtualisation_DHCP.pdf` — Rapport technique complet (14 pages, prêt à imprimer/rendre).
- `rapport/Rapport_G08_Virtualisation_DHCP.tex` — Source LaTeX du rapport.
- `screenshots/` — 6 vraies captures d'écran prises directement sur les VMs.
- `configs/` — Copies lisibles de `dhcpd.conf`, `isc-dhcp-server` et Netplan.
- `scripts/start_demo.ps1` — Lance les 2 VMs en mode fenêtre VirtualBox pour la démo.
- `scripts/setup_lab.ps1` — Script de création complète de la maquette (si besoin de tout recréer).
- `presentation_notes.md` — Fiche simple pour l'oral (répartition Akram / Mehdi + questions du prof).

---

## Identifiants des VMs

- **Utilisateur :** `emsi`
- **Mot de passe :** `emsi`
- **Réseau interne VirtualBox :** `dhcp-net` (`192.168.100.0/24`)
- **Serveur (`DHCP-Server`) :** `192.168.100.1/24` (statique sur `enp0s8`), snapshot `Config_DHCP_OK`
- **Client (`DHCP-Client`) :** `192.168.100.50/24` (attribuée automatiquement par DHCP sur `enp0s3`)

---

## Comment faire la démo en 2 minutes

1. Ouvrir **Oracle VM VirtualBox** (ou exécuter `scripts\start_demo.ps1`).
2. Démarrer **`DHCP-Server`**, puis **`DHCP-Client`**.
3. Sur **`DHCP-Server`** (login `emsi` / `emsi`) :
   ```bash
   sudo systemctl status isc-dhcp-server --no-pager
   cat /var/lib/dhcp/dhcpd.leases
   sudo journalctl -u isc-dhcp-server --no-pager -n 10
   ```
4. Sur **`DHCP-Client`** (login `emsi` / `emsi`) :
   ```bash
   ip address show enp0s3
   ip route
   ping -c 4 192.168.100.1
   ```
