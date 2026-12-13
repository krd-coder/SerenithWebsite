"""Native SVG pages with editable text; no Type 3 font programs or foreignObject."""
import sys, json, base64, re, shutil, zipfile, hashlib, math
from pathlib import Path
from xml.etree import ElementTree as ET
from html import escape

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.preview/pdf-core'))
import pymupdf as fitz

OUT=ROOT/'exports/Serenith-SVG-Affinity'
OUT.mkdir(exist_ok=True)
(OUT/'fonts').mkdir(exist_ok=True)
PDF=ROOT/'exports/PitchDeck-uzupelniony.pdf'
doc=fitz.open(PDF)
source=fitz.open(r'C:\Users\pisar\Desktop\dsktp\SERENITH\PitchDeck\pitch deck.pdf')
manifest=json.loads((ROOT/'exports/investor-deck/validation.json').read_text(encoding='utf-8'))
dom_added={r['id']:r['runs'] for r in json.loads((ROOT/'exports/affinity/additions-text.json').read_text(encoding='utf-8'))}
dom_overlay={r['id']:r['runs'] for r in json.loads((ROOT/'exports/affinity/overlays-text.json').read_text(encoding='utf-8'))}

font_paths={400:Path(r'C:\Windows\Fonts\Inter-Regular-slnt=0.ttf'),700:Path(r'C:\Windows\Fonts\Inter-Bold-slnt=0.ttf')}
font_css=[]
for weight,path in font_paths.items():
    raw=path.read_bytes()
    name=f'Inter-{"Regular" if weight==400 else "Bold"}.ttf'
    (OUT/'fonts'/name).write_bytes(raw)
    font_css.append('@font-face{font-family:Inter;font-style:normal;font-weight:'+str(weight)+';src:url(data:font/ttf;base64,'+base64.b64encode(raw).decode()+') format("truetype");}')
shutil.copyfile(ROOT/'node_modules/@fontsource-variable/inter/LICENSE',OUT/'fonts/OFL-Inter.txt')

names=['okladka','problem-pharma','problem-ubezpieczenia','problem-banki','problem-wspolny','rozwiazanie','schemat-dzialania','architektura','skalowanie-v4','zastosowania','pierwszy-produkt','trakcja','model-biznesowy','potencjal-rynku','go-to-market','konkurencja','plan-wzrostu','zespol-1','zespol-2','runda-pre-seed','kontakt']
svg_ns='http://www.w3.org/2000/svg'
ink_ns='http://www.inkscape.org/namespaces/inkscape'
ET.register_namespace('',svg_ns)
ET.register_namespace('xlink','http://www.w3.org/1999/xlink')
ET.register_namespace('inkscape',ink_ns)

def num(n):
    return f'{n:.4f}'.rstrip('0').rstrip('.') if abs(n)>0.00005 else '0'

def color(value):
    if isinstance(value,int):return f'#{value:06x}'
    return value

def live_text(chars, origin, size, family, weight, fill, direction=(1,0), alpha=1):
    # Absolute character origins preserve kerning and prevent font substitution
    # from changing word spacing or line wrapping. Each span remains SVG text.
    if not chars:return ''
    ox,oy=origin;dx,dy=direction
    xs=[(c['x']-ox)*dx+(c['y']-oy)*dy for c in chars]
    text=''.join(c['c'] for c in chars)
    if not text.strip():return ''
    if abs(dy)<.00001:
        transform=f'translate({num(ox)} {num(oy)})'
    else:
        transform=f'matrix({num(dx)} {num(dy)} {num(-dy)} {num(dx)} {num(ox)} {num(oy)})'
    return f'<text xml:space="preserve" transform="{transform}" font-family="{escape(family,quote=True)}" font-size="{num(size)}" font-weight="{weight}" fill="{color(fill)}" opacity="{num(alpha)}"><tspan x="{" ".join(num(x) for x in xs)}" y="0">{escape(text)}</tspan></text>'

