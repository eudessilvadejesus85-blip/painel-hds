# Canal 2 (regra do Eudes, 21/12/2026): nunca postar o mesmo arquivo do canal 1.
# Gera uma versão própria do corte: zoom leve (6%), cor um pouco diferente, fala 4% mais rápida (mesmo tom),
# e uma capa própria (quadro da versão nova, diferente do canal 1).
# uso (dentro de cortes-thati): python3 canal2_versao.py C60
#   -> grava videos/canal2/<ID>.mp4 e thumbs-canal2/<ID>.jpg e imprime o offset da capa (ms) para o TikTok 2
import json, os, subprocess, sys
ID = sys.argv[1]
VEL = 1.04
base = 'https://raw.githubusercontent.com/eudessilvadejesus85-blip/painel-hds/main/cortes-thati/'
src = f'videos/web/{ID}.mp4' if os.path.exists(f'videos/web/{ID}.mp4') else base + f'videos/web/{ID}.mp4'
os.makedirs('videos/canal2', exist_ok=True); os.makedirs('thumbs-canal2', exist_ok=True)
out, capa = f'videos/canal2/{ID}.mp4', f'thumbs-canal2/{ID}.jpg'
vf = ('crop=trunc(iw*0.94/2)*2:trunc(ih*0.94/2)*2,scale=1080:1920:flags=lanczos,'
      'eq=saturation=1.06:contrast=1.03:gamma=0.98,' f'setpts=PTS/{VEL}')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', vf, '-af', f'atempo={VEL}',
                '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-maxrate', '5M', '-bufsize', '10M', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], check=True)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out],
                           capture_output=True, text=True, check=True).stdout)
# quadro da capa: o quadro de capa do canal 1 (se houver) deslocado 2 s, na escala da versão nova; nunca nos últimos 12 s (chamada final)
c2 = json.load(open('canal2.json', encoding='utf-8'))
cp = json.load(open('capas-proximos.json', encoding='utf-8')).get('thumbnailOffset_ms', {})
ms1 = c2.get('capa_tiktok_ms', {}).get(ID) or cp.get(ID) or int(dur * 1000 * 0.35 * VEL)
ms = int(ms1 / VEL) + 2000
ms = max(500, min(ms, int((dur - 12) * 1000)))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ms / 1000), '-i', out, '-frames:v', '1', '-q:v', '2', capa], check=True)
print(ms)
