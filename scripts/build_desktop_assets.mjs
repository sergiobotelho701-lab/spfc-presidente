import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, "..");
const pythonBin = process.platform === "win32" ? "python" : "python3";

function walkFiles(dir, extFilter) {
  const results = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      if (entry.name === "__pycache__" || entry.name === "node_modules") continue;
      results.push(...walkFiles(full, extFilter));
    } else if (extFilter(entry.name)) {
      results.push(full);
    }
  }
  return results;
}

function copyFiltered(src, dst) {
  fs.mkdirSync(dst, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    if (entry.name === "__pycache__" || entry.name.endsWith(".pyc") || entry.name.endsWith(".pyo")) {
      continue;
    }
    const srcPath = path.join(src, entry.name);
    const dstPath = path.join(dst, entry.name);
    if (entry.isDirectory()) {
      copyFiltered(srcPath, dstPath);
    } else {
      fs.copyFileSync(srcPath, dstPath);
    }
  }
}

console.log("[build] Validando sintaxe Python...");
const pyFiles = [
  path.join(rootDir, "app.py"),
  ...walkFiles(path.join(rootDir, "game"), (n) => n.endsWith(".py")),
];
execFileSync(pythonBin, ["-m", "py_compile", ...pyFiles], { stdio: "inherit" });

console.log("[build] Validando sintaxe JavaScript...");
const jsFiles = [
  ...walkFiles(path.join(rootDir, "static", "js"), (n) => n.endsWith(".js")),
  ...walkFiles(path.join(rootDir, "electron"), (n) => n.endsWith(".cjs") || n.endsWith(".js")),
];
for (const file of jsFiles) {
  execFileSync(process.execPath, ["--check", file], { stdio: "inherit" });
}

console.log("[build] Verificando caminhos relativos em templates/index.html...");
const tplHtml = fs.readFileSync(path.join(rootDir, "templates", "index.html"), "utf-8");
if (tplHtml.includes('href="/static/') || tplHtml.includes('src="/static/')) {
  throw new Error("templates/index.html ainda contém caminhos absolutos '/static/'. Use './static/'.");
}

console.log("[build] Gerando dist/ com caminhos relativos...");
const distDir = path.join(rootDir, "dist");
fs.rmSync(distDir, { recursive: true, force: true });
fs.mkdirSync(distDir, { recursive: true });

fs.writeFileSync(
  path.join(distDir, "styles.css"),
  `:root { color-scheme: dark; }
html, body {
  margin: 0;
  height: 100%;
  background: #181518;
  color: #ece9ec;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  display: grid;
  place-items: center;
}
.splash {
  text-align: center;
  padding: 24px 32px;
  border: 1px solid #342c32;
  border-radius: 10px;
  background: #201c20;
}
.splash h1 {
  margin: 0 0 8px;
  font-size: 20px;
  letter-spacing: 0.04em;
}
.splash span { color: #d91e2a; }
.splash p { margin: 0; color: #9e969d; font-size: 13px; }
`,
  "utf-8"
);

fs.writeFileSync(
  path.join(distDir, "index.html"),
  `<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Presidente Tricolor — São Paulo FC</title>
<link rel="stylesheet" href="./styles.css" />
</head>
<body>
  <div class="splash">
    <h1>PRESIDENTE TRICOLOR <span>v9.5</span></h1>
    <p>Iniciando o gabinete presidencial...</p>
  </div>
</body>
</html>
`,
  "utf-8"
);

console.log("[build] Copiando backend Flask limpo para build-runtime/backend/...");
const backendDir = path.join(rootDir, "build-runtime", "backend");
fs.rmSync(backendDir, { recursive: true, force: true });
fs.mkdirSync(backendDir, { recursive: true });
fs.copyFileSync(path.join(rootDir, "app.py"), path.join(backendDir, "app.py"));
fs.copyFileSync(path.join(rootDir, "requirements.txt"), path.join(backendDir, "requirements.txt"));
copyFiltered(path.join(rootDir, "game"), path.join(backendDir, "game"));
copyFiltered(path.join(rootDir, "templates"), path.join(backendDir, "templates"));
copyFiltered(path.join(rootDir, "static"), path.join(backendDir, "static"));

console.log(`[build] OK — ${pyFiles.length} arquivos Python, ${jsFiles.length} arquivos JS validados.`);
