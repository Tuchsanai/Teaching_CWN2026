// AI จำลองตาม spec/B_beandoctor.md หัวข้อ 4 (AI_MODE=mock) + ตรวจ G2 (JPG/PNG ≤ 5 MB)
const MAP = { als: 'angular_leaf_spot', rust: 'bean_rust', ok: 'healthy' };
const MAX_BYTES = 5 * 1024 * 1024;
const fail2Count = new Map();

// โหมด GPU (AI_MODE=gpu): เรียก vLLM ผ่าน NGINX แบบ OpenAI chat completions (prompt ตาม hw/results/train/prompt.md)
const SYSTEM_PROMPT = 'คุณคือผู้เชี่ยวชาญวินิจฉัยโรคใบถั่วของสหกรณ์ ตอบเป็น JSON 1 ก้อนเท่านั้น ห้ามมีข้อความอื่น รูปแบบ: {"label":"angular_leaf_spot|bean_rust|healthy","advice_th":"คำแนะนำสั้นภาษาไทย 20-200 ตัวอักษร"}';
const USER_TEXT = 'วินิจฉัยภาพใบถั่วนี้และตอบเป็น JSON ที่มีคีย์ label และ advice_th เท่านั้น';
const UPSTREAM_GPU = { '127.0.0.1:8001': 0, '127.0.0.1:8002': 1 };

// เก็บเฉพาะ token ที่ครอบช่วงค่าของ label เพื่อคิด conf_pct (เหมือน eval_val.py)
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

async function predictGpu(file) {
  const base = (process.env.AI_BASE_URL || 'http://127.0.0.1:18081').replace(/\/$/, '');
  const mime = /\.png$/i.test(file.name || '') ? 'image/png' : 'image/jpeg';
  const b64 = Buffer.from(await file.arrayBuffer()).toString('base64');
  const body = {
    model: process.env.AI_MODEL || 'beandoctor-vlm',
    temperature: 0,
    max_tokens: 128,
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
  const t0 = Date.now();
  let r;
  try {
    r = await fetch(`${base}/v1/chat/completions`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${process.env.AI_API_KEY || ''}` },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(60000),
    });
  } catch (e) {
    return Response.json({ error: 'เชื่อมต่อ GPU ไม่ได้' }, { status: 502 });
  }
  const ms = Date.now() - t0;
  const upstream = r.headers.get('x-upstream') || '';
  const requestId = r.headers.get('x-request-id') || '';
  if (!r.ok) return Response.json({ error: `GPU ตอบ HTTP ${r.status}`, upstream, request_id: requestId, ms }, { status: 502 });
  const j = await r.json();
  const c = j.choices?.[0] || {};
  const text = c.message?.content || '';
  const toks = c.logprobs?.content || [];
  const port = upstream.split(':').pop();
  const gpu = UPSTREAM_GPU[upstream];
  return Response.json({
    raw: { text, logprobs: labelLogprobs(text, toks), completion_tokens: j.usage?.completion_tokens ?? toks.length },
    meta: { mode: 'gpu', model: body.model, upstream, gpu: gpu ?? null, port, request_id: requestId, ms },
  });
}

export async function POST(req) {
  const form = await req.formData();
  const file = form.get('image');
  if (!file || typeof file === 'string') return Response.json({ error: 'ไม่พบไฟล์ภาพ' }, { status: 400 });
  const okType = /\.(jpe?g|png)$/i.test(file.name || '') && (!file.type || ['image/jpeg', 'image/png'].includes(file.type));
  if (!okType) return Response.json({ error: 'รับเฉพาะ JPG หรือ PNG' }, { status: 415 });
  if (file.size > MAX_BYTES) return Response.json({ error: 'ไฟล์เกิน 5 MB' }, { status: 413 });
  if (process.env.AI_MODE === 'gpu') return predictGpu(file);
  const lower = (file.name || '').toLowerCase();
  if (lower.includes('poison')) return new Response('poison', { status: 500 });
  if (lower.includes('fail2')) {
    const n = (fail2Count.get(lower) || 0) + 1;
    fail2Count.set(lower, n);
    if (n <= 2) return new Response('fail2', { status: 500 });
  }
  const name = lower.replace(/\.[^.]*$/, '');
  if (name === 'badjson' || name.startsWith('badjson_')) return Response.json({ raw: { text: '{"label":"healthy"', logprobs: [], completion_tokens: 5 } });
  if (name === 'badlabel' || name.startsWith('badlabel_')) return Response.json({ raw: { text: '{"label":"other","advice_th":"คำแนะนำจำลอง other"}', logprobs: [{ token: 'other', logprob: 0 }], completion_tokens: 12 } });
  let label = 'healthy', conf = 90, len = null;
  const m = name.match(/^(als|rust|ok)([0-9]{1,3})(?:_len([0-9]+))?(?:_.*)?$/);
  if (m && Number(m[2]) <= 100) { label = MAP[m[1]]; conf = Number(m[2]); len = m[3] != null ? Number(m[3]) : null; }
  const advice = len == null ? `คำแนะนำจำลอง ${label}` : ' ' + 'ก'.repeat(len) + ' ';
  const lp0 = conf < 100 ? Math.log((conf + 0.5) / 100) : 0.0;
  // token แรกของ label ใช้ ln((conf+0.5)/100) ส่วน token ที่เหลือ 0.0
  const parts = label.split('_');
  const logprobs = parts.map((p, i) => ({ token: i === 0 ? p : '_' + p, logprob: i === 0 ? lp0 : 0.0 }));
  const text = JSON.stringify({ label, advice_th: advice });
  return Response.json({ raw: { text, logprobs, completion_tokens: logprobs.length + 8 } });
}
