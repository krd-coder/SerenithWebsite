import { readFile, writeFile, mkdir, readdir } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { chromium } from '@playwright/test';

const out=resolve('exports/revision-14-19');
await mkdir(out,{recursive:true});
const regular=(await readFile('C:/Windows/Fonts/Inter-Regular-slnt=0.ttf')).toString('base64');
const bold=(await readFile('C:/Windows/Fonts/Inter-Bold-slnt=0.ttf')).toString('base64');
const css=`
@font-face{font-family:Inter;src:url(data:font/ttf;base64,${regular}) format('truetype');font-weight:400;font-style:normal}
@font-face{font-family:Inter;src:url(data:font/ttf;base64,${bold}) format('truetype');font-weight:700;font-style:normal}
@page{size:1920px 1080px;margin:0}*{box-sizing:border-box}html,body{margin:0;font-family:Inter,Arial,sans-serif;background:transparent;color:#101419;print-color-adjust:exact;-webkit-print-color-adjust:exact}.sheet{width:1920px;height:1080px;position:relative;overflow:hidden;break-after:page;background:transparent}.sheet:last-child{break-after:auto}.abs{position:absolute}.fit{box-sizing:border-box}.why-lead{left:100px;top:345px;width:1715px;font-size:45px;font-weight:700;letter-spacing:-1px;color:#004e95}.why-cols{left:100px;right:85px;top:461px;height:469px;display:grid;grid-template-columns:repeat(3,1fr)}.col{padding:0 40px;border-right:1px solid #111}.col:first-child{padding-left:0}.col:last-child{padding-right:0;border-right:0}.eyebrow{font-size:21px;line-height:1.3;letter-spacing:1.5px;text-transform:uppercase;color:#64798b;font-weight:700}.col h2{font-size:42px;line-height:1.18;color:#004e95;font-weight:700;letter-spacing:-.7px;margin:22px 0 25px;min-height:100px}.col p{font-size:30px;line-height:1.4;margin:0}.col .meaning{margin-top:27px;font-size:27px;color:#006bb9;font-weight:700;line-height:1.35}.sources{left:100px;right:85px;top:1009px;padding-top:16px;border-top:1px solid #b8c5cf;font-size:18px;line-height:1.35;color:#66798b}.sources a{color:inherit;text-decoration:none}.gutter{position:absolute;left:55px;top:0;bottom:0;border-left:1.5px solid #111}.round-top{left:99px;right:85px;top:79px}.round-top h1{font-size:77px;line-height:1.18;letter-spacing:-2.7px;font-weight:700;color:#004e95;margin:17px 0 0}.raise-label{left:99px;top:311px;font-size:24px;letter-spacing:2px;color:#536d82;font-weight:700}.runway{left:1040px;top:333px;width:730px}.runway .number{font-size:112px;line-height:1.1;letter-spacing:-4px;font-weight:700;color:#004e95}.runway .unit{font-size:37px;line-height:1.2;color:#151c25;margin-top:8px}.burn{left:99px;top:519px;width:850px;font-size:27px;line-height:1.3;color:#526c82}.team-note{left:1040px;top:518px;width:730px;font-size:24px;line-height:1.35;color:#62768a}.divider{position:absolute;left:99px;right:85px;top:577px;border-top:1.5px solid #111}.phases{left:99px;right:85px;top:625px;height:244px;display:grid;grid-template-columns:1fr 1fr}.phase{padding-right:52px}.phase+.phase{padding-left:52px;padding-right:0;border-left:1px solid #111}.phase h2{font-size:38px;line-height:1.22;margin:17px 0;color:#004e95;font-weight:700;letter-spacing:-.6px}.phase p{font-size:29px;line-height:1.4;margin:0}.budget{left:99px;right:85px;top:929px;height:119px;padding:21px 26px;background:#edf6fe;border-top:1px solid #b9d4eb;border-bottom:1px solid #b9d4eb}.budget .sum{font-size:30px;line-height:1.25;color:#004e95}.budget p{font-size:21px;line-height:1.3;margin:13px 0 0;color:#5e7488}.round-foot{left:99px;right:85px;top:1059px;font-size:15px;line-height:1.15;color:#738493}
`;
const pages=[
{id:'14-dlaczego-teraz',label:'14',html:`<section class="sheet" data-id="14-dlaczego-teraz">
<div class="abs why-lead fit">Trzy zmiany otwierają rynek.</div>
<div class="abs why-cols fit"><div class="col fit"><div class="eyebrow">Rynek / Big Pharma</div><h2>Wyścig po<br>nowe aktywa</h2><p>Wygasanie wyłączności patentowej do 2030 r. nasila presję na uzupełnianie pipeline’u zewnętrznymi aktywami.</p><p class="meaning">Rośnie potrzeba bezpiecznego partneringu R&amp;D.</p></div><div class="col fit"><div class="eyebrow">Technologia / FHE</div><h2>Obliczenia<br>na szyfrogramach</h2><p>Biblioteki TFHE-rs i akceleracja GPU pozwalają rozwijać oraz mierzyć prywatne dopasowanie na współczesnym sprzęcie.</p><p class="meaning">Wydajność można weryfikować w działającym PoC.</p></div><div class="col fit"><div class="eyebrow">Regulacje / UE</div><h2>Nowe ramy<br>współpracy AML</h2><p>AMLR będzie stosowane od 10 lipca 2027 r. Art. 75 przewiduje partnerstwa wymiany informacji z wymogami nadzoru i ochrony danych.</p><p class="meaning">Prywatność staje się elementem infrastruktury współpracy.</p></div></div>
<div class="abs sources fit">Źródła: <a href="https://www.iqvia.com/locations/emea/blogs/2026/01/biopharma-m-and-a-outlook-for-2026">IQVIA, Biopharma M&amp;A: Outlook for 2026</a> · <a href="https://docs.zama.org/tfhe-rs/hardware-acceleration">Zama, TFHE-rs / GPU</a> · <a href="https://eur-lex.europa.eu/eli/reg/2024/1624/oj/eng/pdf">Rozporządzenie (UE) 2024/1624, art. 75 i 90</a>.</div>
</section>`},
{id:'19-runda-runway',label:'19',html:`<section class="sheet" data-id="19-runda-runway"><div class="gutter"></div>
<div class="abs round-top fit"><div class="eyebrow" style="color:#0078cf">Runda Pre-Seed</div><h1>Kapitał na pilotaż i konwersję</h1></div>
<div class="abs raise-label fit">ZBIERAMY</div>
<div class="abs runway fit"><div class="number">12–15</div><div class="unit">miesięcy runwayu</div></div>
<div class="abs burn fit">Planowany burn operacyjny: <b>$24–30 tys. / mies.</b></div><div class="abs team-note fit">4-osobowy zespół w Krakowie</div>
<div class="divider"></div>
<div class="abs phases fit"><div class="phase fit"><div class="eyebrow">M1–M6 / kamień milowy</div><h2>Uruchomienie pilotażu</h2><p>Dopracowanie produktu, uzgodnienie zakresu i warunków pilotażu oraz walidacja jakości i wartości dla klienta.</p></div><div class="phase fit"><div class="eyebrow">Kolejne 6–9 miesięcy / bufor</div><h2>Konwersja i runda Seed</h2><p>Czas na cykl zakupowy Big Pharma, konwersję do płatnej umowy i przygotowanie kolejnej rundy finansowania.</p></div></div>
<div class="abs budget fit"><div class="sum"><b>$360 tys.</b> na 12–15 miesięcy operacji + <b>$40 tys.</b> rezerwy</div><p>Plan oparty na kapitale rundy; przychody z pilotażu stanowią dodatkowy bufor.</p></div>
<div class="abs round-foot fit">Horyzont i burn są założeniami budżetu. Pierwsze 6 miesięcy to kamień milowy pilotażu; pełny runway wynosi 12–15 miesięcy.</div>
</section>`}
];
const html=resolve(out,'revision.html');
await writeFile(html,`<!doctype html><html lang="pl"><meta charset="utf-8"><title>Serenith — poprawki 14 i 19</title><style>${css}</style><body>${pages.map(p=>p.html).join('')}</body></html>`);
let executablePath=chromium.executablePath();
if(!existsSync(executablePath)){
 const cache=resolve(process.env.LOCALAPPDATA,'ms-playwright');
 const versions=(await readdir(cache)).filter(n=>/^chromium_headless_shell-\d+$/.test(n)).sort().reverse();
 executablePath=versions.map(n=>resolve(cache,n,'chrome-headless-shell-win64/chrome-headless-shell.exe')).find(existsSync);
}
const browser=await chromium.launch({executablePath,headless:true});
try{
 const page=await browser.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
 await page.goto(pathToFileURL(html).href);await page.evaluate(()=>document.fonts.ready);
 const issues=await page.evaluate(()=>[...document.querySelectorAll('.fit')].filter(e=>e.scrollHeight>e.clientHeight+2||e.scrollWidth>e.clientWidth+2).map(e=>({text:e.textContent.slice(0,100),size:[e.clientWidth,e.clientHeight],scroll:[e.scrollWidth,e.scrollHeight]})));
 if(issues.length)throw Error(JSON.stringify(issues));
 await page.pdf({path:resolve(out,'revision-overlay.pdf'),printBackground:true,preferCSSPageSize:true});
 const data=await page.evaluate(()=>{
  const ctx=document.createElement('canvas').getContext('2d');
  return [...document.querySelectorAll('.sheet')].map(sheet=>{
   const base=sheet.getBoundingClientRect(),runs=[];
   const walker=document.createTreeWalker(sheet,NodeFilter.SHOW_TEXT);
   let node;
   while(node=walker.nextNode()){
    if(!node.textContent.trim())continue;
    const cs=getComputedStyle(node.parentElement);ctx.font=`${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    let offset=0,lines=[];
    for(const c of node.textContent){
     const range=document.createRange();range.setStart(node,offset);range.setEnd(node,offset+c.length);offset+=c.length;
     const r=range.getBoundingClientRect();if(!r.width)continue;
     const y=r.top-base.top+ctx.measureText(c).fontBoundingBoxAscent;
     const shown=cs.textTransform==='uppercase'?c.toUpperCase():c;
     let line=lines[lines.length-1];if(!line||Math.abs(line.y-y)>2){line={y,chars:[]};lines.push(line);}
     line.chars.push({c:shown,x:r.left-base.left,y});
    }
    for(const l of lines)runs.push({...l,size:parseFloat(cs.fontSize),weight:parseInt(cs.fontWeight),color:cs.color});
   }
   return{id:sheet.dataset.id,runs};
  });
 });
 await writeFile(resolve(out,'native-text.json'),JSON.stringify(data,null,2));
 await writeFile(resolve(out,'layout-check.json'),JSON.stringify({issues,pages:pages.map(({id,label})=>({id,label}))},null,2));
 console.log(JSON.stringify({pages:2,issues,output:out}));
}finally{await browser.close();}