def dom_text(runs, sx=1, sy=1):
    result=[]
    for r in runs:
        if not r['chars']:continue
        chars=[{'c':c['c'],'x':c['x'],'y':r['y']} for c in r['chars']]
        result.append(live_text(chars,(r['x'],r['y']),r['size'],'Inter, Arial, sans-serif',700 if r['weight']>=600 else 400,r['color']))
    return '<g transform="scale('+num(sx)+' '+num(sy)+')">'+''.join(result)+'</g>'

def raw_text(page):
    # Source PDF uses a handful of private-use punctuation glyphs. Recover their
    # actual characters rather than copying the PDF's inaccurate Unicode map.
    glyph_fixes={('Inter-Regular',35):'–',('Inter-Regular',49):'–',('Inter-Regular',65):'(',('Inter-Regular',66):')',('Inter-Bold',34):'~',('Inter-Bold',41):'–',('Inter-Bold',63):'–'}
    fixes={}
    for span in page.get_texttrace():
        if span['font'].startswith('Unnamed'):continue
        for cp,gid,origin,bbox in span['chars']:
            if cp==65533 and (span['font'],gid) in glyph_fixes:
                fixes[(round(origin[0],2),round(origin[1],2),span['font'])]=glyph_fixes[span['font'],gid]
    result=[]
    for block in page.get_text('rawdict')['blocks']:
        for line in block.get('lines',[]):
            for s in line['spans']:
                if s['font'].startswith('Unnamed'):continue
                font=s['font']
                family='Consolas' if 'Consolas' in font else 'Corbel' if 'Corbel' in font else 'Inter' if 'Inter' in font else 'Arial'
                weight=700 if 'Bold' in font or s['flags']&16 else 400
                chars=[]
                for c in s['chars']:
                    x,y=c['origin']
                    ch=fixes.get((round(x,2),round(y,2),font),c['c'])
                    if ord(ch[0])<32:ch='–'
                    chars.append({'c':ch,'x':x,'y':y})
                result.append(live_text(chars,s['origin'],s['size'],family,weight,s['color'],line['dir'],s.get('alpha',255)/255))
    return ''.join(result)

def graphics_only(index):
    # Work on an isolated page copy, deleting text operators without flattening
    # pictures, gradients, clipping masks or the artwork already outlined by its author.
    temp=fitz.open();temp.insert_pdf(doc,from_page=index,to_page=index)
    p=temp[0]
    p.add_redact_annot(p.rect,fill=False,cross_out=False)
    p.apply_redactions(images=0,graphics=0,text=0)
    svg=p.get_svg_image(text_as_path=False)
    root=ET.fromstring(svg)
    # A few rotated source labels extend outside the PDF page; their text
    # operators can survive page-bound redaction. Their native replacements
    # are supplied by raw_text(), so remove those remaining SVG text nodes.
    parents={child:parent for parent in root.iter() for child in parent}
    for el in list(root.iter()):
        if el.tag.split('}')[-1]=='text':parents[el].remove(el)
    for el in root.iter():
        assert el.tag.split('}')[-1] not in ['text','foreignObject'], f'Remaining text in graphics layer on {index}'
    return root

