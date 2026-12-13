"""Update only slides labelled 14 and 19 in the latest user PDF; export live SVG."""
import sys, json, hashlib, base64, zipfile, shutil, re
from pathlib import Path
from xml.etree import ElementTree as ET
from html import escape

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.preview/pdf-core'))
import pymupdf as fitz

SOURCE=Path(r'C:\Users\pisar\Desktop\dsktp\SERENITH\PitchDeck\pitch deck.pdf')
OUT=ROOT/'exports'
WORK=OUT/'revision-14-19'
PACK=WORK/'SVG-Affinity-14-19'
PACK.mkdir(exist_ok=True)
(PACK/'fonts').mkdir(exist_ok=True)
initial_hash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
original=fitz.open(SOURCE)
assert len(original)==21
assert original[14].get_text().strip()=='14'
assert '$400 tys.' in original[19].get_text()
overlay=fitz.open(WORK/'revision-overlay.pdf')
assert len(overlay)==2
new_font_types={t[2] for p in overlay for t in p.get_fonts(full=True)}
assert 'Type3' not in new_font_types, new_font_types
updated=fitz.open(SOURCE)
for j,idx in enumerate([14,19]):
    updated[idx].show_pdf_page(fitz.Rect(0,0,1920,1080),overlay,j,keep_proportion=False,overlay=True)
metadata=original.metadata.copy()
metadata.update({'title':'Serenith — Pitch Deck','subject':'Slajd 14: dlaczego teraz. Slajd 19: $400 tys. na 12–15 miesięcy runwayu.'})
updated.set_metadata(metadata)
target=OUT/'PitchDeck-poprawione-14-19.pdf'
updated.save(target,garbage=4,deflate=True)
updated.close()
deck=fitz.open(target)
assert len(deck)==len(original)
unchanged=[]
for i in range(len(deck)):
    assert deck[i].rect==original[i].rect
    if i in [14,19]:continue
    assert deck[i].get_text()==original[i].get_text()
    a=deck[i].get_pixmap(matrix=fitz.Matrix(.25,.25),alpha=False).samples
    b=original[i].get_pixmap(matrix=fitz.Matrix(.25,.25),alpha=False).samples
    assert hashlib.sha256(a).digest()==hashlib.sha256(b).digest(),i
    unchanged.append(i+1)

svg_ns='http://www.w3.org/2000/svg'
ink_ns='http://www.inkscape.org/namespaces/inkscape'
ET.register_namespace('',svg_ns);ET.register_namespace('xlink','http://www.w3.org/1999/xlink');ET.register_namespace('inkscape',ink_ns)
font_css=[]
for weight,filename in [(400,'Inter-Regular-slnt=0.ttf'),(700,'Inter-Bold-slnt=0.ttf')]:
    raw=(Path('C:/Windows/Fonts')/filename).read_bytes()
    (PACK/'fonts'/f'Inter-{"Regular" if weight==400 else "Bold"}.ttf').write_bytes(raw)
    font_css.append('@font-face{font-family:Inter;font-style:normal;font-weight:'+str(weight)+';src:url(data:font/ttf;base64,'+base64.b64encode(raw).decode()+') format("truetype");}')
shutil.copyfile(ROOT/'node_modules/@fontsource-variable/inter/LICENSE',PACK/'fonts/OFL-Inter.txt')
text_data=json.loads((WORK/'native-text.json').read_text(encoding='utf-8'))

def num(n):return f'{n:.4f}'.rstrip('0').rstrip('.') if abs(n)>.00005 else '0'

def text_node(chars,size,weight,fill,family='Inter'):
    ox,oy=chars[0]['x'],chars[0]['y']
    content=''.join(c['c'] for c in chars)
    if not content.strip():return ''
    xs=' '.join(num(c['x']-ox) for c in chars)
    return f'<text xml:space="preserve" transform="translate({num(ox)} {num(oy)})" font-family="{family}" font-size="{num(size)}" font-weight="{weight}" fill="{fill}"><tspan x="{xs}" y="0">{escape(content)}</tspan></text>'

