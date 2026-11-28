#!/usr/bin/env python3
"""Generate the China 200 leader scenes with Together AI (FLUX.2-dev) from public-domain traditional portraits: each portrait
(art/ref/, from Wikimedia Commons: the Sancai Tuhui woodcuts of 1609 and Qing illustrated editions of the Sanguo yanyi) is cut free
of its calligraphy and given as the reference image of a wide painted scene that keeps the face, beard, headgear and dress of the
source.  (FLUX.1 Kontext repaints of the same sources came out with a yellow cast.)  Variants go to art/gen/; art/build_art.py pick copies the
chosen ones into art/src.

Zhang Lu's scene (ZHANG_scene_*) has no source portrait: it is made from a text prompt alone with FLUX.2-dev.

With --icons the script instead makes the unique unit icons (black silhouettes, turned into white glyphs by build_art.py) and the
unique building icons (painted) from text prompts with FLUX.2-dev (art/gen/<KEY>_unit_<n>.png, <KEY>_building_<n>.png).

Key: $TOGETHER_API_KEY, or the file ~/.together_api_key.  Existing files in art/gen are kept, so a rerun only fills gaps.
Options: --variants N, --only cao,sun, --icons.
"""
import argparse, base64, io, json, os, subprocess, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, 'ref'); GEN = os.path.join(HERE, 'gen'); os.makedirs(GEN, exist_ok=True)
URL = 'https://api.together.xyz/v1/images/generations'

STYLE = ('Realistic oil painting in the style of a Civilization V leader screen, dignified and heroic, rich detail. Natural daylight with a neutral white balance: clean whites, true greens and blues, a clear sky; the colours of the robes vivid and true. Not sepia, not yellowed, no golden or amber cast, no aged-paper tone. '
         'Late Han dynasty, about 200 AD: Han architecture of single-storey halls with straight hipped tiled roofs, square que gate towers and long rammed-earth walls; '
         'no pagodas, no multi-tiered towers, no towers of more than two storeys, no upturned curved eaves; ships without pagoda-like superstructures. '
         'No text, no letters, no calligraphy, no writing on banners, no seals, no signature, no watermark, no border.')
KEEP = ('keeping his face, eyes, beard and moustache, his headgear and the cut of his robe exactly as in the source drawing '
        '(no crown with hanging beads or tassels unless the drawing has one)')
# key, source file, crop of the figure (ImageMagick geometry, '' for the whole), the person, the scene
LEADERS = [
    ('CAO', 'Cao_Cao_scth.jpg', '100%x88%+0+80', 'Cao Cao, chancellor of the Han court, a shrewd middle-aged man in a dark red and black silk robe with a sword at his belt',
     'the Han palace hall at Xu with red-lacquered pillars, the city walls with plain red banners and armoured guards, clear midday light'),
    ('YUAN', 'Yuan_Shao_Portrait.jpg', '', 'Yuan Shao, lord of Hebei, a proud aristocratic general in gilded lamellar armour over a dark blue robe, a sword in his hand',
     'the wide plain of the north before the city of Ye with a vast army camp, cavalry and plain blue banners, a clear blue sky'),
    ('SUN', 'Sun_Quan2.jpg', '100%x86%+0+80', 'Sun Quan, the young lord of Jiangdong, with a full reddish-brown beard, in a dark green and gold silk robe',
     'the bank of the wide Yangtze with a fleet of Han dynasty tower ships (louchuan): long flat-bottomed rectangular wooden hulls carrying three stacked boxy deck houses with railings and crenellated wooden walls, rows of oars, no masts or only a small mat sail; no European ships, no dragon prows; green hills and mist on the river'),
    ('LIUBIAO', 'Liu_Biao_Qing_portait.jpg', '58%x100%+0+0', 'Liu Biao, governor of Jing province, a dignified scholarly official in a pale brown silk robe with a long sword',
     'the walls of Xiangyang above the Han river, scholars with bamboo scrolls in a courtyard, willows and boats on the river, soft morning light'),
    ('LIUZHANG', 'Liu_Zhang_Qing_portrait.jpg', '60%x100%+0+0', 'Liu Zhang, governor of Yi province, a mild and well-fed official in a rich dark purple silk robe',
     'the green Chengdu plain with irrigation canals and rice fields, the walls of Chengdu, steep forested mountains with a wooden plank road along a cliff behind'),
    ('MA', 'Ma_Teng_Qing_illustration.jpg', '50%x88%+0+60', 'Ma Teng, warlord of Liang province, a tall weathered frontier general in lamellar armour and a fur-trimmed cloak, a sword at his side',
     'the loess hills of the northwest with Qiang horsemen in fur and felt, a frontier fortress of rammed earth, a pale sky and wind-blown dust'),
]


