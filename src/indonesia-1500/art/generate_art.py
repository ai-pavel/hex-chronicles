#!/usr/bin/env python3
"""Generate the Indonesia 1500 art with Together AI (FLUX.2-dev by default): per major a wide diplomacy scene and a flat emblem,
plus icons for the unique units and buildings and symbols for the renamed religions, several variants of each, into art/gen/.
Then art/build_art.py pick copies the variants named in its SELECT table into art/src, and art/build_art.py builds the DDS atlases,
scenes and Dawn of Man images (the round portrait is cut from the scene).

Key: $TOGETHER_API_KEY, or the file ~/.together_api_key.  Existing files in art/gen are kept, so a rerun only fills gaps;
delete a file to regenerate it.  Options: --model, --variants N, --only majapahit,demak, --kinds scene,emblem,unit,building,religion.
"""
import argparse, base64, json, os, sys, time, urllib.request, subprocess
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.join(HERE, 'gen'); os.makedirs(GEN, exist_ok=True)
URL = 'https://api.together.xyz/v1/images/generations'

STYLE = ('Realistic oil painting in the style of a Civilization V leader screen, dignified and heroic, dramatic warm light, rich detail, '
         'no text, no letters, no signature, no watermark, no border.')
# key, name, person, place.  Dress of c. 1500: bare chest or a short jacket, a wrapped kain and a headcloth; gold for the Hindu courts,
# a turban or headcloth and a keris for the Muslim rulers; no European ships or buildings anywhere
PEOPLES = [
    ('MAJAPAHIT', 'Ranawijaya', 'Girindrawardhana Dyah Ranawijaya, king of Majapahit at Daha in 1500: a dignified Javanese king of middle age, bare-chested with gold armbands and a tall gilded crown, a patterned kain wrapped at the hips, a keris with a gold hilt at his waist, a lotus sceptre in his hand',
     'a red-brick Majapahit temple gate (candi bentar) with terraced rice fields and the cone of Mount Kelud beyond, under a hazy tropical sky'),
    ('DEMAK', 'Raden Patah', 'Raden Patah, first sultan of Demak in 1500: a lean Javanese man in his forties with a short black beard, a white headcloth tied as a turban, a dark long-sleeved jacket over a checked kain, a keris at the waist, prayer beads in one hand',
     'the Great Mosque of Demak with its three-tiered wooden roof on teak pillars, large Javanese junks with tall woven sails moored in a river harbour behind'),
    ('SUNDA', 'Sri Baduga', 'Sri Baduga Maharaja, king of Sunda at Pakuan Pajajaran in 1500: a stately bearded Sundanese king in a gold crown and a dark sash, bare-chested with gold ornaments, holding a curved kujang blade',
     'a fortified hill town with earthworks and a moat in green volcanic highlands, the forested cone of Mount Salak behind, mist in the valleys'),
    ('MALACCA', 'Mahmud Shah', 'Sultan Mahmud Shah of Malacca in 1500: a proud Malay ruler in a rich silk baju and a gold-embroidered headcloth (tengkolok), a keris with a jewelled sheath at his waist, a royal yellow umbrella held over him',
     'the crowded port of Malacca at the river mouth with a timber palace on the hill, Gujarati, Chinese and Javanese ships at anchor in the strait, no European ships'),
    ('ACEH', 'Ali Mughayat Syah', 'Ali Mughayat Syah, sultan of Aceh: a stern Acehnese warrior-king with a black beard, a turban and a long dark coat, a rencong dagger tucked in his sash, one hand on the trunk of a caparisoned war elephant',
     'a palm-lined beach at the northern tip of Sumatra with the volcano Seulawah behind, war galleys drawn up on the sand'),
    ('BRUNEI', 'Bolkiah', 'Sultan Bolkiah of Brunei, the singing captain: a broad-shouldered Malay sea-king in a dark baju and a gold headcloth, a keris and a brass-hilted sword, standing on the prow of a war prahu',
     'the stilt water village of Brunei Bay with hundreds of wooden houses on piles over the water and boats between them, forested hills of Borneo behind'),
    ('LUWU', 'Dewaraja', 'Dewaraja, datu of Luwu and overlord of the Bugis about 1500: a muscular Bugis noble with long hair knotted on top, bare-chested with a woven sarong and a gold belt, a keris with a dark wavy patterned blade, a red ceremonial umbrella over him',
     'a smithy village at the shore of a deep blue mountain lake (Lake Matano) with smoke rising from forges, forested hills of central Sulawesi'),
    ('TERNATE', 'Bayan Sirrullah', 'Sultan Bayan Sirrullah of Ternate in 1500: a Moluccan sultan in a white turban and a long red coat, a sword in a silver scabbard, a branch of clove buds in his hand',
     'the volcano Gamalama rising steeply from the sea with clove trees on its slopes, long kora-kora war canoes with many paddlers and outriggers in the bay'),
]
EMBLEMS = {
    'MAJAPAHIT': 'the Surya Majapahit: an eight-pointed sun with straight rays around a circle',
    'DEMAK': 'a three-tiered pyramidal mosque roof with a small crescent on top',
    'SUNDA': 'a single kujang blade, curved with a notched spine and a hole near the tip, point up',
    'MALACCA': 'a mouse-deer (kancil) leaping, side view',
    'ACEH': 'a rencong dagger, its L-shaped handle at the top, blade pointing down',
    'BRUNEI': 'a royal umbrella (payung) above an upturned crescent',
    'LUWU': 'a wavy keris blade with nine curves, point up, inside a ring',
    'TERNATE': 'a double-headed bird with spread wings, symmetrical',
}
EMBLEM_STYLE = ('Flat vector emblem, one solid black symbol centered on a plain white background, bold simple shapes, thick lines, '
                'symmetrical, no shading, no gradients, no text, no letters, no frame, no background scene.')
