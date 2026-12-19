# Acha o quadro do vídeo mais parecido com a capa (thumbs/<ID>.jpg) para usar como capa do TikTok no Buffer
# (o Buffer só aceita thumbnailOffset em ms, não uma imagem). Ignora os últimos 12 s (chamada final da Tathi).
# uso (dentro de cortes-thati): python3 capa_tiktok.py C48   -> imprime o offset em ms
import subprocess, sys, numpy as np
ID = sys.argv[1]
W, H, FPS, FIM = 36, 64, 10, 12
base = 'https://raw.githubusercontent.com/eudessilvadejesus85-blip/painel-hds/main/cortes-thati/'
vid, img = base + f'videos/web/{ID}.mp4', base + f'thumbs/{ID}.jpg'
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', vid],
                           capture_output=True, text=True, check=True).stdout)
def quadros(args):
    out = subprocess.run(['ffmpeg', '-v', 'error'] + args + ['-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(out, np.uint8).astype(np.float32).reshape(-1, H * W)
t = quadros(['-i', img, '-vf', f'scale={W}:{H},format=gray'])[0]
f = quadros(['-t', str(max(dur - FIM, dur * 0.6)), '-i', vid, '-vf', f'fps={FPS},scale={W}:{H},format=gray'])
tz = (t - t.mean()) / (t.std() + 1e-6)
fz = (f - f.mean(1, keepdims=True)) / (f.std(1, keepdims=True) + 1e-6)
print(int(round((fz @ tz).argmax() / FPS * 1000)))
