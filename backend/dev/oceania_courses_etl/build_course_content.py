"""Build Universities data/course_content_oceania.xlsx from scraped pages + subject-match file."""
import json, os, re
from collections import Counter, defaultdict
from urllib.parse import urlparse
import pandas as pd

ROOT = os.path.dirname(os.path.abspath(__file__))
REGION = os.environ.get('REGION', 'oceania')
if REGION == 'europe':
    SRC = os.path.join(ROOT, '..', 'Universities data', 'Europe_courses_subject_matches.xlsx'); SHEET = 'Courses + Subjects'
    CC = os.path.join(ROOT, '..', 'europe_courses_etl', 'data', 'course_content')
    OUT = os.path.join(ROOT, '..', 'Universities data', 'course_content_europe.xlsx')
    COLS = {'name': 'Course / Program Name', 'level': 'Level (from wording)'}
else:
    SRC = os.path.join(ROOT, '..', 'Universities data', 'Oceania_courses_subject_matches.xlsx'); SHEET = 0
    CC = os.path.join(ROOT, 'data', 'course_content')
    OUT = os.path.join(ROOT, '..', 'Universities data', 'course_content_oceania.xlsx')
    COLS = {'name': 'Course (as on university page)', 'level': 'Level'}
PAGES = os.path.join(CC, 'pages.jsonl')
FIELDS = ['about', 'eligibility', 'intakes', 'scholarships', 'documents', 'admission']

ILL = re.compile('[' + ''.join(chr(c) for c in list(range(0,9))+[11,12]+list(range(14,32))) + ']')
def sane(v):
    if not isinstance(v, str) or not v: return ''
    v = ILL.sub('', v)
    bad = sum(1 for c in v if ord(c) in (0xfffd,) or ord(c) > 0x2fff or 0x2ff < ord(c) < 0x2000)
    return '' if bad / max(len(v), 1) > 0.03 else v

pages = {}
for l in open(PAGES, encoding='utf-8'):
    try:
        r = json.loads(l); pages[r['url']] = r
    except Exception:
        pass

for BP in (os.path.join(CC, 'pages_retry.jsonl'), os.path.join(CC, 'pages_browser.jsonl')):
  if os.path.exists(BP):
    for l in open(BP, encoding='utf-8'):
        try:
            r = json.loads(l)
        except Exception:
            continue
        if r.get('status') == 200 and r.get('about'):
            pages[r['url']] = r

df = pd.read_excel(SRC, sheet_name=SHEET)
df = df.drop_duplicates(subset=['University Name (DB)', COLS['name'], COLS['level'], 'Course URL']).copy()

# university-level fallback: most common non-empty value per university domain+field
uni_fb = defaultdict(lambda: defaultdict(Counter))
for _, r in df.iterrows():
    p = pages.get(r['Course URL'])
    if p and p.get('status') == 200:
        for f in FIELDS[1:]:
            if sane(p.get(f)):
                uni_fb[r['University Name (DB)']][f][sane(p[f])] += 1

if REGION == 'europe':
    LEVEL_TXT = {
        'Bachelor': 'Undergraduate (Bachelor, EQF Level 6)', 'Master': 'Postgraduate (Master, EQF Level 7)',
        'Doctorate': 'Doctoral / Research (PhD, EQF Level 8)', 'Diploma': 'Diploma / Short-cycle (EQF Level 5-6)',
        'Certificate': 'Certificate / Short programme', 'Associate Degree': 'Short-cycle (EQF Level 5)',
        'Graduate Diploma': 'Postgraduate Diploma (EQF Level 7)', 'Graduate Certificate': 'Postgraduate Certificate (EQF Level 7)',
        'Specialist': 'Specialist programme (EQF Level 7)',
    }
    GEN_DOCS = ('Typically required for international applicants: passport copy; certified academic transcripts and diploma (with translation/apostille if requested); '
                'language proficiency evidence (English IELTS/TOEFL or the local language test); CV and motivation letter / statement of purpose (Master/PhD); '
                'recommendation letters where required; proof of funds; residence-permit/visa documents for non-EU/EEA students. Confirm the exact list with the university.')
else:
    LEVEL_TXT = {
        'Bachelor': 'Undergraduate (Bachelor, AQF Level 7)', 'Master': 'Postgraduate (Master, AQF Level 9)',
        'Doctorate': 'Doctoral / Research (AQF Level 10)', 'Diploma': 'Diploma / Advanced Diploma (AQF Level 5-6)',
        'Graduate Certificate': 'Postgraduate (Graduate Certificate, AQF Level 8)',
        'Graduate Diploma': 'Postgraduate (Graduate Diploma, AQF Level 8)',
        'Certificate': 'Vocational Certificate (AQF Level 1-4)', 'Associate Degree': 'Undergraduate (Associate Degree, AQF Level 6)',
    }
    GEN_DOCS = ('Typically required for international applicants: passport copy; completed academic transcripts and certificates; '
                'English proficiency evidence (IELTS/TOEFL/PTE or equivalent); CV (postgraduate); statement of purpose/personal statement; '
                'financial capacity evidence; Australian student visa (CoE) documents where applicable. Confirm exact list with the university.')

rows = []
for _, r in df.iterrows():
    p = pages.get(r['Course URL'], {})
    ok = p.get('status') == 200
    uni = r['University Name (DB)']
    rec = {'University': uni, 'Country': r['Country (DB)'], 'City': r['City (DB)'],
           'Course Name': r[COLS['name']], 'Level': r[COLS['level']],
           'Levels (Study Level)': LEVEL_TXT.get(r[COLS['level']], r[COLS['level']])}
    srcs = []
    for f in FIELDS:
        v = sane(p.get(f)) if ok else ''
        if v:
            srcs.append(f'{f}:course page')
        elif f != 'about' and uni_fb[uni][f]:
            v = uni_fb[uni][f].most_common(1)[0][0]; srcs.append(f'{f}:university-level')
        elif f == 'documents':
            v = GEN_DOCS; srcs.append('documents:generic')
        else:
            v = ''
        rec[f.capitalize()] = v
    rec['Course URL'] = r['Course URL']
    rec['Verification'] = ('Verified on official course page' if ok else
                           f'Course page not accessible (HTTP {p.get("status", "n/a")}) - fallback data')
    rec['Field Sources'] = '; '.join(srcs)
    rows.append(rec)

out = pd.DataFrame(rows)
with pd.ExcelWriter(OUT, engine='openpyxl') as w:
    out.to_excel(w, 'Course Content', index=False)
    ws = w.sheets['Course Content']
    for col, wd in zip('ABCDEFGHIJKLMNO', [30, 14, 14, 40, 14, 30, 60, 60, 35, 50, 50, 50, 50, 28, 50]):
        ws.column_dimensions[col].width = wd
    ws.freeze_panes = 'E2'
print(len(out), 'rows;', (out['Verification'].str.startswith('Verified')).sum(), 'verified on course page')
for f in FIELDS:
    print(f, (out[f.capitalize()].astype(str).str.len() > 0).sum())
