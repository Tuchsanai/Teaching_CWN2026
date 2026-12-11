'use client';

import { useState, useEffect } from 'react';

// R1: T<=2 OK, T=3 WARN, T>=4 ALERT (+ R2/R3/R4 แบบย่อ, G7: INVALID > ALERT > WARN > OK)
function evaluateSite(a, shortSide) {
  const T = a.excavator + a.dump_truck + a.wheel_loader;
  const L = a.excavator + a.wheel_loader;

  if (shortSide < 320) {
    return {
      status: 'INVALID',
      T,
      L,
      reasons: [`R4: ความละเอียดด้านสั้น ${shortSide} px (< 320 px) — ภาพไม่ผ่านเกณฑ์`],
      rules: { r1: 'skip', r2: 'skip', r3: 'skip', r4: 'fail' },
    };
  }

  const rank = { OK: 0, WARN: 1, ALERT: 2 };
  let s = T <= 2 ? 'OK' : T === 3 ? 'WARN' : 'ALERT';
  const bump = (x) => {
    if (rank[x] > rank[s]) s = x;
  };

  const reasons = [];
  const rules = { r1: 'ok', r2: 'ok', r3: 'ok', r4: 'ok' };

  if (T <= 2) {
    reasons.push(`R1: เครื่องจักรรวม ${T} คัน (≤ 2 คัน) — ความแออัดปกติ`);
  } else if (T === 3) {
    rules.r1 = 'warn';
    reasons.push(`R1: เครื่องจักรรวม ${T} คัน (= 3 คัน) — เริ่มแออัด`);
  } else {
    rules.r1 = 'alert';
    reasons.push(`R1: เครื่องจักรรวม ${T} คัน (≥ 4 คัน) — พื้นที่แออัดสูง`);
  }

  if (L === 0 && a.dump_truck === 1) {
    bump('WARN');
    rules.r2 = 'warn';
    reasons.push('R2: รถบรรทุกดิน 1 คันรอเปล่า ไม่มีรถขุด/รถตักทำงานร่วม');
  }
  if (L === 0 && a.dump_truck >= 2) {
    bump('ALERT');
    rules.r2 = 'alert';
    reasons.push(`R2: รถบรรทุกดิน ${a.dump_truck} คันรอเปล่า ไม่มีรถขุด/รถตักทำงานร่วม`);
  }
  if (T === 0) {
    bump('WARN');
    rules.r3 = 'warn';
    reasons.push('R3: ไม่พบเครื่องจักรในภาพ (ไซต์ว่างหรือกล้องหลุดมุม)');
  }

  return { status: s, T, L, reasons, rules };
}

function readImageMeta(url) {
  return new Promise((res) => {
    const img = new Image();
    img.onload = () =>
      res({
        width: img.naturalWidth,
        height: img.naturalHeight,
        shortSide: Math.min(img.naturalWidth, img.naturalHeight),
      });
    img.onerror = () => res({ width: 0, height: 0, shortSide: 0 });
    img.src = url;
  });
}

const STATUS_META = {
  OK: {
    label: 'สถานะปกติ',
    desc: 'ปริมาณเครื่องจักรและการทำงานในไซต์อยู่ในเกณฑ์เหมาะสม',
    badge: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/50 shadow-[0_0_24px_rgba(16,185,129,0.2)]',
    banner: 'border-emerald-500/35 bg-emerald-500/[0.06]',
    dot: 'bg-emerald-400',
  },
  WARN: {
    label: 'เฝ้าระวัง',
    desc: 'พื้นที่เริ่มแออัด มีรถรอเปล่า หรือไม่พบเครื่องจักรในไซต์',
    badge: 'bg-yellow-400/15 text-yellow-300 border-yellow-400/50 shadow-[0_0_24px_rgba(250,204,21,0.2)]',
    banner: 'border-yellow-400/35 bg-yellow-400/[0.06]',
    dot: 'bg-yellow-400',
  },
  ALERT: {
    label: 'แจ้งเตือนเร่งด่วน',
    desc: 'ความแออัดเกินเกณฑ์หรือมีรถบรรทุกรอเปล่าหลายคัน ต้องตรวจสอบทันที',
    badge: 'bg-red-500/15 text-red-300 border-red-500/50 shadow-[0_0_24px_rgba(239,68,68,0.25)]',
    banner: 'border-red-500/40 bg-red-500/[0.07]',
    dot: 'bg-red-500',
  },
  INVALID: {
    label: 'ภาพไม่ผ่านเกณฑ์',
    desc: 'ไม่สามารถใช้ประเมินได้ เนื่องจากภาพมีความละเอียดต่ำกว่ามาตรฐาน',
    badge: 'bg-zinc-500/20 text-zinc-200 border-zinc-400/40',
    banner: 'border-zinc-600/50 bg-zinc-500/[0.08]',
    dot: 'bg-zinc-400',
  },
};

