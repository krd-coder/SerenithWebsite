"""Append invisible GitHub URI links without altering the source PDF content."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.preview/pdf-core'))
import pymupdf as fitz

SOURCE = Path(r'C:\Users\pisar\Desktop\dsktp\SERENITH\PitchDeck\pitch deck.pdf')
TARGET = ROOT / 'exports/PitchDeck-linki-GitHub.pdf'
source_bytes = SOURCE.read_bytes()
source_hash = hashlib.sha256(source_bytes).hexdigest()
handles = ['krd-coder', 'jakubstachniak-art', 'Maciej-A', 'V3IX']
TARGET.parent.mkdir(exist_ok=True)
shutil.copyfile(SOURCE, TARGET)
added = []
with fitz.open(TARGET) as doc:
    for page in doc:
        for handle in handles:
            seen = set()
            for rect in page.search_for('GitHub / ' + handle):
                key = tuple(round(v, 2) for v in rect)
                if key in seen:
                    continue
                seen.add(key)
                uri = 'https://github.com/' + handle
                page.insert_link({'kind': fitz.LINK_URI, 'from': rect, 'uri': uri})
                added.append({'page': page.number + 1, 'uri': uri})
    assert len(added) == 4, added
    doc.saveIncr()

with fitz.open(SOURCE) as original, fitz.open(TARGET) as updated:
    assert len(original) == len(updated)
    verified_pages = len(updated)
    assert original.metadata == updated.metadata
    for before, after in zip(original, updated):
        assert before.rect == after.rect
        assert before.get_text() == after.get_text()
        a = before.get_pixmap(matrix=fitz.Matrix(.5, .5), alpha=False)
        b = after.get_pixmap(matrix=fitz.Matrix(.5, .5), alpha=False)
        assert a.samples == b.samples, f'Visual change on page {before.number + 1}'
    actual = [link['uri'] for p in updated for link in p.get_links() if link.get('uri', '').startswith('https://github.com/')]
    assert sorted(actual) == sorted('https://github.com/' + h for h in handles), actual
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == source_hash
assert TARGET.read_bytes().startswith(source_bytes)
print(json.dumps({'output': str(TARGET), 'links': added, 'verified_pages': verified_pages, 'source_unchanged': True, 'original_bytes_preserved': True}, ensure_ascii=False))
