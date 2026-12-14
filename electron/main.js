// Desktop app (Windows / macOS): serves the static English Hub web files in its own window.
// Served on app://english-hub/ so ES modules, fonts, icons, and localStorage work cleanly.
const { app, BrowserWindow, protocol, net, shell, Menu, session } = require('electron');
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');

const WWW_DIR = path.join(__dirname, '..', 'www');
const ROOT_DIR = path.join(__dirname, '..');
const WEB_ROOT = fs.existsSync(path.join(WWW_DIR, 'index.html')) ? WWW_DIR : ROOT_DIR;

protocol.registerSchemesAsPrivileged([
  {
    scheme: 'app',
    privileges: {
      standard: true,
      secure: true,
      supportFetchAPI: true,
      corsEnabled: true,
      stream: true,
    },
  },
]);

app.setPath('userData', path.join(app.getPath('appData'), process.env.GLOW_PREVIEW === '1' || require('../package.json').glowPreview === true ? 'Glow English Preview' : 'English Hub'));

function createWindow() {
  const iconPath = path.join(WEB_ROOT, 'icons', 'icon-512.png');
  const win = new BrowserWindow({
    width: 1200,
    height: 820,
    minWidth: 380,
    minHeight: 600,
    title: 'Glow English',
    backgroundColor: '#070910',
    icon: fs.existsSync(iconPath) ? iconPath : undefined,
    autoHideMenuBar: true,
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
    },
  });

  // Open external links in the user's normal browser.
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https?:/.test(url)) shell.openExternal(url);
    return { action: 'deny' };
  });

  win.webContents.on('will-navigate',(event,url)=>{try{const u=new URL(url);if(u.protocol==='app:'&&u.host==='english-hub')return;if(u.protocol==='https:')shell.openExternal(url);}catch{}event.preventDefault();});
  win.loadURL('app://english-hub/index.html');
}

app.whenReady().then(() => {
  protocol.handle('app', (request) => {
    const { host, pathname } = new URL(request.url);
    const denied = new Set(['.git','.env','node_modules','electron','native','scripts']);
    if(host!=='english-hub')return new Response('Not found',{status:404});
    let rel; try{rel=decodeURIComponent(pathname);}catch{return new Response('Not found',{status:404});}
    if(rel.split('/').some(part=>denied.has(part)||part==='..'||part.includes('\\')))return new Response('Not found',{status:404});
    if (rel === '/' || rel === '') rel = '/index.html';
    const file = path.normalize(path.join(WEB_ROOT, rel));
    if (!file.startsWith(WEB_ROOT + path.sep)) {
      return new Response('Not found', { status: 404 });
    }
    return net.fetch(pathToFileURL(file).toString());
  });

  const isApp=(url)=>{try {const u=new URL(url);return u.protocol==='app:'&&u.host==='english-hub';}catch{return false;}};
  session.defaultSession.setPermissionCheckHandler((_wc,permission,origin,details)=>permission==='media'&&isApp(origin||details.requestingUrl)&&details.mediaType==='audio');
  session.defaultSession.setPermissionRequestHandler((wc,permission,done,details)=>done(permission==='media'&&isApp(details.requestingUrl||wc.getURL())&&details.mediaTypes?.length===1&&details.mediaTypes[0]==='audio'));
  if (process.platform !== 'darwin') Menu.setApplicationMenu(null);
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  const isApp=(url)=>{try {const u=new URL(url);return u.protocol==='app:'&&u.host==='english-hub';}catch{return false;}};
  session.defaultSession.setPermissionCheckHandler((_wc,permission,origin,details)=>permission==='media'&&isApp(origin||details.requestingUrl)&&details.mediaType==='audio');
  session.defaultSession.setPermissionRequestHandler((wc,permission,done,details)=>done(permission==='media'&&isApp(details.requestingUrl||wc.getURL())&&details.mediaTypes?.length===1&&details.mediaTypes[0]==='audio'));
  if (process.platform !== 'darwin') app.quit();
});
