"""Extend the user's current PDF, retaining source artwork and editable vector text."""
import sys, json, hashlib, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.preview/pdf-core'))
import pymupdf as fitz

OUT = ROOT / 'exports'
WORK = OUT / 'investor-deck'
SOURCE = Path(r'C:\Users\pisar\Desktop\dsktp\SERENITH\PitchDeck\pitch deck.pdf')
source_hash = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
source = fitz.open(SOURCE)
assert len(source) == 12
added = fitz.open(WORK / 'additions-browser.pdf')
overlays = fitz.open(WORK / 'overlays-browser.pdf')
add_manifest = json.loads((WORK / 'additions-manifest.json').read_text(encoding='utf-8'))
overlay_manifest = json.loads((WORK / 'overlays-manifest.json').read_text(encoding='utf-8'))
add_index = {item['id']: i for i, item in enumerate(add_manifest)}
overlay_index = {item['id']: i for i, item in enumerate(overlay_manifest)}

def spans(page):
    return [s for b in page.get_text('dict')['blocks'] for l in b.get('lines', []) for s in l['spans']]

def redact_text(page, rects):
    for r in rects:
        rect = fitz.Rect(r) & page.rect
        page.add_redact_annot(rect, fill=False, cross_out=False)
    if rects:
        page.apply_redactions(images=0, graphics=0, text=0)

def apply_overlay(page, name):
    idx = overlay_index[name]
    info = overlay_manifest[idx]
    redact_text(page, info['redactions'])
    factor = .75  # 1920 CSS px are emitted as 1440 PDF points by Chromium.
    for clip in info['clips']:
        target = fitz.Rect(clip)
        source_clip = fitz.Rect([v * factor for v in clip])
        page.show_pdf_page(target, overlays, idx, clip=source_clip, keep_proportion=False, overlay=True)

def renumber(page, old, new, white=False, x=2):
    matches = [s for s in spans(page) if s['text'] == old and s['bbox'][1] < 60 and s['bbox'][0] < 200]
    redact_text(page, [s['bbox'] for s in matches])
    page.insert_text((x, 39), new, fontname='hebo', fontsize=43, color=(1, 1, 1) if white else (0, 0, 0))

apply_overlay(source[7], 'applications')
renumber(source[7], '07', '09', x=138)
apply_overlay(source[9], 'team-one')
renumber(source[9], '09', '17')
apply_overlay(source[10], 'team-two')
renumber(source[10], '10', '18', white=True)
apply_overlay(source[11], 'closing')
renumber(source[11], '12', '20', white=True)
apply_overlay(source[8], 'financial-notes')
renumber(source[8], '08', '16')

# Repair the run-together label on the supplied financial chart.
for span in spans(source[8]):
    if span['text'] == 'silnikv4.0':
        rect = fitz.Rect(span['bbox'])
        redact_text(source[8], [rect])
        size = min(span['size'], 18)
        label = 'silnik v4.0'
        width = fitz.get_text_length(label, fontname='helv', fontsize=size)
        point = ((rect.x0 + rect.x1 - width) / 2, span['origin'][1])
        source[8].insert_text(point, label, fontname='helv', fontsize=size, color=(.37,.43,.53))
        break

order = [('source', i) for i in range(7)] + [
    ('new', 'architecture'), ('new', 'scaling'), ('source', 7),
    ('new', 'product'), ('new', 'traction'), ('new', 'business'), ('new', 'market'),
    ('new', 'gtm'), ('new', 'competition'), ('source', 8), ('source', 9),
    ('source', 10), ('new', 'raise'), ('source', 11),
]
assert len(order) == 21
result = fitz.open()
page_map = []
for i, (kind, key) in enumerate(order):
    page = result.new_page(width=1920, height=1080)
    doc, idx = (source, key) if kind == 'source' else (added, add_index[key])
    page.show_pdf_page(page.rect, doc, idx, keep_proportion=False)
    page_map.append({'pdf_page': i+1, 'visible_number': f'{i:02}', 'kind': kind, 'source': key})

result.set_metadata({
    'title': 'Serenith — Pitch Deck Inwestorski',
    'author': 'Serenith',
    'subject': 'Prototyp, architektura FHE / MRL / Threshold KMS / DKG / ZKP, skalowanie v4.0 i runda Pre-Seed $0,4 mln',
    'keywords': 'Serenith, pitch deck, Big Pharma, FHE, MRL, Threshold KMS, DKG, ZKP, pre-seed',
})
result.set_page_labels([{'startpage':0, 'prefix':'', 'style':'D', 'firstpagenum':1}])
result.set_toc([[1, f"{item['visible_number']} / {title}", i+1] for i,(item,title) in enumerate(zip(page_map,[
    'Serenith', 'Problem / Big Pharma', 'Problem / ubezpieczenia', 'Problem / banki',
    'Wspólny problem trzech branż', 'Rozwiązanie', 'Schemat działania',
    'Architektura kryptograficzna', 'Silnik v4.0 i skalowanie', 'Zastosowania',
    'Pierwszy produkt i klient', 'Trakcja', 'Model biznesowy', 'Potencjał przychodowy',
    'Go-to-market', 'Konkurencja i alternatywy', 'Plan wzrostu R1–R7',
    'Zespół / Kordian i Jakub', 'Zespół / Maciej i Wiktor', 'Runda Pre-Seed', 'Kontakt',
]))])
target = OUT / 'PitchDeck-uzupelniony.pdf'
result.save(target, garbage=4, deflate=True)
result.close()

