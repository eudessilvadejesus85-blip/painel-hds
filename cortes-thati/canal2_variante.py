# VERSAO CANAL 2 (regra do Eudes, 21/12/2026): o canal 2 nunca posta o mesmo arquivo do canal 1.
# Redes como TikTok e Instagram reconhecem video repetido entre contas e cortam a entrega.
# Pega videos/web/<ID>.mp4 (versao do canal 1) e grava videos/c2/<ID>.mp4 com:
#   - enquadramento diferente: zoom de ~10% (centralizado no rosto, levemente acima do centro)
#   - cor um pouco diferente (contraste/saturacao), sem estourar pele
#   - fala ~4% mais rapida (atempo: nao muda o tom da voz, nao corta palavra)
#   - arquivo novo (outra codificacao)
# A fala nao e cortada em lugar nenhum (o agente de emendas ja aprovou as emendas do corte).
# Uso: python3 canal2_variante.py <ID> [<ID> ...]   (roda dentro de cortes-thati)
import os, sys, subprocess, urllib.request, shutil

RAW = 'https://raw.githubusercontent.com/eudessilvadejesus85-blip/painel-hds/main/cortes-thati/videos/web/'
ZOOM, VEL = 1.10, 1.04

def baixa(cid, dst):
    if os.path.exists('videos/web/%s.mp4' % cid):
        shutil.copy('videos/web/%s.mp4' % cid, dst); return
    urllib.request.urlretrieve(RAW + cid + '.mp4', dst)

def faz(cid):
    os.makedirs('videos/c2', exist_ok=True)
    src = '/tmp/c1_%s.mp4' % cid
    baixa(cid, src)
    out = 'videos/c2/%s.mp4' % cid
    # crop do centro (um pouco acima, onde fica o rosto) e volta ao tamanho original
    vf = ("crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*0.35,"
          "scale=trunc(iw*{z}/2)*2:trunc(ih*{z}/2)*2:flags=lanczos,"
          "eq=contrast=1.04:saturation=1.06:brightness=0.005,"
          "setpts=PTS/{v}").format(z=ZOOM, v=VEL)
    af = "atempo={v}".format(v=VEL)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-i', src, '-vf', vf, '-af', af,
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-maxrate', '5500k', '-bufsize', '11M', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    mb = os.path.getsize(out) / 1e6
    print('%s: videos/c2/%s.mp4 (%.1f MB)' % (cid, cid, mb))
    return out

if __name__ == '__main__':
    for c in sys.argv[1:]:
        faz(c)
