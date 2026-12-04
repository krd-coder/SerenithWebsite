import { readFile, writeFile, mkdir, readdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { chromium } from '@playwright/test';

const root = process.cwd();
const out = resolve(root, 'exports');
await mkdir(out, { recursive: true });
const embed = async p => (await readFile(resolve(root, p))).toString('base64');
const [inter, interExt, mono] = await Promise.all([
  embed('node_modules/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2'),
  embed('node_modules/@fontsource-variable/inter/files/inter-latin-ext-wght-normal.woff2'),
  embed('node_modules/@fontsource/jetbrains-mono/files/jetbrains-mono-latin-400-normal.woff2'),
]);

// Source: investor deck, financial plan pp. 5–6; exit assumptions p. 7.
const data = [
  { r: 'R1', year: 2027, pharma: .6, insurance: 0, banks: 0, arr: .6, label: 'Pilotaż', label2: 'Big Pharma' },
  { r: 'R2', year: 2028, pharma: 2, insurance: 0, banks: 0, arr: 2, label: 'Pełna kohorta', label2: 'silnik v4.0' },
  { r: 'R3', year: 2029, pharma: 2, insurance: .7, banks: .5, arr: 3.2, label: 'Start SIU', label2: 'pilotaż CEE' },
  { r: 'R4', year: 2030, pharma: 2, insurance: 1.3, banks: 3, arr: 6.3, label: 'Skala CEE', label2: 'rentowność' },
  { r: 'R5', year: 2031, pharma: 2, insurance: 2, banks: 9, arr: 13, label: 'Ekspansja UE', label2: '50 ubezpieczycieli' },
  { r: 'R6', year: 2032, pharma: 2, insurance: 5.5, banks: 19, arr: 26.5, label: 'Efekt sieciowy', label2: 'reasekuratorzy' },
  { r: 'R7', year: 2033, pharma: 2, insurance: 10, banks: 32.5, arr: 44.5, label: 'Standard UE', label2: 'Exit M&A' },
];
for (const d of data) {
  if (Math.abs(d.pharma + d.insurance + d.banks - d.arr) > .0001) throw Error('Inconsistent ARR');
}
const fmt = n => n.toFixed(1).replace('.', ',');
const xs = data.map((_, i) => 160 + i * 198);
const baseline = 795, scale = 9;
const y = n => baseline - n * scale;
const line = values => values.map((v, i) => `${i ? 'L' : 'M'}${xs[i]},${y(v)}`).join(' ');
const area = (low, high) => line(high) + [...low].reverse().map((v, j) => `L${xs[6 - j]},${y(v)}`).join(' ') + 'Z';
const pharma = data.map(d => d.pharma);
const insurance = data.map(d => d.pharma + d.insurance);
const total = data.map(d => d.arr);
const grid = [0, 10, 20, 30, 40].map(v => `
  <path d="M128 ${y(v)}H1390" stroke="#9ab4e0" stroke-opacity="${v ? '.12' : '.3'}" stroke-width="1"/>
  <text x="104" y="${y(v) + 6}" text-anchor="end" class="mono" font-size="16" fill="#71809a">${v}</text>`).join('');
const markers = data.map((d, i) => `
  <path d="M${xs[i]} ${y(d.arr) + 9}V${baseline}" stroke="#82b4ff" stroke-opacity=".2" stroke-dasharray="3 7"/>
  <circle cx="${xs[i]}" cy="${y(d.arr)}" r="${i === 6 ? 9 : 6}" fill="#9ac8ff" stroke="#101c2f" stroke-width="3"/>
  <text x="${xs[i]}" y="${y(d.arr) - 25}" text-anchor="middle" font-size="${i === 6 ? 37 : 29}" font-weight="500" fill="#f5f8ff">$${fmt(d.arr)}</text>
  <text x="${xs[i]}" y="850" text-anchor="middle" font-size="27" font-weight="500" fill="${i === 6 ? '#a9ceff' : '#f1f3f8'}">${d.r}</text>
  <text x="${xs[i]}" y="881" text-anchor="middle" class="mono" font-size="17" fill="#7b8da9">${d.year}</text>
  <text x="${xs[i]}" y="928" text-anchor="middle" font-size="18" fill="#b7c1d1">${d.label}</text>
  <text x="${xs[i]}" y="954" text-anchor="middle" font-size="17" fill="#7f8ba0">${d.label2}</text>`).join('');

let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">
<title>Serenith — droga do wyceny $222,5–$445,0 mln w R7</title>
<desc>Prognoza ARR w mln USD: R1 0,6; R2 2,0; R3 3,2; R4 6,3; R5 13,0; R6 26,5; R7 44,5. Wycena Exit w R7 przy mnożniku 5–10 razy ARR wynosi 222,5–445,0 mln USD. Wariant bazowy przy 8 razy ARR: 356,0 mln USD.</desc>
<defs>
<style>
@font-face{font-family:Inter;src:url(data:font/woff2;base64,${interExt}) format('woff2');font-weight:100 900;unicode-range:U+0100-02FF,U+1E00-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:Inter;src:url(data:font/woff2;base64,${inter}) format('woff2');font-weight:100 900}
@font-face{font-family:JetBrains;src:url(data:font/woff2;base64,${mono}) format('woff2');font-weight:400}
text{font-family:Inter,Arial,sans-serif}.mono{font-family:JetBrains,monospace}
</style>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#030405"/><stop offset=".65" stop-color="#04070c"/><stop offset="1" stop-color="#071b3d"/></linearGradient>
<radialGradient id="halo" cx=".6" cy="1" r=".75"><stop stop-color="#1d57ad" stop-opacity=".19"/><stop offset="1" stop-color="#030405" stop-opacity="0"/></radialGradient>
<linearGradient id="bank" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#3d7df8" stop-opacity=".7"/><stop offset="1" stop-color="#17315e" stop-opacity=".65"/></linearGradient>
<linearGradient id="line" x1="150" y1="800" x2="1350" y2="390" gradientUnits="userSpaceOnUse"><stop stop-color="#3d7df8"/><stop offset="1" stop-color="#b5d8ff"/></linearGradient>
</defs>
<rect width="1920" height="1080" fill="url(#bg)"/>
<rect width="1920" height="1080" fill="url(#halo)"/>
<text x="100" y="83" font-size="17" letter-spacing="3" fill="#7fa7e5" class="mono">PLAN WZROSTU / 2027–2033</text>
<text x="1818" y="83" text-anchor="end" font-size="19" letter-spacing="3" fill="#e2e8f3">SERENITH</text>
<text x="96" y="186" font-size="68" font-weight="400" letter-spacing="-2.7" fill="white">Droga do $222,5–$445,0 mln</text>
<text x="100" y="242" font-size="25" fill="#8f9db3">Od przyczółka w Big Pharma do europejskiej sieci antyfraudowej i strategicznego M&amp;A.</text>
<text x="100" y="320" class="mono" font-size="16" letter-spacing="1.5" fill="#9caec9">PROGNOZA ARR · MLN USD</text>
<g font-size="17" fill="#a8b7cc">
  <circle cx="562" cy="314" r="5" fill="#6b7b9b"/><text x="577" y="320">Big Pharma</text>
  <circle cx="745" cy="314" r="5" fill="#417dba"/><text x="760" y="320">Ubezpieczenia</text>
  <circle cx="956" cy="314" r="5" fill="#3d7df8"/><text x="971" y="320">Banki · AML</text>
</g>
${grid}
<path d="${area(data.map(() => 0), pharma)}" fill="#6b7b9b" fill-opacity=".7"/>
<path d="${area(pharma, insurance)}" fill="#417dba" fill-opacity=".75"/>
<path d="${area(insurance, total)}" fill="url(#bank)"/>
<path d="${line(pharma)}" fill="none" stroke="#93b4df" stroke-opacity=".25"/>
<path d="${line(insurance)}" fill="none" stroke="#93b4df" stroke-opacity=".35"/>
<path d="${line(total)}" fill="none" stroke="url(#line)" stroke-width="4" stroke-linejoin="round"/>
${markers}
<path d="M1417 352V948" stroke="#4f719c" stroke-opacity=".35"/>
<text x="1480" y="373" font-size="16" letter-spacing="2" class="mono" fill="#8fb9f3">R7 / EXIT STRATEGICZNY</text>
<text x="1477" y="448" font-size="56" letter-spacing="-2" fill="#f5f8ff">$222,5–</text>
<text x="1477" y="512" font-size="56" letter-spacing="-2" fill="#a9ceff">$445,0 mln</text>
<text x="1480" y="556" font-size="20" fill="#91a4c0">Wycena przy 5–10× ARR</text>
<path d="M1480 589H1818" stroke="#577aa8" stroke-opacity=".3"/>
<text x="1480" y="630" font-size="16" fill="#8e9bb0">WARIANT BAZOWY · 8× ARR</text>
<text x="1478" y="680" font-size="36" fill="#e7edf7">$356,0 mln</text>
<text x="1480" y="745" font-size="16" fill="#8e9bb0">EBITDA W R7</text>
<text x="1478" y="793" font-size="34" fill="#e7edf7">$19,0 mln</text>
<text x="1480" y="825" font-size="19" fill="#8fa6c7">42,7% marży EBITDA</text>
<text x="1480" y="900" font-size="19" fill="#a7b9d1">Big Pharma → Ubezpieczenia</text>
<text x="1480" y="932" font-size="19" fill="#a7b9d1">→ Banki AML → M&amp;A</text>
<path d="M100 993H1818" stroke="#577aa8" stroke-opacity=".25"/>
<text x="100" y="1033" font-size="14" fill="#667a98">Źródło: Serenith — Pitch Deck Inwestorski (2027–2033), s. 5–7. Wartości prognozowane; wycena Exit dotyczy R7.</text>
<text x="1818" y="1033" text-anchor="end" class="mono" font-size="15" fill="#9bacc3">12</text>
</svg>`;
// Match the content slides in the supplied Pitch Deck: white canvas,
// black rules, Inter typography and the vivid blue-to-navy heading gradient.
const palette = {
  '#030405': '#ffffff', '#04070c': '#ffffff', '#071b3d': '#ffffff',
  '#1d57ad': '#ffffff', '#9ab4e0': '#345775', '#71809a': '#687887',
  '#f5f8ff': '#001c3d', '#f1f3f8': '#111111', '#a9ceff': '#006fcb',
  '#7b8da9': '#667789', '#b7c1d1': '#222d39', '#7f8ba0': '#607187',
  '#7fa7e5': '#006fc6', '#e2e8f3': '#001c3d', '#8f9db3': '#536373',
  '#9caec9': '#33485e', '#a8b7cc': '#44576c', '#9ac8ff': '#007ee8',
  '#101c2f': '#ffffff', '#82b4ff': '#4884b4', '#4f719c': '#222222',
  '#8fb9f3': '#006ac3', '#91a4c0': '#52667b', '#577aa8': '#26374b',
  '#8e9bb0': '#66788a', '#e7edf7': '#001c3d', '#8fa6c7': '#52677c',
  '#a7b9d1': '#485d71', '#667a98': '#748393', '#9bacc3': '#536b85',
  '#b5d8ff': '#00264b', '#3d7df8': '#0088ee', '#17315e': '#bddffa',
  '#6b7b9b': '#97acc1', '#417dba': '#66b6ee',
};
svg = svg.replace(/#[0-9a-f]{6}/g, color => palette[color] || color)
  .replace('<defs>', '<defs><linearGradient id="heading" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#0094ff"/><stop offset="1" stop-color="#001c3d"/></linearGradient>')
  .replace('font-size="68" font-weight="400" letter-spacing="-2.7" fill="white"', 'font-size="68" font-weight="700" letter-spacing="-2.7" fill="#005aab"')
  .replace('<rect width="1920" height="1080" fill="url(#halo)"/>', '<path d="M55 0V1080M55 270H1920" stroke="#111111" stroke-width="1.5"/><text x="4" y="39" font-size="32" font-weight="700" fill="#000000">11</text>')
  .replace('>12</text>\n</svg>', '>12 / 13</text>\n</svg>');
const stem = 'serenith-growth-1920x1080';
await writeFile(resolve(out, stem + '.svg'), svg);
const htmlPath = resolve(out, stem + '.html');
await writeFile(htmlPath, `<!doctype html><html lang="pl"><meta charset="utf-8"><title>Serenith — plan wzrostu</title><style>@page{size:1920px 1080px;margin:0}html,body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#030405;print-color-adjust:exact;-webkit-print-color-adjust:exact}svg{display:block}</style>${svg}</html>`);
let executablePath = chromium.executablePath();
if (!existsSync(executablePath)) {
  const cache = resolve(process.env.LOCALAPPDATA, 'ms-playwright');
  const versions = (await readdir(cache)).filter(n => /^chromium_headless_shell-\d+$/.test(n)).sort().reverse();
  executablePath = versions.map(n => resolve(cache, n, 'chrome-headless-shell-win64/chrome-headless-shell.exe')).find(existsSync);
}
const browser = await chromium.launch({ executablePath, headless: true });
try {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await page.goto(pathToFileURL(htmlPath).href);
  await page.evaluate(() => document.fonts.ready);
  const checks = await page.evaluate(() => ({
    inter: document.fonts.check('16px Inter'),
    mono: document.fonts.check('16px JetBrains'),
    outside: [...document.querySelectorAll('svg text')].filter(e => {
      const b = e.getBBox(); return b.x < 0 || b.y < 0 || b.x + b.width > 1920 || b.y + b.height > 1080;
    }).map(e => e.textContent),
  }));
  if (!checks.inter || !checks.mono || checks.outside.length) throw Error(JSON.stringify(checks));
  await page.screenshot({ path: resolve(out, stem + '.png') });
  await page.pdf({ path: resolve(out, stem + '-browser.pdf'), printBackground: true, preferCSSPageSize: true });
  console.log(JSON.stringify({ stem, checks, data }));
} finally { await browser.close(); }