# unique unit and building icons by key of text/uniques.py (the Imperial Court included)
# Zhang Lu has no source portrait: his scene is made from a text prompt alone (FLUX.2-dev)
ZHANG = ('Zhang Lu, Celestial Master of the Five Pecks of Rice and ruler of Hanzhong, a calm middle-aged Daoist leader with a long black beard and a topknot under a small dark '
         'Daoist cap, in plain dark blue and black robes with a simple sash, holding a bamboo talisman tablet, standing full-length on the left third; on the right the green '
         'Hanzhong valley ringed by the Qinling mountains, a free roadside hostel with rice and meat laid out for travellers, believers in plain robes, mist on the mountains. '
         'Wide cinematic composition. ')
ICON_MODEL = 'black-forest-labs/FLUX.2-dev'
UNIT_ICONS = {
    'HUBAO': 'an armoured Han dynasty cavalryman on a galloping horse, lamellar armour and a helmet, a long halberd (ji) raised, side view',
    'XIANDENG': 'a Han dynasty soldier kneeling and aiming a large crossbow, a tall rectangular shield planted beside him, side view',
    'MENGCHONG': 'a long narrow Han dynasty war boat with a low roofed deck house covered in hides, rows of oars along the side, a pointed ram at the bow, side view',
    'LOUCHUAN': 'a tall Han dynasty tower ship: a flat rectangular hull carrying three stacked boxy deck houses with crenellated wooden walls, rows of oars, no sails, side view',
    'DONGZHOU': 'a Han dynasty swordsman striding forward with a straight ring-pommel sword raised and a small rectangular shield',
    'XILIANG': 'a frontier horseman of the northwest in a fur cap and lamellar armour on a sturdy galloping horse, a long lance couched, side view',
    'GUIZU': 'a soldier standing ready with a long spear and a round shield, a cloth band tied around his head',
}
UNIT_ICON_STYLE = ('Solid black silhouette icon on a plain white background, one figure only, full body, clear readable outline, '
                   'thick simple shapes in the style of a strategy game unit icon, no text, no frame, no background scene, no shading.')
BUILDING_ICONS = {
    'TUNTIAN': 'a Han dynasty military farm colony: soldiers ploughing a field with oxen beside a granary of rammed earth with a tiled hipped roof',
    'WUBAO': 'a Han dynasty fortified manor: a square rammed-earth enclosure with tall corner watchtowers and a gate tower, fields around it',
    'SHIPYARD': 'a Han dynasty river shipyard on the Yangtze: long wooden war boats on slipways, stacks of timber, green hills behind',
    'ACADEMY': 'a Han dynasty academy: scholars in robes reading bundles of bamboo slips in a courtyard before a tiled hall, willow trees',
    'DUJIANGYAN': 'an ancient river weir: a long levee of bamboo baskets filled with stones splitting a mountain river into two channels, green mountains behind',
    'PASTURE': 'horses grazing on a wide steppe grassland in the northwest with a wooden corral and a felt tent, mountains behind',
    'YISHE': 'a simple roadside lodge with an open front on a mountain road, jars of rice and hanging meat set out for travellers',
    'COURT': 'the throne hall of a Han dynasty emperor: red-lacquered pillars, a raised dais with an empty throne under a canopy, bronze incense burners',
}
BUILDING_ICON_STYLE = ('Painted icon in the style of a Civilization V building icon: natural true colours in neutral daylight, not sepia, no yellow cast, clear central object, soft background, '
                       'square composition, no text, no letters, no frame, no people in the foreground unless mentioned.')


def generate_text(key_, prompt, seed, w=1024, h=1024, ref=None):
    body = dict(model=ICON_MODEL, prompt=prompt, width=w, height=h, steps=28, n=1, seed=seed, response_format='b64_json')
    if ref: body['reference_images'] = [ref]
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                 headers={'Authorization': 'Bearer ' + key_, 'Content-Type': 'application/json', 'User-Agent': 'curl/8.7.1', 'Accept': 'application/json'})
    for attempt in range(8):
        try:
            return base64.b64decode(json.load(urllib.request.urlopen(req, timeout=300))['data'][0]['b64_json'])
        except urllib.error.HTTPError as e:
            msg = e.read()[:200]
            if e.code in (429, 500, 502, 503) and attempt < 7: time.sleep(3 * 2 ** attempt); continue
            raise RuntimeError(f'HTTP {e.code}: {msg}')


