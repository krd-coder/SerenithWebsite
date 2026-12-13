"""Translate the supplied final PDF in place within its original vector artwork.

Every replacement retains the original drawing order and clipping context. Only
text objects and the clipping outlines of translated display text are changed.
"""
from pathlib import Path
import hashlib
import json
import re
import sys
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.preview/pdf-core'))
import pymupdf as fitz

SOURCE = Path(r'C:\Users\pisar\Desktop\dsktp\SERENITH\PitchDeck\PitchDeck FINAL.pdf')
WORK = ROOT / 'exports/pitchdeck-en-work'
TARGET = ROOT / 'exports/PitchDeck FINAL EN.pdf'
WORK.mkdir(exist_ok=True)
doc = fitz.open(SOURCE)
source_hash = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
FONT_PATHS = {
    'Inter-Regular': 'C:/Windows/Fonts/Inter-Regular-slnt=0.ttf',
    'Inter-Bold': 'C:/Windows/Fonts/Inter-Bold-slnt=0.ttf',
    'Consolas': 'C:/Windows/Fonts/consola.ttf',
}
FONTS = {k: fitz.Font(fontfile=v) for k, v in FONT_PATHS.items()}

# Trace indices refer to the unmodified final PDF, including clipped text.
# A string with | supplies deliberate line breaks at the original baselines.
JOBS = {}
def add(page, indices, text, width=None, align='left', x=None, y=None, size=None):
    if isinstance(indices, int): indices = [indices]
    JOBS.setdefault(page, []).append(dict(indices=list(indices), text=text,
        width=width, align=align, x=x, y=y, size=size))
def lines(page, start, text, width=None, **kw):
    parts = text.split('|')
    for j, t in enumerate(parts): add(page, start+j, t, width=width, **kw)

add(1, 0, 'Decentralized infrastructure for private semantic comparison', 1448, 'center')

add(2, range(7), 'spent annually on R&D by the <b>pharmaceutical industry</b>,|with over 90% of projects shelved — although|30–40% are safe and may find new applications|through collaboration with an industry partner.', 1330)
add(3, range(5), 'lost annually to <b>insurance fraud</b> in the USA|— fraud accounts for up to 10% of all claims paid.', 1330)
add(4, range(6), 'or 2–5% of global GDP, represents the full scale of|global <b>money laundering</b>. Meanwhile, $442bn is lost|annually to fraud, with stolen funds flowing|through networks of money mules and fronts.', 1330)

add(5, 1, 'Insurance', 345, 'center', x=1000)
add(5, 2, 'Banks', 190, 'center', x=1600)
add(5, 3, 'first deployment', 260, 'center', x=480)
add(5, 4, 'Industry', 220)
lines(5, 5, 'Market|size', 230)
lines(5, 7, 'Serenith|niche', 230)
lines(5, 9, 'Common|root of the|problem', 230)
add(5, 12, 'bridge', 180, 'center', x=1045)
add(5, 13, 'target market', 250, 'center', x=1533)
add(5, [14,15], '<b>~USD 300bn / year</b>|in R&D spending', 470, 'center', x=375)
add(5, range(16,21), '<b>USD 2.2–2.6bn</b> per|drug; <b>>90%</b> of|projects fail', 470, 'center', x=375)
add(5, range(21,27), 'IP secrecy and the risk|of losing IP prevent|corporations from|seeking potential|partners.', 470, 'center', x=375)
add(5, [27,28], '<b>USD 308.6bn / year</b>|in US fraud losses', 470, 'center', x=899)
add(5, range(29,35), '<b>USD 122bn</b> in P&C|(USA); <b>EUR 13bn</b> in|Europe', 470, 'center', x=899)
add(5, range(35,41), 'GDPR and the lack|of international|registries prevent|the detection of|repeatedly paid claims.', 470, 'center', x=899)
add(5, range(41,44), '<b>USD 800bn–2tn /</b>|<b>year</b> laundered', 470, 'center', x=1423)
add(5, range(44,54), '<b>USD 206.1bn / year</b> on|compliance; <b>USD 442bn</b>|in fraud; only <b>1.1%</b>|confiscated', 470, 'center', x=1423)
add(5, range(54,59), 'Banking secrecy and|the failure of central|databases prevent|cross-bank detection|of mule networks.', 470, 'center', x=1423)

lines(6, 0, 'Fully decentralized infrastructure|enabling completely private|semantic comparison.', 1500)
lines(6, 3, '•NO INTERMEDIARY|•MATHEMATICALLY PROVEN PRIVACY|•COMPARING MEANING, NOT CONTENT', 1700)