# unit icons by unique key (text/uniques.py): black silhouettes turned into white glyphs by build_art.py
UNIT_ICONS = {
    'BHAYANGKARA': 'a Javanese royal guard with a long oval shield and a wavy keris raised, standing at attention',
    'JONG': 'a large Javanese junk with four masts and rectangular woven mat sails, side view',
    'KUJANG': 'a warrior holding a long pike diagonally with both hands, a curved kujang blade at his belt',
    'PENJAJAP': 'a long oared war galley with a single mast and a small cannon at the bow, side view',
    'SHAHBANDAR': 'a Malay merchant in a headcloth holding a set of scales, bales and jars at his feet',
    'GAJAH': 'a war elephant with a howdah carrying two warriors with spears, side view',
    'PAHLAWAN': 'a warrior leaping forward with a long kampilan sword and a narrow wooden shield',
    'TOWARANI': 'a warrior holding a long sword raised and a round rattan shield',
    'KORAKORA': 'a long outrigger war canoe with many paddlers and a raised fighting platform, side view',
}
UNIT_ICON_STYLE = ('Solid black silhouette icon on a plain white background, one figure only, full body, clear readable outline, '
                   'thick simple shapes in the style of a strategy game unit icon, no text, no frame, no background scene, no shading.')
BUILDING_ICONS = {
    'MASJID': 'a mosque with a three-tiered pyramidal wooden roof on four teak pillars, open sides, palms around',
    'PARIT': 'an earthen rampart with a water-filled moat and a wooden gate, palms behind',
    'GUDANG': 'a timber warehouse on stilts by a river quay stacked with bales, jars and metal ingots',
    'KUTA': 'a walled royal enclosure of stone and timber with a gate tower, palm trees',
    'KAMPONG': 'wooden houses on tall stilts over the water joined by plank walkways, boats below',
    'PANRE': 'a smith hammering a glowing iron blade at an open forge under a thatched roof',
    'DUSUN': 'a grove of clove trees with pink-red buds and baskets of drying cloves on mats',
}
IMPROVEMENT_ICONS = {}
ACTION_ICONS = {}
# the thirteen stock religions renamed for the archipelago (text/build_text.py); keys are the stock slots, prompts the symbols
RELIGION_ICONS = {
    'HINDUISM': 'a lingga stone on a lotus pedestal with a small bell-shaped stupa behind',
    'BUDDHISM': 'a vajra thunderbolt sceptre standing upright',
    'ISLAM': 'a crescent above a three-tiered pyramidal mosque roof',
    'CONFUCIANISM': 'a round water jar with a spout pouring three streams of water',
    'CHRISTIANITY': 'a kujang blade above a mountain peak',
    'JUDAISM': 'a bird above a tree with three tiers of branches',
    'SHINTO': 'the upswept boat-shaped saddle roof of a Toraja house',
    'SIKHISM': 'a spreading banyan tree with hanging roots',
    'TAOISM': 'a rhinoceros hornbill with spread wings seen from the front',
    'TENGRIISM': 'a megalithic stone tomb with a carved horse head',
    'ZOROASTRIANISM': 'a carved ancestor figure sitting with arms on its knees',
    'ORTHODOXY': 'a morning star above the curved prow of a canoe',
    'PROTESTANTISM': 'a smoking volcanic crater with a woven offering basket in front',
}
BUILDING_ICON_STYLE = ('Painted icon in the style of a Civilization V building icon: warm colours, clear central object, soft background, '
                       'square composition, no text, no letters, no frame, no people in the foreground unless mentioned.')

