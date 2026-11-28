#!/usr/bin/env python3
"""Generate the Greenland 1250 art with Together AI (FLUX.2-dev) from text prompts: there are no portraits of Thule people of the
13th century, so every scene is imagined from the archaeology of the Thule culture (clothing, boats, houses). Per side a wide
diplomacy scene and a flat emblem, plus the icons of the unique units (black silhouettes, turned into white glyphs by
build_art.py) and of the unique building (painted). Variants go to art/gen/ (not committed); art/build_art.py pick copies the
chosen ones into art/src.

Key: $TOGETHER_API_KEY or ~/.together_api_key. Existing files in art/gen are kept, so a rerun only fills gaps; delete a file to
regenerate it. Options: --only aqqaluk,malik --variants N --first N --kinds scene,emblem,unit,building."""
import argparse, base64, json, os, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.join(HERE, 'gen'); os.makedirs(GEN, exist_ok=True)
URL = 'https://api.together.xyz/v1/images/generations'
MODEL = 'black-forest-labs/FLUX.2-dev'
STYLE = ('Realistic oil painting in the style of a Civilization V leader screen, dignified, rich detail, natural daylight with a neutral '
         'white balance: clean whites, true blues of ice and sea, a clear cold sky. Not sepia, no golden cast. A respectful, accurate '
         'depiction of a 13th-century Thule (ancestral Inuit) person; no modern items, no European goods, no stereotypes, no headdress feathers. '
         'Wide cinematic composition, the leader standing on the left third. No text, no letters, no signature, no watermark, no border.')
# what the archaeology of the Thule culture shows, added to every scene from NUKAPPIAQ on (the AQQALUK and MALIK scenes the user
# chose were made before, with STYLE alone)
ACCURACY = ('Archaeological accuracy: Thule winter houses are semi-subterranean, low rounded mounds of stone, whale bone and turf with '
            'a long low entrance tunnel, without doors and without windows, never wooden cabins; summer tents (tupeq) are low tents of '
            'sealskin held down by a ring of stones; the umiak is a large open boat of sealskin stretched over a light wooden frame; '
            'kayaks are slim and fully covered with skin, with one small round cockpit; clothing of caribou fur and sealskin with fur '
            'trim; tools of bone, antler, ivory, stone and driftwood. No metal blades, no wooden doors, no planks, no canvas, no cloth.')
LEADERS = {
    'AQQALUK': ('Aqqaluk, a Thule leader of the far north-west of Greenland (Avanersuaq, about 1250), a weathered strong man in his forties '
                'with a short black beard, wearing a hooded parka of caribou fur, polar-bear-skin trousers and sealskin boots, holding a '
                'harpoon with an ivory head',
                'on the right a sea-ice shore under steep dark cliffs, a dog sledge with a team of Greenland dogs, stone-and-turf winter houses '
                'half sunk into the ground, icebergs in the bay'),
    'MALIK': ('Malik, a Thule whaling leader of Disko Bay (Greenland, about 1250), a calm man in his thirties, wearing a hooded sealskin '
              'anorak with fur trim, holding a slender wooden paddle',
              'on the right the open water of Disko Bay full of huge white icebergs from the icefjord, a skin-covered kayak and a large '
              'open skin boat (umiak) with rowers drawn up on a pebble beach, a bowhead whale breaching far off, tents of sealskin'),
    'NUKAPPIAQ': ('Nukappiaq, a young Thule hunter-leader of the south-west coast of Greenland (the Nuuk fjords, about 1300), a lean '
                  'clean-shaven man in his twenties with long black hair, in a hooded caribou-fur parka with a white fur ruff and sealskin '
                  'boots, holding a short bow of antler and driftwood backed with sinew, a quiver of sealskin on his back',
                  'on the right a wide green and brown autumn fjord under high dark mountains, a herd of caribou on the slope, three low '
                  'sealskin tents held down by rings of stones, split Arctic char drying on a stone rack, two slim skin-covered kayaks '
                  'resting on stone stands, a large low communal house of stone and turf with a long entrance tunnel'),
    'KUNUK': ('Kunuk, an elder Thule leader of the south-east coast of Greenland (Ammassalik, about 1400), a broad grey-haired man in '
              'his fifties with a thin grey beard and a deeply lined face, in a hooded sealskin anorak with fur trim and sealskin trousers, '
              'holding the steering paddle of a boat',
              'on the right a steep fjord of black mountains with drift ice and icebergs, a large open umiak of pale stretched sealskin on '
              'a light wooden frame being rowed by women with a man steering at the stern, two kayaks of skin beside it, on the shore a '
              'low semi-subterranean winter house of stone and turf with a long entrance tunnel and no door'),
}
EMBLEMS = {
    'AQQALUK': 'a polar bear walking, side view',
    'MALIK': 'the tail fluke of a diving whale rising from a wave',
    'NUKAPPIAQ': 'the head of a caribou with large branching antlers, front view',
    'KUNUK': 'a toggling harpoon head of bone with a pointed tip, a line hole and two barbs, point up',
}
EMBLEM_STYLE = ('Flat vector emblem, one solid black symbol centered on a plain white background, bold simple shapes, thick lines, '
                'symmetrical where possible, no shading, no gradients, no text, no letters, no frame, no background scene.')