report=[]
for i,info in enumerate(manifest['page_map']):
    root=graphics_only(i)
    root.set('width','1920');root.set('height','1080');root.set('viewBox','0 0 1920 1080')
    title=ET.Element(f'{{{svg_ns}}}title');title.text=f'Serenith — {i:02} / {names[i]}'
    root.insert(0,title)
    style=ET.Element(f'{{{svg_ns}}}style');style.text=''.join(font_css)
    root.insert(1,style)
    graphic=ET.Element(f'{{{svg_ns}}}g',{'id':'grafika',f'{{{ink_ns}}}groupmode':'layer',f'{{{ink_ns}}}label':'Grafika i zdjecia'})
    for child in list(root)[2:]:
        if child.tag==f'{{{svg_ns}}}defs':continue
        root.remove(child);graphic.append(child)
    root.append(graphic)
    texts=ET.Element(f'{{{svg_ns}}}g',{'id':'tekst-edytowalny',f'{{{ink_ns}}}groupmode':'layer',f'{{{ink_ns}}}label':'TEKST — edytowalny'})
    if info['kind']=='new':
        markup=dom_text(dom_added[info['source']])
    else:
        markup=raw_text(doc[i])
        overlay={7:'applications',8:'financial-notes',9:'team-one',10:'team-two',11:'closing'}.get(info['source'])
        if overlay:
            markup+=dom_text(dom_overlay[overlay],1920/source[info['source']].rect.width,1080/source[info['source']].rect.height)
    fragment=ET.fromstring(f'<g xmlns="{svg_ns}">{markup}</g>')
    for el in fragment: texts.append(el)
    root.append(texts)
    filename=f'{i:02}-{names[i]}.svg'
    path=OUT/filename
    payload=ET.tostring(root,encoding='unicode',xml_declaration=False)
    path.write_text('<?xml version="1.0" encoding="UTF-8"?>\n'+payload,encoding='utf-8')
    check=ET.fromstring(payload)
    text_nodes=check.findall(f'.//{{{svg_ns}}}text')
    assert text_nodes and not check.findall(f'.//{{{svg_ns}}}foreignObject')
    assert 'Unnamed' not in payload and 'fill-opacity="0"' not in ET.tostring(texts,encoding='unicode')
    report.append({'page':i+1,'file':filename,'editable_text_objects':len(text_nodes),'bytes':path.stat().st_size})
    print(filename,len(text_nodes))

readme='''SERENITH — SVG DO AFFINITY DESIGNER

21 osobnych slajdów SVG, każdy 1920 × 1080.

1. Rozpakuj cały katalog. Przed otwarciem SVG zainstaluj Inter-Regular.ttf
   i Inter-Bold.ttf z katalogu fonts, jeśli te odmiany Inter nie są dostępne.
   Pliki fontów Inter są dołączone na licencji SIL OFL (fonts/OFL-Inter.txt).
2. Otwórz wybrany slajd w Affinity Designer przez Plik > Otwórz.
3. Tekst jest w grupie TEKST — edytowalny. To natywne obiekty SVG text/tspan,
   bez fontów Type 3, bez foreignObject i bez rastryzowania warstwy tekstowej.
4. Linie i pozycje znaków są ustalone, aby zachować skład. Po większej zmianie
   treści może być potrzebne ręczne dostosowanie łamania wierszy.

Tekst wprowadzony w dodanych slajdach i uzupełnieniach jest edytowalny.
Elementy zamienione na krzywe już w źródłowej prezentacji (np. logo,
część dużych nagłówków i nazwiska) pozostają krzywymi.
Corbel, Consolas i Arial z pierwotnego decku to standardowe fonty Windows;
pełnych plików tych fontów nie dołączono. SVG zawierają też osadzone Inter
dla przeglądarek; Affinity może korzystać z fontów zainstalowanych w systemie.

Eksport sprawdzony pod względem struktury SVG i renderowania w Chromium.
Nie przeprowadzono otwarcia w Affinity Designer w tej sesji.
'''
(OUT/'JAK-OTWORZYC.txt').write_text(readme,encoding='utf-8-sig')
(OUT/'manifest.json').write_text(json.dumps({'dimensions':[1920,1080],'pages':report,'text':'editable SVG text/tspan','source_pdf':str(PDF)},ensure_ascii=False,indent=2),encoding='utf-8')
archive=ROOT/'exports/Serenith-SVG-Affinity.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for p in sorted(OUT.rglob('*')):
        if p.is_file():z.write(p,Path(OUT.name)/p.relative_to(OUT))
print('ZIP',archive,archive.stat().st_size)