def icons(key_, variants, only, parallel, first=1):
    jobs = []
    for kind, table, style in (('unit', UNIT_ICONS, UNIT_ICON_STYLE), ('building', BUILDING_ICONS, BUILDING_ICON_STYLE)):
        for k, p in table.items():
            if only and k not in only: continue
            for v in range(first, first + variants):
                out = os.path.join(GEN, f'{k}_{kind}_{v}.png')
                if not os.path.exists(out): jobs.append((out, f'{p}. {style}', 1000 + v))
    print(f'{len(jobs)} icons to generate with {ICON_MODEL}')
    def run(job):
        out, prompt, seed = job; t = time.time()
        try: open(out, 'wb').write(generate_text(key_, prompt, seed)); print(f'  {os.path.basename(out)} ({time.time() - t:.0f}s)', flush=True)
        except Exception as e: print(f'  FAILED {os.path.basename(out)}: {e}', flush=True)
    with ThreadPoolExecutor(parallel) as ex: list(ex.map(run, jobs))
    rows = []
    for kind, table in (('unit', UNIT_ICONS), ('building', BUILDING_ICONS)):
        for k in table:
            mine = sorted(os.path.join(GEN, f) for f in os.listdir(GEN) if f.startswith(f'{k}_{kind}_') and f.endswith('.png'))
            if mine: rows += ['('] + sum([[f, '-resize', '200x200'] for f in mine], []) + ['+append', ')']
    if rows: subprocess.run(['magick'] + rows + ['-background', '#333', '-append', os.path.join(GEN, 'contact_icons.jpg')], check=True)


def reference(src, crop):
    """The source figure, cropped, as a JPEG data URL: the reference image of FLUX.2-dev."""
    args = ['magick', os.path.join(REF, src)] + (['-crop', crop, '+repage'] if crop else []) + ['-resize', 'x768', 'jpg:-']
    return 'data:image/jpeg;base64,' + base64.b64encode(subprocess.run(args, capture_output=True, check=True).stdout).decode()


def api_key():
    k = os.environ.get('TOGETHER_API_KEY')
    if not k:
        p = os.path.expanduser('~/.together_api_key')
        if os.path.exists(p): k = open(p).read().strip()
    if not k: sys.exit('no API key: set TOGETHER_API_KEY or create ~/.together_api_key')
    return k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--variants', type=int, default=3)
    ap.add_argument('--first', type=int, default=1, help='number of the first variant (a rerun with a new prompt adds variants)')
    ap.add_argument('--only', default='')
    ap.add_argument('--parallel', type=int, default=3)
    ap.add_argument('--icons', action='store_true', help='make the unique unit and building icons instead of the scenes')
    a = ap.parse_args(); key_ = api_key()
    only = {s.strip().upper() for s in a.only.split(',') if s.strip()}
    if a.icons: icons(key_, a.variants, only, a.parallel, a.first); return
    jobs = []
    for k, src, crop, person, place in LEADERS:
        if only and k not in only: continue
        prompt = (f'{person}: the man of the reference drawing, {KEEP}, standing on the left third; on the right {place}. '
                  f'Wide cinematic composition. {STYLE}')
        img = reference(src, crop)
        for v in range(a.first, a.first + a.variants):
            out = os.path.join(GEN, f'{k}_scene_{v}.png')
            if not os.path.exists(out): jobs.append((out, img, prompt, 4000 + v))
    if not only or 'ZHANG' in only:
        for v in range(a.first, a.first + a.variants):
            out = os.path.join(GEN, f'ZHANG_scene_{v}.png')
            if not os.path.exists(out): jobs.append((out, None, ZHANG + STYLE, 3100 + v))
    print(f'{len(jobs)} images to generate with {ICON_MODEL}')
    def run(job):
        out, img, prompt, seed = job; t = time.time()
        try: open(out, 'wb').write(generate_text(key_, prompt, seed, 1792, 1024, img)); print(f'  {os.path.basename(out)} ({time.time() - t:.0f}s)', flush=True)
        except Exception as e: print(f'  FAILED {os.path.basename(out)}: {e}', flush=True)
    with ThreadPoolExecutor(a.parallel) as ex: list(ex.map(run, jobs))
    files = sorted(f for f in os.listdir(GEN) if '_scene_' in f and f.endswith('.png'))
    rows = []
    for k in [l[0] for l in LEADERS] + ['ZHANG']:
        mine = [os.path.join(GEN, f) for f in files if f.startswith(k + '_scene_')]
        if mine: rows += ['('] + sum([[f, '-resize', 'x300'] for f in mine], []) + ['+append', ')']
    if rows: subprocess.run(['magick'] + rows + ['-background', '#333', '-append', os.path.join(GEN, 'contact_scene.jpg')], check=True)
    print('contact sheet in', GEN)


if __name__ == '__main__':
    main()
