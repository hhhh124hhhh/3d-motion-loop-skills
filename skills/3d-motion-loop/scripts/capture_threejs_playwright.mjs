/**
 * Template for fixed-step Three.js / WebGL motion capture via Playwright + ffmpeg.
 * Requires your page to optionally expose a deterministic frame stepper or record live frames.
 *
 * Usage:
 *   npm i -D playwright
 *   node capture_threejs_playwright.mjs --url http://127.0.0.1:4173 --out captures/threejs --frames 180 --fps 30
 *
 * Optional page hook (recommended for deterministic takes):
 *   window.__CAPTURE_STEP__(dtSeconds) // advances game clock by dt and renders one frame
 */
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { chromium } from "playwright";

function arg(name, fallback) {
  const idx = process.argv.indexOf(name);
  return idx >= 0 && process.argv[idx + 1] ? process.argv[idx + 1] : fallback;
}

const url = arg("--url", "http://127.0.0.1:4173");
const outDir = path.resolve(arg("--out", "captures/threejs"));
const framesDir = path.join(outDir, "frames");
const frames = Number(arg("--frames", "180"));
const fps = Number(arg("--fps", "30"));
const width = Number(arg("--width", "1280"));
const height = Number(arg("--height", "720"));
const waitMs = Number(arg("--wait-ms", "1500"));

fs.mkdirSync(framesDir, { recursive: true });

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width, height } });
await page.goto(url, { waitUntil: "domcontentloaded" });
await page.waitForTimeout(waitMs);

const hasStepper = await page.evaluate(() => typeof window.__CAPTURE_STEP__ === "function");
const dt = 1 / fps;

for (let i = 0; i < frames; i++) {
  if (hasStepper) {
    await page.evaluate((step) => window.__CAPTURE_STEP__(step), dt);
  } else {
    await page.waitForTimeout(Math.round(dt * 1000));
  }
  const file = path.join(framesDir, `frame_${String(i).padStart(5, "0")}.png`);
  await page.screenshot({ path: file });
}

await browser.close();

const mp4 = path.join(outDir, "take.mp4");
execFileSync(
  "ffmpeg",
  [
    "-y", "-v", "error", "-nostdin",
    "-framerate", String(fps),
    "-i", path.join(framesDir, "frame_%05d.png"),
    "-c:v", "libx264", "-preset", "fast", "-crf", "16",
    "-pix_fmt", "yuv420p", mp4,
  ],
  { stdio: "inherit" },
);

console.log(JSON.stringify({ video: mp4, frames, fps, deterministicStepper: hasStepper }));