add(7, 0, 'Big Pharma — Find a partner before disclosing IP', 1790)
add(7, 1, 'Privately matching a shelved R&D asset to a potential partner’s needs.', 1700)
add(7, 2, 'R&D asset', 510)
add(7, 3, 'Biotech startup', 510)
lines(7, 4, 'Locally enters a description of the|project, mechanism of action and|research results. The confidential|document stays in its environment.', 530)
add(7, 8, '01 / INPUT DATA', 530)
add(7, 9, 'Need', 510)
add(7, 10, 'Big Pharma BD&L team', 530)
lines(7, 11, 'Defines the assets or applications|sought. The network checks the|similarity of encrypted|representations against an|agreed threshold.', 530)
add(7, 16, '02 / SEARCH', 530)
add(7, 17, '03 / RESULT AND ACTION', 530)
add(7, 19, 'Signal for further discussion', 535)
lines(7, 20, 'After a match and mutual consent,|partners proceed to a CDA / NDA|and further assessment. The result|does not replace scientific validation.', 540)
add(7, [24,25], '<b>User:</b> BD&L / external innovation.', 820)
add(7, [26,27], '<b>Buyer:</b> pharmaceutical company; partnering / R&D budget.', 820)
add(7, [28,29], '<b>Value:</b> selecting partners before disclosing sensitive parameters.', 810)
add(7, [30,31,32], '<b>Pilot metrics:</b> relevant matches, selection time and willingness|to pay.', 810)

add(8, 0, 'Industry', 265)
add(8, 1, 'Serenith applications', 780)
add(8, 3, 'R&D partnering', 510)
lines(8, 4, 'Matching shelved assets|and research results to a|potential partner’s needs.', 505)
for idx in [7,20,31]: add(8, idx, 'BENEFIT', 500)
lines(8, 8, 'Initial screening before|disclosing confidential|parameters and signing a|CDA / NDA.', 505)
for idx in [12,24,35]: add(8, idx, 'BUYER / USER', 500)
lines(8, 13, 'Big Pharma and biotechs;|BD&L / external innovation teams.', 510)
add(8, 15, 'Multiple-claim fraud', 510)
lines(8, 16, 'Finding similar suspicious|claims across insurers|— a starting point for|the SIU.', 510)
lines(8, 21, 'A signal linking claims without|a shared registry of plaintext|descriptions and documents.', 510)
lines(8, 25, 'Insurers; SIU and|fraud prevention teams.', 510)
add(8, 27, 'AML and mule networks', 510)
lines(8, 28, 'Target: matching identities|and connections despite|typos or transliteration.', 510)
lines(8, 32, 'An interbank signal for analysis,|while source data stays|within each institution.', 510)
lines(8, 36, 'Banks and associations; AML,|fraud and compliance teams.', 510)
add(8, 39, 'first deployment', 260, 'center', x=300)
add(8, 40, 'Insurance', 340, 'center', x=875)
add(8, 41, 'bridge', 220, 'center', x=935)
add(8, 42, 'Banks', 200, 'center', x=1570)
add(8, 43, 'target market', 270, 'center', x=1495)
add(8, 44, 'R1–R2 / 2027–2028', 510)
add(8, 45, 'R3 / FROM 2029', 510)
add(8, 46, 'R4–R7 / 2030–2033', 510)

add(9, 0, 'Working PoC', 530)
lines(9, 1, 'Implemented core:|MRL, TFHE-rs / CUDA, Threshold KMS|and ZK proof modules. A working|prototype undergoing component|and integration testing.', 535)
add(9, 6, 'Testing and threats', 535)
lines(9, 7, 'The prototype is internally audited.|Red team findings inform the|remediation and revalidation plan|before the pilot.', 535)
lines(9, 12, 'Whitepaper reviewed by two PhDs|from Jagiellonian University and|one from AGH University.', 540)
lines(9, 15, 'Scientific review of the document; no claim|of formal university endorsement.', 540)

add(10, 0, 'Client A', 180, 'center', x=60)
add(10, 5, 'Client B', 180, 'center', x=1014)
for a in [1,3]: lines(10, a, 'PRIVATE|COMPUTER', 85)
lines(10, 6, 'COMPARISON COMPUTATIONS|ARE PERFORMED ON|ENCRYPTED DATA', 185, align='center', x=540)
lines(10, 9, 'The client encrypts|data locally', 500)
lines(10, 11, 'The client sends ciphertext|to the infrastructure', 500)
lines(10, 13, 'The infrastructure compares|new data with existing data', 500)
lines(10, 15, 'The infrastructure|decrypts only one bit|(0 or 1) — the secret|comparison result.', 500)
lines(10, 19, 'If the result is 1,|the infrastructure connects|the two clients.', 500)

