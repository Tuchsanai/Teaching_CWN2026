// TC-01..TC-10 ตาม MORETC — ภาพทดสอบสร้างด้วย scripts/make-fixtures.py
const { test, expect } = require('@playwright/test');
const path = require('path');
const fx = (f) => path.join(__dirname, 'fixtures', f);

async function login(page) {
  await page.goto('/');
  await page.getByTestId('username').fill('member1');
  await page.waitForTimeout(300);
  await page.getByTestId('login').click();
  await expect(page.getByTestId('file')).toBeAttached();
}
async function upload(page, file, expected) {
  await login(page);
  await page.getByTestId('file').setInputFiles(fx(file));
  await expect(page.getByTestId('status')).toHaveText(expected);
  await page.getByTestId('status').scrollIntoViewIfNeeded();
  await page.waitForTimeout(1200);
}

test('TC-01 เปิดหน้า login เห็นโลโก้และภาพ hero', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByTestId('logo')).toBeVisible();
  await expect(page.getByTestId('hero')).toBeVisible();
  await expect(page.getByTestId('login')).toBeVisible();
  for (const id of ['logo', 'hero']) {
    const w = await page.getByTestId(id).evaluate((el) => el.naturalWidth);
    expect(w).toBeGreaterThan(0);
  }
  await page.waitForTimeout(1200);
});

test('TC-02 ล็อกอินแล้วเข้าหน้าหลัก เห็นกล่องอัปโหลด', async ({ page }) => {
  await login(page);
  await expect(page.getByText('ลากและวางภาพใบถั่วที่นี่')).toBeVisible();
  await page.waitForTimeout(1200);
});

test('TC-03 rust85.jpg 500×500 → ALERT', async ({ page }) => { await upload(page, 'rust85.jpg', 'ALERT'); });
test('TC-04 als60.jpg → WARN', async ({ page }) => { await upload(page, 'als60.jpg', 'WARN'); });
test('TC-05 ok90.jpg → OK', async ({ page }) => { await upload(page, 'ok90.jpg', 'OK'); });
test('TC-06 ok50.jpg → WARN', async ({ page }) => { await upload(page, 'ok50.jpg', 'WARN'); });
test('TC-07 ok90_len10.jpg → WARN (R3)', async ({ page }) => {
  await upload(page, 'ok90_len10.jpg', 'WARN');
  await expect(page.getByTestId('json')).toContainText('"advice_len": 10');
});
test('TC-08 ok90.jpg 99×500 → INVALID', async ({ page }) => { await upload(page, 'small/ok90.jpg', 'INVALID'); });
test('TC-09 badjson.jpg → ERROR', async ({ page }) => {
  let calls = 0;
  page.on('request', (r) => { if (r.url().includes('/api/predict')) calls++; });
  await upload(page, 'badjson.jpg', 'ERROR');
  expect(calls).toBe(3); // G5 ลอง 3 ครั้ง
});
test('TC-10 ไฟล์ .txt และ JPG > 5 MB ถูกปฏิเสธ (G2)', async ({ page }) => {
  await login(page);
  await page.getByTestId('file').setInputFiles(fx('notes.txt'));
  await expect(page.getByTestId('error')).toContainText('JPG');
  await expect(page.getByTestId('status')).toHaveCount(0);
  await page.waitForTimeout(1200);
  await page.getByTestId('file').setInputFiles(fx('ok90_big.jpg'));
  await expect(page.getByTestId('error')).toContainText('5 MB');
  await expect(page.getByTestId('status')).toHaveCount(0);
  await page.waitForTimeout(1200);
});
