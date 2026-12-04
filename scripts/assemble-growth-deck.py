"""Insert the growth slide at physical page 12 without rasterizing the deck."""
import sys, json, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.preview/pdf-core'))
import pymupdf as fitz

OUT = ROOT / 'exports'
SOURCE = Path(r'C:\Users\pisar\Desktop\dsktp\SERENITH\PitchDeck\pitch deck.pdf')
browser_pdf = fitz.open(OUT / 'serenith-growth-1920x1080-browser.pdf')
slide = fitz.open()
page = slide.new_page(width=1920, height=1080)
page.show_pdf_page(page.rect, browser_pdf, 0)
slide.set_metadata({'title': 'Serenith — droga do $222,5–$445,0 mln', 'author': 'Serenith', 'subject': 'Prognoza ARR R1–R7 (2027–2033) i wycena Exit w R7'})
slide.save(OUT / 'serenith-growth-1920x1080.pdf', garbage=4, deflate=True)

original = fitz.open(SOURCE)
assert len(original) == 12, f'Unexpected original page count: {len(original)}'
result = fitz.open(SOURCE)
result.insert_pdf(slide, start_at=11)
metadata = original.metadata.copy()
metadata.update({'title': 'Serenith — Pitch Deck', 'subject': 'Pitch Deck z planem wzrostu R1–R7 na slajdzie 12'})
result.set_metadata(metadata)
result.save(OUT / 'PitchDeck.pdf', garbage=4, deflate=True)
result.close()

# Verify saved files, exact insertion order, vector/text content and page size.
deck = fitz.open(OUT / 'PitchDeck.pdf')
standalone = fitz.open(OUT / 'serenith-growth-1920x1080.pdf')
assert len(deck) == 13
assert len(standalone) == 1
assert tuple(standalone[0].rect) == (0, 0, 1920, 1080)
assert tuple(deck[11].rect) == (0, 0, 1920, 1080)
text = deck[11].get_text()
for term in ['Droga do', 'R1', 'R2', 'R3', 'R4', 'R5', 'R6', 'R7', '222,5', '445,0', '44,5', '356,0']:
    assert term in text, f'Missing text: {term}'
preserved = []
for src_i in range(len(original)):
    target_i = src_i if src_i < 11 else src_i + 1
    assert original[src_i].rect == deck[target_i].rect
    assert original[src_i].get_text() == deck[target_i].get_text()
    before = original[src_i].get_pixmap(matrix=fitz.Matrix(.25, .25), alpha=False).samples
    after = deck[target_i].get_pixmap(matrix=fitz.Matrix(.25, .25), alpha=False).samples
    assert hashlib.sha256(before).digest() == hashlib.sha256(after).digest(), f'Changed source page {src_i+1}'
    preserved.append(src_i + 1)
deck[11].get_pixmap(matrix=fitz.Matrix(1, 1), alpha=False).save(OUT / 'serenith-growth-pdf-preview.png')
report = {'output': str(OUT / 'PitchDeck.pdf'), 'page_count': len(deck), 'inserted_page': 12, 'slide_size': [1920, 1080], 'all_original_pages_visually_identical': True, 'preserved_original_pages': preserved, 'slide_vector_paths': len(deck[11].get_drawings()), 'pdf_bytes': (OUT / 'PitchDeck.pdf').stat().st_size}
(OUT / 'growth-deck-validation.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(report))
