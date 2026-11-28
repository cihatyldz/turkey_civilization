// Tüm tarayıcı senaryolarını sırayla çalıştırır ve özetler. Önce sunucu açık olmalı: `turkciv serve --port 8765`.
// Kullanım: node tests/browser/run.mjs [senaryo …]   (ör. node tests/browser/run.mjs report fires)
import { spawnSync } from "node:child_process";
import { readdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const out = resolve(process.env.TURKCIV_SCREENSHOTS || "screenshots");
const url = process.env.TURKCIV_TEST_URL || "http://localhost:8765/";

try {
  const r = await fetch(url + "data/nation.json");
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
} catch (err) {
  console.error(`Site açılamadı (${url}): ${err.message}\nÖnce sunucuyu başlatın: turkciv serve --port 8765`);
  process.exit(2);
}

const wanted = process.argv.slice(2);
const files = readdirSync(here).filter((f) => f.endsWith(".mjs") && !["cdplib.mjs", "run.mjs"].includes(f))
  .filter((f) => !wanted.length || wanted.includes(f.replace(/\.mjs$/, "")));
let failed = 0;
for (const f of files) {
  const r = spawnSync(process.execPath, [join(here, f), out], { encoding: "utf8", timeout: 240000 });
  const ok = r.status === 0;
  if (!ok) failed++;
  console.log(`${ok ? "✔" : "✘"} ${f}`);
  if (!ok) console.log((r.stdout || "") + (r.stderr || ""));
}
console.log(`\n${files.length - failed}/${files.length} senaryo geçti · ekran görüntüleri: ${out}`);
process.exit(failed ? 1 : 0);
