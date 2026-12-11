// Mock AI ตาม spec/A_sitefleet.md หัวข้อ 4 (AI_MODE=mock) + G2 + R1–R4 (หัวข้อ 5)
const MAX_BYTES = 5 * 1024 * 1024;

// อ่านขนาดภาพจริงจาก header ของ PNG/JPEG
function imageInfo(buf) {
  if (buf.length > 24 && buf[0] === 0x89 && buf[1] === 0x50 && buf[2] === 0x4e && buf[3] === 0x47) {
    return { type: 'png', width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
  }
  if (buf.length > 4 && buf[0] === 0xff && buf[1] === 0xd8) {
    let i = 2;
    while (i + 9 < buf.length) {
      if (buf[i] !== 0xff) { i++; continue; }
      const marker = buf[i + 1];
      if (marker === 0xd8 || marker === 0x01 || (marker >= 0xd0 && marker <= 0xd7)) { i += 2; continue; }
      const len = buf.readUInt16BE(i + 2);
      if (marker >= 0xc0 && marker <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(marker)) {
        return { type: 'jpeg', height: buf.readUInt16BE(i + 5), width: buf.readUInt16BE(i + 7) };
      }
      i += 2 + len;
    }
    return { type: 'jpeg', width: 0, height: 0 };
  }
  return null;
}

export function evaluate(a, shortSide) {
  const T = a.excavator + a.dump_truck + a.wheel_loader;
  const L = a.excavator + a.wheel_loader;
  if (shortSide < 320) return 'INVALID'; // R4
  const rank = ['OK', 'WARN', 'ALERT'];
  let s = T <= 2 ? 0 : T === 3 ? 1 : 2; // R1
  if (L === 0 && a.dump_truck === 1) s = Math.max(s, 1); // R2
  if (L === 0 && a.dump_truck >= 2) s = 2; // R2
  if (T === 0) s = Math.max(s, 1); // R3
  return rank[s]; // G7
}

export async function POST(req) {
  const form = await req.formData();
  const file = form.get('image');
  if (!file || typeof file === 'string') return Response.json({ error: 'ไม่พบไฟล์ภาพ' }, { status: 400 });
  if (!/\.(jpe?g|png)$/i.test(file.name)) {
    return Response.json({ error: 'รับเฉพาะไฟล์ JPG หรือ PNG (G2)' }, { status: 415 });
  }
  if (file.size > MAX_BYTES) {
    return Response.json({ error: 'ไฟล์ใหญ่เกิน 5 MB (G2)' }, { status: 413 });
  }
  const buf = Buffer.from(await file.arrayBuffer());
  const info = imageInfo(buf);
  if (!info) return Response.json({ error: 'เนื้อไฟล์ไม่ใช่ภาพ JPG/PNG (G2)' }, { status: 415 });

  const base = file.name.split(/[\\/]/).pop().replace(/\.[^.]*$/, '');
  const m = base.match(/^e([0-9]+)_d([0-9]+)_w([0-9]+)/);
  let [e, d, w] = [1, 1, 0];
  if (m) {
    const v = m.slice(1).map(Number);
    if (v.every((x) => x <= 999)) [e, d, w] = v;
  }
  const answer = { excavator: e, dump_truck: d, wheel_loader: w };
  const shortSide = Math.min(info.width, info.height);
  return Response.json({ ...answer, width: info.width, height: info.height, status: evaluate(answer, shortSide) });
}
