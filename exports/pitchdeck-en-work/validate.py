from pathlib import Path
import hashlib,json,math,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'.preview/pdf-core'))
import pymupdf as f
SOURCE=Path(r'C:\Users\pisar\Desktop\dsktp\SERENITH\PitchDeck\PitchDeck FINAL.pdf')
TARGET=ROOT/'exports/PitchDeck FINAL EN.pdf'
original=f.open(SOURCE);translated=f.open(TARGET)
report=json.loads((Path(__file__).parent/'translation-layout.json').read_text(encoding='utf-8'))
scale=.5
checks=[]
for i,(a,b) in enumerate(zip(original,translated)):
    assert a.rect==b.rect and a.mediabox==b.mediabox and a.cropbox==b.cropbox
    pa=a.get_pixmap(matrix=f.Matrix(scale,scale),alpha=False)
    pb=b.get_pixmap(matrix=f.Matrix(scale,scale),alpha=False)
    assert (pa.width,pa.height)==(pb.width,pb.height)
    width,height=pa.width,pa.height
    mask=bytearray(width*height)
    boxes=[]
    for page in [a,b]:
        boxes += [f.Rect(t['bbox']) for t in page.get_texttrace()]
    for r in report:
        if r['page']!=i+1 or 'display_text' not in r:continue
        boxes.extend([f.Rect(r['bbox']),f.Rect(r['translated_bbox'])])
    if i==16:boxes += [f.Rect(1760,515,1785,535),f.Rect(1755,672,1780,695)]
    for box in boxes:
        # Texttrace boxes can exclude accented cap overhangs in the source font.
        box=box+(-12,-12,12,12)
        x0=max(0,math.floor(box.x0*scale));x1=min(width,math.ceil(box.x1*scale))
        y0=max(0,math.floor(box.y0*scale));y1=min(height,math.ceil(box.y1*scale))
        if x1<=x0 or y1<=y0:continue
        row=b'\1'*(x1-x0)
        for y in range(y0,y1):mask[y*width+x0:y*width+x1]=row
    sa,sb=pa.samples,pb.samples
    differences=[]
    for n,covered in enumerate(mask):
        if not covered and sa[3*n:3*n+3]!=sb[3*n:3*n+3]:
            differences.append([n%width,n//width])
    image_a=sorted(hashlib.sha256(original.xref_stream(x[0])).hexdigest() for x in a.get_images(full=True))
    image_b=sorted(hashlib.sha256(translated.xref_stream(x[0])).hexdigest() for x in b.get_images(full=True))
    assert image_a==image_b,(i+1,'images')
    # Page annotations (including all original contact and GitHub links) survive.
    links_a=[(x.get('uri'),list(x['from'])) for x in a.get_links()]
    links_b=[(x.get('uri'),list(x['from'])) for x in b.get_links()]
    assert links_a==links_b,(i+1,'links')
    checks.append({'page':i+1,'outside_text_pixel_differences':len(differences),
        'difference_examples':differences[:12],'image_streams_unchanged':True,
        'page_boxes_unchanged':True,'links_unchanged':True})
assert len(original)==len(translated)==21
assert all(c['outside_text_pixel_differences']==0 for c in checks),checks
assert all(r.get('horizontal_scale',1)>.9 for r in report)
text='\n'.join(p.get_text() for p in translated)
for word in ['Ubezpieczenia','Zdecentralizowana','rozwiązanie','Planowany','miesięcy','Przewaga','zastosowanie','wyłudzenia']:
    assert word.casefold() not in text.casefold(),word
result={'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
    'output_sha256':hashlib.sha256(TARGET.read_bytes()).hexdigest(),
    'pages':21,'output_bytes':TARGET.stat().st_size,'checks':checks}
(Path(__file__).parent/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
