const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('buchportalAPI', {
  notify: (title, body) => ipcRenderer.send('show-notification', { title, body })
});