# Also provide the new slides as one small, standalone PDF.
new_only = fitz.open()
for i in range(len(added)):
    page = new_only.new_page(width=1920, height=1080)
    page.show_pdf_page(page.rect, added, i, keep_proportion=False)
new_only.set_metadata({'title': 'Serenith — nowe slajdy inwestorskie', 'author':'Serenith'})
new_only.save(OUT / 'Serenith-nowe-slajdy.pdf', garbage=4, deflate=True)

deck = fitz.open(target)
assert len(deck) == 21
assert all(tuple(p.rect) == (0,0,1920,1080) for p in deck)
text_by_page = [p.get_text() for p in deck]
required = {
    7: ['MRL', 'FHE', 'Threshold KMS', 'DKG', 'ZKP', 'ZKV2'],
    8: ['Silnik v4.0', 'PSI', 'MPC', 'p95'],
    9: ['Partnering R&D', 'Wyłudzenia wielokrotne', 'AML i sieci mułów'],
    11: ['Red team', 'PoC', 'AGH', 'Jagiellońskiego'],
    12: ['180', '15 tys.', '10 tys.', 'poza ARR'],
    19: ['0,4 mln', '400 tys.', '220 tys.', '80 tys.', '60 tys.', '40 tys.'],
    20: ['contact@serenith.org'],
}
for idx, terms in required.items():
    for term in terms:
        assert term in text_by_page[idx], f'Page {idx+1} missing {term}'
combined_text = '\n'.join(text_by_page)
for bad in ['coś tam ile kasy', 'silnikv4.0', 'National Math and Informatics', 'GitHub / GitHub']:
    assert bad not in combined_text, f'Uncorrected content: {bad}'
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == source_hash, 'Original PDF changed'

# Validate that the seven opening slides retain the exact source rendering.
unmodified_source = fitz.open(SOURCE)
preserved_first_seven = []
for i in range(7):
    expected_doc = fitz.open()
    p = expected_doc.new_page(width=1920,height=1080)
    p.show_pdf_page(p.rect,unmodified_source,i,keep_proportion=False)
    expected = p.get_pixmap(matrix=fitz.Matrix(.25,.25),alpha=False).samples
    actual = deck[i].get_pixmap(matrix=fitz.Matrix(.25,.25),alpha=False).samples
    assert hashlib.sha256(expected).digest() == hashlib.sha256(actual).digest()
    preserved_first_seven.append(i+1)

preview = WORK / 'preview'
preview.mkdir(exist_ok=True)
for i, page in enumerate(deck):
    page.get_pixmap(matrix=fitz.Matrix(.65,.65),alpha=False).save(preview / f'{i:02}.png')
    if i in [7,8,9,11,17,18,19,20]:
        page.get_pixmap(matrix=fitz.Matrix(1,1),alpha=False).save(preview / f'{i:02}-full.png')

# Three contact sheets at readable review resolution.
for group in range(3):
    contact = fitz.open()
    page = contact.new_page(width=1920,height=1080)
    for local in range(9):
        idx = group*9+local
        if idx >= len(deck): break
        rect = fitz.Rect((local%3)*640,(local//3)*360,(local%3+1)*640,(local//3+1)*360)
        page.show_pdf_page(rect,deck,idx,keep_proportion=False)
    page.get_pixmap().save(WORK / f'contact-{group+1}.png')

report = {
    'file': str(target), 'page_count': len(deck), 'dimensions': [1920,1080],
    'new_slides': 9, 'source_sha256': source_hash, 'original_file_unchanged': True,
    'opening_pages_visually_preserved': preserved_first_seven,
    'layout_checks': 'passed in Chromium for new slides and overlays',
    'required_content': 'passed', 'page_map': page_map,
    'round_usd': 400000, 'allocation_usd': [220000,80000,60000,40000],
    'file_bytes': target.stat().st_size,
}
(WORK / 'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(WORK / 'final-deck-text.txt').write_text('\n\n'.join(f'=== {i+1} / {i:02} ===\n{t}' for i,t in enumerate(text_by_page)),encoding='utf-8')
(WORK / 'sources.json').write_text(json.dumps({
    'current_deck': str(SOURCE),
    'business_plan': 'Serenith — Pitch Deck Inwestorski (2027–2033) (1).pdf, pages 3–7',
    'architecture': ['public/Serenith Technical Litepaper.pdf, sections 3–5',
        '../SerenithPoC/README.md', '../SerenithPoC/src/audit-1276a26/AUDYT.md',
        '../SerenithPoC/docs/AUDIT 16.11.2026.md'],
    'founder_confirmation': {
        'date': '2026-12-04', 'traction': 'Działający i testowany prototyp; wewnętrzny audyt i red team; whitepaper zweryfikowany przez 2 doktorów UJ i 1 z AGH.',
        'round': '$0,4 mln',
    },
    'competitor_official_sources': ['https://www.enveil.com/faq/',
        'https://dualitytech.com/platform/secure-ai-collaboration/', 'https://desilo.ai/'],
    'editorial_assumptions': ['Sześciomiesięczny plan i procentowa alokacja rundy są propozycją.',
        'Ceny i liczby klientów opisują scenariusze planu, nie aktualne kontrakty.',
        'Pełna kaskada, DKG i skalowanie v4.0 są oznaczone jako plan rozwoju.'],
},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k != 'page_map'},ensure_ascii=False))
