const { app, BrowserWindow, shell, ipcMain, dialog } = require('electron');
const path = require('path');
const fs = require('fs');
const { spawn } = require('child_process');

let backendProcess = null;
let mainWindow = null;
const backendPort = 8765;

function getLogPath() {
  const dir = path.join(app.getPath('appData'), 'VictorVerseHeroBuilder', 'logs');
  fs.mkdirSync(dir, { recursive: true });
  return path.join(dir, 'electron.log');
}

function log(message) {
  const line = `[${new Date().toISOString()}] ${message}\n`;
  fs.appendFileSync(getLogPath(), line);
  console.log(message);
}

async function waitForHealth(timeoutMs = 20000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const response = await fetch(`http://127.0.0.1:${backendPort}/health`);
      if (response.ok) {
        return true;
      }
    } catch (_) {}
    await new Promise((resolve) => setTimeout(resolve, 500));
  }
  throw new Error('Backend health check timed out');
}

function startBackend() {
  const appRoot = app.getAppPath();
  const exePath = path.join(process.resourcesPath, 'backend', 'backend_server.exe');
  const devCommand = process.platform === 'win32' ? 'python' : 'python3';
  const devArgs = ['-m', 'backend.app', '--port', String(backendPort)];

  if (app.isPackaged && fs.existsSync(exePath)) {
    log(`Starting packaged backend: ${exePath}`);
    backendProcess = spawn(exePath, ['--port', String(backendPort)], { cwd: process.resourcesPath });
  } else {
    log('Starting development backend with Python module backend.app');
    backendProcess = spawn(devCommand, devArgs, { cwd: appRoot });
  }

  backendProcess.stdout.on('data', (data) => log(`[backend] ${data.toString().trim()}`));
  backendProcess.stderr.on('data', (data) => log(`[backend:err] ${data.toString().trim()}`));
  backendProcess.on('exit', (code) => log(`Backend exited with code ${code}`));
}

function stopBackend() {
  if (backendProcess && !backendProcess.killed) {
    backendProcess.kill();
    backendProcess = null;
  }
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false
    }
  });

  const devUrl = process.env.VITE_DEV_SERVER_URL;
  if (devUrl) {
    mainWindow.loadURL(devUrl);
  } else {
    mainWindow.loadFile(path.join(__dirname, '..', 'frontend', 'dist', 'index.html'));
  }
}

app.whenReady().then(async () => {
  try {
    startBackend();
    await waitForHealth();
    createWindow();
  } catch (error) {
    log(`Fatal startup error: ${error.message}`);
    dialog.showErrorBox('Startup Error', `Failed to start backend: ${error.message}`);
    app.quit();
  }
});

app.on('before-quit', () => {
  stopBackend();
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});

ipcMain.handle('open-path', async (_event, targetPath) => {
  return shell.openPath(targetPath);
});