svg_report=[]
for j,idx in enumerate([14,19]):
    isolated=fitz.open();isolated.insert_pdf(original,from_page=idx,to_page=idx)
    p=isolated[0];p.add_redact_annot(p.rect,fill=False,cross_out=False);p.apply_redactions(images=0,graphics=0,text=0)
    root=ET.fromstring(p.get_svg_image(text_as_path=False))
    parents={child:parent for parent in root.iter() for child in parent}
    for el in list(root.iter()):
        if el.tag.split('}')[-1]=='text':parents[el].remove(el)
    root.set('width','1920');root.set('height','1080');root.set('viewBox','0 0 1920 1080')
    style=ET.Element(f'{{{svg_ns}}}style');style.text=''.join(font_css);root.insert(0,style)
    graphics=ET.Element(f'{{{svg_ns}}}g',{'id':'grafika-zrodlowa',f'{{{ink_ns}}}groupmode':'layer',f'{{{ink_ns}}}label':'Grafika zrodlowa'})
    for el in list(root):
        if el.tag in [f'{{{svg_ns}}}defs',f'{{{svg_ns}}}style']:continue
        root.remove(el);graphics.append(el)
    root.append(graphics)
    # Original page labels and the original $400k amount remain editable text.
    native=[]
    for b in original[idx].get_text('rawdict')['blocks']:
        for line in b.get('lines',[]):
            for s in line['spans']:
                chars=[{'c':c['c'],'x':c['origin'][0],'y':c['origin'][1]} for c in s['chars']]
                native.append(text_node(chars,s['size'],700 if s['flags']&16 else 400,f'#{s["color"]:06x}','Corbel' if 'Corbel' in s['font'] else 'Inter'))
    for run in text_data[j]['runs']:
        native.append(text_node(run['chars'],run['size'],run['weight'],run['color']))
    # Simple borders and the budget band as ordinary SVG geometry.
    geometry=[]
    if idx==14:
        for x in [678.3333,1256.6667]:geometry.append(f'<path d="M{x} 461V930" stroke="#111111" stroke-width="1" fill="none"/>')
        geometry.append('<path d="M100 1009H1835" stroke="#b8c5cf" stroke-width="1" fill="none"/>')
    else:
        geometry += ['<path d="M55 0V1080M99 577H1835M967 625V869" stroke="#111111" stroke-width="1.3" fill="none"/>',
            '<rect x="99" y="929" width="1736" height="119" fill="#edf6fe"/>',
            '<path d="M99 929H1835M99 1048H1835" stroke="#b9d4eb" stroke-width="1" fill="none"/>']
    layout=ET.fromstring(f'<g xmlns="{svg_ns}" id="uklad">'+''.join(geometry)+'</g>');root.append(layout)
    live=ET.fromstring(f'<g xmlns="{svg_ns}" id="tekst-edytowalny">'+''.join(native)+'</g>')
    live.set(f'{{{ink_ns}}}groupmode','layer');live.set(f'{{{ink_ns}}}label','TEKST — edytowalny');root.append(live)
    filename=text_data[j]['id']+'.svg'
    payload=ET.tostring(root,encoding='unicode')
    assert 'foreignObject' not in payload and 'Unnamed' not in payload
    (PACK/filename).write_text('<?xml version="1.0" encoding="UTF-8"?>\n'+payload,encoding='utf-8')
    svg_report.append({'file':filename,'text_objects':len(root.findall(f'.//{{{svg_ns}}}text'))})
    deck[idx].get_pixmap(matrix=fitz.Matrix(1,1),alpha=False).save(WORK/(text_data[j]['id']+'.png'))

why=' '.join(deck[14].get_text().split())
funding=' '.join(deck[19].get_text().split())
for term in ['Trzy zmiany','wyłączności patentowej','TFHE-rs','AMLR','10 lipca 2027']:assert term in why,term
for term in ['$400 tys.','12–15','24–30','360 tys.','40 tys.','pilotażu','Seed']:assert term in funding,term
for term in ['wydatków w 6 miesięcy','benchmark v4.0','Sprzedaż założycielska']:assert term not in why+'\n'+funding,term
assert not re.search(r'(?<!\d)60 tys\.',funding)
assert 360000/12==30000 and 360000/15==24000 and 360000+40000==400000
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==initial_hash

(PACK/'JAK-OTWORZYC.txt').write_text('Slajdy 14 i 19, 1920 × 1080, natywny SVG z edytowalnym tekstem.\nPrzed otwarciem w Affinity zainstaluj Inter Regular i Bold z folderu fonts, jeśli brakuje tych odmian.\nTreść znajduje się w grupie TEKST — edytowalny. Źródłowy gradientowy nagłówek slajdu 14 pozostaje krzywymi.\nPozostałe 19 slajdów w pełnym PDF zachowano zgodnie z najnowszym załącznikiem.\n',encoding='utf-8-sig')
sources={
    'pharma':'https://www.iqvia.com/locations/emea/blogs/2026/01/biopharma-m-and-a-outlook-for-2026',
    'fhe_gpu':'https://docs.zama.org/tfhe-rs/hardware-acceleration',
    'amlr':'https://eur-lex.europa.eu/eli/reg/2024/1624/oj/eng/pdf',
    'financial_plan':'Feedback użytkownika: $400 tys., 12–15 miesięcy runwayu; $360 tys. operacji + $40 tys. rezerwy; burn $24–30 tys./mies.',
}
(WORK/'sources.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2),encoding='utf-8')
archive=OUT/'Serenith-slajdy-14-19-SVG.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for path in sorted(PACK.rglob('*')):
        if path.is_file():z.write(path,Path(PACK.name)/path.relative_to(PACK))
report={'pdf':str(target),'svg_zip':str(archive),'source_sha256':initial_hash,'pages':len(deck),'changed_visible_slides':['14','19'],'changed_pdf_pages':[15,20],'unchanged_pdf_pages':unchanged,'other_pages_visually_identical':True,'new_pdf_font_types':sorted(new_font_types),'svg':svg_report,'round_usd':400000,'runway_months':[12,15],'operating_budget_usd':360000,'reserve_usd':40000,'monthly_operating_burn_usd':[24000,30000]}
(WORK/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
