"""Re-fetch failed/blocked course URLs with headless Chrome. Appends to data/course_content/pages_browser.jsonl"""
import asyncio, json, os, sys
from collections import defaultdict
from urllib.parse import urlparse
from playwright.async_api import async_playwright
from scrape_course_content import extract, OUT as PAGES, OUT_DIR

OUT = os.path.join(OUT_DIR, 'pages_browser.jsonl')
WORKERS = 5

def targets():
    rs = {}
    for l in open(PAGES, encoding='utf-8'):
        r = json.loads(l); rs[r['url']] = r
    bad = [u for u, r in rs.items() if r['status'] != 200 or not r.get('about')]
    done = set()
    if os.path.exists(OUT):
        for l in open(OUT, encoding='utf-8'):
            done.add(json.loads(l)['url'])
    return [u for u in bad if u not in done]

async def main(limit):
    todo = targets()[:limit or None]
    print('todo', len(todo), flush=True)
    q = asyncio.Queue()
    for u in todo: q.put_nowait(u)
    doms = defaultdict(lambda: asyncio.Semaphore(2))
    n = {'d': 0}
    async with async_playwright() as pw:
        br = await pw.chromium.launch(channel='chrome', headless=True)
        ctx = await br.new_context(user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36', ignore_https_errors=True)
        await ctx.route('**/*', lambda r: r.abort() if r.request.resource_type in ('image', 'media', 'font') else r.continue_())
        f = open(OUT, 'a', encoding='utf-8')
        async def worker():
            page = await ctx.new_page()
            while True:
                try: u = q.get_nowait()
                except asyncio.QueueEmpty: break
                async with doms[urlparse(u).netloc]:
                    rec = {'url': u, 'status': 0}
                    try:
                        resp = await page.goto(u, wait_until='domcontentloaded', timeout=30000)
                        await page.wait_for_timeout(1500)
                        st = resp.status if resp else 0
                        rec = {'url': u, 'status': st}
                        if st == 200:
                            rec.update(final=page.url, **extract(await page.content()))
                    except Exception as e:
                        rec['err'] = str(e)[:100]
                f.write(json.dumps(rec, ensure_ascii=False) + '\n'); f.flush()
                n['d'] += 1
                if n['d'] % 50 == 0: print(n['d'], '/', len(todo), flush=True)
            await page.close()
        await asyncio.gather(*[worker() for _ in range(WORKERS)])
        await br.close()

asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 0))
