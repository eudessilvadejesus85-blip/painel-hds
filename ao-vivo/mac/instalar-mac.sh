#!/bin/zsh
# Instala o agente do Painel dos HDs neste Mac (roda sozinho a cada 20 s, inclusive depois de reiniciar).
# Uso no Terminal:  zsh instalar-mac.sh
set -e
D="$HOME/.painel-hds"
mkdir -p "$D"; chmod 700 "$D"
cp "${0:A:h}/painel-hds-agente.sh" "$D/agente.sh"; chmod 755 "$D/agente.sh"
if [[ ! -s "$D/token" ]]; then
  read -rs "T?Cole o código do agente (ele não aparece na tela) e aperte Enter: "; echo
  print -r -- "$T" > "$D/token"; chmod 600 "$D/token"
fi
PL="$HOME/Library/LaunchAgents/com.cineholding.painel-hds.plist"
mkdir -p "${PL:h}"
cat > "$PL" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.cineholding.painel-hds</string>
  <key>ProgramArguments</key><array><string>/bin/zsh</string><string>$D/agente.sh</string></array>
  <key>StartInterval</key><integer>20</integer>
  <key>RunAtLoad</key><true/>
  <key>StandardErrorPath</key><string>$D/erros.log</string>
</dict></plist>
PLIST
launchctl bootout "gui/$(id -u)" "$PL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PL"
echo "Pronto. Este Mac já está mandando os HDs para o painel."
echo "Para desinstalar: launchctl bootout gui/$(id -u) $PL && rm $PL"
