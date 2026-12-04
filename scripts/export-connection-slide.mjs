import { readFile, mkdir, writeFile, readdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { chromium } from '@playwright/test';

// Standalone slide. Uses the site's palette, fonts and ParticleGlobe projection.
const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const output = resolve(root, 'exports');
await mkdir(output, { recursive: true });
const font = async (path) => (await readFile(resolve(root, path))).toString('base64');
const [inter, mono] = await Promise.all([
  font('node_modules/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2'),
  font('node_modules/@fontsource/jetbrains-mono/files/jetbrains-mono-latin-400-normal.woff2'),
]);

const points = Array.from({ length: 1050 }, (_, i) => {
  const y = 1 - (i / 1049) * 2;
  const r = Math.sqrt(1 - y * y);
  const theta = Math.PI * (3 - Math.sqrt(5)) * i;
  const x = Math.cos(theta) * r;
  const z = Math.sin(theta) * r;
  const angle = 0.32;
  const rx = x * Math.cos(angle) - z * Math.sin(angle);
  const rz = x * Math.sin(angle) + z * Math.cos(angle);
  const scale = 1 + rz * 0.12;
  return { x: 960 + rx * 341 * scale, y: 423 + (y * 0.95 - rx * 0.18) * 341 * scale,
    r: (i % 9 === 0 ? 2.8 : 1.25) * scale,
    color: i % 7 === 0 ? '#9cc9ff' : '#3d7df8', opacity: 0.16 + (rz + 1) * 0.34,
    z: rz };
}).sort((a, b) => a.z - b.z).map(p =>
  `<circle cx="${p.x.toFixed(2)}" cy="${p.y.toFixed(2)}" r="${p.r.toFixed(2)}" fill="${p.color}" opacity="${p.opacity.toFixed(3)}"/>`
).join('\n');

const lock = (x, y, size = 1) => `<g transform="translate(${x} ${y}) scale(${size})" fill="none" stroke="#9bbbe9" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="-11" y="-2" width="22" height="18" rx="4"/><path d="M-7-2v-6a7 7 0 0 1 14 0v6M0 5v4"/></g>`;
const client = (x, name, hash) => `<g text-anchor="middle">
  <circle cx="${x}" cy="277" r="38" fill="#0c1422" stroke="#28436a"/>
  ${lock(x, 273, 1.1)}
  <text x="${x}" y="369" class="client">${name}</text>
  <text x="${x}" y="410" class="mono" fill="#8b9db8" font-size="15" letter-spacing="2.4">PRIVATE. ALWAYS.</text>
  <text x="${x}" y="444" class="mono" fill="#506783" font-size="14">${hash}</text>
</g>`;

const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080" role="img" aria-labelledby="title desc">
<title id="title">Klient A i Klient B — prywatne połączenie semantyczne</title>
<desc id="desc">Dwie strzałki prowadzą od klientów A i B do zaszyfrowanej kuli z niebieskich cząsteczek. Strzałka w dół prowadzi do zielonego potwierdzenia połączenia, do którego dochodzi również zielona przerywana linia łącząca klientów.</desc>
<defs>
  <style>
    @font-face { font-family: Inter; font-style: normal; font-weight: 100 900; src: url(data:font/woff2;base64,${inter}) format('woff2'); }
    @font-face { font-family: JetBrains; font-style: normal; font-weight: 400; src: url(data:font/woff2;base64,${mono}) format('woff2'); }
    text { font-family: Inter, Arial, sans-serif; }
    .mono { font-family: JetBrains, monospace; font-weight: 400; }
    .client { font-size: 51px; font-weight: 450; letter-spacing: -1.6px; fill: #eef1f7; }
  </style>
  <pattern id="grid" width="160" height="160" patternUnits="userSpaceOnUse"><path d="M160 0H0V160" fill="none" stroke="#9bbbe9" stroke-opacity=".035" stroke-width="1"/></pattern>
  <radialGradient id="sphere"><stop stop-color="#123877" stop-opacity=".28"/><stop offset=".74" stop-color="#0c1e3c" stop-opacity=".20"/><stop offset="1" stop-color="#070709" stop-opacity="0"/></radialGradient>
  <linearGradient id="arrowA" x1="350" y1="250" x2="750" y2="250" gradientUnits="userSpaceOnUse"><stop stop-color="#325a95"/><stop offset="1" stop-color="#9bc9ff"/></linearGradient>
  <linearGradient id="arrowB" x1="1570" y1="250" x2="1170" y2="250" gradientUnits="userSpaceOnUse"><stop stop-color="#325a95"/><stop offset="1" stop-color="#9bc9ff"/></linearGradient>
  <linearGradient id="down" x1="960" y1="500" x2="960" y2="810" gradientUnits="userSpaceOnUse"><stop stop-color="#60a5fa" stop-opacity=".2"/><stop offset=".55" stop-color="#7db8ff"/><stop offset="1" stop-color="#6be8b6"/></linearGradient>
  <linearGradient id="success" x1="920" y1="864" x2="1010" y2="989" gradientUnits="userSpaceOnUse"><stop stop-color="#76f3b9"/><stop offset="1" stop-color="#25b784"/></linearGradient>
  <radialGradient id="successHalo"><stop stop-color="#49dfa3" stop-opacity=".13"/><stop offset="1" stop-color="#49dfa3" stop-opacity="0"/></radialGradient>
  <radialGradient id="star"><stop stop-color="#6caaff" stop-opacity=".6"/><stop offset="1" stop-color="#2563eb" stop-opacity="0"/></radialGradient>
</defs>
<rect width="1920" height="1080" fill="#070709"/>
<rect width="1920" height="1080" fill="url(#grid)"/>

<g class="mono" font-size="14" letter-spacing="2.1">
  <path d="M82 61h16m-8-8v16" stroke="#3d7df8" stroke-width="2"/>
  <text x="115" y="66" fill="#8da9d1">PRIVATE INPUTS. SHARED POSSIBILITY.</text>
  <text x="1830" y="66" text-anchor="end" fill="#566982">SERENITH / ENCRYPTED SPACE</text>
</g>

<circle cx="960" cy="423" r="424" fill="url(#sphere)"/>
<g fill="none" stroke-width="1.5">
  <ellipse cx="960" cy="423" rx="438" ry="319" transform="rotate(-22 960 423)" stroke="#3775d0" opacity=".15"/>
  <ellipse cx="960" cy="423" rx="380" ry="164" transform="rotate(40 960 423)" stroke="#3775d0" opacity=".23"/>
  <ellipse cx="960" cy="423" rx="364" ry="153" transform="rotate(-35 960 423)" stroke="#5897ff" opacity=".30"/>
</g>
${points}
<circle cx="687" cy="552" r="25" fill="url(#star)"/>
<ellipse cx="687" cy="552" rx="6" ry="2.5" transform="rotate(-35 687 552)" fill="#8ac2ff"/>
<circle cx="1241" cy="552" r="20" fill="url(#star)"/>
<circle cx="1241" cy="552" r="3.5" fill="#60a5fa"/>

<g fill="none" stroke-linecap="round" stroke-linejoin="round">
  <path d="M348 224 C490 92 602 96 748 244" stroke="url(#arrowA)" stroke-width="7"/>
  <path d="M700 240 748 244 746 195" stroke="#9bc9ff" stroke-width="7"/>
  <path d="M1572 224 C1430 92 1318 96 1172 244" stroke="url(#arrowB)" stroke-width="7"/>
  <path d="M1220 240 1172 244 1174 195" stroke="#9bc9ff" stroke-width="7"/>
</g>

${client(260, 'Klient A', '0x7f3a…c92e')}
${client(1660, 'Klient B', '0x8b21…d04f')}

<g text-anchor="middle" class="mono" font-size="14" letter-spacing="2.4">
  <rect x="819" y="336" width="282" height="40" rx="5" fill="#0a1220" fill-opacity=".92" stroke="#25426b"/>
  ${lock(842, 352, .5)}
  <text x="973" y="362" fill="#95b9f7">ENCRYPTED SPACE</text>
</g>

<path d="M960 474V810M941 790l19 20 19-20" fill="none" stroke="url(#down)" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>

<path d="M260 497 C390 810 576 933 960 933 C1344 933 1530 810 1660 497" fill="none" stroke="#63e6ad" stroke-opacity=".08" stroke-width="18"/>
<path d="M260 497 C390 810 576 933 960 933 C1344 933 1530 810 1660 497" fill="none" stroke="#63e6ad" stroke-opacity=".83" stroke-width="5" stroke-dasharray="22 17"/>

<circle cx="960" cy="933" r="133" fill="url(#successHalo)"/>
<circle cx="960" cy="933" r="88" fill="#070f10" stroke="#4bca98" stroke-opacity=".27"/>
<circle cx="960" cy="933" r="74" fill="url(#success)"/>
<path d="m929 932 22 22 40-43" fill="none" stroke="#f2fff9" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>

<text x="960" y="1045" text-anchor="middle" class="mono" font-size="15" letter-spacing="3" fill="#a0cfbe">SEMANTIC CONNECTION / WITHOUT DISCLOSURE</text>
</svg>`;

const svgPath = resolve(output, 'serenith-connection-1920x1080.svg');
const htmlPath = resolve(output, 'serenith-connection-1920x1080.html');
await writeFile(svgPath, svg);
await writeFile(htmlPath, `<!doctype html><html lang="pl"><meta charset="utf-8"><title>Serenith — prywatne połączenie</title><style>@page{size:1920px 1080px;margin:0}*{box-sizing:border-box}html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#070709;print-color-adjust:exact;-webkit-print-color-adjust:exact}svg{display:block;width:1920px;height:1080px}</style>${svg}</html>`);

let executablePath = process.env.SLIDE_BROWSER || chromium.executablePath();
if (!existsSync(executablePath) && process.platform === 'win32' && process.env.LOCALAPPDATA) {
  const cache = resolve(process.env.LOCALAPPDATA, 'ms-playwright');
  const versions = (await readdir(cache)).filter(name => /^chromium_headless_shell-\d+$/.test(name)).sort().reverse();
  const cached = versions.map(name => resolve(cache, name, 'chrome-headless-shell-win64/chrome-headless-shell.exe')).find(existsSync);
  if (cached) executablePath = cached;
}
const browser = await chromium.launch({ executablePath, headless: true });
try {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.goto(pathToFileURL(htmlPath).href);
  await page.evaluate(() => document.fonts.ready);
  const fontsLoaded = await page.evaluate(() => document.fonts.check('16px Inter') && document.fonts.check('16px JetBrains'));
  if (!fontsLoaded || errors.length) throw new Error(`Slide validation failed: ${JSON.stringify({ fontsLoaded, errors })}`);
  await page.screenshot({ path: resolve(output, 'serenith-connection-1920x1080.png') });
  await page.pdf({ path: resolve(output, 'serenith-connection-1920x1080.pdf'), printBackground: true, preferCSSPageSize: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  console.log(JSON.stringify({ output, width: 1920, height: 1080, fontsLoaded, errors }));
} finally {
  await browser.close();
}
