#!/bin/zsh
# Painel dos HDs — agente do Mac. Lê os HDs ligados e manda para o painel a cada 20 s.
# Só LÊ espaço e nome dos volumes. Não abre, não move e não apaga nada.
set -u
CONF="$HOME/.painel-hds"
TOKEN=$(<"$CONF/token" 2>/dev/null) || exit 0
URL="https://painel-hds.eudessilvadejesus85.workers.dev/atualizar"
MAQ=$(scutil --get ComputerName 2>/dev/null || hostname)
esc() { print -rn -- "$1" | LC_ALL=C tr -d '\000-\037' | sed 's/\\/\\\\/g; s/"/\\"/g'; }

imagens="$(hdiutil info 2>/dev/null)"$'\n'   # discos virtuais (.dmg) não entram no painel
itens=()
for v in /Volumes/*(N); do
  [[ -d "$v" ]] || continue
  nome=${v:t}
  [[ "$imagens" == *$'\t'"$v"$'\n'* ]] && continue
  linha=$(df -kP "$v" 2>/dev/null | tail -1) || continue
  read -r _ total usado livre _ <<< "$linha"
  fs=$(mount | grep -F " on $v (" | head -1 | sed -E 's/.*\(([^,)]+).*/\1/')
  interno=false; [[ "$nome" == "Macintosh HD" ]] && interno=true
  itens+=("{\"nome\":\"$(esc "$nome")\",\"totalKB\":${total:-0},\"usadoKB\":${usado:-0},\"livreKB\":${livre:-0},\"fs\":\"$(esc "${fs:-}")\",\"interno\":$interno}")
done
copias=$(ps -axo comm= | grep -cE '(^|/)(rsync|ditto|cp)$')

json="{\"maquina\":\"$(esc "$MAQ")\",\"sistema\":\"macOS\",\"copias\":${copias:-0},\"hds\":[${(j:,:)itens}]}"
curl -s -m 15 -X POST -H "Authorization: Bearer $TOKEN" -H 'content-type: application/json' --data-binary "$json" "$URL" >/dev/null