def jobs_for(variants, kinds, only):
    out = []
    for k, name, person, place in PEOPLES:
        if only and k not in only: continue
        if 'scene' in kinds: out.append((k, 'scene', f'{person}, standing full-length in {place}. Wide cinematic composition, the figure on the left third, landscape on the right. {STYLE}', 1792, 1024))
        if 'emblem' in kinds: out.append((k, 'emblem', f'{EMBLEMS[k]}. {EMBLEM_STYLE}', 1024, 1024))
    if 'unit' in kinds:
        for k, p in UNIT_ICONS.items():
            if not only or k in only: out.append((k, 'unit', f'{p}. {UNIT_ICON_STYLE}', 1024, 1024))
    if 'building' in kinds:
        for k, p in BUILDING_ICONS.items():
            if not only or k in only: out.append((k, 'building', f'{p}. {BUILDING_ICON_STYLE}', 1024, 1024))
    if 'improvement' in kinds:
        for k, p in IMPROVEMENT_ICONS.items():
            if not only or k in only: out.append((k, 'improvement', f'{p}. {BUILDING_ICON_STYLE}', 1024, 1024))
    if 'action' in kinds:
        for k, p in ACTION_ICONS.items():
            if not only or k in only: out.append((k, 'action', f'{p}. {UNIT_ICON_STYLE}', 1024, 1024))
    if 'religion' in kinds:
        for k, p in RELIGION_ICONS.items():
            if not only or k in only: out.append((k, 'religion', f'{p}. {EMBLEM_STYLE}', 1024, 1024))
    return [(os.path.join(GEN, f'{k}_{kind}_{v}.png'), prompt, w, h, 1000 + v) for k, kind, prompt, w, h in out for v in range(1, variants + 1)]

def api_key():
    k = os.environ.get('TOGETHER_API_KEY')
    if not k:
        p = os.path.expanduser('~/.together_api_key')
        if os.path.exists(p): k = open(p).read().strip()
    if not k: sys.exit('no API key: set TOGETHER_API_KEY or create ~/.together_api_key')
    return k

def generate(key_, model, prompt, w, h, steps, seed):
    body = dict(model=model, prompt=prompt, width=w, height=h, steps=steps, n=1, seed=seed, response_format='b64_json')
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                 headers={'Authorization': 'Bearer ' + key_, 'Content-Type': 'application/json', 'User-Agent': 'curl/8.7.1', 'Accept': 'application/json'})
    for attempt in range(8):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=300))
            return base64.b64decode(r['data'][0]['b64_json'])
        except urllib.error.HTTPError as e:
            msg = e.read()[:200]
            if e.code in (429, 500, 502, 503) and attempt < 7:
                wait = 3 * 2 ** attempt; print(f'  HTTP {e.code}, retry in {wait}s'); time.sleep(wait); continue
            raise RuntimeError(f'HTTP {e.code}: {msg}')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', default='black-forest-labs/FLUX.2-dev')
    ap.add_argument('--variants', type=int, default=2)
    ap.add_argument('--steps', type=int, default=28)
    ap.add_argument('--only', default='', help='comma-separated people or unique keys')
    ap.add_argument('--kinds', default='scene,emblem,unit,building,improvement,action,religion')
    ap.add_argument('--parallel', type=int, default=2)
    a = ap.parse_args()
    key_ = api_key()
    only = {s.strip().upper() for s in a.only.split(',') if s.strip()}
    jobs = [j for j in jobs_for(a.variants, a.kinds.split(','), only) if not os.path.exists(j[0])]
    print(f'{len(jobs)} images to generate with {a.model}')
    failed = []
    def run(job):
        out, prompt, w, h, seed = job; t = time.time()
        try:
            png = generate(key_, a.model, prompt, w, h, a.steps, seed)
            open(out, 'wb').write(png); print(f'  {os.path.basename(out)} ({time.time() - t:.0f}s)', flush=True)
        except Exception as e:
            failed.append(out); print(f'  FAILED {os.path.basename(out)}: {e}', flush=True)
    with ThreadPoolExecutor(a.parallel) as ex: list(ex.map(run, jobs))
    if failed: print(f'{len(failed)} failed; rerun to retry them')
    for kind in ('scene', 'emblem', 'unit', 'building', 'improvement', 'action', 'religion'):
        files = sorted(f for f in os.listdir(GEN) if f'_{kind}_' in f and f.endswith('.png'))
        if not files: continue
        keys = []
        for f in files:
            k = f.split(f'_{kind}_')[0]
            if k not in keys: keys.append(k)
        args = ['magick']
        for k in keys: args += ['('] + sum([[os.path.join(GEN, f), '-resize', 'x300'] for f in files if f.startswith(k + f'_{kind}_')], []) + ['+append', ')']
        args += ['-background', '#333', '-append', os.path.join(GEN, f'contact_{kind}.jpg')]
        subprocess.run(args, check=True)
    print('contact sheets in', GEN)

if __name__ == '__main__':
    main()
