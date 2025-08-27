const { app, BrowserWindow, Notification, ipcMain } = require('electron');
const path = require('path');

function createWindow () {
  const win = new BrowserWindow({
    width: 1100,
    height: 800,
    icon: path.join(__dirname, 'assets', 'magicbook.png'),
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false
    }
  });

  win.loadURL('https://cyanchampion5.damnserver.com:444/buchportal/');
}

// Trigger über IPC aus Webseite
ipcMain.on('show-notification', (event, { title, body }) => {
  new Notification({ title, body }).show();
});

app.whenReady().then(createWindow);
app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
