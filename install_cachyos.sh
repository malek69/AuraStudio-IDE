#!/bin/bash
sudo pacman -S --needed pyside6 qt6-webengine python-pygments git p7zip
mkdir -p ~/.aurastudio
cat << 'EOF' > ~/Desktop/AuraStudio-IDE.desktop
[Desktop Entry]
Name=AuraStudio-IDE
Exec=python3 %HOME/AuraStudio-IDE/core/app.py
Icon=applications-games
Type=Application
EOF
chmod +x ~/Desktop/AuraStudio-IDE.desktop
echo "Gotowe! Ipona AuraStudio-IDE jest na pulpicie."
