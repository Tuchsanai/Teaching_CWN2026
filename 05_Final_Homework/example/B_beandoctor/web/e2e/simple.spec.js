const { test, expect } = require('@playwright/test');
const path = require('path');
async function login(page) { await page.goto('/'); await page.getByTestId('username').fill('member1'); await page.getByTestId('login').click(); }
test('TC-1 เปิดหน้าแรก', async ({ page }) => {
  await page.goto('/'); await expect(page.getByTestId('login')).toBeVisible(); await page.waitForTimeout(800);
});
test('TC-2 ล็อกอินแล้วอัปโหลด ok90.png ได้ OK', async ({ page }) => {
  await login(page); await page.getByTestId('file').setInputFiles(path.join(__dirname, '../fixtures/ok90.png'));
  await expect(page.getByTestId('status')).toHaveText('OK'); await page.waitForTimeout(800);
});
test('TC-3 อัปโหลด rust85.png ได้ ALERT', async ({ page }) => {
  await login(page); await page.getByTestId('file').setInputFiles(path.join(__dirname, '../fixtures/rust85.png'));
  await expect(page.getByTestId('status')).toHaveText('ALERT'); await page.waitForTimeout(800);
});
