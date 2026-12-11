// อัดเดโม streaming: node scripts/demo-stream.mjs <out_dir> <img1> <img2> <img3>
import { chromium } from '@playwright/test';
import fs from 'node:fs';
import path from 'node:path';
const [outDir, ...imgs] = process.argv.slice(2);
const BASE = process.env.BASE_URL || 'http://127.0.0.1:3461';
const browser = await chromium.launch();
const results = [];
for (let i = 0; i < imgs.length; i++) {
  const n = i + 1;
  const vdir = path.join(outDir, `vid-${n}`);
  const ctx = await browser.newContext({ viewport: { width: 1100, height: 760 }, recordVideo: { dir: vdir, size: { width: 1100, height: 760 } } });
  const page = await ctx.newPage();
  // บันทึกจังหวะที่ข้อความในกล่องเปลี่ยนจริงในเบราว์เซอร์ (เพื่อรายงานเท่านั้น ไม่ได้หน่วงอะไร)
  await page.addInitScript(() => {
    window.__frames = [];
    new MutationObserver(() => {
      const el = document.querySelector('[data-testid="stream-raw"]');
      if (el) { const t = el.textContent; const f = window.__frames; if (!f.length || f[f.length - 1].t !== t) f.push({ at: performance.now(), t }); }
    }).observe(document, { subtree: true, childList: true, characterData: true });
  });
  await page.goto(BASE);
  await page.waitForTimeout(700);
  await page.getByTestId('username').pressSequentially('somchai', { delay: 70 });
  await page.waitForTimeout(300);
  await page.getByTestId('login').click();
  await page.getByTestId('file').waitFor({ state: 'attached' });
  await page.waitForTimeout(800);
  await page.getByTestId('file').setInputFiles(imgs[i]);
  await page.getByTestId('predict').waitFor();
  await page.waitForTimeout(1200);
  await page.getByTestId('predict').click();
  await page.getByTestId('stream-box').waitFor();
  // ภาพนิ่งระหว่างกำลังวิ่ง: รอ token แรกแล้วถ่ายทันที (ถ้า stream จบก่อนถ่ายจะรายงานไว้)
  await page.waitForFunction(() => (document.querySelector('[data-testid="stream-raw"]')?.textContent || '').startsWith('{'), null, { polling: 'raf', timeout: 60000 });
  const midDone = await page.evaluate(() => document.querySelector('[data-testid="stream-box"] h2').textContent.includes('เสร็จ'));
  const midText = await page.getByTestId('stream-raw').textContent();
  await page.screenshot({ path: path.join(outDir, `demo-stream-${n}-mid.png`) });
  await page.getByTestId('status').waitFor({ timeout: 60000 });
  await page.waitForTimeout(500);
  await page.getByTestId('upstream').scrollIntoViewIfNeeded();
  const json = JSON.parse(await page.getByTestId('json').textContent());
  await page.waitForTimeout(3000);
  await page.screenshot({ path: path.join(outDir, `demo-stream-${n}.png`) });
  const frames = await page.evaluate(() => window.__frames.filter((f) => f.t.startsWith('{')).map((f) => ({ at: Math.round(f.at), len: f.t.length })));
  const video = page.video();
  await ctx.close();
  fs.renameSync(await video.path(), path.join(outDir, `demo-stream-${n}.webm`));
  fs.rmSync(vdir, { recursive: true, force: true });
  results.push({ n, file: path.basename(imgs[i]), status: json.status, answer: json.answer, meta: json.meta, advice: JSON.parse(json.raw.text).advice_th, mid: { done_at_capture: midDone, chars: midText.length }, dom_updates: frames });
}
await browser.close();
fs.writeFileSync(path.join(outDir, 'demo-stream-results.json'), JSON.stringify(results, null, 2));
console.log(JSON.stringify(results.map(({ dom_updates, ...r }) => ({ ...r, dom_updates: dom_updates.length })), null, 1));
