// Runs the REAL browser-side code (frontend/lib/stega.ts, visual-editing.ts, stega-dom.ts) on a page rendered by the site in
// preview mode. Called by 05_wiring_check.py:  node 05_dom_check.mjs <html file> <frontend dir>
// Needs jsdom:  cd frontend && npm i --no-save jsdom
import { readFileSync, writeFileSync, mkdtempSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const [htmlFile, frontend] = process.argv.slice(2);
const require = createRequire(join(frontend, "package.json"));
const ts = require("typescript");
const { JSDOM } = require("jsdom");

// transpile the three modules to plain JS next to each other (alias @/lib/x -> ./x.mjs)
const dir = mkdtempSync(join(tmpdir(), "stega-"));
for (const f of ["stega", "visual-editing", "stega-dom"]) {
  const src = readFileSync(join(frontend, "lib", `${f}.ts`), "utf8");
  const js = ts.transpileModule(src, { compilerOptions: { module: "esnext", target: "es2022" } }).outputText.replace(/from "@\/lib\/([\w-]+)"/g, 'from "./$1.mjs"');
  writeFileSync(join(dir, `${f}.mjs`), js);
}
const { tagMarkedText } = await import(pathToFileURL(join(dir, "stega-dom.mjs")).href);

const dom = new JSDOM(readFileSync(htmlFile, "utf8"));
const doc = dom.window.document;
const before = doc.querySelectorAll("[data-directus]").length;
const added = tagMarkedText(doc);
const again = tagMarkedText(doc); // second pass must find nothing new (the observer relies on it)
const found = [...doc.querySelectorAll("[data-directus]")].map((e) => {
  const m = Object.fromEntries(e.getAttribute("data-directus").split(";").map((p) => p.split(/:(.*)/s).slice(0, 2)));
  return { collection: m.collection, item: m.item, fields: m.fields, mode: m.mode, tag: e.tagName.toLowerCase(), text: e.textContent.replace(/[⁠-⁤​-‍]/g, "").trim().slice(0, 60) };
});
console.log(JSON.stringify({ before, added, again, found }));