add(11, 0, 'MRL · coarse-to-fine selection', 825)
lines(11, 1, 'The target 64D → 256D → 768D cascade sends only promising|pairs for expensive analysis.', 825)
add(11, 3, 'Embeddings and tests: PoC. Full cascade: integration and validation.', 825)
add(11, 4, 'FHE · computation without decryption', 825)
lines(11, 5, 'TFHE-rs computes similarity and the threshold condition on|encrypted vectors; plaintext stays local.', 825)
add(11, 7, 'Native Rust / CUDA core and benchmarks in the prototype.', 825)
add(11, 8, 'Threshold KMS / DKG · key control', 825)
lines(11, 9, 'k of n nodes must approve decryption. T²KMS / DKG removes|the intermediary and distributes key generation.', 825)
add(11, 11, 'Threshold KMS: PoC. DKG and share rotation: production roadmap.', 825)
add(11, 12, 'ZKP · verifiable operations', 825)
lines(11, 13, 'ZKV2 verifies correct encryption; RISC Zero / Groth16|provides proofs of decryption shares.', 825)
add(11, 15, 'The proof covers neither full FHE evaluation nor document provenance.', 825)
add(11, 17, 'LOCAL CLIENT ENVIRONMENT', 500, 'center', x=85)
add(11, 18, 'Document', 300, 'center', x=170)
add(11, 19, 'MRL embedding', 360, 'center', x=140)
add(11, 20, 'TFHE-rs encryption', 420, 'center', x=110)
add(11, 21, 'D768 int8 vector', 400, 'center', x=120)
add(11, 22, 'DECISION', 480, 'center', x=1350)
lines(11, 23, 'The T²KMS network decrypts|only the result bit', 480, align='center', x=1350)
lines(11, 25, 'The result is visible only|to the comparing parties', 480, align='center', x=1350)
add(11, 27, 'COMPUTE NETWORK', 560, 'center', x=665)
add(11, 28, 'Computations run on GPU clusters', 585, 'center', x=665)
add(11, 29, 'All data remains encrypted', 585, 'center', x=665)
add(11, [30,31], 'The T²KMS network decrypts only <b>the result bit</b>', 585, 'center', x=665)
add(11, 32, 'whether the documents are similar enough', 585, 'center', x=665)

add(12, 0, 'TECHNOLOGY / PERFORMANCE ROADMAP', 1700)
add(12, 1, 'Engine v4.0: from 10³ to 10⁶ records', 1720)
add(12, 2, 'v4.0 is a planned redesign of candidate selection and the compute backend for banking scale.', 1720)
add(12, 3, 'STARTING POINT · BIG PHARMA', 820)
add(12, 5, 'Small datasets, high-value matches', 820)
lines(12, 6, 'MRL + TFHE / GPU, limiting the domain and active data|window. First, validate match quality and the economics|of a paid R&D cohort.', 825)
add(12, 9, 'TARGET SCALE · BANKS', 825)
add(12, 10, '10⁵–10⁶', 825)
lines(12, 11, 'Identity and event records require narrowing the search|before costly fuzzy matching.', 825)
add(12, 13, '01 / FILTER', 185)
add(12, 14, 'Blocking + fast PSI layer', 600)
lines(12, 15, 'Case type, country / domain and time window|limit the number of candidates.', 600)
add(12, 18, 'CASCADE', 185)
lines(12, 20, 'Increasing precision; calibrating thresholds|and measuring missed matches.', 600)
add(12, 24, 'Packed FHE or MPC + batching', 600)
lines(12, 25, 'Selected after benchmarking cost, latency|and the trust model.', 600)
add(12, 28, 'VALIDATION', 185)
add(12, 29, 'First 10⁵, then 10⁶ records', 600)
lines(12, 30, 'query cost, throughput, recall and|FPR on domain-specific data.', 600)

