"""Retry course URLs that failed in the first aiohttp pass (timeouts / 4xx / 5xx / no About).
    REGION=europe python retry_failed.py     -> data/course_content/pages_retry.jsonl (resumable)
Gentler than the first pass: fewer parallel connections, longer timeout, 2 per domain."""
import asyncio, json, os
from collections import defaultdict
import aiohttp
from scrape_course_content import extract, OUT as PAGES, OUT_DIR
from urllib.parse import urlparse

OUT = os.path.join(OUT_DIR, 'pages_retry.jsonl')


def targets():
    rs = {}
    for l in open(PAGES, encoding='utf-8'):
        try: r = json.loads(l); rs[r['url']] = r
        except Exception: pass
    done = set()
    if os.path.exists(OUT):
        for l in open(OUT, encoding='utf-8'):
            try: done.add(json.loads(l)['url'])
            except Exception: pass
    return [u for u, r in rs.items() if (r['status'] != 200 or not r.get('about')) and u not in done]


async def fetch(sess, sems, url, f, st):
    async with sems[urlparse(url).netloc]:
        rec = {'url': url, 'status': 0}
        for _ in range(2):
            try:
                async with sess.get(url, timeout=aiohttp.ClientTimeout(total=45), allow_redirects=True) as r:
                    rec = {'url': url, 'status': r.status}
                    if r.status == 200:
                        rec.update(final=str(r.url), **extract(await r.text(errors='ignore')))
                    break
            except Exception as e:
                rec = {'url': url, 'status': 0, 'err': (type(e).__name__ + ' ' + str(e))[:100]}
                await asyncio.sleep(1)
        f.write(json.dumps(rec, ensure_ascii=False) + '\n'); f.flush()
        st['d'] += 1
        if st['d'] % 200 == 0: print(st['d'], '/', st['n'], flush=True)


async def main():
    todo = targets(); print('todo', len(todo), flush=True)
    sems = defaultdict(lambda: asyncio.Semaphore(2)); st = {'d': 0, 'n': len(todo)}
    conn = aiohttp.TCPConnector(limit=40, ssl=False)
    async with aiohttp.ClientSession(connector=conn, headers={'User-Agent': 'Mozilla/5.0 (compatible; UniverstaBot/1.0)'}) as s:
        with open(OUT, 'a', encoding='utf-8') as f:
            await asyncio.gather(*[fetch(s, sems, u, f, st) for u in todo])

asyncio.run(main())
