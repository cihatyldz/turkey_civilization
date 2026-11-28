// Chromium tabanlı tarayıcıyı (Edge/Chrome) DevTools protokolüyle süren küçük test kütüphanesi.
// Tarayıcı: TURKCIV_BROWSER ortam değişkeni ya da bilinen kurulum yolları. Site: TURKCIV_TEST_URL (varsayılan localhost:8765).
import { spawn } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const CANDIDATES = [
  process.env.TURKCIV_BROWSER,
  "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/google-chrome",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
].filter(Boolean);

export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export async function launch({ base = process.env.TURKCIV_TEST_URL || "http://localhost:8765/", out = "screenshots",
  port = 9300 + Math.floor(Math.random() * 600) } = {}) {
  const exe = CANDIDATES.find((p) => existsSync(p));
  if (!exe) throw new Error("Chromium tabanlı tarayıcı bulunamadı; TURKCIV_BROWSER ile yolunu verin");
  mkdirSync(out, { recursive: true });
  const profile = mkdtempSync(join(tmpdir(), "turkciv-cdp-"));
  const proc = spawn(exe, ["--headless=new", "--disable-gpu", `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, "about:blank"], { stdio: "ignore" });
  let targets = [];
  for (let k = 0; k < 40; k++) {
    try { targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); if (targets.some((t) => t.type === "page")) break; } catch {}
    await sleep(250);
  }
  const ws = new WebSocket(targets.find((t) => t.type === "page").webSocketDebuggerUrl);
  await new Promise((r) => (ws.onopen = r));
  let id = 0;
  const pending = new Map();
  const errors = [];
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
    if (msg.method === "Runtime.exceptionThrown") errors.push(msg.params.exceptionDetails.exception?.description || msg.params.exceptionDetails.text);
    if (msg.method === "Runtime.consoleAPICalled" && msg.params.type === "error") errors.push(msg.params.args.map((a) => a.value ?? a.description).join(" "));
    if (msg.method === "Log.entryAdded" && msg.params.entry.level === "error") errors.push(msg.params.entry.text + " " + (msg.params.entry.url || ""));
  };
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  await send("Runtime.enable");
  await send("Log.enable");
  await send("Page.enable");
  const api = {
    send, errors,
    async evaluate(expr) {
      const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
      if (r.result?.exceptionDetails) errors.push("evaluate: " + (r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text));
      return r.result?.result?.value;
    },
    async shot(name) {
      const r = await send("Page.captureScreenshot", { format: "png" });
      writeFileSync(join(out, name), Buffer.from(r.result.data, "base64"));
      console.log("görüntü:", name);
    },
    async view(w, h, dpr = 1, mobile = false) {
      await send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: dpr, mobile });
      await send("Emulation.setTouchEmulationEnabled", { enabled: mobile });
    },
    async go(hash = "") {
      await send("Page.navigate", { url: base + "?t=" + Date.now() + hash });
      for (let k = 0; k < 75; k++) { if (await api.evaluate("!!window.turkciv && document.getElementById('loading').hidden")) break; await sleep(200); }
      await sleep(1200);
    },
    // Gerçek fare tıklaması (öğeyi görünür alana kaydırıp ortasına). element.click()'ten farkı: belge düzeyindeki
    // dinleyiciler ve koordinat temelli davranış da kullanıcıdaki gibi çalışır.
    async click(sel) {
      const p = await api.evaluate(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); if (!e) return null;
        e.scrollIntoView({ block: "center" }); const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()`);
      if (!p) { errors.push(`tıklanacak öğe yok: ${sel}`); return; }
      for (const type of ["mousePressed", "mouseReleased"]) await send("Input.dispatchMouseEvent", { type, x: p[0], y: p[1], button: "left", clickCount: 1 });
      await sleep(250);
    },
    async downloadsTo(dir) {
      await send("Browser.setDownloadBehavior", { behavior: "allow", downloadPath: dir });
    },
    close() { ws.close(); proc.kill(); },
  };
  return api;
}

export function report(t) {
  console.log("HATALAR:", t.errors.length ? JSON.stringify(t.errors, null, 1) : "yok");
  t.close();
  process.exit(t.errors.length ? 1 : 0);
}
