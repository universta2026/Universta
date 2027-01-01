"""Scrape per-course content (about/eligibility/intakes/scholarships/documents/admission)
from official course URLs in Oceania_courses_subject_matches.xlsx.
Usage: python scrape_course_content.py [limit]   -> data/course_content/pages.jsonl (resumable)
"""
import asyncio, json, re, sys, os
from collections import defaultdict
from urllib.parse import urlparse
import aiohttp, pandas as pd
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.abspath(__file__))
REGION = os.environ.get('REGION', 'oceania')
if REGION == 'europe':
    SRC = os.path.join(ROOT, '..', 'Universities data', 'Europe_courses_subject_matches.xlsx'); SHEET = 'Courses + Subjects'
    OUT_DIR = os.path.join(ROOT, '..', 'europe_courses_etl', 'data', 'course_content')
else:
    SRC = os.path.join(ROOT, '..', 'Universities data', 'Oceania_courses_subject_matches.xlsx'); SHEET = 0
    OUT_DIR = os.path.join(ROOT, 'data', 'course_content')
os.makedirs(OUT_DIR, exist_ok=True)
OUT = os.path.join(OUT_DIR, 'pages.jsonl')

KEYS = {
    'eligibility': r'entry requirement|admission requirement|eligib|who can apply|academic requirement|english (language )?(requirement|proficiency)|prerequisite|entry criteria|requirements|zulassung|voraussetzung|bewerbungsvoraussetz|admission requise|conditions d.admission|pr[ée]requis|requisitos|acceso|admisi[óo]n|requisiti|ammissione|toelating|vereisten|wymagania|rekrutacja|krav|opptak|antagning|behörighet|vaatimukset|pr[ií]jmac|felv[ée]tel|cerin|admitere|requisitos de acesso|candidatura',
    'scholarships': r'scholarship|bursar|financial (aid|support Assist)|fee (help|assistance)|funding|stipend|beurs|bourse|beca|borsa di studio|bolsa|stypend|stipendium|stipendi|apuraha|tunde|ösztöndíj|burs',
    'documents': r'document|what you.?ll need|what to submit|supporting|checklist|evidence|unterlagen|dokumente|nachweise|pi[èe]ces|documents? requis|documentaci[óo]n|documenti|documentos|documenten|dokument|dokumentation',
    'admission': r'how to apply|apply now|application (process|steps)|admission|applying|selection|pathway|next steps|enrol|bewerbung|bewerben|einschreibung|candidature|inscription|admisi[óo]n|solicitud|matr[ií]cula|iscrizione|domanda|aanmelding|inschrijving|candidaturas|inscri[cç][aã]o|zapis|ansökan|søknad|hakeminen|jelentkez',
    'intakes': r'intake|start date|starts?|commencement|semester|trimester|term dates|when can i start|available (start|intake)|semesterbeginn|studienbeginn|wintersemester|sommersemester|rentr[ée]e|d[ée]but des cours|inicio|comienzo|inizio|iscrizioni|start van|begin|in[ií]cio|rozpocz|terminstart|starttid|alkaa|kezdés',
    'about': r'overview|about|course (description|summary|details)|why study|program (overview|highlights)|introduction|description|highlights|beschreibung|[üu]berblick|studieninhalt|pr[ée]sentation|description|descripci[óo]n|presentaci[óo]n|presentazione|descrizione|omschrijving|apresenta|opis|beskrivning|kuvaus|bemutat|[ée]rtekezés',
}
MONTHS = r'(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)'


def clean(t):
    return re.sub(r'\s+', ' ', t or '').strip()


