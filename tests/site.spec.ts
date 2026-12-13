import { test, expect } from "@playwright/test";

test("renders all sections, local assets and both Pitch Deck PDFs without browser errors", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toContainText(
    "Breakthroughs.",
  );
  for (const id of [
    "trust-crisis",
    "workflow-scroll-track",
    "pillars",
    "use-cases",
    "security",
    "foundation",
  ])
    await expect(page.locator(`#${id}`)).toHaveCount(1);
  expect((await page.request.get("/logo.svg")).status()).toBe(200);
  await page.locator(".header-cta").click();
  await expect(page).toHaveURL(/\/pitch-deck\/$/);
  await expect(
    page.getByRole("heading", { name: "Pitch Deck", exact: true }),
  ).toBeVisible();
  for (const language of ["EN", "PL", "EN"]) {
    await page
      .getByRole("link", {
        name: language === "EN" ? "English (EN)" : "Polski (PL)",
        exact: true,
      })
      .click();
    const pdfPath = `/Serenith%20Pitch%20Deck%20${language}.pdf`;
    const pdfLink = page.getByRole("link", {
      name: language === "EN" ? "Open PDF" : "Otwórz PDF",
    });
    await expect(pdfLink).toHaveAttribute("href", pdfPath);
    await expect(pdfLink).toHaveAttribute("target", "_blank");
    const pdf = await page.request.get(pdfPath);
    expect(pdf.status()).toBe(200);
    expect(pdf.headers()["content-type"]).toBe("application/pdf");
    expect((await pdf.body()).subarray(0, 5).toString()).toBe("%PDF-");
    const viewer = page.getByTitle(
      `Serenith Pitch Deck ${language} PDF viewer`,
    );
    await expect(viewer).toBeVisible();
    await expect(viewer).toHaveAttribute("src", `${pdfPath}#view=FitH`);
    const downloadLink = page.getByRole("link", {
      name: language === "EN" ? "Download PDF" : "Pobierz PDF",
    });
    await expect(downloadLink).toHaveAttribute("href", pdfPath);
    const downloadEvent = page.waitForEvent("download");
    await downloadLink.click();
    expect((await downloadEvent).suggestedFilename()).toBe(
      `Serenith Pitch Deck ${language}.pdf`,
    );
  }
  expect(errors).toEqual([]);
});

test("Pitch Deck language links work without JavaScript on a small phone and survive reload", async ({
  browser,
}) => {
  const context = await browser.newContext({
    javaScriptEnabled: false,
    viewport: { width: 320, height: 568 },
  });
  try {
    const page = await context.newPage();
    await page.goto("/pitch-deck/");
    await page.getByRole("link", { name: "Polski (PL)", exact: true }).click();
    await expect(page).toHaveURL(/\/pitch-deck\/pl\/$/);
    await page.reload();
    await expect(
      page.getByRole("link", { name: "Polski (PL)", exact: true }),
    ).toHaveAttribute("aria-current", "page");
    await expect(
      page.getByTitle("Serenith Pitch Deck PL PDF viewer"),
    ).toHaveAttribute("src", "/Serenith%20Pitch%20Deck%20PL.pdf#view=FitH");
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    await page.getByRole("link", { name: "English (EN)", exact: true }).click();
    await expect(
      page.getByTitle("Serenith Pitch Deck EN PDF viewer"),
    ).toBeVisible();
    await page.goto("/litepaper/");
    await expect(
      page.getByRole("heading", { name: "Pitch Deck", exact: true }),
    ).toBeVisible();
  } finally {
    await context.close();
  }
});

test("journey controls move through all six stages and reverse correctly", async ({
  page,
}) => {
  await page.goto("/");
  await page.locator(".hero-actions .button-primary").click();
  const labels = ["Local", "MRL", "TFHE", "Escrow", "Match", "NDA"];
  for (const index of [0, 1, 2, 3, 4, 5, 0]) {
    const button = page.getByRole("button", {
      name: `Stage ${index + 1}: ${labels[index]}`,
      exact: true,
    });
    await button.click();
    await expect(button).toHaveAttribute("aria-current", "step");
    await expect(page.locator(".workflow-visual")).toHaveAttribute(
      "data-stage",
      String(index),
    );
    await expect(page.locator(".scene-layer.is-visible")).toHaveCount(1);
  }
});

