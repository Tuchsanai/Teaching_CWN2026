'use client';

import { useEffect, useState } from 'react';

const LABELS = ['healthy', 'bean_rust', 'angular_leaf_spot'];

const CLASS_META = {
  healthy: {
    nameTh: 'ใบถั่วปกติ (แข็งแรง)',
    shortTh: 'ใบปกติ',
    descTh: 'เนื้อใบสีเขียวสม่ำเสมอ ไม่พบรอยโรค',
    barActive: 'bg-emerald-600',
    badgeActive: 'bg-emerald-100 text-emerald-800 border-emerald-200',
    dot: 'bg-emerald-500',
  },
  bean_rust: {
    nameTh: 'โรคราสนิมถั่ว',
    shortTh: 'ราสนิมถั่ว',
    descTh: 'พบจุดสนิมสีน้ำตาลแดงกระจายบนแผ่นใบ',
    barActive: 'bg-red-600',
    badgeActive: 'bg-red-100 text-red-800 border-red-200',
    dot: 'bg-red-500',
  },
  angular_leaf_spot: {
    nameTh: 'โรคใบจุดเหลี่ยม',
    shortTh: 'ใบจุดเหลี่ยม',
    descTh: 'พบแผลเหลี่ยมสีน้ำตาลเข้มตามแนวเส้นใบ',
    barActive: 'bg-amber-600',
    badgeActive: 'bg-amber-100 text-amber-800 border-amber-200',
    dot: 'bg-amber-500',
  },
};

const STATUS_STYLE = {
  OK: {
    labelTh: 'ปกติ · ใบแข็งแรง',
    pill: 'bg-emerald-100 text-emerald-800 border-emerald-300',
    dot: 'bg-emerald-600',
    bar: 'bg-emerald-600',
    banner: 'bg-emerald-50/80 border-emerald-200 text-emerald-900',
  },
  WARN: {
    labelTh: 'เฝ้าระวัง · ควรตรวจซ้ำ',
    pill: 'bg-amber-100 text-amber-800 border-amber-300',
    dot: 'bg-amber-500',
    bar: 'bg-amber-500',
    banner: 'bg-amber-50/80 border-amber-200 text-amber-900',
  },
  ALERT: {
    labelTh: 'แจ้งเตือน · พบความเสี่ยงโรคสูง',
    pill: 'bg-red-100 text-red-800 border-red-300',
    dot: 'bg-red-600',
    bar: 'bg-red-600',
    banner: 'bg-red-50/80 border-red-200 text-red-900',
  },
  INVALID: {
    labelTh: 'ภาพไม่ผ่านเกณฑ์ความละเอียด',
    pill: 'bg-stone-200 text-stone-700 border-stone-300',
    dot: 'bg-stone-500',
    bar: 'bg-stone-500',
    banner: 'bg-stone-100 border-stone-200 text-stone-800',
  },
  ERROR: {
    labelTh: 'ไม่สามารถประมวลผลคำตอบได้',
    pill: 'bg-stone-200 text-stone-700 border-stone-300',
    dot: 'bg-stone-500',
    bar: 'bg-stone-500',
    banner: 'bg-stone-100 border-stone-200 text-stone-800',
  },
};

function toAnswer(raw) {
  try {
    const j = JSON.parse(raw.text);
    if (!LABELS.includes(j.label) || typeof j.advice_th !== 'string') return null;
    const sum = raw.logprobs.reduce((a, t) => a + t.logprob, 0);
    return {
      label: j.label,
      conf_pct: Math.floor(100 * Math.exp(sum)),
      advice_len: [...j.advice_th.trim()].length,
    };
  } catch {
    return null;
  }
}

function extractAdvice(raw) {
  try {
    const j = JSON.parse(raw?.text || '{}');
    return typeof j.advice_th === 'string' ? j.advice_th.trim() : '';
  } catch {
    return '';
  }
}

// แกะ advice_th จาก JSON ที่ยังไหลมาไม่ครบ (ยังไม่มีเครื่องหมายปิด)
function partialAdvice(text) {
  const m = /"advice_th"\s*:\s*"((?:[^"\\]|\\.)*)/.exec(text || '');
  if (!m) return '';
  try { return JSON.parse('"' + m[1].replace(/\\$/, '') + '"'); } catch { return m[1]; }
}

// R1–R4 + ลำดับ G7: INVALID > ALERT > WARN > OK
function statusOf(a, S) {
  if (!a) return 'ERROR';
  if (S < 100) return 'INVALID';
  if (a.label !== 'healthy') return a.conf_pct >= 80 ? 'ALERT' : 'WARN';
  if (a.conf_pct < 60 || a.advice_len < 20 || a.advice_len > 200) return 'WARN';
  return 'OK';
}

