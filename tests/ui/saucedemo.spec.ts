import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

test.describe('Login @smoke', () => {
  test('valid user reaches inventory', async ({ page }) => {
    await page.goto('/');
    await page.locator('[data-test=username]').fill('standard_user');
    await page.locator('[data-test=password]').fill('secret_sauce');
    await page.locator('[data-test=login-button]').click();
    await expect(page).toHaveURL(/inventory/);
    await expect(page.locator('.inventory_item')).toHaveCount(6);
  });
  test('locked user sees error', async ({ page }) => {
    await page.goto('/');
    await page.locator('[data-test=username]').fill('locked_out_user');
    await page.locator('[data-test=password]').fill('secret_sauce');
    await page.locator('[data-test=login-button]').click();
    await expect(page.locator('[data-test=error]')).toContainText('locked out');
  });
  test('empty submit validates', async ({ page }) => {
    await page.goto('/');
    await page.locator('[data-test=login-button]').click();
    await expect(page.locator('[data-test=error]')).toContainText('Username is required');
  });
});

test('cart flow @regression', async ({ page }) => {
  await page.goto('/');
  await page.locator('[data-test=username]').fill('standard_user');
  await page.locator('[data-test=password]').fill('secret_sauce');
  await page.locator('[data-test=login-button]').click();
  await page.locator('[data-test=add-to-cart-sauce-labs-backpack]').click();
  await expect(page.locator('.shopping_cart_badge')).toHaveText('1');
});

test('login page a11y report', async ({ page }) => {
  await page.goto('/');
  const r = await new AxeBuilder({ page }).analyze();
  console.log('axe violations:', r.violations.map(v => v.id));
  expect(r.violations.filter(v => v.impact === 'critical')).toEqual([]);
});

test('API contract via Playwright request @api', async ({ request }) => {
  const res = await request.get('https://restful-booker.herokuapp.com/ping');
  expect(res.status()).toBe(201);
});