UNIT_ICONS = {   # by key of text/uniques.py
    'QIMUSSEQ': 'a dog sledge of bone and driftwood pulled by a fan of four running sled dogs, a hunter riding on it, side view',
    'QAJAQ': 'a slim skin-covered kayak with one paddler holding a double-bladed paddle and a harpoon lying on the deck, side view',
    'UMIAQ': ('a large open Inuit skin boat (umiak) with five rowers and a steersman at the stern, side view: a low, flat-bottomed hull with '
              'straight flaring sides and blunt square ends, no carved prow, no figurehead, no mast'),
}
BUILDING_ICONS = {
    'QAGGIQ': ('the inside of a large communal feast house of the Thule (qaggiq) lit by soapstone seal-oil lamps, people dancing to a '
               'big frame drum held by a man, stone and turf walls, whale-rib rafters'),
}
ICON_STYLE = ('Solid black silhouette on a plain white background, one object, centered, crisp edges, no shading, no ground, no text, '
              'no letters, no frame.')
PAINT_STYLE = ('Square oil painting, warm firelight, rich detail, centered composition, no text, no letters, no frame, no border, '
               'no logos, no app icons, no inset pictures.')


def api_key():
    k = os.environ.get('TOGETHER_API_KEY')
    if not k and os.path.exists(os.path.expanduser('~/.together_api_key')): k = open(os.path.expanduser('~/.together_api_key')).read().strip()
    if not k: sys.exit('no API key: set TOGETHER_API_KEY or create ~/.together_api_key')
    return k


def generate(key_, prompt, seed, w=1792, h=1024):
    body = dict(model=MODEL, prompt=prompt, width=w, height=h, steps=28, n=1, seed=seed, response_format='b64_json')
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={'Authorization': 'Bearer ' + key_, 'Content-Type': 'application/json', 'User-Agent': 'curl/8.7.1'})
    for attempt in range(8):
        try: return base64.b64decode(json.load(urllib.request.urlopen(req, timeout=300))['data'][0]['b64_json'])
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < 7: time.sleep(3 * 2 ** attempt); continue
            raise


def jobs_for(first, variants, kinds, only):
    out = []
    def add(k, kind, prompt, w, h):
        if only and k not in only: return
        for v in range(first, first + variants):
            path = os.path.join(GEN, f'{k}_{kind}_{v}.png')
            if not os.path.exists(path): out.append((path, prompt, 5000 + v, w, h))
    for k, (person, place) in LEADERS.items():
        if 'scene' in kinds: add(k, 'scene', f'{person}; {place}. {STYLE} ' + ('' if k in ('AQQALUK', 'MALIK') else ACCURACY), 1792, 1024)
        if 'emblem' in kinds: add(k, 'emblem', f'{EMBLEMS[k]}. {EMBLEM_STYLE}', 1024, 1024)
    if 'unit' in kinds:
        for k, p in UNIT_ICONS.items(): add(k, 'unit', f'{p}. {ICON_STYLE}', 1024, 1024)
    if 'building' in kinds:
        for k, p in BUILDING_ICONS.items(): add(k, 'building', f'{p}. {PAINT_STYLE} {ACCURACY}', 1024, 1024)
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--variants', type=int, default=2); ap.add_argument('--first', type=int, default=1)
    ap.add_argument('--only', default=''); ap.add_argument('--kinds', default='scene,emblem,unit,building')
    a = ap.parse_args(); key_ = api_key(); only = {x.strip().upper() for x in a.only.split(',') if x.strip()}
    jobs = jobs_for(a.first, a.variants, set(a.kinds.split(',')), only)
    def run(job):
        out, prompt, seed, w, h = job; t = time.time()
        open(out, 'wb').write(generate(key_, prompt, seed, w, h)); print(f'  {os.path.basename(out)} ({time.time() - t:.0f}s)', flush=True)
    print(f'{len(jobs)} images to make')
    with ThreadPoolExecutor(4) as ex: list(ex.map(run, jobs))


if __name__ == '__main__':
    main()