add(13, 0, 'Subscription for private matching', 1735)
add(13, 1, 'Initial market: closed Big Pharma and biotech cohorts; pricing to be validated in the pilot.', 1735)
add(13, 2, 'ANCHOR COMPANY', 530)
add(13, 3, '$180–220k', 530)
add(13, 4, 'annually / Big Pharma', 530)
lines(13, 5, 'Access to the cohort and matching|assets to R&D needs. Enterprise|agreement, onboarding and an|agreed data scope.', 535)
add(13, 9, 'COHORT PARTICIPANT', 535)
add(13, 10, '$15k', 535)
add(13, 11, 'annually / biotech', 535)
lines(13, 12, 'Private partner discovery|without publicly disclosing|confidential parameters|of the asset.', 535)
add(13, 17, '$10k', 535)
add(13, 18, 'transaction fee', 535)
lines(13, 19, 'Fee for an agreed disclosure after|a match and consent by both parties.|Billed separately from the recurring|subscription.', 535)
add(13, 23, 'FINANCIAL SECTOR EXPANSION · R3–R7', 1670)
add(13, range(24,28), '<b>Large bank:</b> $100–150k / year · <b>Small / medium bank:</b> $3–5k / year', 1670)
add(13, 28, 'Insurance: contracts depend on scale and scope; the R7 plan assumes average ARR of $100k per institution. Reveal Fee remains outside ARR.', 1670)

lines(14, 0, 'Institutions × annual contract value|shows the assumptions behind the revenue path.', 630)
add(14, 2, 'SEGMENT AND HORIZON', 380)
add(14, 3, 'BOTTOM-UP MODEL', 830)
add(14, 4, 'ANNUAL POTENTIAL', 440)
add(14, 6, 'First cohort', 380)
lines(14, 7, '10 anchor companies × $180k|+ 30 biotechs × $15k', 830)
add(14, 9, '$2.25m', 440)
add(14, 10, 'at full conversion', 440)
add(14, 11, 'Insurance', 380)
add(14, 12, 'R7 scenario', 380)
lines(14, 13, '100 institutions|× average ARR of $100k', 830)
add(14, 15, '$10.0m', 440)
add(14, 16, 'R7 ARR target', 440)
add(14, 17, 'Banks AML', 380)
add(14, 18, 'EU / R7 scenario', 380)
lines(14, 19, '150 large banks × $150k|+ 2,000 small / medium banks × $5k', 830)
add(14, 21, '$32.5m', 440)
add(14, 22, 'R7 ARR target', 440)
add(14, [23,24], 'For Pharma, the financial plan assumes $2.0m ARR from R2 — below the full-cohort potential in the scenario above. The priority is validation and acquiring|the first customers.', 1725)

add(15, 2, 'Three changes are opening the market.', 1735)
add(15, 3, 'MARKET / BIG PHARMA', 530)
lines(15, 4, 'The race for|new assets', 530)
lines(15, 6, 'Patent exclusivity expiring|by 2030 increases pressure|to replenish pipelines with|external assets.', 535)
lines(15, 10, 'Growing need for secure|R&D partnering.', 535)
add(15, 12, 'TECHNOLOGY / FHE', 535)
lines(15, 13, 'Modern|Technology', 535)
lines(15, 15, 'TFHE-rs libraries and GPU|acceleration enable the development|and measurement of private|matching on modern hardware.', 535)
lines(15, 19, 'Performance can be verified|in a working PoC.', 535)
add(15, 21, 'REGULATION / EU', 535)
lines(15, 22, 'A new framework|for AML cooperation', 540)
lines(15, 24, 'AMLR will apply from 10 July 2027.|Article 75 provides for information-|sharing partnerships, subject to|oversight and data-protection rules.', 540)
lines(15, 28, 'Privacy is becoming part of|collaboration infrastructure.', 540)
add(15, range(30,37), 'Sources: IQVIA, Biopharma M&A: Outlook for 2026 · Zama, TFHE-rs / GPU · Regulation (EU) 2024/1624, Articles 75 and 90.', 1735)

add(16, 0, 'ALTERNATIVE', 390)
add(16, 1, 'WHAT THE CLIENT GETS', 590)
add(16, 2, 'WHERE SERENITH IS BETTER', 650)
lines(16, 3, 'Teasers, CDA / NDA|and manual partnering', 395)
lines(16, 5, 'Direct screening and negotiations|between known entities.', 590)
lines(16, 7, 'An initial match signal before disclosing|confidential parameters.', 655)
lines(16, 9, 'Central registry|or data room', 395)
lines(16, 11, 'A shared access point and controls|on information sharing.', 590)
lines(16, 13, 'Computation on ciphertext and, in the future,|DKG without a central dealer.', 655)
lines(16, 15, 'PSI / matching|exact identifiers', 395)
lines(16, 17, 'Finding shared set elements using|a defined representation.', 590)
lines(16, 19, 'Semantic and fuzzy matching; PSI as|a fast preliminary stage in v4.0.', 655)
add(16, 21, 'PET platforms', 395)
lines(16, 23, 'Encrypted search, analytics or|private data collaboration.', 590)
lines(16, 25, 'Combining MRL, FHE, threshold KMS and|an industry-specific post-match workflow.', 655)
add(16, range(27,33), 'enveil.com/faq · dualitytech.com · desilo.ai · offering descriptions: December 2026.', 1735)
add(16, range(34,39), '<b>We find similar, not just identical, information in data that no one can</b>|<b>disclose.</b> FHE enables data comparison without decryption, so even the|party performing the computations cannot see the data. Blockchain and smart|contracts ensure that no one can alter the computations or the result.', 1735)
add(16, 39, 'COMPARISON WITH EXISTING SOLUTIONS', 655)

