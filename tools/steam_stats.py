#!/usr/bin/env python3
"""Steam Workshop statistics of the released mods (the "steam" links in site/mods.json), from the public Steam Web API
(ISteamRemoteStorage/GetPublishedFileDetails, no key needed).

  python3 tools/steam_stats.py          a table of every mod and the totals

site/build_site.py uses stats() for the Stats section of the index page. The API gives current and lifetime subscribers,
current and lifetime favourites and unique page views; votes need a Web API key and are left out.
"""
import json, os, re, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/'
FIELDS = ('subscriptions', 'lifetime_subscriptions', 'favorited', 'lifetime_favorited', 'views')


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
    return sorted(rows, key=lambda r: -r[2]['subscriptions'])


def main():
    mods = json.load(open(os.path.join(ROOT, 'site', 'mods.json'), encoding='utf-8'))['mods']
    rows = stats(mods)
    head = ('Mod', 'Subscribers', 'All-time', 'Favourites', 'Views')
    print(f'{head[0]:<20}' + ''.join(f'{h:>13}' for h in head[1:]))
    total = {f: 0 for f in FIELDS}
    for title, slug, v in rows:
        for f in FIELDS: total[f] += v[f]
        print(f'{(title or slug):<20}{v["subscriptions"]:>13}{v["lifetime_subscriptions"]:>13}{v["favorited"]:>13}{v["views"]:>13}')
    print(f'{"Total":<20}{total["subscriptions"]:>13}{total["lifetime_subscriptions"]:>13}{total["favorited"]:>13}{total["views"]:>13}')


if __name__ == '__main__':
    main()
