const { app, BrowserWindow } = require('electron');

const URL = process.env.CALBOARD_URL || 'https://calboard.arbeitermili.eu';

function createWindow() {
  const win = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: { contextIsolation: true, nodeIntegration: false }
  });
  win.loadURL(URL);
}

app.whenReady().then(createWindow);
app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });
