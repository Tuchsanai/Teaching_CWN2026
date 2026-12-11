const { test, expect } = require('@playwright/test');
const path = require('path');
const fx = (n) => path.join(__dirname, '..', 'fixtures', n);

async function login(page) {
  await page.goto('/');
  await page.getByTestId('username').fill('tester');
  await page.getByTestId('login').click();
}

test('TC-1 เปิดหน้าแรก', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByRole('heading')).toContainText('Login');
  await page.waitForTimeout(800);
});

test('TC-2 ล็อกอินแล้วอัปโหลดภาพ → OK', async ({ page }) => {
  await login(page);
  await page.getByTestId('file').setInputFiles(fx('e1_d1_w0.png'));
  await expect(page.getByTestId('status')).toHaveText('OK');
  await page.waitForTimeout(800);
});

test('TC-3 อัปโหลดภาพ → ALERT', async ({ page }) => {
  await login(page);
  await page.getByTestId('file').setInputFiles(fx('e2_d1_w1.png'));
  await expect(page.getByTestId('status')).toHaveText('ALERT');
  await page.waitForTimeout(800);
});
