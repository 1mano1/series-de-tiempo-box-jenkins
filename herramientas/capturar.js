// Uso: node capturar.js <carpeta_proyecto>
const puppeteer = require('puppeteer-core');
const path = require('path');
const fs = require('fs');
(async () => {
  const dir = path.resolve(process.argv[2] || '.');
  const browser = await puppeteer.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
  const page = await browser.newPage();
  await page.setViewport({ width: 960, height: 1000, deviceScaleFactor: 2 });
  await page.goto('file:///' + path.join(dir, 'documento', '_capturas.html').replace(/\\/g, '/'), { waitUntil: 'networkidle0' });
  fs.mkdirSync(path.join(dir, 'capturas'), { recursive: true });
  const cells = await page.$$('.cell');
  for (let i = 0; i < cells.length; i++) {
    const n = String(i + 1).padStart(2, '0');
    await cells[i].screenshot({ path: path.join(dir, 'capturas', `celda${n}.png`) });
  }
  await browser.close();
  console.log('capturas:', cells.length);
})();
