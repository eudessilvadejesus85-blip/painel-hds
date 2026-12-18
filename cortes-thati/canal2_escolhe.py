# Canal 2 ("Melhores cortes Tathi Deândhela"): dá nota a cada corte do canal 1 e monta a gaveta e a fila.
# uso: python3 canal2_escolhe.py            -> reescreve canal2.json (nota, gaveta, proximo, longo_da_semana)
# Regras (Eudes, 18/12/2026):
#  - só entra corte com pelo menos 48 h no ar no canal 1 (número já firmado)
#  - nota = desempenho do corte comparado com os outros cortes da MESMA semana, rede por rede
#    (70% views em relação à mediana da semana naquela rede + 30% engajamento em relação à mediana)
#  - "bom" = nota >= 1.0 (acima da mediana da semana). Nenhum bom é descartado: fica na gaveta, ordenado pela nota
#  - todo dia sai o 1º da gaveta que ainda não foi postado no canal 2, de qualquer semana; a nota é refeita todo dia
#  - se a gaveta ficar vazia, sai o melhor restante com nota >= 0.8
#  - longo da semana: o vídeo longo do canal 1 com mais views entre os publicados nos últimos 7 dias (e ainda não postado no canal 2)
import json, re, datetime as dt, statistics as st, os

AGORA = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) - dt.timedelta(hours=3)          # hora de Brasília
d = json.load(open('data.json', encoding='utf-8'))
c2 = json.load(open('canal2.json', encoding='utf-8'))
meta = json.load(open('fila-meta.json', encoding='utf-8'))
bloq = set(c2.get('bloqueados', []))
# Instagram 2 e TikTok 2 andam juntos: um corte conta como já usado quando saiu no Instagram 2
ja = {p['corte'] for p in c2.get('postados', []) if p.get('rede') in ('Instagram', 'TikTok')}
ja_yt = {p['corte'] for p in c2.get('postados', []) if p.get('rede') == 'YouTube'} | {a['corte'] for a in c2.get('agendados_yt', [])}
hoje = AGORA.strftime('%Y-%m-%d')
forcado = next((a['corte'] for a in c2.get('agendados_yt', []) if a['quando'][:10] == hoje), None)
REDES = ['Instagram', 'TikTok', 'YouTube']

def cid(p):
    m = re.search(r'thumbs/(?:capa-)?([^./]+)\.jpg', p.get('capa') or '')
    return m.group(1) if m else None

posts = []
for p in d.get('feed', []):
    k = cid(p)
    if not k or not re.match(r'^[CDV]\d+$', k): continue          # longos (L) e testes ficam de fora dos shorts
    q = dt.datetime.strptime(p['quando'][:16], '%Y-%m-%d %H:%M')
    eng = (p.get('curtidas') or 0) + 2 * (p.get('comentarios') or 0) + 3 * (p.get('compart') or 0) + 3 * (p.get('salvos') or 0)
    posts.append(dict(corte=k, rede=p['rede'], quando=q, semana=q.isocalendar()[:2], views=p.get('views') or 0, eng=eng))

# medianas por rede e semana
med = {}
for r in REDES:
    for s in {x['semana'] for x in posts}:
        g = [x for x in posts if x['rede'] == r and x['semana'] == s]
        if g:
            med[(r, s)] = (max(1, st.median([x['views'] for x in g])), max(0.5, st.median([x['eng'] for x in g])))

nota = {}
for k in {x['corte'] for x in posts}:
    g = [x for x in posts if x['corte'] == k]
    primeiro = min(x['quando'] for x in g)
    partes = []
    for x in g:
        mv, me = med[(x['rede'], x['semana'])]
        partes.append(0.7 * x['views'] / mv + 0.3 * x['eng'] / me)
    nota[k] = dict(corte=k, nota=round(sum(partes) / len(partes), 2), views=sum(x['views'] for x in g),
                   redes={x['rede']: x['views'] for x in g}, no_ar=primeiro.strftime('%Y-%m-%d %H:%M'),
                   semana='%d-S%02d' % primeiro.isocalendar()[:2], horas=round((AGORA - primeiro).total_seconds() / 3600),
                   titulo=(meta.get(k) or {}).get('titulo', k))

def pronto(k):
    return os.path.exists('videos/web/%s.mp4' % k)

elegiveis = [n for n in nota.values() if n['horas'] >= 48 and n['corte'] not in bloq and pronto(n['corte'])]
gaveta = sorted([n for n in elegiveis if n['nota'] >= 1.0 and n['corte'] not in ja], key=lambda n: -n['nota'])
reserva = sorted([n for n in elegiveis if 0.8 <= n['nota'] < 1.0 and n['corte'] not in ja], key=lambda n: -n['nota'])

# longo da semana
longo = None
try:
    L = json.load(open('yt-longo.json', encoding='utf-8')).get('videos', [])
    jal = {p['corte'] for p in c2.get('longos_postados', [])}
    cand = [v for v in L if v.get('video_id') and v.get('quando') and v['id'] not in jal
            and AGORA - dt.datetime.strptime(v['quando'][:16], '%Y-%m-%d %H:%M') <= dt.timedelta(days=7)]
    if cand:
        b = max(cand, key=lambda v: v.get('views') or 0)
        longo = dict(id=b['id'], titulo=b['titulo'], views=b.get('views'), arquivo=b.get('arquivo'), thumb=b.get('thumb'))
except Exception as e:
    longo = None

c2['notas'] = sorted(nota.values(), key=lambda n: -n['nota'])
c2['gaveta'] = [n['corte'] for n in gaveta]
c2['reserva'] = [n['corte'] for n in reserva]
top = (gaveta or reserva)[0]['corte'] if (gaveta or reserva) else None
# se hoje já tem corte agendado no YouTube 2, o Instagram 2 e o TikTok 2 postam o MESMO corte
c2['proximo'] = forcado if forcado and forcado not in ja else top
c2['proximo_yt'] = None if (forcado or c2['proximo'] in ja_yt) else c2['proximo']   # None = YouTube 2 já tem post hoje ou já tem esse corte
c2['longo_da_semana'] = longo
c2['calculado'] = AGORA.strftime('%Y-%m-%d %H:%M')
json.dump(c2, open('canal2.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('proximo:', c2['proximo'], '| yt:', c2['proximo_yt'], '| gaveta:', len(gaveta), c2['gaveta'][:12], '| reserva:', len(reserva), '| longo:', longo and longo['id'])
