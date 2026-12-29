"""
Cree les images ISO cloud-init (cidata) pour DHCP-Server et DHCP-Client.
Usage: python create_seed_isos.py
"""
import io
from pathlib import Path
import pycdlib

BASE = Path(__file__).resolve().parent.parent
IMAGES_DIR = BASE / "images"
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

SERVER_META_DATA = """instance-id: dhcp-server-01
local-hostname: dhcp-server
"""

SERVER_USER_DATA = """#cloud-config
hostname: dhcp-server
manage_etc_hosts: true
users:
  - name: emsi
    sudo: ALL=(ALL) NOPASSWD:ALL
    groups: users, admin, sudo
    shell: /bin/bash
    lock_passwd: false
    plain_text_passwd: emsi
ssh_pwauth: true
chpasswd:
  expire: false
write_files:
  - path: /etc/netplan/99-dhcp-lab.yaml
    permissions: '0600'
    content: |
      network:
        version: 2
        ethernets:
          enp0s3:
            dhcp4: true
          enp0s8:
            dhcp4: false
            addresses:
              - 192.168.100.1/24
  - path: /tmp/dhcpd.conf
    permissions: '0644'
    content: |
      # Configuration du serveur DHCP (Projet G08 - EMSI 4IIR)
      # BATICHA Akram & AOUINA Mehdi
      default-lease-time 600;
      max-lease-time 7200;
      authoritative;

      subnet 192.168.100.0 netmask 255.255.255.0 {
          range 192.168.100.50 192.168.100.100;
          option subnet-mask 255.255.255.0;
          option routers 192.168.100.1;
          option domain-name-servers 8.8.8.8, 1.1.1.1;
      }
  - path: /tmp/isc-dhcp-server
    permissions: '0644'
    content: |
      INTERFACESv4="enp0s8"
      INTERFACESv6=""
package_update: true
packages:
  - isc-dhcp-server
runcmd:
  - rm -f /etc/netplan/50-cloud-init.yaml
  - netplan apply
  - cp /tmp/dhcpd.conf /etc/dhcp/dhcpd.conf
  - cp /tmp/isc-dhcp-server /etc/default/isc-dhcp-server
  - systemctl enable isc-dhcp-server
  - systemctl restart isc-dhcp-server
  - sed -i 's/PasswordAuthentication no/PasswordAuthentication yes/g' /etc/ssh/sshd_config.d/*.conf || true
  - systemctl reload ssh || systemctl restart ssh || true
  - touch /var/log/dhcp-lab-ready
"""

CLIENT_META_DATA = """instance-id: dhcp-client-01
local-hostname: dhcp-client
"""

CLIENT_USER_DATA = """#cloud-config
hostname: dhcp-client
manage_etc_hosts: true
users:
  - name: emsi
    sudo: ALL=(ALL) NOPASSWD:ALL
    groups: users, admin, sudo
    shell: /bin/bash
    lock_passwd: false
    plain_text_passwd: emsi
ssh_pwauth: true
chpasswd:
  expire: false
write_files:
  - path: /etc/netplan/99-dhcp-client.yaml
    permissions: '0600'
    content: |
      network:
        version: 2
        ethernets:
          enp0s3:
            dhcp4: true
runcmd:
  - rm -f /etc/netplan/50-cloud-init.yaml
  - netplan apply
  - sed -i 's/PasswordAuthentication no/PasswordAuthentication yes/g' /etc/ssh/sshd_config.d/*.conf || true
  - systemctl reload ssh || systemctl restart ssh || true
  - touch /var/log/dhcp-client-ready
"""


def build_seed_iso(iso_path: Path, meta_data: str, user_data: str) -> None:
    iso = pycdlib.PyCdlib()
    iso.new(interchange_level=3, vol_ident="cidata", joliet=3, rock_ridge="1.09")

    for name, content in [("meta-data", meta_data), ("user-data", user_data)]:
        data = content.encode("utf-8")
        iso_name = "/" + name.upper().replace("-", "_") + ";1"
        iso.add_fp(
            io.BytesIO(data),
            len(data),
            iso_path=iso_name,
            joliet_path="/" + name,
            rr_name=name,
        )

    iso.write(str(iso_path))
    iso.close()
    print(f"Created {iso_path}")


if __name__ == "__main__":
    build_seed_iso(IMAGES_DIR / "server-seed.iso", SERVER_META_DATA, SERVER_USER_DATA)
    build_seed_iso(IMAGES_DIR / "client-seed.iso", CLIENT_META_DATA, CLIENT_USER_DATA)
