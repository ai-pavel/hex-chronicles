#!/usr/bin/env python3
"""Steam Workshop statistics of the released mods (the "steam" links in site/mods.json), from the public Steam Web API
(ISteamRemoteStorage/GetPublishedFileDetails, no key needed).

  python3 tools/steam_stats.py          a table of every mod and the totals

site/build_site.py uses stats() for the Stats section of the index page. The API gives current and lifetime subscribers,
current and lifetime favourites and unique page views; votes need a Web API key and are left out.
"""
import json, os, re, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/'
FIELDS = ('subscriptions', 'lifetime_subscriptions', 'favorited', 'lifetime_favorited', 'views', 'time_created', 'time_updated')


def workshop_id(url):
    m = re.search(r'[?&]id=(\d+)', url or '')
    return m.group(1) if m else None


def fetch(ids, timeout=20):
    """{id: details dict} for the given Workshop ids, in one request."""
    data = {'itemcount': len(ids)}
    data.update({f'publishedfileids[{i}]': pid for i, pid in enumerate(ids)})
    req = urllib.request.Request(URL, data=urllib.parse.urlencode(data).encode(), headers={'User-Agent': 'hex-chronicles-site'})
    details = json.load(urllib.request.urlopen(req, timeout=timeout))['response']['publishedfiledetails']
    return {d['publishedfileid']: d for d in details if d.get('result') == 1}


def ago(ts, now=None):
    """A Unix time as 'today', '3 days ago', '2 weeks ago', '5 months ago' or '2 years ago'."""
    days = int(((now or time.time()) - ts) // 86400)
    def n(k, unit): return f'{k} {unit}{"" if k == 1 else "s"} ago'
    if days < 1: return 'today'
    if days < 14: return n(days, 'day')
    if days < 60: return n(days // 7, 'week')
    if days < 730: return n(days // 30, 'month')
    return n(days // 365, 'year')


def stats(mods):
    """[(title, slug, {field: int})] for the mods (dicts with title or slug and a steam link) that are on the Workshop."""
    ids = {workshop_id(m.get('steam')): m for m in mods if workshop_id(m.get('steam'))}
    if not ids:
        return []
    got = fetch(list(ids))
    rows = []
    for pid, mod in ids.items():
        d = got.get(pid)
        if d:
            rows.append((mod.get('title') or d.get('title') or mod['slug'], mod['slug'], {f: int(d.get(f, 0)) for f in FIELDS}))
    # most subscribers first; ties go by all-time subscribers, then favourites, then page views, then the older release first
    return sorted(rows, key=lambda r: (-r[2]['subscriptions'], -r[2]['lifetime_subscriptions'], -r[2]['favorited'], -r[2]['views'],
                                       r[2]['time_created']))


def main():
    mods = json.load(open(os.path.join(ROOT, 'site', 'mods.json'), encoding='utf-8'))['mods']
    rows = stats(mods)
    head = ('#', 'Mod', 'Subscribers', 'All-time', 'Favourites', 'Views', 'Released')
    print(f'{head[0]:>3}  {head[1]:<20}' + ''.join(f'{h:>13}' for h in head[2:6]) + f'   {head[6]}')
    total = {f: 0 for f in FIELDS}
    for n, (title, slug, v) in enumerate(rows, 1):
        for f in FIELDS: total[f] += v[f]
        print(f'{n:>3}  {(title or slug):<20}{v["subscriptions"]:>13}{v["lifetime_subscriptions"]:>13}{v["favorited"]:>13}{v["views"]:>13}   {ago(v["time_created"])}')
    print(f'{"":>3}  {"Total":<20}{total["subscriptions"]:>13}{total["lifetime_subscriptions"]:>13}{total["favorited"]:>13}{total["views"]:>13}')


if __name__ == '__main__':
    main()