test("scroll thresholds drive progressive matching and reverse to pending", async ({
  page,
}) => {
  await page.goto("/");
  // Let Lenis initialize before driving the native position used by ScrollTrigger.
  await page
    .getByRole("button", { name: "Stage 5: Match", exact: true })
    .click();
  await expect(page.locator(".workflow-visual")).toHaveAttribute(
    "data-stage",
    "4",
  );
  // A stage becomes active before its smooth navigation finishes. Wait for
  // Lenis to settle so a native test scroll is not overwritten by that tween.
  await expect(page.locator("html")).not.toHaveClass(/lenis-scrolling/);
  for (const [progress, passed] of [
    [0.73, 1],
    [0.78, 2],
    [0.83, 2],
    [0.7, 0],
  ]) {
    await page.evaluate((value) => {
      const track = document.querySelector<HTMLElement>(
        "#workflow-scroll-track",
      )!;
      window.scrollTo(
        0,
        track.offsetTop + (track.offsetHeight - innerHeight) * value,
      );
    }, progress);
    await expect(
      page
        .locator(".scene-layer.is-visible")
        .getByText("PASSED", { exact: true }),
    ).toHaveCount(passed);
    if (progress === 0.83)
      await expect(
        page
          .locator(".scene-layer.is-visible")
          .getByText("CONFIRMED", { exact: true }),
      ).toBeVisible();
  }
});

test("sector tabs support mouse and keyboard selection", async ({ page }) => {
  await page.goto("/");
  const tabs = page.getByRole("tab");
  await expect(tabs).toHaveText([
    "01Big Pharma & biotech",
    "02Insurance",
    "03Banks & AML",
  ]);
  await tabs.nth(1).click();
  await expect(page.getByRole("tabpanel")).toContainText("Separate claims.");
  await tabs.nth(1).press("ArrowRight");
  await expect(tabs.nth(2)).toBeFocused();
  await expect(tabs.nth(2)).toHaveAttribute("aria-selected", "true");
  await expect(page.getByRole("tabpanel")).toContainText("Across banks.");
  await tabs.nth(2).press("ArrowRight");
  await expect(tabs.nth(0)).toBeFocused();
  await expect(page.getByRole("tabpanel")).toContainText("A shelved asset.");
  await tabs.nth(0).press("End");
  await expect(page.getByRole("tabpanel")).toContainText("Across banks.");
  await tabs.nth(2).press("Home");
  await expect(page.getByRole("tabpanel")).toContainText("A shelved asset.");
});

test("mobile navigation, workflow and page fit a narrow screen", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await page.getByRole("button", { name: "Open navigation" }).click();
  await expect(
    page.getByRole("navigation", { name: "Main navigation" }),
  ).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(
    page.getByRole("button", { name: "Open navigation" }),
  ).toBeFocused();
  await page.getByRole("button", { name: "Open navigation" }).click();
  await page
    .getByRole("navigation", { name: "Main navigation" })
    .getByRole("link", { name: "The protocol" })
    .click();
  await expect(
    page.getByRole("button", { name: "Open navigation" }),
  ).toHaveAttribute("aria-expanded", "false");
  await page
    .getByRole("button", { name: "Stage 3: TFHE", exact: true })
    .click();
  await expect(page.locator(".workflow-visual")).toHaveAttribute(
    "data-stage",
    "2",
  );
  const bounds = await page.locator(".journey-nav").boundingBox();
  expect(bounds!.y + bounds!.height).toBeLessThanOrEqual(844);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
});

test("reduced motion exposes every step without the long scroll track", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await expect(page.locator(".workflow-track")).toHaveClass(/reduced-motion/);
  expect(
    await page.locator(".workflow-track").evaluate((el) => el.clientHeight),
  ).toBeLessThan(1500);
  await page.getByRole("button", { name: "Stage 6: NDA", exact: true }).click();
  await expect(page.locator(".workflow-visual")).toHaveAttribute(
    "data-stage",
    "5",
  );
  await expect(page.locator(".stage-narrative h2")).toContainText(
    "Single-Bit Reveal",
  );
  await page
    .getByRole("button", { name: "Stage 1: Local", exact: true })
    .click();
  await expect(page.locator(".workflow-visual")).toHaveAttribute(
    "data-stage",
    "0",
  );
});

test("small phone keeps the workflow controls in the viewport", async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 568 });
  await page.goto("/");
  await page.getByRole("button", { name: "Stage 2: MRL", exact: true }).click();
  await expect(page.locator(".workflow-visual")).toHaveAttribute(
    "data-stage",
    "1",
  );
  const bounds = await page.locator(".journey-nav").boundingBox();
  expect(bounds!.y + bounds!.height).toBeLessThanOrEqual(568);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
});

test("hero headline remains fully readable at narrow mobile widths", async ({
  page,
}) => {
  for (const width of [320, 390, 768]) {
    await page.setViewportSize({ width, height: 844 });
    await page.goto("/");
    await page.evaluate(() => document.fonts.ready);
    const bounds = await page.locator("h1").evaluate((heading) => {
      const range = document.createRange();
      range.selectNodeContents(heading);
      return Array.from(range.getClientRects(), (rect) => ({
        left: rect.left,
        right: rect.right,
      }));
    });
    for (const rect of bounds) {
      expect(rect.left).toBeGreaterThanOrEqual(0);
      expect(rect.right).toBeLessThanOrEqual(width);
    }
  }
});
