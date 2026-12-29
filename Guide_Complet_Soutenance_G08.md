# Guide Complet de Soutenance — Mini-Projet G08 : Virtualisation d'un serveur DHCP

**École :** EMSI — 4ème année IIR (Groupe 1)  
**Module :** Virtualisation & Cloud  
**Encadrant :** Pr A. Ouardi  
**Binôme (G08) :** BATICHA Akram & AOUINA Mehdi  
**Année universitaire :** 2026 – 2027  

---

## 1. Fiche technique rapide (à connaître par cœur)

| Élément | Valeur |
|---|---|
| **Hyperviseur** | Oracle VM VirtualBox 7.2 (Hyperviseur de **Type 2**, gratuit & open source) |
| **OS Invité (2 VMs)** | Ubuntu Server 24.04 LTS (64 bits) |
| **Ressources par VM** | 1 Go RAM, 1 vCPU, disque 10 Go **VDI** (allocation dynamique) |
| **Identifiants VMs** | Utilisateur : `emsi` / Mot de passe : `emsi` |
| **Réseau virtuel** | **Réseau interne (`intnet`)** nommé **`dhcp-net`** (vSwitch isolé) |
| **Sous-réseau / Masque** | `192.168.100.0/24` (`255.255.255.0`) — Broadcast : `192.168.100.255` |
| **VM 1 : `DHCP-Server`** | `enp0s3` (NAT, install paquet uniquement) + `enp0s8` (`dhcp-net`, IP statique **`192.168.100.1/24`**, MAC `08:00:27:e1:e2:ba`) |
| **Service DHCP** | `isc-dhcp-server` — Plage : **`192.168.100.50` → `192.168.100.100`**, bail `600 s` (max `7200 s`), passerelle `192.168.100.1`, DNS `8.8.8.8, 1.1.1.1` |
| **Snapshot** | `Config_DHCP_OK` (sauvegarde de l'état fonctionnel sur `DHCP-Server`) |
| **VM 2 : `DHCP-Client`** | 1 seule carte `enp0s3` (`dhcp-net`, DHCP auto, MAC `08:00:27:69:6f:64`) → IP reçue : **`192.168.100.50/24`** (`dynamic`) |

---

## 2. Récapitulatif pas à pas du projet (de la création jusqu'à l'attribution IP)

### Étape 1 : Création des VMs et du réseau isolé (VirtualBox)
1. Téléchargement de l'image officielle **Ubuntu Server 24.04 LTS**, convertie en disque natif VirtualBox **`.vdi`** (allocation dynamique, 10 Go).
2. Création de **`DHCP-Server`** :
   - Carte 1 (`enp0s3`) : **NAT** (uniquement pour accéder à Internet et installer `isc-dhcp-server`).
   - Carte 2 (`enp0s8`) : **Réseau interne** nommé `dhcp-net`.
3. Création de **`DHCP-Client`** :
   - Carte 1 (`enp0s3`) : **Réseau interne** nommé `dhcp-net` **uniquement** (aucune autre interface réseau, donc impossible de recevoir une IP d'un autre serveur DHCP).

### Étape 2 : Configuration de `DHCP-Server`
1. **IP statique sur `enp0s8`** (`/etc/netplan/99-dhcp-lab.yaml`) :
   ```yaml
   network:
     version: 2
     ethernets:
       enp0s3:
         dhcp4: true
       enp0s8:
         dhcp4: false
         addresses:
           - 192.168.100.1/24
   ```
   Application : `sudo netplan apply` puis vérification avec `ip address show enp0s8`.

2. **Installation du serveur DHCP :**
   ```bash
   sudo apt update
   sudo apt install -y isc-dhcp-server
   ```

3. **Définition de l'interface d'écoute** (`/etc/default/isc-dhcp-server`) :
   ```bash
   INTERFACESv4="enp0s8"
   INTERFACESv6=""
   ```

4. **Configuration de la plage DHCP** (`/etc/dhcp/dhcpd.conf`) :
   ```text
   default-lease-time 600;
   max-lease-time 7200;
   authoritative;

   subnet 192.168.100.0 netmask 255.255.255.0 {
       range 192.168.100.50 192.168.100.100;
       option subnet-mask 255.255.255.0;
       option routers 192.168.100.1;
       option domain-name-servers 8.8.8.8, 1.1.1.1;
   }
   ```

5. **Démarrage du service et Snapshot :**
   ```bash
   sudo systemctl enable isc-dhcp-server
   sudo systemctl restart isc-dhcp-server
   sudo systemctl status isc-dhcp-server --no-pager
   ```
   Création du snapshot VirtualBox **`Config_DHCP_OK`** pour pouvoir revenir à cet état propre en un clic.

### Étape 3 : Configuration de `DHCP-Client`
Fichier `/etc/netplan/99-dhcp-client.yaml` :
```yaml
network:
  version: 2
  ethernets:
    enp0s3:
      dhcp4: true
```

### Étape 4 : Attribution automatique de l'IP (Cycle DORA)
Dès que `DHCP-Client` démarre sur `dhcp-net` :
1. **D — DHCPDISCOVER (Client → Broadcast) :** le client cherche un serveur DHCP disponible sur le réseau interne.
2. **O — DHCPOFFER (Serveur → Client) :** `DHCP-Server` propose la première IP libre de sa plage (`192.168.100.50`).
3. **R — DHCPREQUEST (Client → Broadcast) :** le client accepte officiellement l'IP proposée.
4. **A — DHCPACK (Serveur → Client) :** le serveur valide le bail (600 s), l'enregistre dans `/var/lib/dhcp/dhcpd.leases` et transmet le masque, la passerelle (`192.168.100.1`) et les DNS (`8.8.8.8`, `1.1.1.1`).

### Étape 5 : Vérification finale (les 4 preuves)
- **Sur `DHCP-Server` :**
  1. `sudo systemctl status isc-dhcp-server --no-pager` → `active (running)` sur `enp0s8`.
  2. `sudo journalctl -u isc-dhcp-server --no-pager -n 10` → affiche les 4 messages **DORA**.
  3. `cat /var/lib/dhcp/dhcpd.leases` → bail actif **`192.168.100.50`** pour `08:00:27:69:6f:64` (`dhcp-client`).
- **Sur `DHCP-Client` :**
  4. `ip address show enp0s3` → **`192.168.100.50/24`** avec la mention **`dynamic`**.
  5. `ip route` → passerelle par défaut `192.168.100.1` (`proto dhcp`).
  6. `ping -c 4 192.168.100.1` → **4/4 paquets reçus, 0 % de perte** (latence ≈ 2,1 ms).

---

## 3. Commandes pratiques pour la démo en direct

### Passer le clavier en français (AZERTY) dans la console VirtualBox
- **Si la VM est encore en QWERTY** (sur un clavier français, appuyer sur `q` pour taper `a`) :
  ```text
  sudo loqdkeys fr
  ```
- **Rendre le clavier français permanent :**
  ```bash
  sudo loadkeys fr
  sudo localectl set-keymap fr
  sudo sed -i 's/XKBLAYOUT=".*"/XKBLAYOUT="fr"/' /etc/default/keyboard
  sudo setupcon -k
  ```

### Commandes de démonstration (ordre exact)
1. **Démarrer `DHCP-Server` d'abord** (attendre ~20 s), puis démarrer **`DHCP-Client`**.
2. **Sur `DHCP-Server` (`emsi` / `emsi`) :**
   ```bash
   ip address show enp0s8
   cat /etc/dhcp/dhcpd.conf
   sudo systemctl status isc-dhcp-server --no-pager
   sudo journalctl -u isc-dhcp-server --no-pager -n 10
   cat /var/lib/dhcp/dhcpd.leases
   ```
3. **Sur `DHCP-Client` (`emsi` / `emsi`) :**
   ```bash
   ip address show enp0s3
   ip route
   ping -c 4 192.168.100.1
   ```
4. **Si le prof demande de renouveler l'IP en direct :**
   - Sur `DHCP-Client` : `sudo netplan apply` puis `ip address show enp0s3`.
   - Sur `DHCP-Server` : `sudo journalctl -u isc-dhcp-server --no-pager -n 8` (un nouvel échange DORA apparaît aussitôt).

---

## 4. Script oral complet (Slide par Slide — ~5 minutes)

> **Répartition suggérée :** Akram (Slides 1 à 4) — Mehdi (Slides 5 à 8).

### Slide 1 — Page de garde *(Akram — 20 s)*
« Bonjour Monsieur, bonjour à tous. Aujourd'hui, avec mon binôme Mehdi Aouina, nous allons vous présenter notre mini-projet du groupe G08 portant sur la **virtualisation d'un serveur DHCP**. L'objectif était de déployer un serveur DHCP virtuel sous Ubuntu Server 24.04 LTS et de vérifier l'attribution automatique des adresses IP dans un réseau isolé. »

### Slide 2 — Contexte et objectifs *(Akram — 35 s)*
« Pourquoi virtualiser un serveur DHCP ? D'abord pour le **cloisonnement** : on peut tester un service réseau critique sans aucun risque de perturber le réseau réel. Ensuite pour l'**économie de matériel**, puisqu'un seul PC héberge toute la maquette, et pour la **reproductibilité** grâce aux snapshots.  
Pour rappel, le protocole DHCP automatise la configuration IP (adresse, masque, passerelle et DNS) en suivant le cycle **DORA** : Discover, Offer, Request et Acknowledge.  
Notre objectif est donc de déployer 2 VMs sous **Oracle VM VirtualBox**, de les relier par un réseau interne isolé, de configurer `isc-dhcp-server` et de prouver le bon fonctionnement en direct. »

### Slide 3 — Architecture de la maquette *(Akram — 45 s)*
« Voici l'architecture de notre maquette sous **VirtualBox**, qui est un hyperviseur de **type 2**.  
Nous avons deux machines virtuelles Ubuntu Server 24.04 LTS : **`DHCP-Server`** et **`DHCP-Client`**, toutes deux reliées au même commutateur virtuel en mode **Réseau interne**, nommé `dhcp-net`, sur le sous-réseau `192.168.100.0/24`.  
Le choix du **Réseau interne** est essentiel : en mode NAT, VirtualBox impose son propre serveur DHCP et les VMs ne communiquent pas entre elles ; et en mode Bridged, notre serveur entrerait en conflit avec le routeur physique (problème de *rogue DHCP*).  
Sur le serveur, la carte `enp0s3` en NAT a servi uniquement à télécharger le paquet DHCP ; le service écoute exclusivement sur `enp0s8`. Le client, lui, n'a qu'une seule carte sur `dhcp-net`. »

### Slide 4 — Spécifications et plan d'adressage *(Akram — 30 s)*
« Ce tableau résume les ressources virtuelles allouées : 1 Go de RAM, 1 vCPU et un disque VDI dynamique de 10 Go par VM.  
Côté adressage, `DHCP-Server` possède l'adresse statique `192.168.100.1/24` et `DHCP-Client` reçoit dynamiquement `192.168.100.50/24`.  
Avec le masque `/24`, les deux machines ont la **même adresse réseau** (`192.168.100.0`) et la **même adresse de broadcast** (`192.168.100.255`), ce qui garantit qu'elles peuvent communiquer directement. Je laisse maintenant la parole à Mehdi pour la configuration et les résultats. »

### Slide 5 — Configuration du serveur DHCP *(Mehdi — 45 s)*
« Merci Akram. Pour configurer `DHCP-Server`, nous avons suivi 5 étapes simples :  
1. Fixer l'adresse IP statique `192.168.100.1/24` sur `enp0s8` via **Netplan**.  
2. Installer le paquet **`isc-dhcp-server`** avec APT.  
3. Limiter son écoute à l'interface interne `enp0s8` dans `/etc/default/isc-dhcp-server`.  
4. Comme on le voit sur la capture à droite, définir dans `/etc/dhcp/dhcpd.conf` le sous-réseau `192.168.100.0/24`, la plage d'attribution de `.50` à `.100`, la passerelle `.1`, les DNS `8.8.8.8` / `1.1.1.1` et un bail de 600 secondes.  
5. Enfin, démarrer le service et créer un **snapshot VirtualBox** (`Config_DHCP_OK`) pour sauvegarder cet état fonctionnel. »

### Slide 6 — Cycle DORA & preuves côté serveur *(Mehdi — 40 s)*
« Une fois le client démarré, nous avons vérifié les logs du serveur.  
Sur la capture de gauche (`journalctl`), on observe clairement les 4 étapes du cycle **DORA** : le client envoie un `DHCPDISCOVER`, le serveur répond avec un `DHCPOFFER` pour `192.168.100.50`, le client confirme par un `DHCPREQUEST`, et le serveur valide avec un `DHCPACK`.  
Sur la capture de droite, le fichier `/var/lib/dhcp/dhcpd.leases` confirme que le bail `192.168.100.50` est bien **actif** et associé à l'adresse MAC et au nom d'hôte `dhcp-client`. »

### Slide 7 — Validation côté client *(Mehdi — 35 s)*
« Pour confirmer côté client, nous avons exécuté trois commandes visibles sur cette capture :  
- `ip address show enp0s3` montre que le client a bien reçu **`192.168.100.50/24`** avec la mention **`dynamic`**.  
- `ip route` confirme que la passerelle par défaut `192.168.100.1` a été apprise automatiquement par DHCP.  
- Enfin, le `ping` vers `192.168.100.1` réussit avec **4 paquets reçus sur 4**, soit **0 % de perte** et une latence d'environ 2 millisecondes. »

### Slide 8 — Analyse, limites et conclusion *(Mehdi — 35 s)*
« En conclusion, ce projet illustre concrètement les apports de la virtualisation : consolidation sur un seul poste, isolation totale des tests réseau et agilité grâce aux snapshots et au clonage.  
En environnement de production d'entreprise, nous ferions évoluer cette architecture vers un hyperviseur de **type 1** comme **VMware ESXi** ou **Proxmox VE**, avec deux serveurs DHCP en **Failover** pour la haute disponibilité, des réservations d'IP par adresse MAC pour les serveurs critiques, et du **DHCP Snooping** pour la sécurité.  
Merci pour votre attention ! »

---

## 5. Résumé complet du cours (les 7 PDFs)

### Chapitre 1 — Introduction à la virtualisation
- **Définition :** créer une version virtuelle (couche d'abstraction) de ressources physiques (serveur, stockage, réseau, OS) pour les partager efficacement.
- **2 principes fondamentaux :**
  1. **Cloisonnement (isolation) :** chaque OS invité fonctionne indépendamment ; une panne n'affecte pas les autres VMs.
  2. **Transparence (compatibilité) :** les OS et applications tournent comme sur du matériel réel, sans modification.
- **4 objectifs & enjeux en entreprise :**
  - Optimisation des ressources (taux d'utilisation des serveurs passe de 5–30 % à ~90 %).
  - Réduction des coûts (-60 %) et économie d'énergie / GreenIT (-80 %).
  - Flexibilité commerciale (déploiement rapide de nouveaux environnements, tests isolés).
  - Réduction des temps d'arrêt (haute disponibilité, migration à chaud / vMotion).
- **Historique clé :** 1960 IBM Mainframes → 1999 VMware x86 → 2003 Xen (**Paravirtualisation** : OS invité modifié parle directement à l'hyperviseur, vs **Virtualisation complète** : hyperviseur intercepte et traduit) → 2005 **Intel VT-x / AMD-V** (virtualisation matérielle activée dans le BIOS) → 2007 **KVM** (intégré au noyau Linux ≥ 2.6.20) → 2008 **Microsoft Hyper-V** → 2009 **Virtualisation 3.0** (conteneurs, microservices, automatisation, Cloud).
- **6 types de virtualisation :** Serveurs, Stockage, Applications, Postes de travail (VDI distant vs local), Données, Réseaux.

### Chapitre 2 — Fondamentaux, Hyperviseurs Type 1 / Type 2 & Réseaux virtuels
- **Terminologie :** Machine hôte (*host*), OS hôte, Machine virtuelle (VM), OS invité (*guest*), Hyperviseur (VMM — *Virtual Machine Monitor*).
- **4 ressources physiques → virtuelles :** CPU (vCPU), RAM (vRAM), Carte réseau (vNIC), Disque (disque virtuel).
- **2 rôles majeurs d'un hyperviseur :**
  1. Créer les ressources virtuelles propres à chaque VM.
  2. Agréger les ressources physiques dans un pool commun et les répartir entre les VMs.
- **Type 1 (*bare-metal* / natif) vs Type 2 (hébergé) :**
  - **Type 1 :** s'installe directement sur le matériel, un seul Type 1 par machine physique, meilleures performances et isolation, utilisé en entreprise.
    - **VMware vSphere (ESXi) :** noyau VMkernel, gestion via **VMware Host Client** (Web, autonome) ou **vSphere Client** (via **vCenter Server** pour plusieurs hôtes + vMotion/DRS), console locale **DCUI** (`F2`). Prérequis : 2+ cœurs 64 bits, 4 Go RAM min (8 Go prod), 32 Go disque, NIC Gigabit.
    - **Proxmox VE :** open source (GNU AGPL v3), basé sur Debian 64 bits + LVM, gère **KVM** (VMs) + **LXC** (conteneurs), interface Web + API REST. Prérequis test : 1 Go RAM + RAM des VMs (peut tourner imbriqué dans VirtualBox/VMware).
    - **Microsoft Hyper-V :** intégré gratuitement dans Windows Pro et Windows Server (ou Hyper-V Server autonome), supporte Windows et Linux.
  - **Type 2 :** s'installe comme une application sur un OS hôte (pas de priorité sur le matériel, on peut installer plusieurs Type 2), idéal pour un PC personnel / tests (ex. : **Oracle VirtualBox**, **VMware Workstation Pro/Player**, **VMware Fusion**, **QEMU**).
- **Réseaux virtuels :**
  - **vSwitch (commutateur virtuel) :** gère le trafic entre VMs sur un réseau logique ; peut être relié à une carte physique.
  - **Réseau virtuel isolé :** les VMs communiquent entre elles sans accès direct au réseau extérieur.
  - **Réseau virtuel non isolé :** communication directe avec le réseau physique extérieur.
- **Modes réseau (VirtualBox / VMware) :**
  - **NAT :** accès Internet via l'IP de l'hôte, DHCP intégré à l'hyperviseur (mode par défaut).
  - **Bridged (Accès par pont) :** la VM est sur le LAN physique avec sa propre IP (DHCP du routeur local).
  - **Host-Only (Réseau privé d'hôte) :** VMs + hôte uniquement (pas de LAN ni Internet).
  - **Réseau interne (`intnet`) / LAN Segment :** VMs uniquement, totalement isolé (ni hôte, ni LAN, ni Internet).
  - **NAT Network (VirtualBox) :** comme NAT mais plusieurs VMs peuvent communiquer entre elles.
  - **Custom (`VMnetX` sur VMware) :** commutateur virtuel personnalisé.

### Ateliers Pratiques (TP 1 VirtualBox, TP 2 VMware, TP 3 ESXi)
- **Disques virtuels :** `.vdi` (VirtualBox), `.vmdk` (VMware). **Allocation dynamique** (grossit au fur et à mesure jusqu'à la limite) vs **Taille fixe** (réserve tout l'espace immédiatement).
- **Export vs Clonage vs Snapshot :**
  - **Export (OVF/OVA) :** format standard pour transférer/partager une VM entre plateformes.
  - **Clonage :** copie exacte (**Complet** = indépendant ; **Lié** = partage le disque d'origine).
  - **Snapshot :** capture l'état de la VM (disque/config/mémoire) à un instant T dans un fichier delta pour restaurer facilement en cas d'erreur.
- **TP 1 Manip 5 (Réseau) :** vérifier IP/MAC (`ip address show` sur Linux, `ipconfig` sur Windows), résoudre un conflit MAC (générer une MAC aléatoire), calculer **adresse réseau** et **broadcast** pour vérifier si deux machines sont sur le même sous-réseau.
- **TP 1 Manip 6 & 7 :** dossier partagé (`mount -t vboxsf`), serveur Web Apache (`apt install apache2`, test `127.0.0.1`, puis mode Bridged pour accès distant `http://<IP>`).
- **TP 3 (ESXi) :** installation imbriquée dans une VM (4 Go RAM), config IP via `F2` (DCUI, login `root`), accès Web `https://<IP>`, upload ISO (Tiny Core Linux) dans `datastore1`, création et démarrage de VM.

---

## 6. Questions-pièges probables du professeur (et réponses courtes)

### Sur votre projet (G08)
1. **Pourquoi le mode *Réseau interne (`dhcp-net`)* et pas *NAT* ou *Bridged* ?**  
   *En NAT, VirtualBox impose son propre DHCP et les VMs ne se parlent pas. En Bridged, notre serveur entrerait en conflit avec le vrai serveur DHCP du réseau (rogue DHCP). En Réseau interne, notre serveur est le seul : zéro conflit.*
2. **Pourquoi `DHCP-Server` a-t-il 2 cartes réseau (`enp0s3` et `enp0s8`) ?**  
   *`enp0s3` (NAT) sert uniquement à télécharger le paquet `isc-dhcp-server`. `enp0s8` (`dhcp-net`) porte l'IP fixe `192.168.100.1/24` et c'est la seule interface où DHCP écoute.*
3. **Pourquoi le serveur DHCP doit-il avoir une IP statique ?**  
   *Parce qu'il distribue les adresses et sert de référence (et de passerelle) aux clients ; son IP ne doit jamais changer.*
4. **Quelle est l'adresse réseau et de broadcast de vos VMs ?**  
   *Masque `/24` (`255.255.255.0`) → Réseau : `192.168.100.0`, Broadcast : `192.168.100.255`. Les deux VMs sont sur le même sous-réseau, donc elles communiquent directement.*
5. **Que signifie DORA ?**  
   *Discover (client cherche un serveur), Offer (serveur propose une IP), Request (client accepte), Acknowledge (serveur valide le bail).*
6. **Que fait `authoritative;` dans `dhcpd.conf` ?**  
   *Indique que ce serveur est le serveur DHCP officiel pour ce sous-réseau (il peut envoyer un `DHCPNAK` si un client demande une mauvaise IP).*
7. **À quoi sert le snapshot `Config_DHCP_OK` ?**  
   *C'est un point de restauration : si on casse la configuration pendant un test, on revient instantanément à l'état fonctionnel.*

### Sur le cours
8. **Différence entre Type 1 et Type 2 ?**  
   *Type 1 = bare-metal, directement sur le matériel (ESXi, Proxmox, Hyper-V), pour la production. Type 2 = application sur un OS hôte (VirtualBox, VMware Workstation), pour les tests/maquettes.*
9. **Quels sont les 2 principes fondamentaux de la virtualisation ?**  
   *Cloisonnement (isolation) et Transparence (compatibilité).*
10. **Quelle option activer dans le BIOS ?**  
    *Intel VT-x (Intel) ou AMD-V / SVM (AMD).*
11. **Différence entre Virtualisation complète et Paravirtualisation ?**  
    *Complète : OS invité non modifié, l'hyperviseur intercepte et traduit. Paravirtualisation (Xen) : OS invité modifié pour parler directement à l'hyperviseur.*
12. **Différence entre Clone complet, Clone lié et Export OVA ?**  
    *Clone complet = copie indépendante ; Clone lié = partage le disque d'origine ; Export OVA/OVF = format standard portable vers un autre hyperviseur.*

---

## 7. Checklist rapide avant la soutenance
- [ ] Ouvrir le PowerPoint : `Presentation_G08_Virtualisation_DHCP.pptx`
- [ ] Garder le rapport PDF sous la main : `rapport/Rapport_G08_Virtualisation_DHCP.pdf` (14 pages)
- [ ] Démarrer **`DHCP-Server`** d'abord, attendre 20 s, puis démarrer **`DHCP-Client`**
- [ ] Passer le clavier en AZERTY si besoin (`sudo loqdkeys fr` en QWERTY)
- [ ] Tester `ping -c 4 192.168.100.1` depuis `DHCP-Client` avant de passer devant le prof
