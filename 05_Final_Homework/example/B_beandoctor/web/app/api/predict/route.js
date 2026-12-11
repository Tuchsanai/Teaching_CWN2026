// AI จำลองตาม spec/B_beandoctor.md หัวข้อ 4 (AI_MODE=mock) + ตรวจ G2 (JPG/PNG ≤ 5 MB)
const MAP = { als: 'angular_leaf_spot', rust: 'bean_rust', ok: 'healthy' };
const MAX_BYTES = 5 * 1024 * 1024;
const fail2Count = new Map();
export async function POST(req) {
  const form = await req.formData();
  const file = form.get('image');
  if (!file || typeof file === 'string') return Response.json({ error: 'ไม่พบไฟล์ภาพ' }, { status: 400 });
  const okType = /\.(jpe?g|png)$/i.test(file.name || '') && (!file.type || ['image/jpeg', 'image/png'].includes(file.type));
  if (!okType) return Response.json({ error: 'รับเฉพาะ JPG หรือ PNG' }, { status: 415 });
  if (file.size > MAX_BYTES) return Response.json({ error: 'ไฟล์เกิน 5 MB' }, { status: 413 });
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
