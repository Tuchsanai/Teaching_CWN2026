// อัดเดโมโหมด GPU: node scripts/demo-gpu.mjs <out_dir> <img1> <img2> <img3>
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
  const ctx = await browser.newContext({ viewport: { width: 1100, height: 700 }, recordVideo: { dir: vdir, size: { width: 1100, height: 700 } } });
  const page = await ctx.newPage();
  await page.goto(BASE);
  await page.waitForTimeout(800);
  await page.getByTestId('username').pressSequentially('somchai', { delay: 80 });
  await page.waitForTimeout(400);
  await page.getByTestId('login').click();
  await page.getByTestId('file').waitFor({ state: 'attached' });
  await page.waitForTimeout(1000);
  await page.getByTestId('file').setInputFiles(imgs[i]);
  await page.getByTestId('predict').waitFor();
  await page.waitForTimeout(1500); // ให้เห็นพรีวิว
  await page.getByTestId('predict').click();
  await page.getByTestId('status').waitFor({ timeout: 60000 });
  await page.waitForTimeout(600);
  await page.getByTestId('upstream').scrollIntoViewIfNeeded();
  const json = JSON.parse(await page.getByTestId('json').textContent());
  await page.waitForTimeout(3000); // ค้างหน้าผล
  await page.screenshot({ path: path.join(outDir, `demo-gpu-${n}.png`) });
  const video = page.video();
  await ctx.close();
  fs.renameSync(await video.path(), path.join(outDir, `demo-gpu-${n}.webm`));
  fs.rmSync(vdir, { recursive: true, force: true });
  results.push({ n, file: path.basename(imgs[i]), status: json.status, answer: json.answer, meta: json.meta, advice: JSON.parse(json.raw.text).advice_th });
}
await browser.close();
fs.writeFileSync(path.join(outDir, 'demo-gpu-results.json'), JSON.stringify(results, null, 2));
console.log(JSON.stringify(results, null, 2));
