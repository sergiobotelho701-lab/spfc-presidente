"use strict";

const { app, BrowserWindow, dialog, Menu, shell } = require("electron");
const { spawn, spawnSync } = require("node:child_process");
const fs = require("node:fs");
const http = require("node:http");
const net = require("node:net");
const path = require("node:path");

const PREFERRED_PORT = 17830;
const FALLBACK_PORT_END = 17845;
const BACKEND_TIMEOUT_MS = 30000;
const BG_COLOR = "#181518";
const DEV_MODE = !app.isPackaged || process.argv.includes("--dev") || process.env.SPFC_DEBUG === "1";

let mainWindow = null;
let backendProcess = null;
let backendPort = null;
let backendExited = false;
let backendExitCode = null;
let backendLogTail = "";
let isShuttingDown = false;

const hasSingleInstanceLock = app.requestSingleInstanceLock();
if (!hasSingleInstanceLock) {
  app.quit();
} else {
  app.on("second-instance", () => {
    if (!mainWindow) return;
    if (mainWindow.isMinimized()) mainWindow.restore();
    if (!mainWindow.isVisible()) mainWindow.show();
    mainWindow.focus();
  });

  app.whenReady().then(bootstrap).catch((err) => {
    showStartupError(`Erro inesperado ao iniciar o Presidente Tricolor:\n\n${err.message || err}`);
    stopBackend();
    app.quit();
  });

  app.on("before-quit", () => {
    isShuttingDown = true;
    stopBackend();
  });

  app.on("will-quit", () => {
    isShuttingDown = true;
    stopBackend();
  });

  app.on("window-all-closed", () => {
    isShuttingDown = true;
    stopBackend();
    app.quit();
  });

  process.on("exit", () => {
    stopBackend();
  });
}

function appendLog(chunk) {
  const txt = String(chunk || "");
  if (!txt) return;
  backendLogTail = (backendLogTail + txt).slice(-4096);
}

function showStartupError(message) {
  try {
    dialog.showErrorBox("Presidente Tricolor — Erro ao iniciar", message);
  } catch {
    console.error(message);
  }
}

function tryListenPort(port) {
  return new Promise((resolve) => {
    const server = net.createServer();
    server.unref();
    server.once("error", () => resolve(null));
    server.listen(port, "127.0.0.1", () => {
      const addr = server.address();
      const chosen = typeof addr === "object" && addr ? addr.port : port;
      server.close(() => resolve(chosen));
    });
  });
}

async function findPort() {
  for (let p = PREFERRED_PORT; p <= FALLBACK_PORT_END; p++) {
    const chosen = await tryListenPort(p);
    if (chosen !== null) return chosen;
  }
  const ephemeral = await tryListenPort(0);
  if (ephemeral === null) {
    throw new Error("Não foi possível alocar uma porta local em 127.0.0.1.");
  }
  return ephemeral;
}

function resolveBackendCommand() {
  if (app.isPackaged) {
    const backendDir = path.join(process.resourcesPath, "backend");
    const appPy = path.join(backendDir, "app.py");
    if (!fs.existsSync(appPy)) {
      throw new Error(`Backend não encontrado em: ${appPy}`);
    }
    if (process.platform === "win32") {
      const winPythonDir = path.join(process.resourcesPath, "python-win");
      const pythonW = path.join(winPythonDir, "pythonw.exe");
      const pythonExe = path.join(winPythonDir, "python.exe");
      if (fs.existsSync(pythonW)) {
        return { cmd: pythonW, args: [appPy], cwd: backendDir };
      }
      if (fs.existsSync(pythonExe)) {
        return { cmd: pythonExe, args: [appPy], cwd: backendDir };
      }
      return { cmd: "python", args: [appPy], cwd: backendDir };
    }
    return { cmd: "python3", args: [appPy], cwd: backendDir };
  }

  const rootDir = path.resolve(__dirname, "..");
  const appPy = path.join(rootDir, "app.py");
  const cmd = process.platform === "win32" ? "python" : "python3";
  return { cmd, args: [appPy], cwd: rootDir };
}

function startBackend(port) {
  const { cmd, args, cwd } = resolveBackendCommand();
  const saveDir = path.join(app.getPath("userData"), "saves");
  fs.mkdirSync(saveDir, { recursive: true });

  backendExited = false;
  backendExitCode = null;
  backendLogTail = "";

  backendProcess = spawn(cmd, args, {
    cwd,
    windowsHide: true,
    stdio: ["ignore", "pipe", "pipe"],
    env: {
      ...process.env,
      SPFC_DESKTOP: "1",
      SPFC_PORT: String(port),
      SPFC_SAVE_DIR: saveDir,
      PYTHONIOENCODING: "utf-8",
      PYTHONUNBUFFERED: "1",
    },
  });

  if (backendProcess.stdout) {
    backendProcess.stdout.on("data", appendLog);
  }
  if (backendProcess.stderr) {
    backendProcess.stderr.on("data", appendLog);
  }

  backendProcess.once("error", (err) => {
    backendExited = true;
    appendLog(`\n[spawn error] ${err.message}\n`);
  });

  backendProcess.once("exit", (code) => {
    backendExited = true;
    backendExitCode = code;
    backendProcess = null;
  });
}