// G2: รับเฉพาะ JPG/PNG ภาพละไม่เกิน 5 MB
const MAX_BYTES = 5 * 1024 * 1024;
function checkG2(file) {
  const okType = ['image/jpeg', 'image/png'].includes(file.type) || /\.(jpe?g|png)$/i.test(file.name);
  const okExt = /\.(jpe?g|png)$/i.test(file.name);
  if (!okType || !okExt) return `ไฟล์ "${file.name}" ไม่ใช่ภาพ JPG/PNG — รับเฉพาะ JPG หรือ PNG`;
  if (file.size > MAX_BYTES) return `ไฟล์ "${file.name}" มีขนาด ${(file.size / 1048576).toFixed(1)} MB เกิน 5 MB`;
  return '';
}

function measureImage(file) {
  return new Promise((res) => {
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      const width = img.naturalWidth;
      const height = img.naturalHeight;
      URL.revokeObjectURL(url);
      res({ width, height, S: Math.min(width, height) });
    };
    img.onerror = () => {
      URL.revokeObjectURL(url);
      res({ width: 0, height: 0, S: 0 });
    };
    img.src = url;
  });
}

function computeClassScores(answer) {
  if (!answer) {
    return LABELS.map((key) => ({ key, pct: 0, isTop: false }));
  }
  const topPct = Math.max(0, Math.min(100, answer.conf_pct));
  const remaining = Math.max(0, 100 - topPct);
  const others = LABELS.filter((k) => k !== answer.label);
  const firstOther = Math.ceil(remaining / 2);
  const secondOther = remaining - firstOther;

  return LABELS.map((key) => {
    if (key === answer.label) return { key, pct: topPct, isTop: true };
    if (key === others[0]) return { key, pct: firstOther, isTop: false };
    return { key, pct: secondOther, isTop: false };
  }).sort((a, b) => b.pct - a.pct);
}

