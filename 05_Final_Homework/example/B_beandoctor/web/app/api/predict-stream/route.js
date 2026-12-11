// โหมด GPU แบบ streaming: เรียก vLLM (ผ่าน NGINX) ด้วย stream:true + logprobs
// แล้วส่งต่อให้เบราว์เซอร์เป็น SSE ทีละ token ตามที่โมเดลสร้างจริง (ไม่หน่วงหรือแต่งเวลาเพิ่ม)
export const dynamic = 'force-dynamic';
export const runtime = 'nodejs';

const MAX_BYTES = 5 * 1024 * 1024;
const SYSTEM_PROMPT = 'คุณคือผู้เชี่ยวชาญวินิจฉัยโรคใบถั่วของสหกรณ์ ตอบเป็น JSON 1 ก้อนเท่านั้น ห้ามมีข้อความอื่น รูปแบบ: {"label":"angular_leaf_spot|bean_rust|healthy","advice_th":"คำแนะนำสั้นภาษาไทย 20-200 ตัวอักษร"}';
const USER_TEXT = 'วินิจฉัยภาพใบถั่วนี้และตอบเป็น JSON ที่มีคีย์ label และ advice_th เท่านั้น';
const UPSTREAM_GPU = { '127.0.0.1:8001': 0, '127.0.0.1:8002': 1 };

function labelLogprobs(text, toks) {
  const m = /"label"\s*:\s*"([^"]*)"/.exec(text);
  if (!m) return [];
  const start = m.index + m[0].length - 1 - m[1].length;
  const end = start + m[1].length;
  const out = [];
  let pos = 0;
  for (const t of toks) {
    const a = pos, b = pos + t.token.length;
    pos = b;
    if (b > start && a < end) out.push({ token: t.token, logprob: t.logprob });
  }
  return out;
}

export async function POST(req) {
  if (process.env.AI_MODE !== 'gpu') return Response.json({ error: 'predict-stream ใช้ได้เฉพาะ AI_MODE=gpu' }, { status: 404 });
  const form = await req.formData();
  const file = form.get('image');
  if (!file || typeof file === 'string') return Response.json({ error: 'ไม่พบไฟล์ภาพ' }, { status: 400 });
  const okType = /\.(jpe?g|png)$/i.test(file.name || '') && (!file.type || ['image/jpeg', 'image/png'].includes(file.type));
  if (!okType) return Response.json({ error: 'รับเฉพาะ JPG หรือ PNG' }, { status: 415 });
  if (file.size > MAX_BYTES) return Response.json({ error: 'ไฟล์เกิน 5 MB' }, { status: 413 });

  const base = (process.env.AI_BASE_URL || 'http://127.0.0.1:18081').replace(/\/$/, '');
  const mime = /\.png$/i.test(file.name || '') ? 'image/png' : 'image/jpeg';
  const b64 = Buffer.from(await file.arrayBuffer()).toString('base64');
  const body = {
    model: process.env.AI_MODEL || 'beandoctor-vlm',
    temperature: 0,
    max_tokens: 256,
    stream: true,
    stream_options: { include_usage: true },
    logprobs: true,
    top_logprobs: 1,
    messages: [
      { role: 'system', content: SYSTEM_PROMPT },
      { role: 'user', content: [
        { type: 'image_url', image_url: { url: `data:${mime};base64,${b64}` } },
        { type: 'text', text: USER_TEXT },
      ] },
    ],
  };

  const enc = new TextEncoder();
  const stream = new ReadableStream({
    async start(ctrl) {
      const send = (event, data) => ctrl.enqueue(enc.encode(`event: ${event}\ndata: ${JSON.stringify(data)}\n\n`));
      const t0 = Date.now();
      let r;
      try {
        r = await fetch(`${base}/v1/chat/completions`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${process.env.AI_API_KEY || ''}` },
          body: JSON.stringify(body),
          signal: AbortSignal.timeout(60000),
        });
      } catch {
        send('error', { error: 'เชื่อมต่อ GPU ไม่ได้' });
        return ctrl.close();
      }
      const upstream = r.headers.get('x-upstream') || '';
      const meta = {
        mode: 'gpu', stream: true, model: body.model, upstream,
        gpu: UPSTREAM_GPU[upstream] ?? null, port: upstream.split(':').pop(),
        request_id: r.headers.get('x-request-id') || '',
      };
      send('meta', meta);
      if (!r.ok || !r.body) {
        send('error', { error: `GPU ตอบ HTTP ${r.status}`, meta });
        return ctrl.close();
      }
      const dec = new TextDecoder();
      let buf = '', text = '', toks = [], usage = null, tFirst = 0, tLast = 0;
      try {
        for await (const chunk of r.body) {
          buf += dec.decode(chunk, { stream: true });
          let i;
          while ((i = buf.indexOf('\n\n')) >= 0) {
            const ev = buf.slice(0, i);
            buf = buf.slice(i + 2);
            const line = ev.split('\n').find((l) => l.startsWith('data:'));
            if (!line) continue;
            const data = line.slice(5).trim();
            if (data === '[DONE]') continue;
            const j = JSON.parse(data);
            if (j.usage) usage = j.usage;
            const c = j.choices?.[0];
            if (!c) continue;
            const lp = c.logprobs?.content || [];
            const delta = c.delta?.content || '';
            if (!delta) continue;
            const now = Date.now();
            if (!tFirst) tFirst = now;
            tLast = now;
            // ส่งทีละ token ของโมเดล (ถ้า chunk เดียวมีหลาย token ก็แยกตาม logprobs)
            const parts = lp.length ? lp.map((t) => t.token) : [delta];
            parts.forEach((p, k) => send('token', { t: p, ms: now - t0, i: toks.length + k }));
            toks.push(...(lp.length ? lp : [{ token: delta, logprob: 0 }]));
            text += delta;
          }
        }
      } catch (e) {
        send('error', { error: 'stream ขาดระหว่างทาง', meta });
        return ctrl.close();
      }
      const n = usage?.completion_tokens ?? toks.length;
      const genMs = tLast - tFirst;
      send('done', {
        raw: { text, logprobs: labelLogprobs(text, toks), completion_tokens: n },
        meta: {
          ...meta,
          ms: Date.now() - t0,
          ttft_ms: tFirst ? tFirst - t0 : null,
          gen_ms: genMs,
          tokens: n,
          tok_s: genMs > 0 ? Math.round(((n - 1) / genMs) * 1000 * 10) / 10 : null,
        },
      });
      ctrl.close();
    },
  });
  return new Response(stream, {
    headers: {
      'Content-Type': 'text/event-stream; charset=utf-8',
      'Cache-Control': 'no-cache, no-transform',
      'X-Accel-Buffering': 'no',
      Connection: 'keep-alive',
    },
  });
}
