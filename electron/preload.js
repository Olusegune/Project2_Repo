const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('desktopAPI', {
  openPath: (targetPath) => ipcRenderer.invoke('open-path', targetPath),
  backendBaseUrl: 'http://127.0.0.1:8765'
});
