"""Read our public channel page once and add the view counts to channel/views_log.csv.

    python3 -I channel/track_views.py            read, show and save
    python3 -I channel/track_views.py --show     only show the log, no request

One request to the channel page and, twelve seconds later, one to YouTube's own feed of the channel (likes).
Nothing else: no watch pages, no repeats (a reading less than an hour old is shown again instead). If YouTube
answers with a bot check, the script stops and saves nothing. The public pages lag far behind YouTube Studio while a video is moving (24 December 2026: 77
against 256), so a Studio screenshot wins. The content list in
Studio lags too (28 December 2026: 2.3K there, 2.7K on the video's own page), so compare video page with video page. The public pages also lag behind each other a little, so changes are counted between
channel page readings only, and "views" is the highest reading of the last three hours. Comments, impressions and
click-through rate are not public here: those come from YouTube Studio screenshots.
"""
import csv, datetime as dt, html, json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, 'views_log.csv')
PAGE = 'https://www.youtube.com/@TheSteelAndStrategy/videos'
FEED = 'https://www.youtube.com/feeds/videos.xml?channel_id=UCFgSWa77BfmkgYIpCdhT-ZA'   # YouTube's own feed of our channel: exact times and likes
# video number -> id, short name, time it went live (UTC, from the feed)
VIDEOS = {
    1: ('VVeMnqdgQUg', 'Cold War', '2026-12-06 15:55'),
    2: ('5xj9ngxY9xo', 'SR-71', '2026-12-08 22:37'),
    3: ('1JQPdkJsqYs', 'Cuba', '2026-12-10 12:16'),
    4: ('lwoW_ABSsaE', 'Typhoon', '2026-12-12 10:33'),
    5: ('PkxHi5DqVkY', 'NORAD Santa', '2026-12-15 13:11'),
    6: ('B9Iq4CH2Ua4', 'Polaris', '2026-12-15 23:57'),
    7: ('t_jHtlOcSoA', 'Boot camp', '2026-12-17 08:04'),
    8: ('k8Sjf7QZwI4', 'Tin cans', '2026-12-20 20:50'),
    9: ('B_qCMbYbuvU', '12 vs. 8 weeks', '2026-12-22 19:58'),
    10: ('hVGxXqpAFmo', '7 worst places', '2026-12-25 21:28'),
    11: ('ORODUVaWhAM', 'Navy chief', '2026-12-27 23:00'),
    12: ('L2xvTTkaGoc', 'Fake sailor', '2026-12-31 00:03'),
    13: ('4t8BHAVz9qs', '7 worst ships', '2026-12-31 23:00'),
    14: ('lslaWWshUJ4', '10 bases', '2027-01-01 23:00'),
}


def find(o, key, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == key: out.append(v)
            find(v, key, out)
    elif isinstance(o, list):
        for v in o: find(v, key, out)
    return out


def number(t):
    m = re.fullmatch(r'([\d.,]+)([KM]?)', t.strip())
    return int(float(m.group(1).replace(',', '')) * {'': 1, 'K': 1000, 'M': 1000000}[m.group(2)]) if m else None


def read_page():
    r = subprocess.run(['curl', '-sS', '-m', '40', '-H', 'Accept-Language: en-US,en;q=0.9', PAGE], capture_output=True)
    page = r.stdout.decode('utf-8', 'ignore')
    m = re.search(r'var ytInitialData = (\{.*?\});</script>', page)
    if not m: sys.exit('No data on the page (bot check or no connection). Nothing saved; do not repeat right away.')
    subs = re.search(r'([\d,.]+[KM]?) subscribers?, ', page)
    views = {}
    for card in find(json.loads(m.group(1)), 'lockupViewModel', []):
        parts = [p.get('text', {}).get('content', '') for row in find(card, 'metadataParts', []) for p in row]
        if parts: views[card.get('contentId')] = number(parts[0])
    return views, number(subs.group(1)) if subs else ''


TITLES = {}


def read_likes():
    """likes (and, in TITLES, the titles that are live) of our newest fifteen videos; empty if the feed does not answer"""
    s = subprocess.run(['curl', '-sS', '-m', '40', FEED], capture_output=True).stdout.decode('utf-8', 'ignore'); out = {}
    for e in re.findall(r'<entry>(.*?)</entry>', s, re.S):
        v, k = re.search(r'<yt:videoId>(.*?)<', e), re.search(r'starRating count="(\d+)"', e); name = re.search(r'<title>(.*?)</title>', e, re.S)
        if v and k: out[v.group(1)] = int(k.group(1))
        if v and name: TITLES[v.group(1)] = html.unescape(name.group(1))
    return out


def log():
    return list(csv.DictReader(open(LOG))) if os.path.exists(LOG) else []


def show(rows):
    print(f"{'':16}{'age':>9}  {'views':>5}  earlier readings (age: views)")
    now = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    for n, (_, name, live) in sorted(VIDEOS.items(), reverse=True):
        t0 = dt.datetime.fromisoformat(live); mine = [r for r in rows if r['video'] == str(n)]
        if not mine: continue
        age = lambda r: (dt.datetime.fromisoformat(r['utc']) - t0).total_seconds() / 3600
        word = lambda h: f'{h:.0f} h' if h < 72 else f'{h/24:.1f} d'
        mine.sort(key=age); last = [r for r in mine if age(r) > age(mine[-1]) - 3]
        top = max(int(r['views']) for r in last)
        print(f"{n} {name:14}{word((now - t0).total_seconds() / 3600):>9}  {top:>5}  " + ', '.join(f"{word(age(r))}: {r['views']}" for r in mine if r not in last))


if __name__ == '__main__':
    rows = log(); page_rows = [r for r in rows if r['source'] == 'channel page']
    utc = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    fresh = page_rows and utc - dt.datetime.fromisoformat(page_rows[-1]['utc']) < dt.timedelta(hours=1)
    if fresh and '--show' not in sys.argv: print('Last reading:', page_rows[-1]['utc'], 'UTC, less than an hour ago. No new request.')
    elif '--show' not in sys.argv:
        views, subs = read_page(); now = utc.strftime('%Y-%m-%d %H:%M'); new = []
        for n, (vid, name, _) in VIDEOS.items():
            if views.get(vid) is None: print(f'Video {n} ({name}): not on the page'); continue
            old = [int(r['views']) for r in page_rows if r['video'] == str(n)]
            new.append({'utc': now, 'video': str(n), 'views': views[vid], 'subscribers': subs, 'source': 'channel page'})
            if old and views[vid] != old[-1]: print(f'Video {n} ({name}): {old[-1]} -> {views[vid]}')
        for vid in set(views) - {v[0] for v in VIDEOS.values()}: print('Not in the list yet:', vid, views[vid])
        with open(LOG, 'a', newline='') as f:
            w = csv.DictWriter(f, ['utc', 'video', 'views', 'subscribers', 'source'], lineterminator='\n')
            if not rows: w.writeheader()
            w.writerows(new)
        rows += new; print('Subscribers:', subs); time.sleep(12); likes = read_likes()
        if likes: print('Likes:', ', '.join(f'Video {n}: {likes[v[0]]}' for n, v in sorted(VIDEOS.items(), reverse=True) if v[0] in likes))
        for n, v in sorted(VIDEOS.items(), reverse=True)[:3]: print(f'Title of Video {n}:', TITLES.get(v[0], 'not in the feed' if TITLES else 'not read, the feed did not answer'))
    show(rows)