const CLASSES = [
  {
    key: 'excavator',
    th: 'รถขุด',
    en: 'excavator',
    bar: 'bg-yellow-400',
    badge: 'bg-yellow-400/15 text-yellow-300 border-yellow-400/35',
    iconColor: 'text-yellow-400',
  },
  {
    key: 'dump_truck',
    th: 'รถบรรทุกดิน',
    en: 'dump_truck',
    bar: 'bg-amber-500',
    badge: 'bg-amber-500/15 text-amber-300 border-amber-500/35',
    iconColor: 'text-amber-400',
  },
  {
    key: 'wheel_loader',
    th: 'รถตักล้อยาง',
    en: 'wheel_loader',
    bar: 'bg-zinc-300',
    badge: 'bg-zinc-400/15 text-zinc-200 border-zinc-400/35',
    iconColor: 'text-zinc-300',
  },
];

function MachineIcon({ type, className = 'w-5 h-5' }) {
  if (type === 'excavator') {
    return (
      <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
        <path d="M4 17h10a2 2 0 0 1 2 2v0a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v0a2 2 0 0 1 2-2Z" />
        <path d="M5 17v-5h6l2 5" />
        <path d="M11 12l4-6 4 3-1 4" />
        <path d="M17 13l3 1-1 3-3-1" />
      </svg>
    );
  }
  if (type === 'dump_truck') {
    return (
      <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
        <path d="M2 8h11l-1 7H3L2 8Z" />
        <path d="M13 10h5l3 3v3h-8v-6Z" />
        <circle cx="6.5" cy="18" r="2" />
        <circle cx="17.5" cy="18" r="2" />
      </svg>
    );
  }
  return (
    <svg className={className} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="M4 15v-4h7l2 4H4Z" />
      <path d="M13 13h4l3-4v7h-3" />
      <circle cx="7" cy="18" r="2" />
      <circle cx="15" cy="18" r="2" />
    </svg>
  );
}