for i in range(5): add(17, i, 'BANKS')
for i in [5,6]: add(17, i, 'INSURANCE')
for i,t in enumerate(['$0.6','$2.0','$3.2','$6.3','$13.0','$26.5','$44.5'],12): add(17,i,t)
add(17, 20, 'Pilot', 170, 'center', x=75)
add(17, 23, 'Full cohort', 170, 'center', x=273)
add(17, 24, 'engine v4.0', 170, 'center', x=273)
add(17, 26, 'SIU launch', 170, 'center', x=471)
add(17, 27, 'CEE pilot', 170, 'center', x=471)
add(17, 29, 'CE scale', 170, 'center', x=669)
add(17, 30, 'profitability', 170, 'center', x=669)
add(17, 32, 'EU expansion', 180, 'center', x=862)
add(17, 33, '50 insurers', 180, 'center', x=862)
add(17, 35, 'Network effect', 180, 'center', x=1060)
add(17, 36, 'reinsurers', 180, 'center', x=1060)
add(17, 38, 'EU standard', 180, 'center', x=1258)
add(17, 39, 'M&A exit', 180, 'center', x=1258)
add(17, 41, 'Valuation at 5–10 × ARR', 400)
add(17, 42, 'Base case 8 × ARR', 400)
add(17, 43, '42.7% EBITDA margin', 400)
add(17, 51, 'Insurance', 250)
add(17, 52, 'Banks — AML', 250)
add(17, 53, '$222–445m', 400)
add(17, 54, '$356m', 400)
add(17, 55, '$19m', 400)

lines(18, 0, 'Finalist in the Mathematical and Informatics Olympiads. Built|MIKO — a community of over 3,000 members — and ran|events for hundreds. At Serenith, he leads product vision,|protocol architecture and business development.', 1010)
lines(18, 8, 'Two-time Mathematical Olympiad finalist, studying Theoretical|Computer Science at Jagiellonian University. Combines mathematics|with systems engineering. At Serenith, he develops the verification|layer, contracts and protocol integration with on-chain settlement.', 1070)

lines(19, 0, 'Theoretical Computer Science student at Jagiellonian University;|former Software Engineering Intern at Dropbox. Informatics Olympiad|laureate, Mathematical Olympiad finalist and two-time bronze|medalist in the Polish team programming championships.|At Serenith, he is responsible for FHE and cryptography.', 1050)
lines(19, 5, 'Econverse finalist, hackathon winner, studying|Computer Science and Econometrics at AGH University.|Combines experience in AI, quantitative models|and ZK proofs. At Serenith, he develops the|Threshold KMS network, client-side encryption|and the execution layer.', 820)

add(20, 2, 'PRE-SEED ROUND', 1735)
add(20, 3, 'Capital for the pilot and conversion', 1735)
add(20, 4, 'RAISING', 800)
add(20, 5, 'Planned operating burn:', 360)
add(20, 6, 'months of runway', 700)
add(20, 7, '$24–30k / month', 510)
add(20, 8, 'M1–M6 / MILESTONE', 820)
add(20, 9, 'Pilot launch', 820)
lines(20, 10, 'Refine the product, agree on the pilot’s scope and terms,|and validate match quality and value for the client.', 820)
add(20, 12, 'NEXT 6–9 MONTHS / BUFFER', 820)
add(20, 13, 'Conversion and Seed round', 820)
lines(20, 14, 'Time for Big Pharma’s procurement cycle, conversion to a|paid contract and preparation for the next funding round.', 820)
add(20, range(16,20), '<b>$360k</b> for 12–15 months of operations + <b>$40k</b> reserve', 910)
add(20, 20, 'Plan funded by the round; pilot revenue provides an additional buffer.', 910)
lines(20, 21, 'Time horizon and burn are budget assumptions.|The first 6 months are the pilot milestone;|the full runway is 12–15 months.', 750)
add(21, 2, 'serenith.org · Kraków, Poland', 500, 'center', x=710)