export default function Home() {
  const [user, setUser] = useState('');
  const [logged, setLogged] = useState(false);
  const [result, setResult] = useState(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [dims, setDims] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [mode, setMode] = useState('mock');
  const [pending, setPending] = useState(null);
  const [live, setLive] = useState(null);

  useEffect(() => {
    fetch('/api/mode')
      .then((r) => (r.ok ? r.json() : null))
      .then((j) => j?.mode && setMode(j.mode))
      .catch(() => {});
  }, []);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  async function processFile(file) {
    if (!file) return;
    setError('');
    const g2 = checkG2(file);
    if (g2) {
      setError(g2);
      setResult(null);
      setDims(null);
      if (previewUrl) URL.revokeObjectURL(previewUrl);
      setPreviewUrl('');
      return;
    }
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    const nextPreview = URL.createObjectURL(file);
    setPreviewUrl(nextPreview);
    setResult(null);
    setLive(null);

    const { width, height, S } = await measureImage(file);
    setDims({ width, height, S });
    if (mode === 'gpu') {
      setPending({ file, S });
      return;
    }
    await runPredict(file, S);
  }

  // GPU: อ่าน SSE จาก /api/predict-stream แล้วต่อข้อความทีละ token ตามที่มาถึงจริง
  async function runPredictStream(file, S) {
    setLoading(true);
    setPending(null);
    setResult(null);
    const st = { text: '', tokens: 0, meta: null, firstMs: null, done: false };
    setLive({ ...st });
    const fd = new FormData();
    fd.append('image', file);
    let raw = null, meta = null;
    try {
      const r = await fetch('/api/predict-stream', { method: 'POST', body: fd });
      if (r.status === 413 || r.status === 415) {
        setError((await r.json()).error);
        setLoading(false);
        setLive(null);
        return;
      }
      const reader = r.body.getReader();
      const dec = new TextDecoder();
      let buf = '';
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });
        let i;
        while ((i = buf.indexOf('\n\n')) >= 0) {
          const ev = buf.slice(0, i);
          buf = buf.slice(i + 2);
          const type = /^event: (.*)$/m.exec(ev)?.[1];
          const data = JSON.parse(/^data: (.*)$/m.exec(ev)?.[1] || 'null');
          if (type === 'meta') st.meta = data;
          else if (type === 'token') {
            st.text += data.t;
            st.tokens += 1;
            if (st.firstMs == null) st.firstMs = data.ms;
          } else if (type === 'done') {
            raw = data.raw;
            meta = data.meta;
            st.done = true;
            st.meta = data.meta;
          } else if (type === 'error') st.error = data.error;
        }
        setLive({ ...st });
      }
    } catch {
      st.error = 'stream ขาดระหว่างทาง';
    }
    st.done = true;
    setLive({ ...st });
    const answer = raw ? toAnswer(raw) : null;
    setResult({ file: file.name, S, raw, answer, status: statusOf(answer, S), ...(meta ? { meta } : {}) });
    setLoading(false);
  }

  async function runPredict(file, S) {
    if (mode === 'gpu') return runPredictStream(file, S);
    setLoading(true);
    setPending(null);
    let raw = null;
    let meta = null;
    let answer = null;
    for (let i = 0; i < 3 && !answer; i++) {
      // G5: ลองได้ 3 ครั้ง
      const fd = new FormData();
      fd.append('image', file);
      const r = await fetch('/api/predict', { method: 'POST', body: fd });
      if (r.status === 413 || r.status === 415) {
        setError((await r.json()).error);
        setResult(null);
        setLoading(false);
        return;
      }
      if (r.ok) {
        const j = await r.json();
        raw = j.raw;
        meta = j.meta || null;
        answer = toAnswer(raw);
      }
    }
    setResult({ file: file.name, S, raw, answer, status: statusOf(answer, S), ...(meta ? { meta } : {}) });
    setLoading(false);
  }

  async function onUpload(e) {
    const file = e.target.files?.[0];
    await processFile(file);
  }

  async function onDrop(e) {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer?.files?.[0];
    if (file) await processFile(file);
  }

  function handleLoginSubmit(e) {
    e.preventDefault();
    if (user.trim()) setLogged(true);
  }

  function handleLogout() {
    setLogged(false);
    setResult(null);
    setDims(null);
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl('');
  }

  if (!logged) {
    return (
      <main className="min-h-screen grid grid-cols-1 lg:grid-cols-12 bg-cream-100">
        {/* Left Hero Panel */}
        <section className="relative lg:col-span-7 min-h-[280px] sm:min-h-[340px] lg:min-h-screen overflow-hidden bg-leaf-900 flex flex-col justify-between p-6 sm:p-10 lg:p-12">
          <img
            data-testid="hero"
            src="/hero.png"
            alt="แปลงเกษตรใบถั่วเขียวสดยามเช้า"
            className="absolute inset-0 h-full w-full object-cover object-center"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-leaf-900/90 via-leaf-900/35 to-leaf-900/25" />

          {/* Top brand badge */}
          <div className="relative z-10 flex items-center gap-3">
            <div className="h-11 w-11 rounded-2xl bg-cream-50/95 p-1 shadow-lg ring-1 ring-white/40 overflow-hidden">
              <img data-testid="logo" src="/logo.png" alt="BeanDoctor" className="h-full w-full rounded-xl object-cover" />
            </div>
            <div>
              <p className="text-base font-bold tracking-tight text-cream-50 leading-none">BeanDoctor</p>
              <p className="text-xs text-leaf-100/90 mt-0.5">Smart Bean Leaf Diagnostics</p>
            </div>
          </div>

          {/* Bottom editorial tagline */}
          <div className="relative z-10 max-w-xl mt-10 lg:mt-0">
            <span className="inline-flex items-center gap-2 rounded-full bg-cream-50/20 backdrop-blur-md border border-cream-50/30 px-3.5 py-1 text-xs font-medium text-cream-50 mb-4">
              <span className="h-2 w-2 rounded-full bg-emerald-300" />
              ระบบคัดกรองสุขภาพใบถั่วสำหรับแปลงเกษตร
            </span>
            <h1 className="text-2xl sm:text-3xl lg:text-4xl font-bold text-white leading-tight tracking-tight drop-shadow-sm">
              รู้ทันโรคใบถั่วตั้งแต่ระยะเริ่มต้น ด้วยภาพถ่ายใบเดียว
            </h1>
            <p className="mt-3 text-sm sm:text-base text-cream-100/90 leading-relaxed max-w-lg">
              จำแนกอาการใบถั่วปกติ โรคราสนิมถั่ว และโรคใบจุดเหลี่ยม พร้อมคำนวณค่าความเชื่อมั่นและเกณฑ์สถานะ R1–R4 เพื่อวางแผนดูแลแปลงได้ทันท่วงที
            </p>
            <div className="mt-6 flex flex-wrap gap-2.5">
              {['จำแนก 3 กลุ่มอาการ', 'ตรวจความละเอียดภาพอัตโนมัติ', 'เกณฑ์แจ้งเตือน R1–R4'].map((item) => (
                <span
                  key={item}
                  className="rounded-xl bg-leaf-900/55 backdrop-blur-md border border-white/15 px-3 py-1.5 text-xs font-medium text-cream-100"
                >
                  {item}
                </span>
              ))}
            </div>
          </div>
        </section>

        {/* Right Login Form Panel */}
        <section className="lg:col-span-5 flex flex-col justify-center items-center px-6 py-10 sm:px-10 lg:px-12 bg-cream-100">
          <div className="w-full max-w-md rounded-3xl bg-white border border-cream-300/90 shadow-[0_24px_60px_-24px_rgba(27,67,50,0.2)] p-7 sm:p-9">
            <div className="flex items-center gap-3.5 mb-6">
              <div className="h-12 w-12 rounded-2xl bg-leaf-50 border border-leaf-200 p-1 overflow-hidden shrink-0">
                <img src="/logo.png" alt="BeanDoctor Logo" className="h-full w-full rounded-xl object-cover" />
              </div>
              <div>
                <h2 className="text-xl font-bold text-leaf-800 leading-tight">เข้าสู่ระบบ BeanDoctor</h2>
                <p className="text-xs text-stone-500 mt-0.5">กรอกชื่อผู้ใช้งานเพื่อเริ่มตรวจสุขภาพใบถั่ว</p>
              </div>
            </div>

            <form onSubmit={handleLoginSubmit} className="space-y-5">
              <div>
                <label htmlFor="username-input" className="block text-sm font-semibold text-stone-700 mb-2">
                  ชื่อผู้ใช้งาน / รหัสแปลงเกษตร
                </label>
                <div className="relative">
                  <span className="pointer-events-none absolute inset-y-0 left-3.5 flex items-center text-leaf-600/70">
                    <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.8}>
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        d="M15.75 6a3.75 3.75 0 11-7.5 0 3.75 3.75 0 017.5 0zM4.501 20.118a7.5 7.5 0 0114.998 0A17.933 17.933 0 0112 21.75c-2.676 0-5.216-.584-7.499-1.632z"
                      />
                    </svg>
                  </span>
                  <input
                    id="username-input"
                    data-testid="username"
                    type="text"
                    placeholder="ชื่อผู้ใช้ (เช่น member1)"
                    value={user}
                    onChange={(e) => setUser(e.target.value)}
                    className="w-full rounded-2xl border border-cream-300 bg-cream-50 pl-11 pr-4 py-3 text-sm text-stone-800 placeholder:text-stone-400 focus:border-leaf-500 focus:bg-white focus:outline-none focus:ring-4 focus:ring-leaf-100 transition"
                  />
                </div>
              </div>

              <button
                type="submit"
                data-testid="login"
                onClick={() => user && setLogged(true)}
                className="w-full rounded-2xl bg-leaf-700 hover:bg-leaf-600 active:bg-leaf-800 text-white font-semibold py-3.5 px-5 text-sm shadow-md shadow-leaf-700/20 transition flex items-center justify-center gap-2 cursor-pointer"
              >
                <span>เข้าสู่ระบบ</span>
                <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3" />
                </svg>
              </button>
            </form>

            <div className="mt-7 pt-5 border-t border-cream-200">
              <p className="text-[11px] font-semibold uppercase tracking-wider text-stone-400 mb-2.5">
                ระดับสถานะการคัดกรอง (R1–R4)
              </p>
              <div className="grid grid-cols-4 gap-1.5 text-center text-[11px] font-semibold">
                <span className="rounded-lg bg-emerald-100 text-emerald-800 py-1 border border-emerald-200">OK</span>
                <span className="rounded-lg bg-amber-100 text-amber-800 py-1 border border-amber-200">WARN</span>
                <span className="rounded-lg bg-red-100 text-red-800 py-1 border border-red-200">ALERT</span>
                <span className="rounded-lg bg-stone-200 text-stone-700 py-1 border border-stone-300">INVALID</span>
              </div>
            </div>
          </div>

          <p className="mt-6 text-xs text-stone-500 text-center">
            BeanDoctor Agricultural Screening · รองรับภาพถ่าย PNG และ JPG
          </p>
        </section>
      </main>
    );
  }

  const statusMeta = result ? STATUS_STYLE[result.status] || STATUS_STYLE.ERROR : null;
  const classScores = result ? computeClassScores(result.answer) : [];
  const topClass = result?.answer ? CLASS_META[result.answer.label] : null;
  const adviceText = result ? extractAdvice(result.raw) : '';

  return (
    <div className="min-h-screen flex flex-col bg-cream-100">
      {/* Top Header */}
      <header className="sticky top-0 z-20 bg-white/90 backdrop-blur-md border-b border-cream-300/80">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="h-10 w-10 rounded-xl bg-leaf-50 border border-leaf-200 p-0.5 overflow-hidden shadow-sm shrink-0">
              <img src="/logo.png" alt="BeanDoctor Logo" className="h-full w-full rounded-lg object-cover" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-base sm:text-lg font-bold text-leaf-800 tracking-tight leading-none">
                  BeanDoctor
                </span>
                <span className="hidden sm:inline-flex items-center rounded-full bg-leaf-50 border border-leaf-200 px-2.5 py-0.5 text-[11px] font-semibold text-leaf-700">
                  เกษตรอัจฉริยะ
                </span>
              </div>
              <p className="text-[11px] text-stone-500 leading-tight mt-0.5">ระบบตรวจคัดกรองโรคใบถั่ว</p>
            </div>
          </div>

          <div className="flex items-center gap-2.5 sm:gap-3">
            <div className="inline-flex items-center gap-2 rounded-full bg-leaf-50 border border-leaf-200 px-3.5 py-1.5 text-xs sm:text-sm font-medium text-leaf-800">
              <span className="h-2 w-2 rounded-full bg-emerald-500" />
              <span>สวัสดี {user}</span>
            </div>
            <button
              type="button"
              onClick={handleLogout}
              className="rounded-xl border border-cream-300 bg-cream-50 hover:bg-cream-200/70 px-3 py-1.5 text-xs font-semibold text-stone-600 transition cursor-pointer"
            >
              ออกจากระบบ
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-6 sm:py-8">
        {/* Page Heading Bar */}
        <div className="mb-6 flex flex-col sm:flex-row sm:items-end justify-between gap-3">
          <div>
            <h1 className="text-xl sm:text-2xl font-bold text-leaf-900 tracking-tight">
              ตรวจวิเคราะห์สุขภาพใบถั่วจากภาพถ่าย
            </h1>
            <p className="text-sm text-stone-600 mt-1">
              อัปโหลดภาพใบถั่ว 1 ภาพเพื่อประเมินกลุ่มอาการ ความเชื่อมั่นต่อคลาส และระดับการแจ้งเตือน
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-1.5 text-[11px] font-semibold">
            <span className="rounded-full bg-emerald-100 text-emerald-800 border border-emerald-200 px-2.5 py-0.5">
              OK ปกติ
            </span>
            <span className="rounded-full bg-amber-100 text-amber-800 border border-amber-200 px-2.5 py-0.5">
              WARN เฝ้าระวัง
            </span>
            <span className="rounded-full bg-red-100 text-red-800 border border-red-200 px-2.5 py-0.5">
              ALERT แจ้งเตือน
            </span>
            <span className="rounded-full bg-stone-200 text-stone-700 border border-stone-300 px-2.5 py-0.5">
              INVALID ภาพเล็ก
            </span>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Left Column: Drag-and-Drop Upload + Image Preview */}
          <section className="lg:col-span-5 bg-white rounded-3xl border border-cream-300/90 shadow-sm p-5 sm:p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-base font-bold text-leaf-800 flex items-center gap-2">
                <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-leaf-100 text-leaf-700">
                  <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5"
                    />
                  </svg>
                </span>
                อัปโหลดภาพใบถั่ว
              </h2>
              <span className="text-[11px] font-medium text-stone-400">PNG · JPG ≤ 5 MB</span>
            </div>

            {error && (
              <div
                data-testid="error"
                role="alert"
                className="mb-3 rounded-xl border border-red-300 bg-red-50 px-4 py-3 text-sm font-semibold text-red-800"
              >
                {error}
              </div>
            )}

            <div
              onDragOver={(e) => {
                e.preventDefault();
                setIsDragging(true);
              }}
              onDragLeave={() => setIsDragging(false)}
              onDrop={onDrop}
              className={`relative rounded-2xl border-2 border-dashed transition-all duration-200 overflow-hidden ${
                isDragging
                  ? 'border-leaf-500 bg-leaf-50/90 scale-[1.01]'
                  : previewUrl
                  ? 'border-leaf-200 bg-cream-50/60 hover:border-leaf-500'
                  : 'border-cream-300 bg-cream-50 hover:border-leaf-500 hover:bg-leaf-50/40'
              }`}
            >
              <input
                data-testid="file"
                type="file"
                accept="image/png,image/jpeg"
                onChange={onUpload}
                aria-label="อัปโหลดภาพใบถั่ว"
                className="absolute inset-0 z-10 h-full w-full cursor-pointer opacity-0"
              />

              {!previewUrl ? (
                <div className="px-6 py-12 text-center flex flex-col items-center">
                  <div className="h-14 w-14 rounded-2xl bg-leaf-100 text-leaf-700 flex items-center justify-center mb-4 shadow-sm">
                    <svg className="h-7 w-7" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.8}>
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        d="M2.25 15.75l5.159-5.159a2.25 2.25 0 013.182 0l5.159 5.159m-1.5-1.5l1.409-1.409a2.25 2.25 0 013.182 0l2.909 2.909m-18 3.75h16.5a1.5 1.5 0 001.5-1.5V6a1.5 1.5 0 00-1.5-1.5H3.75A1.5 1.5 0 002.25 6v12a1.5 1.5 0 001.5 1.5zm10.5-11.25h.008v.008h-.008V8.25zm.375 0a.375.375 0 11-.75 0 .375.375 0 01.75 0z"
                      />
                    </svg>
                  </div>
                  <p className="text-sm font-bold text-leaf-900">ลากและวางภาพใบถั่วที่นี่</p>
                  <p className="text-xs text-stone-500 mt-1">หรือคลิกเพื่อเลือกไฟล์จากเครื่องของคุณ</p>
                  <span className="mt-4 inline-flex items-center gap-1.5 rounded-xl bg-leaf-700 px-4 py-2 text-xs font-semibold text-white shadow-sm">
                    เลือกไฟล์ภาพ
                  </span>
                  <p className="mt-3 text-[11px] text-stone-400">แนะนำภาพด้านสั้นอย่างน้อย 100 px เพื่อความแม่นยำ</p>
                </div>
              ) : (
                <div className="p-3.5">
                  <div className="relative aspect-[4/3] max-h-64 w-full overflow-hidden rounded-xl bg-stone-900/5 border border-cream-200 flex items-center justify-center">
                    <img
                      src={previewUrl}
                      alt="พรีวิวภาพใบถั่วที่อัปโหลด"
                      className="h-full w-full object-contain"
                    />
                    {dims && (
                      <span className="absolute bottom-2.5 right-2.5 rounded-lg bg-leaf-900/80 backdrop-blur-sm px-2.5 py-1 text-[11px] font-semibold text-cream-50">
                        {dims.width} × {dims.height} px
                      </span>
                    )}
                  </div>
                  <div className="mt-3 flex items-center justify-between gap-2 text-xs">
                    <span className="truncate font-semibold text-stone-700">
                      {result?.file || 'ภาพที่เลือก'}
                    </span>
                    <span className="shrink-0 rounded-lg bg-leaf-100 text-leaf-800 px-2.5 py-1 font-semibold">
                      เปลี่ยนภาพ / ลากวางใหม่
                    </span>
                  </div>
                </div>
              )}
            </div>

            {pending && !loading && (
              <button
                type="button"
                data-testid="predict"
                onClick={() => runPredict(pending.file, pending.S)}
                className="mt-4 w-full rounded-2xl bg-leaf-700 hover:bg-leaf-600 text-white font-semibold py-3 text-sm shadow-md transition cursor-pointer"
              >
                ตรวจภาพด้วยโมเดล AI (GPU)
              </button>
            )}

            {loading && (
              <div className="mt-4 flex items-center gap-2.5 rounded-2xl bg-leaf-50 border border-leaf-200 px-4 py-3 text-xs font-semibold text-leaf-800">
                <span className="h-3.5 w-3.5 rounded-full border-2 border-leaf-600 border-t-transparent animate-spin" />
                กำลังส่งภาพวิเคราะห์โรคใบถั่ว...
              </div>
            )}

            {/* Image Quality Quick Check */}
            {dims && (
              <div className="mt-4 grid grid-cols-2 gap-2.5">
                <div className="rounded-2xl bg-cream-50 border border-cream-200 px-3.5 py-2.5">
                  <p className="text-[11px] text-stone-500">ขนาดด้านสั้น (S)</p>
                  <p className="text-sm font-bold text-stone-800 mt-0.5">{dims.S} px</p>
                </div>
                <div className="rounded-2xl bg-cream-50 border border-cream-200 px-3.5 py-2.5">
                  <p className="text-[11px] text-stone-500">เกณฑ์ความละเอียด</p>
                  <p
                    className={`text-sm font-bold mt-0.5 ${
                      dims.S >= 100 ? 'text-emerald-700' : 'text-stone-600'
                    }`}
                  >
                    {dims.S >= 100 ? 'ผ่านเกณฑ์ (≥100)' : 'ต่ำกว่าเกณฑ์ (<100)'}
                  </p>
                </div>
              </div>
            )}
          </section>

          {/* Right Column: Result Card */}
          <section className="lg:col-span-7 space-y-5">
            {live && (
              <div data-testid="stream-box" className="bg-white rounded-3xl border border-leaf-300 shadow-sm p-5 sm:p-6">
                <div className="flex items-center justify-between gap-2 mb-3">
                  <h2 className="text-base font-bold text-leaf-900 flex items-center gap-2">
                    {!live.done && <span className="h-2.5 w-2.5 rounded-full bg-emerald-500 animate-pulse" />}
                    {live.done ? 'BeanDoctor วิเคราะห์เสร็จแล้ว' : 'BeanDoctor กำลังวิเคราะห์…'}
                  </h2>
                  <span data-testid="stream-count" className="text-[11px] font-semibold text-stone-500 tabular-nums">
                    {live.tokens} token{live.firstMs != null ? ` · token แรก ${live.firstMs} ms` : ''}
                    {live.meta?.upstream ? ` · ${live.meta.upstream}` : ''}
                  </span>
                </div>
                <div className="rounded-2xl bg-cream-50 border border-cream-200 p-4 min-h-[88px]">
                  <p className="text-[11px] font-semibold text-stone-400 mb-1">คำแนะนำ (advice_th) ที่โมเดลกำลังเขียน</p>
                  <p data-testid="stream-advice" className="text-lg leading-relaxed text-leaf-900 font-semibold">
                    {partialAdvice(live.text)}
                    {!live.done && <span className="stream-caret" />}
                  </p>
                </div>
                <pre data-testid="stream-raw" className="mt-3 whitespace-pre-wrap break-all rounded-xl bg-leaf-900 p-3.5 text-xs text-emerald-100 leading-relaxed min-h-[44px]">
                  {live.text || (live.done ? '' : 'รอ token แรกจาก GPU…')}
                  {!live.done && <span className="stream-caret stream-caret-light" />}
                </pre>
                {live.error && <p className="mt-2 text-xs font-semibold text-red-700">{live.error}</p>}
              </div>
            )}
            {!result ? (
              <div className="bg-white rounded-3xl border border-cream-300/90 shadow-sm p-6 sm:p-8">
                <div className="flex flex-col sm:flex-row sm:items-center gap-4 pb-6 border-b border-cream-200">
                  <div className="h-14 w-14 rounded-2xl bg-leaf-50 border border-leaf-200 flex items-center justify-center text-leaf-700 shrink-0">
                    <svg className="h-7 w-7" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.8}>
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        d="M9 12.75L11.25 15 15 9.75M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                      />
                    </svg>
                  </div>
                  <div>
                    <h2 className="text-lg font-bold text-leaf-900">พร้อมตรวจวิเคราะห์ใบถั่ว</h2>
                    <p className="text-sm text-stone-500 mt-0.5">
                      อัปโหลดภาพทางด้านซ้ายเพื่อดูผลการจำแนกโรค ค่าความเชื่อมั่นรายคลาส และคำแนะนำการดูแลแปลง
                    </p>
                  </div>
                </div>

                <div className="mt-5">
                  <p className="text-xs font-bold uppercase tracking-wider text-stone-400 mb-3">
                    คลาสอาการที่ระบบรองรับ
                  </p>
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                    {LABELS.map((key) => {
                      const m = CLASS_META[key];
                      return (
                        <div
                          key={key}
                          className="rounded-2xl bg-cream-50 border border-cream-200 p-3.5 flex flex-col justify-between"
                        >
                          <div>
                            <div className="flex items-center gap-2">
                              <span className={`h-2.5 w-2.5 rounded-full ${m.dot}`} />
                              <span className="text-sm font-bold text-stone-800">{m.shortTh}</span>
                            </div>
                            <p className="text-xs text-stone-500 mt-1.5 leading-relaxed">{m.descTh}</p>
                          </div>
                          <code className="mt-2.5 inline-block w-fit rounded-md bg-white border border-cream-300 px-2 py-0.5 text-[10px] font-semibold text-stone-500">
                            {key}
                          </code>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>
            ) : (
              <div className="bg-white rounded-3xl border border-cream-300/90 shadow-sm overflow-hidden">
                {/* Status Accent Strip */}
                <div className={`h-2 w-full ${statusMeta.bar}`} />

                <div className="p-5 sm:p-7 space-y-6">
                  {/* Top Result Summary & Status Badge */}
                  <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
                    <div>
                      <p className="text-xs font-semibold uppercase tracking-wider text-stone-400">
                        ผลการตรวจวิเคราะห์
                      </p>
                      <h2 className="text-xl sm:text-2xl font-bold text-leaf-900 mt-1">
                        {topClass ? topClass.nameTh : 'ไม่สามารถจำแนกได้'}
                      </h2>
                      <div className="mt-2 flex flex-wrap items-center gap-2">
                        {result.answer && (
                          <span
                            className={`inline-flex items-center rounded-lg border px-2.5 py-0.5 text-xs font-semibold ${
                              topClass?.badgeActive || 'bg-stone-100 text-stone-700 border-stone-200'
                            }`}
                          >
                            {result.answer.label}
                          </span>
                        )}
                        <span className="text-xs text-stone-500">{statusMeta.labelTh}</span>
                      </div>
                      {result.meta && (
                        <p data-testid="upstream" className="mt-2 inline-flex flex-wrap items-center gap-1.5 rounded-lg bg-leaf-900 px-2.5 py-1 text-[11px] font-semibold text-cream-50">
                          ประมวลผลบน GPU {result.meta.gpu ?? '?'} · {result.meta.port || result.meta.upstream}
                          <span className="opacity-70">· {result.meta.ms} ms · {result.meta.model}</span>
                          <span className="opacity-60 font-mono">· req {String(result.meta.request_id).slice(0, 8)}</span>
                          {result.meta.ttft_ms != null && (
                            <span className="ml-1 rounded bg-emerald-600 px-1.5">
                              TTFT <span data-testid="ttft">{result.meta.ttft_ms}</span> ms · <span data-testid="tps">{result.meta.tok_s}</span> tok/s · {result.meta.tokens} tokens
                            </span>
                          )}
                        </p>
                      )}
                    </div>

                    <div className="flex flex-col sm:items-end gap-1 shrink-0">
                      <span className="text-[11px] font-semibold text-stone-400">สถานะการคัดกรอง</span>
                      <div
                        className={`inline-flex items-center gap-2 rounded-2xl border px-4 py-2 text-base font-bold shadow-sm ${statusMeta.pill}`}
                      >
                        <span className={`h-2.5 w-2.5 rounded-full ${statusMeta.dot}`} />
                        <span data-testid="status">{result.status}</span>
                      </div>
                    </div>
                  </div>

                  {/* Per-Class Confidence Bars & Badges */}
                  <div className="rounded-2xl bg-cream-50/90 border border-cream-200 p-4 sm:p-5">
                    <div className="flex items-center justify-between mb-3.5">
                      <h3 className="text-sm font-bold text-leaf-900">คะแนนความเชื่อมั่นต่อคลาส</h3>
                      {result.answer && (
                        <span className="rounded-full bg-leaf-100 text-leaf-800 px-3 py-0.5 text-xs font-bold">
                          สูงสุด {result.answer.conf_pct}%
                        </span>
                      )}
                    </div>

                    <div className="space-y-3.5">
                      {classScores.map(({ key, pct, isTop }) => {
                        const meta = CLASS_META[key];
                        return (
                          <div key={key} className="space-y-1.5">
                            <div className="flex items-center justify-between gap-2 text-xs sm:text-sm">
                              <div className="flex items-center gap-2 min-w-0">
                                <span className={`h-2.5 w-2.5 rounded-full shrink-0 ${meta.dot}`} />
                                <span className={`truncate ${isTop ? 'font-bold text-stone-900' : 'font-medium text-stone-600'}`}>
                                  {meta.nameTh}
                                </span>
                                <code className="hidden sm:inline rounded bg-white border border-cream-300 px-1.5 py-0.5 text-[10px] text-stone-500">
                                  {key}
                                </code>
                                {isTop && (
                                  <span className={`rounded-full border px-2 py-0.5 text-[10px] font-bold ${meta.badgeActive}`}>
                                    คลาสหลัก
                                  </span>
                                )}
                              </div>
                              <span
                                className={`shrink-0 rounded-lg px-2.5 py-0.5 text-xs font-bold tabular-nums ${
                                  isTop
                                    ? meta.badgeActive + ' border'
                                    : 'bg-cream-200/80 text-stone-600'
                                }`}
                              >
                                {pct}%
                              </span>
                            </div>

                            <div className="h-2.5 w-full rounded-full bg-cream-200 overflow-hidden">
                              <div
                                className={`h-full rounded-full transition-all duration-500 ${
                                  isTop ? meta.barActive : 'bg-stone-300'
                                }`}
                                style={{ width: `${Math.max(pct, 2)}%` }}
                              />
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>

                  {/* Advice Callout */}
                  <div className={`rounded-2xl border p-4 sm:p-5 ${statusMeta.banner}`}>
                    <div className="flex items-center justify-between gap-2 mb-1.5">
                      <h3 className="text-sm font-bold">คำแนะนำการดูแลแปลง</h3>
                      {result.answer && (
                        <span className="text-[11px] font-semibold opacity-80">
                          {result.answer.advice_len} ตัวอักษร
                        </span>
                      )}
                    </div>
                    <p className="text-sm leading-relaxed">
                      {adviceText || 'ไม่มีคำแนะนำจากการประมวลผลในครั้งนี้'}
                    </p>
                  </div>
                </div>

                {/* Collapsible Raw JSON Inspector (preserves data-testid="json") */}
                <details className="border-t border-cream-200 bg-cream-50/70 px-5 sm:px-7 py-3">
                  <summary className="cursor-pointer text-xs font-semibold text-stone-500 hover:text-leaf-700 select-none">
                    ดูข้อมูลดิบสำหรับการตรวจสอบ (JSON)
                  </summary>
                  <pre
                    data-testid="json"
                    className="mt-2.5 max-h-48 overflow-auto rounded-xl bg-leaf-900 p-3.5 text-xs text-emerald-100 leading-relaxed"
                  >
                    {JSON.stringify(result, null, 2)}
                  </pre>
                </details>
              </div>
            )}
          </section>
        </div>
      </main>
    </div>
  );
}