def extract(html):
    s = BeautifulSoup(html, 'html.parser')
    meta = ''
    for sel in [{'name': 'description'}, {'property': 'og:description'}]:
        m = s.find('meta', attrs=sel)
        if m and m.get('content'):
            meta = clean(m['content']); break
    for t in s(['script', 'style', 'nav', 'footer', 'header', 'noscript', 'form', 'svg']):
        t.decompose()
    secs = []  # (heading, text)
    cur_h, buf = 'intro', []
    body = s.find('main') or s.body or s
    for el in body.find_all(['h1', 'h2', 'h3', 'h4', 'p', 'li', 'td', 'dd']):
        if el.name in ('h1', 'h2', 'h3', 'h4'):
            if buf: secs.append((cur_h, ' '.join(buf)))
            cur_h, buf = clean(el.get_text()), []
        else:
            tx = clean(el.get_text(' '))
            if len(tx) > 3: buf.append(tx)
    if buf: secs.append((cur_h, ' '.join(buf)))
    res = {k: [] for k in KEYS}
    for h, tx in secs:
        for k, pat in KEYS.items():
            if re.search(pat, h, re.I):
                res[k].append(f'{h}: {tx[:900]}'); break
    # intakes fallback: sentences with months near intake words
    full = ' '.join(tx for _, tx in secs)
    if not res['intakes']:
        found = re.findall(r'[^.]{0,80}\b(?:intake|start date|commenc|starts?)\b[^.]{0,120}' + MONTHS + r'[^.]{0,80}', full, re.I)
        if found:
            m = re.findall(r'[^.]{0,80}\b(?:intake|start date|commenc|starts?)\b[^.]{0,200}', full, re.I)
            res['intakes'] = [clean(x) for x in m if re.search(MONTHS, x)][:3]
    months = sorted(set(re.findall(r'\b' + MONTHS + r'\b', ' '.join(res['intakes']))))
    if not res['about']:
        res['about'] = [meta] if meta else [tx[:700] for h, tx in secs if len(tx) > 150][:1]
    elif meta:
        res['about'].insert(0, meta)
    out = {k: ' | '.join(v)[:2500] for k, v in res.items()}
    out['months'] = months
    out['title'] = clean((s.find('h1') or s.title or s).get_text())[:200] if s else ''
    return out


async def fetch(sess, sem_dom, url, out_f, stats):
    dom = urlparse(url).netloc
    async with sem_dom[dom]:
        for attempt in range(2):
            try:
                async with sess.get(url, timeout=aiohttp.ClientTimeout(total=int(os.environ.get('TMO','25'))), allow_redirects=True) as r:
                    if r.status != 200:
                        rec = {'url': url, 'status': r.status}
                    else:
                        html = await r.text(errors='ignore')
                        rec = {'url': url, 'status': 200, 'final': str(r.url), **extract(html)}
                    out_f.write(json.dumps(rec, ensure_ascii=False) + '\n'); out_f.flush()
                    stats['done'] += 1
                    if stats['done'] % 100 == 0: print(stats['done'], '/', stats['total'], flush=True)
                    return
            except Exception as e:
                err = str(e)[:100]
        out_f.write(json.dumps({'url': url, 'status': 0, 'err': err}) + '\n'); out_f.flush()
        stats['done'] += 1


async def main(limit):
    df = pd.read_excel(SRC, sheet_name=SHEET)
    urls = list(dict.fromkeys(df['Course URL'].dropna().astype(str)))
    done = set()
    if os.path.exists(OUT):
        for l in open(OUT, encoding='utf-8'):
            try: done.add(json.loads(l)['url'])
            except Exception: pass
    todo = [u for u in urls if u not in done]
    if limit: todo = todo[:limit]
    print('todo', len(todo), 'of', len(urls), flush=True)
    sem_dom = defaultdict(lambda: asyncio.Semaphore(int(os.environ.get('DOM_CONC','4'))))
    stats = {'done': 0, 'total': len(todo)}
    conn = aiohttp.TCPConnector(limit=int(os.environ.get('CONC','80')), ssl=False)
    async with aiohttp.ClientSession(connector=conn, headers={'User-Agent': 'Mozilla/5.0 (compatible; UniverstaBot/1.0)'}) as sess:
        with open(OUT, 'a', encoding='utf-8') as f:
            await asyncio.gather(*[fetch(sess, sem_dom, u, f, stats) for u in todo])


if __name__ == '__main__':
    asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 0))
