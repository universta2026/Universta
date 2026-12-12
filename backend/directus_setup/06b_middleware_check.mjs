// Runs the REAL frontend/middleware.ts (transpiled) against the REAL API (API_URL, default http://127.0.0.1:8000/api).
// Only the Next.js classes NextResponse / NextRequest are replaced by tiny stand-ins. Called by 06b_tools_check.py:
//   node 06b_middleware_check.mjs <cases.json> <frontend dir> [middleware file]      cases: [{path, search?, expect: {kind, url?, status?}}]
import { readFileSync, writeFileSync, mkdtempSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const [casesFile, frontend, middlewareFile = join(frontend, "middleware.ts")] = process.argv.slice(2); // 3rd argument: test another copy of the file
const ts = createRequire(join(frontend, "package.json"))("typescript");
const dir = mkdtempSync(join(tmpdir(), "mw-"));
writeFileSync(join(dir, "next-server.mjs"), `
export class NextResponse {
  static next() { return { kind: "next" }; }
  static redirect(url, status) { return { kind: "redirect", url: String(url), status }; }
}`);
const js = ts.transpileModule(readFileSync(middlewareFile, "utf8"), { compilerOptions: { module: "esnext", target: "es2022" } })
  .outputText.replace('from "next/server"', 'from "./next-server.mjs"');
writeFileSync(join(dir, "middleware.mjs"), js);
const { middleware, config } = await import(pathToFileURL(join(dir, "middleware.mjs")).href);

const base = "http://localhost:3000";
const results = [];
for (const c of JSON.parse(readFileSync(casesFile, "utf8"))) {
  const url = new URL(base + c.path + (c.search ?? ""));
  const got = await middleware({ url: url.href, nextUrl: url });
  const ok = got.kind === c.expect.kind && (c.expect.url === undefined || got.url === c.expect.url) && (c.expect.status === undefined || got.status === c.expect.status);
  results.push({ path: c.path + (c.search ?? ""), ok, got, want: c.expect });
}
// the matcher decides which requests reach the middleware at all: evaluate it on real paths (a wrong escape once excluded every page)
const re = new RegExp("^" + config.matcher[0] + "$");
const wantMatch = { "/subjects": true, "/subjects/engineering/bachelors": true, "/study-abroad/germany": true, "/old-name": true, "/api/draft": false, "/api/revalidate": false, "/_next/static/chunks/main.js": false, "/universta-logo.png": false, "/favicon.ico": false };
const matcherErrors = Object.entries(wantMatch).filter(([p, want]) => re.test(p) !== want).map(([p, want]) => `${p} should ${want ? "" : "not "}match`);
console.log(JSON.stringify({ matcher: config.matcher, matcherErrors, results }));
