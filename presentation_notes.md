# Fiche de Présentation Orale (5 minutes) — Projet G08

**Sujet :** Virtualisation d'un serveur DHCP  
**Binôme :** BATICHA Akram & AOUINA Mehdi

---

## Répartition simple (2 min 30 chacun)

### Partie 1 — Akram (Contexte + Architecture + Réseau)
1. **Objectif :** Mettre en place un serveur DHCP dans un environnement virtualisé et prouver l'attribution automatique d'une adresse IP à une VM cliente.
2. **Hyperviseur choisi :** **Oracle VM VirtualBox** (hyperviseur de **Type 2**, gratuit, idéal pour les tests réseau sur un seul PC).
3. **Architecture (2 VMs Ubuntu Server 24.04 LTS, 1 Go RAM, disque VDI dynamique 10 Go) :**
   - `DHCP-Server` : IP statique `192.168.100.1/24` sur le réseau interne `dhcp-net` (+ NAT uniquement pour installer le paquet).
   - `DHCP-Client` : 1 seule carte réseau sur `dhcp-net`, en mode DHCP.
4. **Point clé à souligner :** On a choisi le mode **Réseau interne (`intnet`)** (un réseau virtuel isolé / vSwitch) pour qu'aucun autre serveur DHCP (ni VirtualBox NAT, ni le Wi-Fi de l'école) ne puisse interférer.

### Partie 2 — Mehdi (Configuration + DORA + Démonstration)
1. **Configuration serveur (`isc-dhcp-server`) :**
   - `/etc/default/isc-dhcp-server` : écoute uniquement sur `enp0s8`.
   - `/etc/dhcp/dhcpd.conf` : sous-réseau `192.168.100.0/24`, plage `192.168.100.50` à `192.168.100.100`, passerelle `192.168.100.1`, DNS `8.8.8.8`.
   - **Snapshot VirtualBox** (`Config_DHCP_OK`) pour sauvegarder un état propre.
2. **Vérification en direct (4 commandes) :**
   - Serveur : `systemctl status isc-dhcp-server` (actif), `journalctl -u isc-dhcp-server` (montre **DORA** : Discover → Offer → Request → Ack), `cat /var/lib/dhcp/dhcpd.leases` (bail `192.168.100.50`).
   - Client : `ip address show enp0s3` (montre `192.168.100.50/24 dynamic`) et `ping -c 4 192.168.100.1` (0 % de perte).
3. **Conclusion :** La virtualisation permet de tester un service réseau critique sans risque, sans matériel supplémentaire, et de façon reproductible.

---

## 5 Questions probables du professeur (et réponses courtes)

1. **Pourquoi ne pas avoir utilisé le mode Bridged (Accès par pont) ?**  
   *Parce qu'en Bridged, notre serveur DHCP entrerait en conflit avec le vrai serveur DHCP du routeur/Wi-Fi (problème de « rogue DHCP »).*
2. **Pourquoi ne pas avoir utilisé le mode NAT ?**  
   *Parce que VirtualBox intègre déjà son propre serveur DHCP en mode NAT et les VMs ne peuvent pas communiquer directement entre elles.*
3. **Que signifie DORA ?**  
   *Discover (le client cherche un serveur), Offer (le serveur propose une IP), Request (le client accepte), Acknowledge (le serveur confirme le bail).*
4. **Quelle est la différence entre votre maquette (Type 2) et une entreprise (Type 1) ?**  
   *En entreprise, on installerait ce serveur DHCP sur un hyperviseur bare-metal de Type 1 (ESXi ou Proxmox VE) pour de meilleures performances et une haute disponibilité (2 serveurs DHCP en failover).*
5. **À quoi sert le snapshot que vous avez créé ?**  
   *Il capture l'état exact de la VM (disque et configuration) à un instant T : si on casse `dhcpd.conf` pendant un test, on revient à l'état fonctionnel en un clic.*
