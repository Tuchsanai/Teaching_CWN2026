const { test, expect } = require('@playwright/test');
const path = require('path');
const fx = (...n) => path.join(__dirname, '..', 'fixtures', ...n);

async function login(page) {
  await page.goto('/');
  await page.getByTestId('username').fill('tester');
  await page.waitForTimeout(300);
  await page.getByTestId('login').click();
  await expect(page.getByTestId('file')).toBeAttached();
}

async function upload(page, file, expected) {
  await login(page);
  await page.getByTestId('file').setInputFiles(file);
  await expect(page.getByTestId('status')).toHaveText(expected);
  await page.getByTestId('status').scrollIntoViewIfNeeded();
  await page.waitForTimeout(1200);
}

test('TC-01 เปิดหน้า login เห็นโลโก้และภาพ hero', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByTestId('logo')).toBeVisible();
  await expect(page.getByTestId('hero')).toBeVisible();
  await expect(page.getByTestId('login')).toBeVisible();
  const ok = await page.getByTestId('hero').evaluate((i) => i.complete && i.naturalWidth > 0);
  expect(ok).toBe(true);
  await page.waitForTimeout(1200);
});

test('TC-02 ล็อกอินแล้วเข้าหน้าหลัก', async ({ page }) => {
  await login(page);
  await expect(page.getByTestId('file')).toBeAttached();
  await expect(page.locator('label:has(#site-file-input)')).toBeVisible();
  await expect(page.getByTestId('username')).toHaveCount(0);
  await page.waitForTimeout(1200);
});

const cases = [
  ['TC-03', 'e1_d1_w0.jpg', 'OK'],
  ['TC-04', 'e1_d1_w1.jpg', 'WARN'],
  ['TC-05', 'e2_d1_w1.jpg', 'ALERT'],
  ['TC-06', 'e0_d1_w0.jpg', 'WARN'],
  ['TC-07', 'e0_d2_w0.jpg', 'ALERT'],
  ['TC-08', 'e0_d0_w0.jpg', 'WARN'],
];
for (const [id, f, exp] of cases) {
  test(`${id} ${f} 640x640 → ${exp}`, async ({ page }) => upload(page, fx(f), exp));
}

test('TC-09 e1_d1_w0.jpg 640x319 → INVALID (R4)', async ({ page }) => {
  await upload(page, fx('small', 'e1_d1_w0.jpg'), 'INVALID');
});

test('TC-10 ไฟล์ .txt และ JPG > 5 MB ถูกปฏิเสธ (G2)', async ({ page }) => {
  await login(page);
  await page.getByTestId('file').setInputFiles(fx('notes.txt'));
  await expect(page.getByTestId('error')).toBeVisible();
  await expect(page.getByTestId('status')).toHaveCount(0);
  await page.waitForTimeout(1200);
  await page.getByTestId('file').setInputFiles(fx('big', 'e1_d1_w0.jpg'));
  await expect(page.getByTestId('error')).toContainText('5 MB');
  await expect(page.getByTestId('status')).toHaveCount(0);
  await page.waitForTimeout(1200);
  // ฝั่ง API ก็ต้องปฏิเสธ
  const r = await page.request.post('/api/predict', { multipart: { image: { name: 'notes.txt', mimeType: 'text/plain', buffer: Buffer.from('x') } } });
  expect(r.status()).toBe(415);
});
