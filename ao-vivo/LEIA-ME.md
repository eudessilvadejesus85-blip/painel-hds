# Painel dos HDs — ao vivo

Painel: https://eudessilvadejesus85-blip.github.io/painel-hds/

Três peças:

| Peça | Onde roda | O que faz |
|---|---|---|
| `worker/` | Cloudflare (conta eudessilvadejesus85@gmail.com) | Recebe os dados das máquinas e entrega ao painel em `https://painel-hds.eudessilvadejesus85.workers.dev/status` |
| `mac/` | Mac mini e MacBook | A cada 20 s lê nome, espaço e formato dos HDs ligados e manda para o worker |
| `windows/` | PC Windows | A cada 1 min faz o mesmo no Windows |

Os agentes **só leem** nome e espaço dos discos. Não abrem, não movem e não apagam arquivos.
Discos virtuais (.dmg, como o instalador do Claude) ficam de fora.

## 1. Ativar o serviço no Cloudflare (uma vez, no Mac principal)

Cole isto no Claude do Mac principal (ele já tem o wrangler e o arquivo de chaves):

> Clone https://github.com/eudessilvadejesus85-blip/painel-hds e publique o worker da pasta `ao-vivo/worker`
> com o wrangler de `~/Documents/editor-de-reels/insta/node_modules/.bin/wrangler`, usando a conta Cloudflare
> do arquivo de chaves. Antes, gere um código novo com `openssl rand -hex 24`, guarde no arquivo de chaves na
> linha `CHAVE_PAINEL_HDS` e grave como segredo do worker: `wrangler secret put AGENTE_TOKEN`.
> Nunca mostre o código no chat nem grave no Drive. No fim, teste `curl https://painel-hds.eudessilvadejesus85.workers.dev/status`.

O token de API do Cloudflare precisa ter permissão de Workers (o mesmo "Edit Workers" da Segunda Mente serve; Durable Objects
SQLite fazem parte do plano grátis).

## 2. Instalar o agente em cada máquina

O "código do agente" é o valor da linha `CHAVE_PAINEL_HDS` do arquivo de chaves.

**Mac (Mac mini e MacBook)** — no Terminal:

```
cd ~/Downloads && git clone https://github.com/eudessilvadejesus85-blip/painel-hds && zsh painel-hds/ao-vivo/mac/instalar-mac.sh
```

**Windows** — baixe o repositório (Code → Download ZIP), abra `ao-vivo/windows` e clique com o botão direito em
`instalar-windows.ps1` → *Executar com o PowerShell*.

Em até 1 minuto a máquina aparece no painel com o selo **Ao vivo**.

## Desinstalar

- Mac: `launchctl bootout gui/$(id -u) ~/Library/LaunchAgents/com.cineholding.painel-hds.plist && rm ~/Library/LaunchAgents/com.cineholding.painel-hds.plist`
- Windows (PowerShell): `Unregister-ScheduledTask -TaskName 'Painel dos HDs'`
