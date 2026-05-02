import { cpSync, existsSync, mkdirSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";

const rootDir = process.cwd();
const distDir = resolve(rootDir, "app", "dist");
const docsDir = resolve(rootDir, "docs");

if (!existsSync(distDir)) {
  console.error("Missing app/dist. Run the frontend build before syncing GitHub Pages files.");
  process.exit(1);
}

mkdirSync(docsDir, { recursive: true });
for (const entry of readdirSync(docsDir)) {
  rmSync(resolve(docsDir, entry), { recursive: true, force: true });
}
cpSync(distDir, docsDir, { recursive: true });
cpSync(resolve(docsDir, "index.html"), resolve(docsDir, "404.html"));
writeFileSync(resolve(docsDir, ".nojekyll"), "");

console.log("GitHub Pages files synced to docs/.");