SHADED = re.compile(r'q\s+(?P<path>(?:(?:[-.0-9 ]+ (?:[mlcvy]|re)|h)\s+)+)W\s+n\s+(?P<shade>(?:/GS\d+ gs\s+)*(?:[-.0-9 ]+ cm\s+)?/Sh\d+ sh)\s+Q')
TEXT = re.compile(r'BT\s.*?ET', re.S)
TOKEN = re.compile(r'(?P<bt>@@TEXT_(\d+)@@)|(?P<cm>(?:[-+.0-9]+\s+){6}cm)|(?P<state>\b[qQ]\b)')

def n(v): return f'{v:.6f}'.rstrip('0').rstrip('.') if abs(v)>1e-7 else '0'
def matrix_pdf(m): return ' '.join(n(v) for v in m) + ' cm\n'

def tokens(text, default_bold):
    bold=default_bold
    result=[]
    for t in re.split(r'(<b>|</b>)', text):
        if t=='<b>': bold=True
        elif t=='</b>': bold=default_bold
        elif t: result.append((t,'Inter-Bold' if bold else 'Inter-Regular'))
    return result

report=[]
def generate_native(page, trace, job, all_traces):
    first=all_traces[job['indices'][0]]
    font=first['font']
    if font not in FONTS: raise ValueError(font)
    size=job['size'] or first['size']
    # Keep page-space origin, font size, and text direction.
    origin=first['chars'][0][2]
    x=origin[0] if job['x'] is None else job['x']
    y=origin[1] if job['y'] is None else job['y']
    direction=first['dir']
    rotate=90 if direction[1]<-.5 else 270 if direction[1]>.5 else 0
    parts=job['text'].split('|')
    baselines=sorted({round(all_traces[i]['chars'][0][2][1],3) for i in job['indices']})
    line_height=next((b-a for a,b in zip(baselines,baselines[1:]) if b-a>size*.5), size)
    if len(parts)>1 and len(baselines)<len(parts): line_height=size*1.35
    # For single-trace line jobs, the explicit line text stays at its baseline.
    color=first['color']
    if isinstance(color,(int,float)):color=(color,)*3
    shape=page.new_shape()
    for j, text in enumerate(parts):
        runs=tokens(text,False) if '<b>' in job['text'] else [(text,font)]
        w=sum(FONTS[f].text_length(t,fontsize=size) for t,f in runs)
        width=job['width'] or w
        scale=min(1,width/w) if w else 1
        left=x+(width-w*scale)/2 if job['align']=='center' else x
        yy=y+j*line_height
        cursor=left
        for t,f in runs:
            name='EN'+('B' if f=='Inter-Bold' else 'M' if f=='Consolas' else 'R')
            point=fitz.Point(cursor,yy)
            morph=(point,fitz.Matrix(scale,1)) if scale<.99999 else None
            shape.insert_text(point,t,fontname=name,fontfile=FONT_PATHS[f],fontsize=size,
                              color=color,rotate=rotate,morph=morph)
            cursor+=FONTS[f].text_length(t,fontsize=size)*scale
        report.append({'page':page.number+1,'indices':job['indices'],'text':text,
            'origin':[left,yy],'size':size,'width':w*scale,'horizontal_scale':scale,
            'rotation':rotate})
    return shape.text_cont

def path_rect(path):
    coords=[]
    for line in path.splitlines():
        pieces=line.split()
        if not pieces or pieces[0]=='h':continue
        values=[float(v) for v in pieces[:-1]]
        if pieces[-1]=='re':
            x,y,w,h=values;coords.extend([x,y,x+w,y+h])
        else:coords.extend(values)
    vals=coords
    return fitz.Rect(min(vals[::2]),1080-max(vals[1::2]),max(vals[::2]),1080-min(vals[1::2]))

def outline_drawings(text, rotation=0):
    tmp=fitz.open()
    p=tmp.new_page(width=4000,height=4000)
    p.insert_text((100,2000),text,fontsize=100,fontname='ENB',fontfile=FONT_PATHS['Inter-Bold'],rotate=rotation)
    svg=p.get_svg_image(text_as_path=True)
    vector=fitz.open('svg',svg.encode())
    outlined=fitz.open('pdf',vector.convert_to_pdf())
    drawings=outlined[0].get_drawings()
    rect=fitz.Rect()
    for d in drawings: rect|=d['rect']
    tmp.close();vector.close();outlined.close()
    return rect,drawings

