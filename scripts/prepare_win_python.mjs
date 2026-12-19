import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, "..");
const pythonBin = process.platform === "win32" ? "python" : "python3";

const PYTHON_VERSION = "3.12.8";
const EMBED_URL = `https://www.python.org/ftp/python/${PYTHON_VERSION}/python-${PYTHON_VERSION}-embed-amd64.zip`;
const CACHE_DIR = path.join(rootDir, ".cache", "desktop");
const ZIP_PATH = path.join(CACHE_DIR, `python-${PYTHON_VERSION}-embed-amd64.zip`);
const OUT_DIR = path.join(rootDir, "build-runtime", "python-win");
const SITE_PACKAGES = path.join(OUT_DIR, "Lib", "site-packages");

async function downloadFile(url, destPath) {
  console.log(`[python-win] Baixando ${url}...`);
  const res = await fetch(url);
  if (!res.ok) {
    throw new Error(`Falha ao baixar Python embeddable: HTTP ${res.status}`);
  }
  const buf = Buffer.from(await res.arrayBuffer());
  fs.mkdirSync(path.dirname(destPath), { recursive: true });
  const tmpPath = `${destPath}.tmp`;
  fs.writeFileSync(tmpPath, buf);
  fs.renameSync(tmpPath, destPath);
  console.log(`[python-win] Download concluído (${(buf.length / (1024 * 1024)).toFixed(1)} MB).`);
}

function extractZip(zipPath, destDir) {
  execFileSync(
    pythonBin,
    [
      "-c",
      "import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])",
      zipPath,
      destDir,
    ],
    { stdio: "inherit" }
  );
}

function assertExists(relPath) {
  const full = path.join(OUT_DIR, relPath);
  if (!fs.existsSync(full)) {
    throw new Error(`[python-win] Arquivo obrigatório ausente: ${full}`);
  }
}

async function main() {
  if (!fs.existsSync(ZIP_PATH) || fs.statSync(ZIP_PATH).size < 1_000_000) {
    await downloadFile(EMBED_URL, ZIP_PATH);
  } else {
    console.log(`[python-win] Usando cache local: ${ZIP_PATH}`);
  }

  console.log("[python-win] Extraindo runtime Python 3.12.8 x64 para build-runtime/python-win/...");
  fs.rmSync(OUT_DIR, { recursive: true, force: true });
  fs.mkdirSync(SITE_PACKAGES, { recursive: true });
  extractZip(ZIP_PATH, OUT_DIR);

  console.log("[python-win] Instalando wheels Windows (win_amd64 / cp312) de Flask e Colorama...");
  execFileSync(
    pythonBin,
    [
      "-m",
      "pip",
      "install",
      "--upgrade",
      "--only-binary=:all:",
      "--platform",
      "win_amd64",
      "--python-version",
      "312",
      "--implementation",
      "cp",
      "--abi",
      "cp312",
      "--target",
      SITE_PACKAGES,
      "flask",
      "colorama",
    ],
    { stdio: "inherit" }
  );

  // Ativa import site + caminhos relativos para site-packages e backend
  const pthLines = ["python312.zip", ".", "Lib/site-packages", "../backend", "import site", ""];
  fs.writeFileSync(path.join(OUT_DIR, "python312._pth"), pthLines.join("\r\n"), "utf-8");

  // Valida arquivos essenciais do runtime Windows
  assertExists("pythonw.exe");
  assertExists("python.exe");
  assertExists("python312.dll");
  assertExists("vcruntime140.dll");
  assertExists("python312._pth");
  assertExists(path.join("Lib", "site-packages", "flask", "__init__.py"));
  assertExists(path.join("Lib", "site-packages", "markupsafe", "__init__.py"));

  console.log("[python-win] Runtime Python 3.12.8 + Flask (win_amd64) pronto!");
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