export default function Page() {
  const [user, setUser] = useState('');
  const [logged, setLogged] = useState(false);
  const [result, setResult] = useState(null);
  const [status, setStatus] = useState('');
  const [evalInfo, setEvalInfo] = useState(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [fileMeta, setFileMeta] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  function handleLogin(e) {
    e.preventDefault();
    if (user.trim()) setLogged(true);
  }

  function handleLogout() {
    setLogged(false);
    setResult(null);
    setStatus('');
    setEvalInfo(null);
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl('');
    setFileMeta(null);
  }

  async function processFile(file) {
    if (!file) return;
    setError('');
    // G2: รับเฉพาะ JPG/PNG ≤ 5 MB
    if (!/\.(jpe?g|png)$/i.test(file.name) || !['image/jpeg', 'image/png', ''].includes(file.type)) {
      setError(`ไฟล์ "${file.name}" ไม่ใช่ภาพ JPG หรือ PNG — รับเฉพาะ JPG/PNG (G2)`);
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setError(`ไฟล์ "${file.name}" ขนาด ${(file.size / 1048576).toFixed(1)} MB เกิน 5 MB (G2)`);
      return;
    }
    setResult(null);
    setStatus('');
    setEvalInfo(null);
    setLoading(true);
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    const url = URL.createObjectURL(file);
    setPreviewUrl(url);

    const dims = await readImageMeta(url);
    setFileMeta({
      name: file.name,
      sizeKb: Math.max(1, Math.round(file.size / 1024)),
      width: dims.width,
      height: dims.height,
      shortSide: dims.shortSide,
    });

    const fd = new FormData();
    fd.append('image', file);
    try {
      const r = await fetch('/api/predict', { method: 'POST', body: fd });
      const json = await r.json();
      setResult(json);
      if (r.ok) {
        const ev = evaluateSite(json, json.width ? Math.min(json.width, json.height) : dims.shortSide);
        setStatus(ev.status);
        setEvalInfo(ev);
      } else if (r.status === 413 || r.status === 415) {
        setError(json.error || 'ไฟล์ไม่ผ่านเกณฑ์ G2');
        setResult(null);
      } else {
        setStatus('INVALID');
        setEvalInfo({
          status: 'INVALID',
          T: 0,
          L: 0,
          reasons: ['ไม่สามารถประมวลผลไฟล์ภาพนี้ได้'],
          rules: { r1: 'skip', r2: 'skip', r3: 'skip', r4: 'fail' },
        });
      }
    } finally {
      setLoading(false);
    }
  }

  async function onFile(e) {
    const file = e.target.files?.[0];
    await processFile(file);
  }

  async function onDrop(e) {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer?.files?.[0];
    await processFile(file);
  }

  if (!logged) {
    return (
      <div className="min-h-screen flex flex-col bg-[#0d0f12] text-zinc-100">
        <div className="h-1.5 w-full hazard-stripe shrink-0" />
        <main className="flex-1 grid grid-cols-1 lg:grid-cols-12">
          {/* Left Hero Split Panel */}
          <section className="relative lg:col-span-6 xl:col-span-7 min-h-[280px] sm:min-h-[340px] lg:min-h-0 overflow-hidden border-b lg:border-b-0 lg:border-r border-zinc-800/90 bg-zinc-950">
            <img
              src="/hero.png"
              data-testid="hero"
              alt="เครื่องจักรหนักในไซต์ก่อสร้าง"
              className="absolute inset-0 h-full w-full object-cover object-center scale-[1.01]"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-[#0d0f12] via-[#0d0f12]/55 to-[#0d0f12]/30 lg:bg-gradient-to-tr lg:from-[#0d0f12] lg:via-[#0d0f12]/55 lg:to-transparent" />

            <div className="relative z-10 h-full flex flex-col justify-between p-6 sm:p-10 lg:p-12">
              <div className="flex items-center gap-3">
                <span className="inline-flex items-center gap-2 rounded-full border border-yellow-400/40 bg-zinc-950/80 px-3.5 py-1.5 text-xs font-semibold tracking-wider text-yellow-300 backdrop-blur-md">
                  <span className="h-2 w-2 rounded-full bg-yellow-400 animate-pulse" />
                  SITEFLEET HEAVY EQUIPMENT AI
                </span>
              </div>

              <div className="max-w-xl mt-10 lg:mt-0">
                <p className="text-2xl sm:text-3xl lg:text-4xl font-bold tracking-tight text-white leading-snug drop-shadow">
                  ควบคุมและตรวจนับเครื่องจักรหนักในไซต์ก่อสร้างอย่างแม่นยำ
                </p>
                <p className="mt-3 text-sm sm:text-base text-zinc-300 leading-relaxed">
                  วิเคราะห์ภาพจากกล้องประจำไซต์งาน แยกจำนวนรถขุด รถบรรทุกดิน และรถตักล้อยาง
                  พร้อมแจ้งเตือนความแออัดและรถบรรทุกรอเปล่าตามเกณฑ์ปฏิบัติการ
                </p>

                <div className="mt-6 grid grid-cols-3 gap-2.5 sm:gap-3">
                  <div className="rounded-xl border border-white/10 bg-zinc-950/75 px-3 py-2.5 backdrop-blur-md">
                    <div className="text-lg sm:text-xl font-bold text-yellow-400">3 คลาส</div>
                    <div className="text-[11px] sm:text-xs text-zinc-400">ขุด · ดั๊มป์ · ตัก</div>
                  </div>
                  <div className="rounded-xl border border-white/10 bg-zinc-950/75 px-3 py-2.5 backdrop-blur-md">
                    <div className="text-lg sm:text-xl font-bold text-yellow-400">R1–R4</div>
                    <div className="text-[11px] sm:text-xs text-zinc-400">ประเมินสถานะอัตโนมัติ</div>
                  </div>
                  <div className="rounded-xl border border-white/10 bg-zinc-950/75 px-3 py-2.5 backdrop-blur-md">
                    <div className="text-lg sm:text-xl font-bold text-yellow-400">≥ 320px</div>
                    <div className="text-[11px] sm:text-xs text-zinc-400">ตรวจคุณภาพภาพ</div>
                  </div>
                </div>
              </div>
            </div>
          </section>

          {/* Right Login Form Panel */}
          <section className="lg:col-span-6 xl:col-span-5 flex items-center justify-center p-6 sm:p-10 lg:p-12 bg-[#0d0f12]">
            <div className="w-full max-w-md">
              <div className="rounded-2xl border border-zinc-800 bg-[#15181e] p-6 sm:p-8 shadow-2xl shadow-black/50">
                <div className="flex items-center gap-3.5 mb-6">
                  <img
                    src="/logo.png"
                    data-testid="logo"
                    alt="SiteFleet Logo"
                    className="h-12 w-12 rounded-xl border border-yellow-400/35 object-cover shadow-md"
                  />
                  <div>
                    <div className="text-xs font-semibold uppercase tracking-widest text-yellow-400">
                      Siam Machine Rental
                    </div>
                    <h1 className="text-xl sm:text-2xl font-bold text-white tracking-tight">
                      SiteFleet — Login
                    </h1>
                  </div>
                </div>

                <p className="text-sm text-zinc-400 mb-6">
                  กรอกชื่อผู้ใช้งานเพื่อเข้าสู่แดชบอร์ดอัปโหลดและวิเคราะห์ภาพไซต์ก่อสร้าง
                </p>

                <form onSubmit={handleLogin} className="space-y-5">
                  <div>
                    <label
                      htmlFor="username-input"
                      className="block text-sm font-medium text-zinc-300 mb-2"
                    >
                      ชื่อผู้ใช้งาน
                    </label>
                    <div className="relative">
                      <span className="pointer-events-none absolute inset-y-0 left-0 flex items-center pl-3.5 text-zinc-500">
                        <svg className="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
                          <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 6a3.75 3.75 0 1 1-7.5 0 3.75 3.75 0 0 1 7.5 0ZM4.5 20.118a7.5 7.5 0 0 1 15 0A17.933 17.933 0 0 1 12 21.75c-2.676 0-5.216-.584-7.5-1.632Z" />
                        </svg>
                      </span>
                      <input
                        id="username-input"
                        data-testid="username"
                        type="text"
                        autoFocus
                        placeholder="เช่น staff1, reviewer1"
                        value={user}
                        onChange={(e) => setUser(e.target.value)}
                        className="w-full rounded-xl border border-zinc-700/90 bg-[#0f1116] py-3 pl-11 pr-4 text-sm text-white placeholder-zinc-500 transition focus:border-yellow-400 focus:outline-none focus:ring-2 focus:ring-yellow-400/25"
                      />
                    </div>
                  </div>

                  <div className="flex flex-wrap items-center gap-2 text-xs">
                    <span className="text-zinc-500">บัญชีตัวอย่าง:</span>
                    {['staff1', 'reviewer1'].map((preset) => (
                      <button
                        key={preset}
                        type="button"
                        onClick={() => setUser(preset)}
                        className="rounded-lg border border-zinc-700/80 bg-zinc-900 px-2.5 py-1 text-zinc-300 transition hover:border-yellow-400/50 hover:text-yellow-300 cursor-pointer"
                      >
                        {preset}
                      </button>
                    ))}
                  </div>

                  <button
                    data-testid="login"
                    type="submit"
                    className="w-full flex items-center justify-center gap-2 rounded-xl bg-yellow-400 px-4 py-3 text-sm font-bold text-zinc-950 shadow-lg shadow-yellow-400/15 transition hover:bg-yellow-300 active:scale-[0.99] cursor-pointer"
                  >
                    <span>เข้าสู่ระบบ</span>
                    <svg className="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3" />
                    </svg>
                  </button>
                </form>

                <div className="mt-6 pt-5 border-t border-zinc-800/90 flex items-center justify-between text-xs text-zinc-500">
                  <span>ระบบตรวจนับเครื่องจักรหนัก v1.0</span>
                  <span className="inline-flex items-center gap-1.5 text-emerald-400">
                    <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
                    พร้อมใช้งาน
                  </span>
                </div>
              </div>
            </div>
          </section>
        </main>
      </div>
    );
  }

  const statusMeta = STATUS_META[status] || null;
  const totalCount = evalInfo?.T ?? 0;
  const maxBarRef = Math.max(totalCount, 4);

  return (
    <div className="min-h-screen flex flex-col bg-[#0d0f12] text-zinc-100">
      {/* Industrial hazard stripe */}
      <div className="h-1.5 w-full hazard-stripe shrink-0" />

      {/* Header */}
      <header className="sticky top-0 z-30 border-b border-zinc-800/90 bg-[#12151a]/95 backdrop-blur-md">
        <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 min-w-0">
            <img
              src="/logo.png"
              alt="SiteFleet Logo"
              className="h-10 w-10 rounded-xl border border-yellow-400/40 object-cover shrink-0 shadow"
            />
            <div className="min-w-0">
              <div className="flex items-center gap-2">
                <h1 className="text-base sm:text-lg font-bold tracking-tight text-white truncate">
                  SiteFleet
                </h1>
                <span className="hidden sm:inline-flex items-center rounded-md border border-yellow-400/35 bg-yellow-400/10 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-yellow-300">
                  Site Monitor
                </span>
              </div>
              <p className="text-[11px] sm:text-xs text-zinc-400 truncate">
                ระบบตรวจนับเครื่องจักรหนักในไซต์ก่อสร้าง
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2.5 sm:gap-3 shrink-0">
            <div className="flex items-center gap-2 rounded-full border border-zinc-700/80 bg-zinc-900/90 px-3 py-1.5 text-xs sm:text-sm">
              <span className="flex h-6 w-6 items-center justify-center rounded-full bg-yellow-400 text-xs font-bold text-zinc-950 uppercase">
                {user.trim().slice(0, 1)}
              </span>
              <span className="text-zinc-200 font-medium max-w-[120px] truncate">
                สวัสดี {user}
              </span>
            </div>
            <button
              type="button"
              onClick={handleLogout}
              className="rounded-xl border border-zinc-700/80 bg-zinc-900 px-3 py-1.5 text-xs sm:text-sm font-medium text-zinc-300 transition hover:border-zinc-500 hover:text-white cursor-pointer"
            >
              ออกจากระบบ
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 mx-auto w-full max-w-6xl px-4 sm:px-6 lg:px-8 py-6 sm:py-8">
        {/* Page Header Strip */}
        <div className="mb-6 flex flex-col sm:flex-row sm:items-end justify-between gap-3">
          <div>
            <p className="text-xs font-semibold uppercase tracking-widest text-yellow-400">
              Equipment Inspection
            </p>
            <h2 className="text-xl sm:text-2xl font-bold text-white tracking-tight mt-0.5">
              อัปโหลดภาพไซต์งานเพื่อตรวจนับเครื่องจักร
            </h2>
          </div>
          <div className="flex flex-wrap items-center gap-2 text-xs text-zinc-400">
            <span className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-800 bg-[#15181e] px-2.5 py-1">
              <span className="h-2 w-2 rounded-full bg-emerald-400" /> OK: T≤2
            </span>
            <span className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-800 bg-[#15181e] px-2.5 py-1">
              <span className="h-2 w-2 rounded-full bg-yellow-400" /> WARN: T=3 / รอเปล่า
            </span>
            <span className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-800 bg-[#15181e] px-2.5 py-1">
              <span className="h-2 w-2 rounded-full bg-red-500" /> ALERT: T≥4
            </span>
          </div>
        </div>

        {/* 2-Column Workspace */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Left Column: Drag-and-Drop Upload + Preview */}
          <section className="lg:col-span-5 space-y-4">
            <div className="rounded-2xl border border-zinc-800 bg-[#15181e] p-5 shadow-xl shadow-black/30">
              <div className="flex items-center justify-between mb-3.5">
                <div className="flex items-center gap-2">
                  <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-yellow-400/15 text-yellow-400">
                    <svg className="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 0 0 5.25 21h13.5A2.25 2.25 0 0 0 21 18.75V16.5m-13.5-9L12 3m0 0 4.5 4.5M12 3v13.5" />
                    </svg>
                  </span>
                  <h3 className="text-sm font-bold text-white">ภาพจากกล้องประจำไซต์</h3>
                </div>
                <span className="text-[11px] text-zinc-400">JPG / PNG</span>
              </div>

              <label
                htmlFor="site-file-input"
                onDragOver={(e) => {
                  e.preventDefault();
                  setIsDragging(true);
                }}
                onDragLeave={() => setIsDragging(false)}
                onDrop={onDrop}
                className={`group relative block cursor-pointer rounded-xl border-2 border-dashed transition-all ${
                  isDragging
                    ? 'border-yellow-400 bg-yellow-400/10 shadow-[0_0_24px_rgba(250,204,21,0.18)]'
                    : previewUrl
                      ? 'border-zinc-700/90 bg-[#0f1116] hover:border-yellow-400/60'
                      : 'border-zinc-700 bg-[#0f1116] hover:border-yellow-400/70 hover:bg-zinc-900/70'
                }`}
              >
                <input
                  id="site-file-input"
                  data-testid="file"
                  type="file"
                  accept="image/jpeg,image/png"
                  onChange={onFile}
                  className="sr-only"
                />

                {previewUrl ? (
                  <div className="p-3">
                    <div className="relative overflow-hidden rounded-lg border border-zinc-800 bg-zinc-950">
                      <img
                        src={previewUrl}
                        alt={fileMeta?.name || 'ภาพตัวอย่างไซต์งาน'}
                        className="w-full max-h-64 object-contain mx-auto"
                      />
                      {fileMeta && (
                        <div className="absolute bottom-2 left-2 right-2 flex items-center justify-between gap-2 rounded-lg bg-zinc-950/85 px-2.5 py-1.5 text-[11px] backdrop-blur-sm border border-white/10">
                          <span className="truncate font-mono text-zinc-200">{fileMeta.name}</span>
                          <span className="shrink-0 font-mono text-yellow-300">
                            {fileMeta.width}×{fileMeta.height}
                          </span>
                        </div>
                      )}
                    </div>

                    <div className="mt-3 flex items-center justify-between gap-2 text-xs">
                      <span className="text-zinc-400">
                        {fileMeta ? `${fileMeta.sizeKb} KB` : ''}
                        {fileMeta && fileMeta.shortSide >= 320 ? (
                          <span className="ml-2 text-emerald-400 font-medium">✓ ผ่านเกณฑ์ R4</span>
                        ) : fileMeta ? (
                          <span className="ml-2 text-red-400 font-medium">✕ ด้านสั้น &lt; 320px</span>
                        ) : null}
                      </span>
                      <span className="inline-flex items-center gap-1 rounded-lg bg-yellow-400/15 px-2.5 py-1 font-semibold text-yellow-300 group-hover:bg-yellow-400 group-hover:text-zinc-950 transition">
                        เปลี่ยนภาพใหม่
                      </span>
                    </div>
                  </div>
                ) : (
                  <div className="px-6 py-10 text-center">
                    <div className="mx-auto mb-3.5 flex h-14 w-14 items-center justify-center rounded-2xl border border-yellow-400/30 bg-yellow-400/10 text-yellow-400 transition group-hover:scale-105 group-hover:bg-yellow-400/20">
                      <svg className="h-7 w-7" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
                        <path strokeLinecap="round" strokeLinejoin="round" d="M12 16.5V9.75m0 0 3 3m-3-3-3 3M6.75 19.5a4.5 4.5 0 0 1-1.41-8.775 5.25 5.25 0 0 1 10.233-2.33 3 3 0 0 1 3.758 3.848A3.752 3.752 0 0 1 18 19.5H6.75Z" />
                      </svg>
                    </div>
                    <p className="text-sm font-semibold text-white">
                      ลากวางไฟล์ภาพที่นี่ หรือคลิกเพื่อเลือกไฟล์
                    </p>
                    <p className="mt-1 text-xs text-zinc-400">
                      รองรับ JPG และ PNG · ความละเอียดด้านสั้นอย่างน้อย 320 พิกเซล
                    </p>
                    <span className="mt-4 inline-flex items-center gap-1.5 rounded-xl bg-yellow-400 px-4 py-2 text-xs font-bold text-zinc-950 shadow transition group-hover:bg-yellow-300">
                      เลือกไฟล์ภาพจากเครื่อง
                    </span>
                  </div>
                )}
              </label>
              {error && (
                <div
                  data-testid="error"
                  role="alert"
                  className="mt-3 rounded-lg border border-red-500/50 bg-red-500/10 px-4 py-3 text-sm font-medium text-red-300"
                >
                  ⚠ {error}
                </div>
              )}
            </div>

            {/* Compact Rules Reference Card */}
            <div className="rounded-2xl border border-zinc-800/90 bg-[#15181e]/90 p-4 text-xs">
              <div className="font-bold text-zinc-200 mb-2.5 flex items-center gap-2">
                <span className="h-2 w-2 rounded-sm bg-yellow-400" />
                เกณฑ์ประเมินสถานะ (R1–R4)
              </div>
              <div className="grid grid-cols-2 gap-2 text-zinc-400">
                <div className="rounded-lg bg-[#0f1116] border border-zinc-800/80 p-2.5">
                  <div className="font-semibold text-zinc-200">R1 ความแออัด</div>
                  <div className="mt-0.5">T≤2 OK · T=3 WARN · T≥4 ALERT</div>
                </div>
                <div className="rounded-lg bg-[#0f1116] border border-zinc-800/80 p-2.5">
                  <div className="font-semibold text-zinc-200">R2 รถรอเปล่า (L=0)</div>
                  <div className="mt-0.5">ดั๊มป์ 1 WARN · ≥2 ALERT</div>
                </div>
                <div className="rounded-lg bg-[#0f1116] border border-zinc-800/80 p-2.5">
                  <div className="font-semibold text-zinc-200">R3 ไซต์ว่าง</div>
                  <div className="mt-0.5">ไม่พบเครื่องจักร (T=0) → WARN</div>
                </div>
                <div className="rounded-lg bg-[#0f1116] border border-zinc-800/80 p-2.5">
                  <div className="font-semibold text-zinc-200">R4 คุณภาพภาพ</div>
                  <div className="mt-0.5">ด้านสั้น &lt; 320px → INVALID</div>
                </div>
              </div>
            </div>
          </section>

          {/* Right Column: Analysis Result Card */}
          <section className="lg:col-span-7">
            <div className="rounded-2xl border border-zinc-800 bg-[#15181e] p-5 sm:p-6 shadow-xl shadow-black/30">
              <div className="flex items-center justify-between gap-3 pb-4 border-b border-zinc-800/90">
                <div>
                  <h3 className="text-base font-bold text-white">ผลการตรวจนับเครื่องจักร</h3>
                  <p className="text-xs text-zinc-400 mt-0.5">
                    จำแนกรายคลาสและประเมินสถานะไซต์ก่อสร้างอัตโนมัติ
                  </p>
                </div>
                {loading && (
                  <span className="inline-flex items-center gap-2 rounded-full border border-yellow-400/40 bg-yellow-400/10 px-3 py-1 text-xs font-semibold text-yellow-300">
                    <span className="h-2 w-2 rounded-full bg-yellow-400 animate-ping" />
                    กำลังวิเคราะห์...
                  </span>
                )}
              </div>

              {!result ? (
                <div className="py-12 text-center">
                  <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl border border-zinc-800 bg-[#0f1116] text-zinc-500">
                    <svg className="h-7 w-7" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 3v11.25A2.25 2.25 0 0 0 6 16.5h2.25M3.75 3h-1.5m1.5 0h16.5m0 0h1.5m-1.5 0v11.25A2.25 2.25 0 0 1 18 16.5h-2.25m-7.5 0h7.5m-7.5 0-1 3m8.5-3 1 3m0 0 .5 1.5m-.5-1.5h-9.5m0 0-.5 1.5" />
                    </svg>
                  </div>
                  <p className="text-sm font-semibold text-zinc-200">ยังไม่มีผลการวิเคราะห์</p>
                  <p className="mt-1 text-xs text-zinc-400 max-w-sm mx-auto">
                    อัปโหลดภาพจากกล้องประจำไซต์งานทางด้านซ้าย เพื่อตรวจนับจำนวนรถขุด รถบรรทุกดิน และรถตักล้อยาง
                  </p>
                  <div className="mt-6 grid grid-cols-3 gap-3 max-w-md mx-auto">
                    {CLASSES.map((c) => (
                      <div key={c.key} className="rounded-xl border border-zinc-800/80 bg-[#0f1116] p-3 text-center">
                        <div className={`mx-auto mb-1.5 flex justify-center ${c.iconColor} opacity-60`}>
                          <MachineIcon type={c.key} />
                        </div>
                        <div className="text-xs font-medium text-zinc-300">{c.th}</div>
                        <div className="mt-1 text-lg font-bold text-zinc-600">—</div>
                      </div>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="mt-5 space-y-5">
                  {/* Status Banner */}
                  <div className={`rounded-xl border p-4 sm:p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4 ${statusMeta?.banner || 'border-zinc-700 bg-zinc-900'}`}>
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <span className={`h-2.5 w-2.5 rounded-full ${statusMeta?.dot || 'bg-zinc-400'}`} />
                        <span className="text-xs font-semibold uppercase tracking-wider text-zinc-300">
                          ผลการประเมินสถานะไซต์
                        </span>
                      </div>
                      <p className="mt-1 text-lg font-bold text-white">{statusMeta?.label}</p>
                      <p className="mt-0.5 text-xs text-zinc-300/90">
                        {evalInfo?.reasons?.[0] || statusMeta?.desc}
                      </p>
                    </div>

                    <div
                      className={`shrink-0 inline-flex items-center justify-center rounded-xl border px-5 py-2.5 text-2xl sm:text-3xl font-extrabold tracking-wider ${statusMeta?.badge || ''}`}
                    >
                      <span data-testid="status">{status}</span>
                    </div>
                  </div>

                  {/* Summary Metrics */}
                  <div className="grid grid-cols-3 gap-3">
                    <div className="rounded-xl border border-zinc-800 bg-[#0f1116] p-3.5">
                      <div className="text-[11px] text-zinc-400">เครื่องจักรรวม (T)</div>
                      <div className="mt-1 flex items-baseline gap-1.5">
                        <span className="text-2xl font-bold text-yellow-400 tabular-nums">{totalCount}</span>
                        <span className="text-xs text-zinc-500">คัน</span>
                      </div>
                    </div>
                    <div className="rounded-xl border border-zinc-800 bg-[#0f1116] p-3.5">
                      <div className="text-[11px] text-zinc-400">กลุ่มขุด/ตัก (L)</div>
                      <div className="mt-1 flex items-baseline gap-1.5">
                        <span className="text-2xl font-bold text-white tabular-nums">{evalInfo?.L ?? 0}</span>
                        <span className="text-xs text-zinc-500">คัน</span>
                      </div>
                    </div>
                    <div className="rounded-xl border border-zinc-800 bg-[#0f1116] p-3.5">
                      <div className="text-[11px] text-zinc-400">ความละเอียดภาพ</div>
                      <div className="mt-1 text-base sm:text-lg font-bold text-zinc-200 tabular-nums font-mono">
                        {fileMeta ? `${fileMeta.width}×${fileMeta.height}` : '—'}
                      </div>
                    </div>
                  </div>

                  {/* Per-class breakdown badges + bars */}
                  <div className="space-y-3">
                    <div className="flex items-center justify-between text-xs text-zinc-400">
                      <span className="font-semibold text-zinc-200">จำนวนเครื่องจักรแยกตามประเภท</span>
                      <span>สัดส่วนจากทั้งหมด {totalCount} คัน</span>
                    </div>

                    <div className="space-y-2.5">
                      {CLASSES.map((c) => {
                        const count = Number(result[c.key] ?? 0);
                        const sharePct = totalCount > 0 ? Math.round((count / totalCount) * 100) : 0;
                        const barWidth = count > 0 ? Math.max(12, Math.min(100, Math.round((count / maxBarRef) * 100))) : 0;
                        return (
                          <div
                            key={c.key}
                            className="rounded-xl border border-zinc-800/90 bg-[#0f1116] p-3.5 transition hover:border-zinc-700"
                          >
                            <div className="flex items-center justify-between gap-3 mb-2">
                              <div className="flex items-center gap-2.5">
                                <span className={`flex h-9 w-9 items-center justify-center rounded-lg bg-zinc-900 border border-zinc-800 ${c.iconColor}`}>
                                  <MachineIcon type={c.key} className="w-5 h-5" />
                                </span>
                                <div>
                                  <div className="text-sm font-bold text-white">{c.th}</div>
                                  <div className="text-[11px] font-mono text-zinc-500">{c.en}</div>
                                </div>
                              </div>
                              <div className="flex items-center gap-2">
                                <span className="text-xs text-zinc-400 tabular-nums">{sharePct}%</span>
                                <span
                                  className={`inline-flex items-center rounded-lg border px-2.5 py-1 text-sm font-bold tabular-nums ${c.badge}`}
                                >
                                  {count} คัน
                                </span>
                              </div>
                            </div>
                            <div className="h-2.5 w-full overflow-hidden rounded-full bg-zinc-800/90">
                              <div
                                className={`h-full rounded-full transition-all duration-500 ${c.bar}`}
                                style={{ width: `${barWidth}%` }}
                              />
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>

                  {/* Additional reasons if multiple */}
                  {evalInfo?.reasons?.length > 1 && (
                    <div className="rounded-xl border border-zinc-800 bg-[#0f1116] p-3.5 text-xs space-y-1.5">
                      <div className="font-semibold text-zinc-300">รายละเอียดกติกาที่ตรวจพบ</div>
                      {evalInfo.reasons.map((r, i) => (
                        <div key={i} className="text-zinc-400">
                          • {r}
                        </div>
                      ))}
                    </div>
                  )}

                  {/* Raw JSON output */}
                  <div className="rounded-xl border border-zinc-800 bg-[#0a0c10] overflow-hidden">
                    <div className="flex items-center justify-between px-3.5 py-2 border-b border-zinc-800/80 text-[11px] text-zinc-400">
                      <span className="font-mono">POST /api/predict</span>
                      <span className="font-mono text-yellow-400/90">application/json</span>
                    </div>
                    <pre
                      data-testid="result"
                      className="p-3.5 text-xs font-mono text-zinc-300 overflow-x-auto leading-relaxed"
                    >
                      {JSON.stringify(result, null, 2)}
                    </pre>
                  </div>
                </div>
              )}
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}
