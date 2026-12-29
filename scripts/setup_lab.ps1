# Script de creation de la maquette VirtualBox - Projet G08 (Serveur DHCP)
# EMSI 4IIR - BATICHA Akram & AOUINA Mehdi

$ErrorActionPreference = "Stop"
$VBox = "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"
$Proj = Split-Path -Parent $PSScriptRoot
$BaseVmdk = Join-Path $Proj "images\ubuntu-24.04-cloud.vmdk"
$VmRoot = Join-Path $env:USERPROFILE "VirtualBox VMs"

function Remove-VmIfExists($name) {
    $list = & $VBox list vms
    if ($list -match "`"$name`"") {
        Write-Host "Suppression de l'ancienne VM $name..."
        try { & $VBox controlvm $name poweroff 2>$null } catch {}
        Start-Sleep -Seconds 2
        & $VBox unregistervm $name --delete
    }
}

# 1. Generer les ISO cloud-init
python (Join-Path $PSScriptRoot "create_seed_isos.py")

# 2. Creer DHCP-Server
Remove-VmIfExists "DHCP-Server"
$srvDir = Join-Path $VmRoot "DHCP-Server"
New-Item -ItemType Directory -Force -Path $srvDir | Out-Null
$srvVdi = Join-Path $srvDir "DHCP-Server.vdi"

Write-Host "Conversion du disque VDI pour DHCP-Server..."
& $VBox clonemedium disk $BaseVmdk $srvVdi --format VDI
& $VBox modifymedium disk $srvVdi --resize 10240

& $VBox createvm --name "DHCP-Server" --ostype "Ubuntu_64" --register
& $VBox modifyvm "DHCP-Server" --memory 1024 --cpus 1 --vram 16 --graphicscontroller vmsvga --boot1 disk --boot2 dvd --audio-enabled off
# Carte 1: NAT (pour installation du paquet isc-dhcp-server + SSH localhost:2222)
& $VBox modifyvm "DHCP-Server" --nic1 nat --nictype1 82540EM --natpf1 "ssh,tcp,127.0.0.1,2222,,22"
# Carte 2: Reseau interne isole dhcp-net (vSwitch)
& $VBox modifyvm "DHCP-Server" --nic2 intnet --intnet2 "dhcp-net" --nictype2 82540EM --nicpromisc2 allow-all

& $VBox storagectl "DHCP-Server" --name "SATA" --add sata --controller IntelAhci
& $VBox storageattach "DHCP-Server" --storagectl "SATA" --port 0 --device 0 --type hdd --medium $srvVdi
& $VBox storagectl "DHCP-Server" --name "IDE" --add ide
& $VBox storageattach "DHCP-Server" --storagectl "IDE" --port 0 --device 0 --type dvddrive --medium (Join-Path $Proj "images\server-seed.iso")

# 3. Creer DHCP-Client
Remove-VmIfExists "DHCP-Client"
$cliDir = Join-Path $VmRoot "DHCP-Client"
New-Item -ItemType Directory -Force -Path $cliDir | Out-Null
$cliVdi = Join-Path $cliDir "DHCP-Client.vdi"

Write-Host "Conversion du disque VDI pour DHCP-Client..."
& $VBox clonemedium disk $BaseVmdk $cliVdi --format VDI
& $VBox modifymedium disk $cliVdi --resize 10240

& $VBox createvm --name "DHCP-Client" --ostype "Ubuntu_64" --register
& $VBox modifyvm "DHCP-Client" --memory 1024 --cpus 1 --vram 16 --graphicscontroller vmsvga --boot1 disk --boot2 dvd --audio-enabled off
# Carte 1 uniquement: Reseau interne isole dhcp-net (aucun autre serveur DHCP possible!)
& $VBox modifyvm "DHCP-Client" --nic1 intnet --intnet1 "dhcp-net" --nictype1 82540EM --nicpromisc1 allow-all

& $VBox storagectl "DHCP-Client" --name "SATA" --add sata --controller IntelAhci
& $VBox storageattach "DHCP-Client" --storagectl "SATA" --port 0 --device 0 --type hdd --medium $cliVdi
& $VBox storagectl "DHCP-Client" --name "IDE" --add ide
& $VBox storageattach "DHCP-Client" --storagectl "IDE" --port 0 --device 0 --type dvddrive --medium (Join-Path $Proj "images\client-seed.iso")

Write-Host "=== VMs CREEES AVEC SUCCES ==="
& $VBox list vms
