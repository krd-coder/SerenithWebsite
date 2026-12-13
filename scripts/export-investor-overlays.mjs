import { readFile, writeFile, readdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { chromium } from '@playwright/test';
const out = resolve('exports/investor-deck');
const source = await readFile(resolve(out, 'additions.html'), 'utf8');
const fonts = source.match(/@font-face\{[^}]+\}/g).join('\n');
const sheets = [];
const box = (x,y,w,h,body,cls='') => `<div class="box ${cls}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px">${body}</div>`;
function add(id, html, clips, redactions=[]) { sheets.push({ id, html:`<section class="sheet" data-id="${id}">${html}</section>`, clips, redactions }); }
const app = (title,first,benefit,buyer) => `<h2>${title}</h2><p>${first}</p><h3>Korzyść</h3><p>${benefit}</p><h3>Nabywca / użytkownik</h3><p>${buyer}</p>`;
add('applications',
  box(176,333,507,655,app('Partnering R&D','Dopasowanie odłożonych aktywów i wyników badań do potrzeb potencjalnego partnera.','Wstępna selekcja przed ujawnieniem poufnych parametrów i zawarciem CDA / NDA.','Big Pharma i biotechy; zespoły BD&L / external innovation.'),'application')+
  box(772,333,507,655,app('Wyłudzenia wielokrotne','Wyszukiwanie podobnych podejrzanych roszczeń między ubezpieczycielami — punkt startowy dla SIU.','Sygnał powiązania szkód bez wspólnego rejestru jawnych opisów i dokumentów.','Ubezpieczyciele; działy SIU i przeciwdziałania nadużyciom.'),'application')+
  box(1369,333,507,655,app('AML i sieci mułów','Docelowo: dopasowanie tożsamości i powiązań mimo literówek lub transliteracji.','Międzybankowy sygnał do analizy przy zachowaniu danych źródłowych w instytucjach.','Banki i zrzeszenia; działy AML, fraud i compliance.'),'application')+
  box(175,1010,1600,43,'Sekwencja wdrożeń: Big Pharma → ubezpieczenia → banki. Zastosowania finansowe wymagają walidacji silnika v4.0.','note'),
  [[160,320,709,995],[755,320,1304,995],[1351,320,1900,995],[170,1005,1800,1060]]);

const bio1 = [65,223,1120,485];
const bio2 = [525,760,1550,1025];
add('team-one',
  box(68,227,1035,248,'Finalista Olimpiad Matematycznej i Informatycznej. Zbudował MIKO — społeczność ponad 2 000 uczestników — i prowadził wydarzenia dla setek osób. W Serenith odpowiada za wizję produktu, architekturę protokołu oraz rozwój biznesowy.','bio')+
  box(530,766,1010,252,'Dwukrotny finalista Olimpiady Matematycznej, student Informatyki Teoretycznej na UJ. Łączy przygotowanie matematyczne z inżynierią systemów. W Serenith rozwija sieć Threshold KMS, szyfrowanie po stronie klienta i warstwę wykonawczą.','bio'),
  [bio1,bio2], [bio1,bio2]);

const bio3 = [347,229,1445,494];
const bio4 = [810,768,1820,1032];
add('team-two',
  box(351,234,1075,252,'Student Informatyki Teoretycznej na UJ, były Software Engineering Intern w Dropbox. Laureat Olimpiady Informatycznej, finalista Olimpiady Matematycznej i dwukrotny brązowy medalista drużynowych mistrzostw Polski w programowaniu. W Serenith odpowiada za FHE i kryptografię.','bio')+
  box(815,775,990,248,'Finalista Econverse, zwycięzca hackathonów, student Informatyki i Ekonometrii na AGH. Łączy doświadczenie w AI, modelach ilościowych i dowodach ZKP. W Serenith rozwija warstwę weryfikacji, kontrakty oraz integrację protokołu z rozliczeniami on-chain.','bio'),
  [bio3,bio4], [bio3,bio4]);

add('closing', box(460,629,1000,130,'<div style="font-size:38px">contact@serenith.org</div><div style="font-size:27px;margin-top:16px">serenith.org · Kraków, Polska</div>','closing'), [[455,620,1465,780]], [[755,624,1160,684]]);
add('financial-notes',
  box(1080,26,760,50,'PROGNOZA ARR · MLN USD / SCENARIUSZ R7','chart-tag')+
  box(84,1061,1730,19,'Prognoza; wycena Exit w R7 przy założeniu 5–10× ARR. Źródło: plan inwestorski 2027–2033.','chart-note'),
  [[1070,15,1860,90],[79,1058,1830,1080]]);

const css = `${fonts}
@page{size:1920px 1080px;margin:0}*{box-sizing:border-box}html,body{margin:0;font-family:Inter,Arial,sans-serif;background:transparent;print-color-adjust:exact;-webkit-print-color-adjust:exact}.sheet{position:relative;width:1920px;height:1080px;break-after:page;overflow:hidden;background:transparent}.sheet:last-child{break-after:auto}.box{position:absolute;background:transparent}.application h2{font-size:40px;line-height:1.15;color:#0058a5;font-weight:750;margin:0 0 25px;letter-spacing:-.8px}.application p{font-size:32px;line-height:1.32;margin:0;color:#151c24}.application h3{font-size:21px;text-transform:uppercase;letter-spacing:1.5px;color:#667686;margin:36px 0 13px}.note{font-size:20px;line-height:1.35;color:#627081}.bio{font-size:32px;line-height:1.16;color:#090909;background:white}.closing{text-align:center;color:white;line-height:1.22}.chart-tag{font-size:20px;letter-spacing:1.2px;text-align:right;color:#39759d}.chart-note{font-size:15px;line-height:1.1;color:#6b7b8d}
`;
const htmlPath = resolve(out,'overlays.html');
await writeFile(htmlPath, `<!doctype html><html lang="pl"><meta charset="utf-8"><style>${css}</style><body>${sheets.map(s=>s.html).join('')}</body></html>`);
await writeFile(resolve(out,'overlays-manifest.json'),JSON.stringify(sheets.map(({id,clips,redactions})=>({id,clips,redactions})),null,2));
let executablePath=chromium.executablePath();
if(!existsSync(executablePath)) {
 const cache=resolve(process.env.LOCALAPPDATA,'ms-playwright');
 const versions=(await readdir(cache)).filter(n=>/^chromium_headless_shell-\d+$/.test(n)).sort().reverse();
 executablePath=versions.map(n=>resolve(cache,n,'chrome-headless-shell-win64/chrome-headless-shell.exe')).find(existsSync);
}
const browser=await chromium.launch({executablePath,headless:true});
try {
 const page=await browser.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
 await page.goto(pathToFileURL(htmlPath).href);
 await page.evaluate(()=>document.fonts.ready);
 const issues=await page.evaluate(()=>[...document.querySelectorAll('.box')].filter(e=>e.scrollHeight>e.clientHeight+1||e.scrollWidth>e.clientWidth+1).map(e=>({text:e.textContent.slice(0,100),h:e.clientHeight,scroll:e.scrollHeight,w:e.clientWidth,sw:e.scrollWidth})));
 if(issues.length)throw Error(JSON.stringify(issues));
 await page.pdf({path:resolve(out,'overlays-browser.pdf'),printBackground:true,preferCSSPageSize:true});
 console.log(JSON.stringify({pages:sheets.length,issues}));
}finally{await browser.close();}
