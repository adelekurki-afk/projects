// Screenshot every slide of a deck at 1920x1080.
// Usage: node scripts/screenshot.mjs <deck.html> <output-dir> [light|dark|maker]
import { mkdirSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { chromium } from "playwright";

const [deck, outDir = "screenshots", mode = "light"] = process.argv.slice(2);
if (!deck) {
  console.error("Usage: node scripts/screenshot.mjs <deck.html> <output-dir> [light|dark|maker]");
  process.exit(1);
}

mkdirSync(outDir, { recursive: true });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
const url = `${pathToFileURL(resolve(deck)).href}?mode=${mode}`;
await page.goto(`${url}#1`);
await page.evaluate(() => document.fonts.ready);
const count = await page.locator(".slide").count();

for (let i = 1; i <= count; i++) {
  await page.evaluate((n) => { location.hash = `#${n}`; }, i);
  await page.waitForFunction((n) => document.querySelectorAll(".slide")[n - 1].classList.contains("is-active"), i);
  await page.waitForFunction(() => [...document.images].every((img) => img.complete));
  const layout = await page.locator(".slide.is-active").getAttribute("data-layout");
  const file = `${outDir}/${String(i).padStart(2, "0")}-${layout}-${mode}.png`;
  await page.screenshot({ path: file });
  console.log(file);
}

await browser.close();
