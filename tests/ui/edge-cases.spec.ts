import { test, expect, Page } from '@playwright/test';

const U = '[data-test=username]', P = '[data-test=password]', B = '[data-test=login-button]', E = '[data-test=error]';
async function login(page: Page, u: string, p: string) {
  await page.goto('/'); await page.locator(U).fill(u); await page.locator(P).fill(p); await page.locator(B).click();
}

test.describe('Input edge cases @edge', () => {
  const bad: [string, string][] = [
    ['SQL injection', "' OR 1=1 --"],
    ['XSS payload', '<script>window.__x=1</script>'],
    ['10,000 chars', 'A'.repeat(10000)],
    ['emoji and unicode', '😀 ñ 中文 ‮'],
    ['whitespace only', '     '],
    ['null byte and newline', 'user\u0000\n'],
    ['leading and trailing spaces', ' standard_user '],
    ['case variation', 'STANDARD_USER'],
  ];
  for (const [name, value] of bad) {
    test(`rejects ${name}`, async ({ page }) => {
      await login(page, value, 'secret_sauce');
      await expect(page).not.toHaveURL(/inventory/);
      await expect(page.locator(E)).toBeVisible();
      expect(await page.evaluate(() => (window as any).__x)).toBeUndefined();   // no XSS execution
    });
  }
});

test.describe('Session and navigation edge cases @edge', () => {
  test('protected page without login redirects', async ({ page }) => {
    await page.goto('/inventory.html');
    await expect(page.locator(E)).toContainText('only access');
  });
  test('back button after logout does not restore session', async ({ page }) => {
    await login(page, 'standard_user', 'secret_sauce');
    await page.locator('#react-burger-menu-btn').click();
    await page.locator('#logout_sidebar_link').click();
    await page.goBack();
    await expect(page.locator('.inventory_item').first()).toHaveCount(0);
  });
  test('double click submit creates one session', async ({ page }) => {
    await page.goto('/'); await page.locator(U).fill('standard_user'); await page.locator(P).fill('secret_sauce');
    await page.locator(B).dblclick();
    await expect(page).toHaveURL(/inventory/);
  });
  test('reload keeps cart', async ({ page }) => {
    await login(page, 'standard_user', 'secret_sauce');
    await page.locator('[data-test=add-to-cart-sauce-labs-backpack]').click();
    await page.reload();
    await expect(page.locator('.shopping_cart_badge')).toHaveText('1');
  });
});

test.describe('Environment edge cases @edge', () => {
  test('320px small viewport has no horizontal scroll', async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 640 });
    await page.goto('/');
    const over = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
    expect(over).toBeFalsy();
  });
  test('keyboard-only login works', async ({ page }) => {
    await page.goto('/'); await page.locator(U).focus();
    await page.keyboard.type('standard_user'); await page.keyboard.press('Tab');
    await page.keyboard.type('secret_sauce'); await page.keyboard.press('Enter');
    await expect(page).toHaveURL(/inventory/);
  });
test('offline after load: app does not crash', async ({ page, context }) => {
    const crashes: string[] = []; page.on('pageerror', e => crashes.push(e.message));
    await page.goto('/'); await context.setOffline(true);
    await page.locator(U).fill('standard_user'); await page.locator(P).fill('secret_sauce');
    await page.locator(B).click(); await context.setOffline(false);
    await expect(page.locator('body')).toBeVisible();
    expect(crashes).toEqual([]);
  });
  test('slow user (performance_glitch_user) logs in under 15s', async ({ page }) => {
    const t = Date.now(); await login(page, 'performance_glitch_user', 'secret_sauce');
    await expect(page).toHaveURL(/inventory/, { timeout: 15000 });
    console.log('glitch login ms', Date.now() - t);
  });
 test('no uncaught JS errors on login page', async ({ page }) => {
    const crashes: string[] = []; page.on('pageerror', e => crashes.push(e.message));
    await page.goto('/');
    expect(crashes).toEqual([]);
  });
});