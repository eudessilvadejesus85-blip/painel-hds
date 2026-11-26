// Painel dos HDs — serviço ao vivo (Cloudflare Worker + Durable Object)
// POST /atualizar  (Authorization: Bearer <AGENTE_TOKEN>)  -> cada máquina manda seus HDs
// GET  /status                                             -> o painel lê tudo
const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'content-type,authorization',
  'Access-Control-Allow-Methods': 'GET,POST,OPTIONS',
};
const txt = (v, n) => String(v ?? '').slice(0, n);
const num = v => (Number.isFinite(+v) && +v >= 0 ? Math.round(+v) : 0);

function limpar(d) {
  const hds = Array.isArray(d.hds) ? d.hds.slice(0, 40) : [];
  return {
    maquina: txt(d.maquina, 60),
    sistema: txt(d.sistema, 20),
    copias: num(d.copias),
    hds: hds.map(h => ({
      nome: txt(h.nome, 80),
      totalKB: num(h.totalKB),
      usadoKB: num(h.usadoKB),
      livreKB: num(h.livreKB),
      fs: txt(h.fs, 20),
      interno: !!h.interno,
    })),
  };
}

export class Painel {
  constructor(state) { this.state = state; }
  async fetch(req) {
    if (req.method === 'POST') {
      let d;
      try { d = limpar(await req.json()); } catch { return new Response('json inválido', { status: 400 }); }
      if (!d.maquina) return new Response('falta maquina', { status: 400 });
      d.recebido = Date.now();
      await this.state.storage.put('m:' + d.maquina, d);
      return new Response('ok');
    }
    const todas = await this.state.storage.list({ prefix: 'm:' });
    return Response.json({ agora: Date.now(), maquinas: [...todas.values()] });
  }
}

export default {
  async fetch(req, env) {
    if (req.method === 'OPTIONS') return new Response(null, { headers: CORS });
    const url = new URL(req.url);
    const painel = env.PAINEL.get(env.PAINEL.idFromName('principal'));

    if (url.pathname === '/atualizar' && req.method === 'POST') {
      if (!env.AGENTE_TOKEN || req.headers.get('authorization') !== 'Bearer ' + env.AGENTE_TOKEN)
        return new Response('não autorizado', { status: 401, headers: CORS });
      const corpo = await req.text();
      if (corpo.length > 100000) return new Response('grande demais', { status: 413, headers: CORS });
      const r = await painel.fetch('https://painel/', { method: 'POST', body: corpo });
      return new Response(await r.text(), { status: r.status, headers: CORS });
    }
    if (url.pathname === '/status') {
      const r = await painel.fetch('https://painel/');
      return new Response(r.body, { headers: { ...CORS, 'content-type': 'application/json', 'cache-control': 'no-store' } });
    }
    return new Response('painel-hds no ar', { headers: CORS });
  },
};
