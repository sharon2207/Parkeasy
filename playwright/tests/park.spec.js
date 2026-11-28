const { test, expect } = require('@playwright/test');

test.beforeEach(async ({ request }) => {
  const response = await request.post('/api/test/reset');
  expect(response.ok()).toBeTruthy();
});

test('dashboard shows seeded statistics and slots', async ({ page }) => {
  await page.goto('/');
  await expect(page.locator('#stat-total')).toHaveText('8');
  await expect(page.locator('#stat-available')).toHaveText('5');
  await expect(page.locator('#slot-grid article.slot-card')).toHaveCount(8);
  await expect(page.locator('#slot-A04')).toContainText('Maintenance');
});

test('filters show only available bike slots', async ({ page }) => {
  await page.goto('/');
  await page.locator('#filter-vehicle-type').selectOption('Bike');
  await page.locator('#filter-status').selectOption('Available');
  await page.locator('#apply-filters').click();
  await expect(page.locator('#slot-grid article.slot-card')).toHaveCount(3);
  await expect(page.locator('#slot-B02')).toBeVisible();
  await expect(page.locator('#slot-A01')).toHaveCount(0);
});

test('books a slot and releases it after cancellation', async ({ page, request }) => {
  await page.goto('/');
  await page.locator('#book-A03').click();
  await page.locator('#modal-vehicle-no').fill('KA03AB1234');
  await page.locator('#modal-duration').fill('2');
  await page.locator('#submit-booking').click();

  await expect(page.locator('#booking-confirmation')).toBeVisible();
  const bookingId = await page.locator('#booking-id').textContent();
  expect(bookingId).toMatch(/^PE-\d+$/);

  const bookingResponse = await request.get(`/api/bookings/${bookingId}`);
  expect((await bookingResponse.json()).status).toBe('Confirmed');

  await page.goto('/bookings');
  await page.locator(`#cancel-${bookingId}`).click();
  await expect(page.locator(`#row-${bookingId} .badge`)).toHaveText('Cancelled');

  const slotResponse = await request.get('/api/slots/A03');
  expect((await slotResponse.json()).status).toBe('Available');
});
