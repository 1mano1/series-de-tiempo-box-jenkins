// Convierte un HTML a PDF con Chrome. Uso: node html_a_pdf.js entrada.html salida.pdf [--pie]
const puppeteer = require('puppeteer-core');
const path = require('path');

const CHROME = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';

(async () => {
  const [entrada, salida, bandera] = process.argv.slice(2);
  const browser = await puppeteer.launch({ executablePath: CHROME, headless: true });
  const page = await browser.newPage();
  await page.goto('file:///' + path.resolve(entrada).replace(/\\/g, '/'), { waitUntil: 'networkidle0', timeout: 120000 });
  await page.waitForFunction('window.__listo !== false', { timeout: 60000 });
  await page.evaluate(() => document.fonts.ready);
  const pie = bandera === '--pie';
  await page.pdf({
    path: salida, format: 'Letter', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: pie,
    headerTemplate: pie ? `<div style="width:100%;font-family:Segoe UI,sans-serif;font-size:7.5pt;color:#8a94a3;padding:0 2.4cm;display:flex;justify-content:space-between;">
        <span>Series de tiempo · Trabajo de investigación</span><span>Ciencia de Datos</span></div>` : '<span></span>',
    footerTemplate: pie ? `<div style="width:100%;font-family:Segoe UI,sans-serif;font-size:8.5pt;color:#12305a;text-align:center;">
        <span class="pageNumber"></span></div>` : '<span></span>',
  });
  await browser.close();
})();