function stopBackend() {
  if (!backendProcess) return;
  const proc = backendProcess;
  backendProcess = null;
  const pid = proc.pid;
  try {
    if (process.platform === "win32" && pid) {
      spawnSync("taskkill", ["/pid", String(pid), "/T", "/F"], {
        windowsHide: true,
        stdio: "ignore",
      });
    } else {
      proc.kill("SIGTERM");
    }
  } catch {
    try {
      proc.kill();
    } catch {
      // processo já encerrado
    }
  }
}

function probeHealth(port) {
  return new Promise((resolve) => {
    const req = http.get(
      {
        host: "127.0.0.1",
        port,
        path: "/api/health",
        timeout: 1200,
      },
      (res) => {
        res.resume();
        resolve(res.statusCode === 200);
      }
    );
    req.on("error", () => resolve(false));
    req.on("timeout", () => {
      req.destroy();
      resolve(false);
    });
  });
}

async function waitForBackend(port, timeoutMs = BACKEND_TIMEOUT_MS) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    if (backendExited) {
      const detail = backendLogTail.trim() ? `\n\nDetalhes:\n${backendLogTail.trim()}` : "";
      throw new Error(
        `O motor local do jogo encerrou inesperadamente (código ${backendExitCode ?? "desconhecido"}).${detail}`
      );
    }
    const ok = await probeHealth(port);
    if (ok) return;
    await new Promise((r) => setTimeout(r, 150));
  }
  const detail = backendLogTail.trim() ? `\n\nDetalhes:\n${backendLogTail.trim()}` : "";
  throw new Error(`Tempo esgotado aguardando o servidor local (http://127.0.0.1:${port}).${detail}`);
}

function isAllowedOrigin(urlStr, allowedOrigin) {
  try {
    return new URL(urlStr).origin === allowedOrigin;
  } catch {
    return false;
  }
}

function createMainWindow(port) {
  const appOrigin = `http://127.0.0.1:${port}`;
  const iconFile = process.platform === "win32" ? "icon.ico" : "icon.png";
  const iconPath = path.join(__dirname, "..", "build", iconFile);

  if (app.isPackaged && !DEV_MODE) {
    Menu.setApplicationMenu(null);
  }

  mainWindow = new BrowserWindow({
    show: false,
    backgroundColor: BG_COLOR,
    width: 1440,
    height: 900,
    minWidth: 1280,
    minHeight: 720,
    autoHideMenuBar: true,
    icon: fs.existsSync(iconPath) ? iconPath : undefined,
    title: "Presidente Tricolor — São Paulo FC",
    webPreferences: {
      preload: path.join(__dirname, "preload.cjs"),
      nodeIntegration: false,
      contextIsolation: true,
      sandbox: true,
      spellcheck: false,
    },
  });

  mainWindow.once("ready-to-show", () => {
    if (!mainWindow || mainWindow.isDestroyed()) return;
    mainWindow.maximize();
    mainWindow.show();
  });

  mainWindow.webContents.on("before-input-event", (event, input) => {
    if (input.type !== "keyDown") return;
    if (input.key === "F11") {
      event.preventDefault();
      if (mainWindow && !mainWindow.isDestroyed()) {
        mainWindow.setFullScreen(!mainWindow.isFullScreen());
      }
      return;
    }
    if (input.key === "F12") {
      if (DEV_MODE) {
        mainWindow.webContents.toggleDevTools();
      } else {
        event.preventDefault();
      }
      return;
    }
    if (!DEV_MODE && (input.control || input.meta) && input.shift) {
      const k = String(input.key || "").toLowerCase();
      if (k === "i" || k === "j" || k === "c") {
        event.preventDefault();
      }
    }
  });

  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https?:\/\//i.test(url) && !isAllowedOrigin(url, appOrigin)) {
      shell.openExternal(url);
    }
    return { action: "deny" };
  });

  mainWindow.webContents.on("will-navigate", (event, url) => {
    if (!isAllowedOrigin(url, appOrigin)) {
      event.preventDefault();
      if (/^https?:\/\//i.test(url)) {
        shell.openExternal(url);
      }
    }
  });

  mainWindow.on("closed", () => {
    mainWindow = null;
  });

  return mainWindow.loadURL(appOrigin);
}

async function bootstrap() {
  backendPort = await findPort();
  startBackend(backendPort);
  await waitForBackend(backendPort, BACKEND_TIMEOUT_MS);
  if (isShuttingDown) return;
  await createMainWindow(backendPort);
}
