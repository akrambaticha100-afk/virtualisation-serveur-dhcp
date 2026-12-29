# Lance les deux VMs en mode graphique (GUI) pour la demonstration locale
$VBox = "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"
Write-Host "Demarrage de DHCP-Server..."
& $VBox startvm "DHCP-Server" --type gui
Start-Sleep -Seconds 5
Write-Host "Demarrage de DHCP-Client..."
& $VBox startvm "DHCP-Client" --type gui
Write-Host "VMs lancees ! Login: emsi / Mot de passe: emsi"
