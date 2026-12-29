"""
Capture de vraies captures d'ecran console depuis DHCP-Server et DHCP-Client
via VBoxManage screenshotpng.
"""
import subprocess
import time
from pathlib import Path
import paramiko

VBOX = r"C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"
SHOTS = Path(__file__).resolve().parent.parent / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)


def run_on_tty(ssh: paramiko.SSHClient, vm_name: str, filename: str, script: str) -> None:
    cmd = f"sudo bash -c 'printf \"\\033[2J\\033[H\" > /dev/tty1; ({script}) > /dev/tty1 2>&1'"
    _, out, err = ssh.exec_command(cmd)
    out.channel.recv_exit_status()
    time.sleep(0.8)
    dest = SHOTS / filename
    subprocess.run([VBOX, "controlvm", vm_name, "screenshotpng", str(dest)], check=True)
    print(f"Captured {dest.name}")


def main() -> None:
    srv = paramiko.SSHClient()
    srv.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    srv.connect("127.0.0.1", port=2222, username="emsi", password="emsi", timeout=10, look_for_keys=False, allow_agent=False)

    # 1. Server IP & Netplan
    run_on_tty(
        srv,
        "DHCP-Server",
        "01_server_ip_config.png",
        'echo "emsi@dhcp-server:~$ cat /etc/netplan/99-dhcp-lab.yaml"; '
        'cat /etc/netplan/99-dhcp-lab.yaml; '
        'echo ""; echo "emsi@dhcp-server:~$ ip address show enp0s8"; '
        'ip address show enp0s8',
    )

    # 2. dhcpd.conf & isc-dhcp-server
    run_on_tty(
        srv,
        "DHCP-Server",
        "02_dhcpd_conf.png",
        'echo "emsi@dhcp-server:~$ cat /etc/default/isc-dhcp-server"; '
        'cat /etc/default/isc-dhcp-server; '
        'echo ""; echo "emsi@dhcp-server:~$ cat /etc/dhcp/dhcpd.conf"; '
        'cat /etc/dhcp/dhcpd.conf',
    )

    # 3. systemctl status isc-dhcp-server
    run_on_tty(
        srv,
        "DHCP-Server",
        "03_dhcp_service_status.png",
        'echo "emsi@dhcp-server:~$ sudo systemctl status isc-dhcp-server --no-pager"; '
        'systemctl status isc-dhcp-server --no-pager -l | head -n 18',
    )

    # 4. DORA logs
    run_on_tty(
        srv,
        "DHCP-Server",
        "04_dhcp_dora_logs.png",
        'echo "emsi@dhcp-server:~$ sudo journalctl -u isc-dhcp-server --no-pager | grep -E \\"Listening|DHCP(DISCOVER|OFFER|REQUEST|ACK)\\""; '
        'journalctl -u isc-dhcp-server --no-pager | grep -E "Listening|DHCP(DISCOVER|OFFER|REQUEST|ACK)" | tail -n 12',
    )

    # 5. dhcpd.leases
    run_on_tty(
        srv,
        "DHCP-Server",
        "05_dhcp_leases.png",
        'echo "emsi@dhcp-server:~$ cat /var/lib/dhcp/dhcpd.leases"; '
        'cat /var/lib/dhcp/dhcpd.leases',
    )

    # Connect to DHCP-Client (192.168.100.50) via SSH tunnel through DHCP-Server
    transport = srv.get_transport()
    chan = transport.open_channel("direct-tcpip", ("192.168.100.50", 22), ("127.0.0.1", 0))
    cli = paramiko.SSHClient()
    cli.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    cli.connect("192.168.100.50", port=22, username="emsi", password="emsi", sock=chan, timeout=10, look_for_keys=False, allow_agent=False)

    # 6. Client IP, route & ping
    run_on_tty(
        cli,
        "DHCP-Client",
        "06_client_ip_and_ping.png",
        'echo "emsi@dhcp-client:~$ ip address show enp0s3"; '
        'ip address show enp0s3; '
        'echo ""; echo "emsi@dhcp-client:~$ ip route"; '
        'ip route; '
        'echo ""; echo "emsi@dhcp-client:~$ ping -c 4 192.168.100.1"; '
        'ping -c 4 192.168.100.1',
    )

    cli.close()
    srv.close()
    print("ALL SCREENSHOTS CAPTURED")


if __name__ == "__main__":
    main()
