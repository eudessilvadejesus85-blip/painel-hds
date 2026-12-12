import json,datetime,sys
# uso: python3 atualiza_central.py numeros.json  (cada post: views, curtidas, comentarios, compart, salvos; use null quando a rede não informa)
#  -> reescreve data.json (canais, feed, cortes, totais) e acrescenta/atualiza o dia de hoje em base (seguidores por dia); mantém analise
d=json.load(open('data.json',encoding='utf-8'))
N=json.load(open(sys.argv[1],encoding='utf-8'))
meta=json.load(open('fila-meta.json',encoding='utf-8'))
try: longos={v.get('id'):v for v in json.load(open('yt-longo.json',encoding='utf-8')).get('videos',[])}
except Exception: longos={}
def tit(c):
    if c in longos: return 'Vídeo longo · '+longos[c].get('titulo','').split(' | ')[0]
    m=meta.get(c) if isinstance(meta,dict) else None
    return (m or {}).get('titulo') or c
canais=[];feed=[];cortes={}
for rede,info in N['redes'].items():
    def soma(k):  # None = a rede não informa essa métrica (a página mostra "—")
        vs=[p.get(k) for p in info['posts'] if p.get(k) is not None]
        return sum(vs) if vs or not info['posts'] else None
    v=soma('views'); l=soma('curtidas'); cm=soma('comentarios'); sh=soma('compart'); sv=soma('salvos')
    canais.append(dict(canal=rede,perfil="@cortes.thatideandhela",seguidores=info['seguidores'],visualizacoes=v or 0,curtidas=l or 0,comentarios=cm or 0,compartilhamentos=sh,salvamentos=sv,posts=len(info['posts'])))
    for p in info['posts']:
        cid=p['corte']
        feed.append(dict(rede=rede,quando=p['quando'],texto=p['texto'],link=p['link'],capa=("capa-teste-01.jpg" if cid=='teste-01' else "thumbs/%s.jpg"%cid),views=p['views'],curtidas=p['curtidas'],comentarios=p['comentarios'],compart=p.get('compart'),salvos=p.get('salvos')))
        c=cortes.setdefault(cid,dict(post=cid,titulo=("Por dentro da Imersão Palcos Milionários" if cid=='teste-01' else tit(cid)),ig_views=0,tt_views=0,yt_views=0))
        c[{'Instagram':'ig_views','TikTok':'tt_views','YouTube':'yt_views'}[rede]]+=p['views']
feed.sort(key=lambda x:x['quando'],reverse=True)
d['canais']=canais; d['feed']=feed; d['cortes']=sorted(cortes.values(),key=lambda c:-(c['ig_views']+c['tt_views']+c['yt_views']))
d['totais']=dict(seguidores=sum(c['seguidores'] for c in canais),visualizacoes=sum(c['visualizacoes'] for c in canais),interacoes=sum(c['curtidas']+c['comentarios']+(c['compartilhamentos'] or 0)+(c['salvamentos'] or 0) for c in canais),compartilhamentos=sum(c['compartilhamentos'] or 0 for c in canais),salvamentos=sum(c['salvamentos'] or 0 for c in canais),posts=sum(c['posts'] for c in canais))
d['atualizado']=N['atualizado']
# Crescimento: guarda os seguidores de cada rede no fim do dia (hora de Brasília); a rodada mais recente do dia substitui a anterior
hoje=(datetime.datetime.strptime(N['atualizado'][:19],'%Y-%m-%dT%H:%M:%S')-datetime.timedelta(hours=3)).strftime('%Y-%m-%d')
seg={c['canal'].lower():c['seguidores'] for c in canais}
base=[r for r in (d.get('base') or []) if isinstance(r,dict) and r.get('data')!=hoje]
base.append(dict(data=hoje,instagram=seg.get('instagram'),tiktok=seg.get('tiktok'),youtube=seg.get('youtube')))
d['base']=sorted(base,key=lambda r:r['data'])[-90:]
json.dump(d,open('data.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(d['totais'])
