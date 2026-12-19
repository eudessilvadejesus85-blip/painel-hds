import sys,subprocess,json,re
from faster_whisper import WhisperModel
model=sys.argv[1]; files=sys.argv[2:]
m=WhisperModel(model,device='cpu',compute_type='int8',cpu_threads=2)
def ff(args):
    return subprocess.run(['ffmpeg','-hide_banner','-nostats']+args+['-f','null','-'],capture_output=True,text=True).stderr
for f in files:
    out={'arq':f.split('/')[-1]}
    s=ff(['-i',f,'-af','astats=metadata=0:reset=0','-vn'])
    def g(k):
        r=re.findall(k+r':\s*(-?[\d.inf]+)',s); return r[-1] if r else None
    out['pico_db']=g('Peak level dB'); out['rms_db']=g('RMS level dB'); out['piso_ruido_db']=g('Noise floor dB'); out['amostras_estouradas']=g('Number of samples clipped') or g('Peak count')
    sd=ff(['-i',f,'-af','silencedetect=n=-40dB:d=1.2','-vn'])
    out['silencios_1.2s']=re.findall(r'silence_start: ([\d.]+)',sd)[:8]
    dur=float(subprocess.run(['ffprobe','-v','0','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
    out['dur']=round(dur,1)
    for nome,ss in [('inicio_rms',0),('fim_rms',max(dur-0.3,0))]:
        r=ff(['-ss',str(ss),'-t','0.3','-i',f,'-af','astats=metadata=0','-vn'])
        x=re.findall(r'RMS level dB:\s*(-?[\d.inf]+)',r); out[nome]=x[-1] if x else None
    import numpy as np
    raw=subprocess.run(['ffmpeg','-v','0','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    aud=np.frombuffer(raw,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(aud,language='pt',word_timestamps=True,vad_filter=False)
    words=[];txt=[]
    for sg in segs:
        txt.append(sg.text.strip()); words+= [(w.start,w.end,w.word) for w in (sg.words or [])]
    out['texto']=' '.join(txt)
    if words:
        out['primeira_palavra_em']=round(words[0][0],2); out['ultima_palavra_termina']=round(words[-1][1],2)
        out['buracos']=[(round(a[1],1),round(b[0]-a[1],1)) for a,b in zip(words,words[1:]) if b[0]-a[1]>1.0]
    print(json.dumps(out,ensure_ascii=False),flush=True)
