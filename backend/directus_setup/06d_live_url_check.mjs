// Tests frontend/lib/live-url.ts (the address behind the "View live site" button) with the real file, transpiled.
//   node 06d_live_url_check.mjs <frontend dir>
import { readFileSync, writeFileSync, mkdtempSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const frontend = process.argv[2];
const ts = createRequire(join(frontend, "package.json"))("typescript");
const dir = mkdtempSync(join(tmpdir(), "live-"));
writeFileSync(join(dir, "live-url.mjs"), ts.transpileModule(readFileSync(join(frontend, "lib", "live-url.ts"), "utf8"), { compilerOptions: { module: "esnext", target: "es2022" } }).outputText);
const { liveUrl } = await import(pathToFileURL(join(dir, "live-url.mjs")).href);

const at = (hostname, port, pathname, search = "", protocol = "http:") => ({ protocol, hostname, port, pathname, search });
const cases = [
  ["dev: localhost -> 127.0.0.1, path and query kept", liveUrl(at("localhost", "3000", "/subjects/engineering", "?from=india")), "http://127.0.0.1:3000/subjects/engineering?from=india"],
  ["dev: 127.0.0.1 -> localhost", liveUrl(at("127.0.0.1", "3000", "/universities")), "http://localhost:3000/universities"],
  ["production: configured live address wins", liveUrl(at("example.com", "", "/subjects", "?x=1", "https:"), "https://live.example.com"), "https://live.example.com/subjects?x=1"],
  ["production: trailing slash of the setting is tidied", liveUrl(at("example.com", "", "/a", "", "https:"), "https://live.example.com/"), "https://live.example.com/a"],
  ["production: blank setting + real domain = no button (never a link that shows drafts)", liveUrl(at("example.com", "", "/a", "", "https:"), "  "), null],
  ["production: no setting + real domain = no button", liveUrl(at("www.example.com", "", "/a", "", "https:")), null],
  ["root page", liveUrl(at("localhost", "3000", "/")), "http://127.0.0.1:3000/"],
];
let bad = 0;
for (const [name, got, want] of cases) { const ok = got === want; bad += !ok; console.log(`${ok ? "PASS" : "FAIL"}  ${name}${ok ? "" : `  got ${got}, wanted ${want}`}`); }
process.exit(bad ? 1 : 0);
