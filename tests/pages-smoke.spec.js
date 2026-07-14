const { test, expect } = require("@playwright/test");

test("overview page has working assets and application links", async ({ page, request }, testInfo) => {
  await page.goto("./");
  await expect(page).toHaveTitle("Radiology Agent Tools");
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Bosniak-Klassifikation");
  await expect(page.getByRole("link", { name: "Bosniak-Rechner öffnen" }).first()).toBeVisible();
  await expect(page.getByText("gpt-5.6-sol", { exact: true })).toHaveCount(0);
  await expect(page.locator("body")).not.toContainText("transparent dokumentiert");
  await expect(page.getByText(/eine DICOM-Uploadfunktion besteht hier nicht/)).toBeVisible();
  await expect(page.getByText(/not approved medical devices/)).toBeVisible();

  const images = page.locator("main img");
  await expect(images).toHaveCount(2);
  for (let index = 0; index < 2; index += 1) {
    await expect(images.nth(index)).toBeVisible();
    expect(await images.nth(index).evaluate((image) => image.complete && image.naturalWidth > 0)).toBe(true);
  }

  const bosniakResponse = await request.get("./bosniak/");
  expect(bosniakResponse.ok()).toBe(true);
  const cssResponse = await request.get("./assets/site.css");
  expect(cssResponse.ok()).toBe(true);

  await page.screenshot({ path: testInfo.outputPath("overview.png"), fullPage: true });
});

test("Bosniak demo responds to a category IV input", async ({ page }, testInfo) => {
  await page.goto("./bosniak/");
  await expect(page).toHaveTitle("Bosniak 2019 Rechner");
  await page.locator('select[name="applicability"]').selectOption("yes");
  await page.locator('select[name="differentials"]').selectOption("yes");
  await page.locator('select[name="nodule"]').selectOption("acute");
  await expect(page.locator("#category-value")).toHaveText("IV");
  await expect(page.locator("#logic-list li")).not.toHaveCount(0);
  await expect(page.getByRole("heading", { name: "Medizinischer Hinweis" })).toBeVisible();
  await page.screenshot({ path: testInfo.outputPath("bosniak-category-iv.png"), fullPage: true });
});