SOURCE_LABELS={
    'c. $300bn':'ok. $300 mld', '$308.6bn':'$308.6 mld', '$0.8–2tn':'$0.8–2 bln',
    'SOLUTION:':'ROZWIĄZANIE:', 'FIRST DEPLOYMENT':'PIERWSZE WDROŻENIE',
    'IMPLEMENTATION STRATEGY':'STRATEGIA WEJŚCIA', 'PROTOTYPE':'PROTOTYP',
    'BUSINESS MODEL':'MODEL BIZNESOWY', 'FINANCIAL':'POTENCJAŁ',
    'POTENTIAL':'FINANSOWY', 'WHY':'DLACZEGO', 'NOW?':'TERAZ?',
    'ADVANTAGE':'PRZEWAGA', 'Path to $222–445m':'Droga do $222-445 mln', '$400k':'$400 tys.',
}
def english_outline(text, target, rotation=0, source_label=None):
    """Keep the source font's size and proportions; constrain only long labels."""
    rect,drawings=outline_drawings(text,rotation)
    source_label=source_label or SOURCE_LABELS.get(text)
    if source_label:
        source_rect,_=outline_drawings(source_label,rotation)
        sy=target.height/source_rect.height
        sx=min(sy,target.width/rect.width)
        ox=target.x0
        oy=target.y0+(rect.y0-source_rect.y0)*sy
    else:
        sx=target.width/rect.width
        sy=target.height/rect.height
        ox,oy=target.x0,target.y0
    actual=fitz.Rect(ox,oy,ox+rect.width*sx,oy+rect.height*sy)
    def xy(pt):return (ox+(pt.x-rect.x0)*sx,1080-(oy+(pt.y-rect.y0)*sy))
    def point(pt):return ' '.join(n(a) for a in xy(pt))
    result=[]
    for d in drawings:
        current=None
        for item in d['items']:
            if item[0]=='l':
                if current is None or abs(current.x-item[1].x)>.001 or abs(current.y-item[1].y)>.001:
                    result.append(point(item[1])+' m')
                result.append(point(item[2])+' l'); current=item[2]
            elif item[0]=='c':
                if current is None or abs(current.x-item[1].x)>.001 or abs(current.y-item[1].y)>.001:
                    result.append(point(item[1])+' m')
                result.append(' '.join(point(pt) for pt in item[2:])+' c');current=item[-1]
            elif item[0]=='qu':
                quad=item[1]
                result.extend([point(quad.ul)+' m',point(quad.ur)+' l',point(quad.lr)+' l',point(quad.ll)+' l','h'])
                current=None
            else: raise ValueError(item[0])
        if d['closePath']:result.append('h')
    return '\n'.join(result)+'\n',actual

# Page, shading name, optional region, translated text, optional target bounds.
DISPLAY = [
    (2,'Sh0',None,'c. $300bn',None),
    (3,'Sh0',None,'$308.6bn',None),
    (4,'Sh0',None,'$0.8–2tn',None),
    (6,'Sh3',None,'SOLUTION:',None),
    (7,'Sh1',None,'FIRST DEPLOYMENT',None),
    (8,'Sh1',None,'IMPLEMENTATION STRATEGY',None),
    (9,'Sh1',None,'PROTOTYPE',None),
    (10,'Sh4',None,'HOW IT WORKS',None),
    (11,'Sh3',(0,-5,1000,86),'TECHNOLOGY',None),
    (11,'Sh3',(0,86,1000,180),'HOW IT WORKS',None),
    (13,'Sh1',None,'BUSINESS MODEL',None),
    (14,'Sh1',(0,-5,1200,132),'FINANCIAL',None),
    (14,'Sh1',(0,132,1200,280),'POTENTIAL',None),
    (15,'Sh1',(0,-5,1200,139),'WHY',None),
    (15,'Sh1',(0,139,1200,290),'NOW?',None),
    (16,'Sh1',None,'ADVANTAGE',None),
    (17,'Sh0',None,'Path to $222–445m',None),
    (18,'Sh3',(1600,-10,1950,1100),'TEAM',None),
    (19,'Sh3',(-10,-10,300,1100),'TEAM',None),
    (20,'Sh12',(0,300,1000,520),'$400k',None),
]

for page in doc:
    number=page.number+1
    original=page.read_contents().decode('latin1')
    native=list(TEXT.finditer(original))
    traces=page.get_texttrace()
    assert len(native)==len(traces),(number,len(native),len(traces))
    substitutions={}
    for job in JOBS.get(number,[]):
        for i in job['indices']:
            assert i not in substitutions,(number,i)
            substitutions[i]=''
        substitutions[job['indices'][0]]=generate_native(page,traces[job['indices'][0]],job,traces)
    # Placeholder parsing ignores all text-string bytes when tracking CTM.
    counter=iter(range(len(native)))
    working=TEXT.sub(lambda m:f'@@TEXT_{next(counter)}@@',original)
    matches=list(SHADED.finditer(working))
    display_replacements={}
    for pno,shade,region,label,bounds in DISPLAY:
        if pno!=number:continue
        selected=[]
        for m in matches:
            if not re.search('/'+shade+r' sh\b',m['shade']):continue
            r=path_rect(m['path'])
            if region and not fitz.Rect(region).contains((r.tl+r.br)/2):continue
            selected.append(m)
        assert selected,(number,label)
        rect=fitz.Rect()
        for m in selected:rect|=path_rect(m['path'])
        target=fitz.Rect(bounds) if bounds else rect
        rotation=90 if label=='TEAM' else 0
        source_label=None
        if number==10:source_label='SCHEMAT DZIAŁANIA'
        elif number==11:source_label='TECHNOLOGIA' if label=='TECHNOLOGY' else 'JAK TO DZIAŁA'
        outline,actual=english_outline(label,target,rotation,source_label)
        first=selected[0]
        display_replacements[first.start()]='q\n'+outline+'W n\n'+first['shade']+'\nQ'
        for m in selected[1:]: display_replacements[m.start()]=''
        report.append({'page':number,'display_text':label,'bbox':list(target),
            'translated_bbox':list(actual),'source_glyphs':len(selected),'gradient_preserved':True})
    for m in reversed(matches):
        if m.start() in display_replacements:
            working=working[:m.start()]+display_replacements[m.start()]+working[m.end():]
    if number==17:
        # These four strokes are outlined multiplication signs in the original
        # valuation captions; their English replacements include the same signs.
        for geometry in [
            '1779.18 560.728 m\n1768.53 550.075 l\nS',
            '1768.53 560.728 m\n1779.18 550.075 l\nS',
            '1773.86 402.746 m\n1763.2 392.093 l\nS',
            '1763.2 402.746 m\n1773.86 392.093 l\nS',
        ]:
            assert geometry in working
            working=working.replace(geometry,'')
    stack=[];ctm=fitz.Matrix(1,0,0,1,0,0)
    def transform(m):
        global ctm
        if m['state']=='q':stack.append(fitz.Matrix(ctm));return m[0]
        if m['state']=='Q':ctm=stack.pop();return m[0]
        if m['cm']:
            values=[float(v) for v in m['cm'].split()[:6]]
            ctm=fitz.Matrix(*values)*ctm;return m[0]
        idx=int(m.group(2))
        if idx not in substitutions:return native[idx][0]
        content=substitutions[idx]
        return 'q\n'+matrix_pdf(~ctm)+content+'Q\n' if content else ''
    translated=TOKEN.sub(transform,working)
    assert not stack,(number,len(stack))
    xref=doc.get_new_xref()
    doc.update_object(xref,'<<>>')
    doc.update_stream(xref,translated.encode('latin1'))
    page.set_contents(xref)

doc.subset_fonts()
doc.save(TARGET,garbage=4,deflate=True)
doc.close()
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==source_hash
(WORK/'translation-layout.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
result=fitz.open(TARGET)
assert len(result)==21
original_check=fitz.open(SOURCE)
assert all(p.rect==original_check[i].rect for i,p in enumerate(result))
for i,p in enumerate(result):p.get_pixmap(matrix=fitz.Matrix(.65,.65),alpha=False).save(WORK/f'en-{i+1:02}.png')
contact=fitz.open();p=contact.new_page(width=1920,height=2520)
for i in range(len(result)):
    p.show_pdf_page(fitz.Rect((i%3)*640,(i//3)*360,(i%3+1)*640,(i//3+1)*360),result,i,keep_proportion=False)
p.get_pixmap().save(WORK/'english-contact.png')
(WORK/'english-text.txt').write_text('\n\n'.join(f'PAGE {i+1}\n'+p.get_text() for i,p in enumerate(result)),encoding='utf-8')
print(json.dumps({'file':str(TARGET),'pages':len(result),'source_unchanged':True,
    'replacements':len(report),'compressed_lines':[r for r in report if r.get('horizontal_scale',1)<.9]},ensure_ascii=False))
