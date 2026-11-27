#!/usr/bin/env python3
"""Read and write .Civ5Map files in the format the generators use (0x8C with scenario data).

    python3 tools/civ5map.py path/to/Map.Civ5Map     prints a summary
    from civ5map import read_map                     returns a dict (see below)
    from civ5map import write_map, tile_bytes, ...   the generators' writer and its record encoders

read_map decodes only the parts the tests and tooling need: the map size, player count, name, the terrain / feature /
wonder / resource / improvement / unit / tech / policy / building / promotion name lists, the victory and game-option
lists, the game speed and start year, plus the raw flags, plot bytes (8 per hex), unit and city records and scenario section.
write_map(read_map(p)-style fields) reproduces the file byte for byte (tests/test_builds.py checks this on every mod).
"""
import hashlib, numbers, struct, sys


def _strlist(buf):
    return [s.decode() for s in buf.split(b'\0') if s]


def _plist(buf):
    out, i = [], 0
    while i < len(buf):
        n = buf[i]; out.append(buf[i + 1:i + 1 + n].decode()); i += n + 2
    return out


def read_map(path):
    b = open(path, 'rb').read()
    version, W, H, P = struct.unpack_from('<BIIB', b, 0); flags = b[10:14]; o = 14
    lt, lf, lw, lr, _, ln, ld = struct.unpack_from('<7I', b, o); o += 28
    terrains = _strlist(b[o:o + lt]); o += lt
    features = _strlist(b[o:o + lf]); o += lf
    wonders = _strlist(b[o:o + lw]); o += lw
    resources = _strlist(b[o:o + lr]); o += lr
    name = b[o:o + ln].rstrip(b'\0').decode(); o += ln
    desc = b[o:o + ld].rstrip(b'\0').decode(); o += ld
    (wl,) = struct.unpack_from('<I', b, o); o += 4
    world = b[o:o + wl].rstrip(b'\0').decode(); o += wl
    plots = b[o:o + W * H * 8]; o += W * H * 8
    hdr = struct.unpack_from('<64sIIIiBBBB9I', b, o); o += 120
    speed = hdr[0].rstrip(b'\0').decode(); year = hdr[4]; players, city_states, teams = hdr[5], hdr[6], hdr[7]
    li, lu, ltc, lp, lb, lpr, lud, _, lcd = hdr[9:]
    lv, lo = struct.unpack_from('<II', b, o); o += 8
    improvements = _strlist(b[o:o + li]); o += li
    units = _strlist(b[o:o + lu]); o += lu
    techs = _strlist(b[o:o + ltc]); o += ltc
    policies = _strlist(b[o:o + lp]); o += lp
    buildings = _strlist(b[o:o + lb]); o += lb
    promotions = _strlist(b[o:o + lpr]); o += lpr
    unit_data = b[o:o + lud]; (unit_count,) = struct.unpack_from('<I', b, o); o += lud
    city_data = b[o:o + lcd]; (city_count,) = struct.unpack_from('<I', b, o); o += lcd
    victories = _plist(b[o:o + lv]); o += lv
    options = _plist(b[o:o + lo]); o += lo
    return dict(version=version, width=W, height=H, players=P, flags=flags, name=name, description=desc, world_size=world,
                terrains=terrains, features=features, wonders=wonders, resources=resources, plots=plots,
                speed=speed, year=year, scenario_players=players, city_states=city_states, teams=teams,
                improvements=improvements, units=units, techs=techs, policies=policies, buildings=buildings,
                promotions=promotions, unit_count=unit_count, city_count=city_count, unit_data=unit_data,
                city_data=city_data, victories=victories, options=options, scenario=b[o:])


# ---------------------------------------------------------------- writing
def cfix(s, n):
    """s as a NUL-padded n-byte field (UTF-8, cut to n - 1 bytes)."""
    b = s.encode('utf-8')[:n - 1]; return b + b'\0' * (n - len(b))
def strlist(names): return b''.join(n.encode() + b'\0' for n in names)
def plist(names): return b''.join(bytes([len(n)]) + n.encode() + b'\0' for n in names)
def bitset(names, index, nbytes):
    """An nbytes bit field with bit index[n] set for every n in names."""
    b = bytearray(nbytes)
    for n in names:
        i = index[n]; b[i // 8] |= 1 << (i % 8)
    return bytes(b)
def pow2(n, lo=64):
    """The record-table capacity for n records: the smallest power of two >= n, at least lo."""
    c = lo
    while c < n: c *= 2
    return c
def relbits(pairs, teams):
    """A triangular bit matrix over teams with the unordered team pairs in pairs set (contact, war, peace and similar)."""
    nbits = teams * (teams - 1) // 2; b = bytearray((nbits + 7) // 8)
    for i, j in pairs:
        lg, sm = max(i, j), min(i, j); k = lg * (lg - 1) // 2 + sm; b[k // 8] |= 1 << (k % 8)
    return bytes(b)
def team_records(teams, techs):
    """One record per team: its name and every tech in techs known."""
    index = {t: k for k, t in enumerate(techs)}
    return b''.join(cfix(f'Team {i + 1}', 32) + bitset(techs, index, 32) for i in range(teams))


def tile_bytes(width, height, terrain, resource, feature, river, elev, is_land, wonder, resamt):
    """The 8-byte plot records, row by row. Each layer is a [y, x]-indexable grid or one int for the whole map."""
    def at(a): return (lambda y, x: a) if isinstance(a, numbers.Integral) else (lambda y, x: a[y, x])
    t, r, f, rv, e, land, w, ra = map(at, (terrain, resource, feature, river, elev, is_land, wonder, resamt))
    return b''.join(bytes([t(y, x), r(y, x), f(y, x), rv(y, x), e(y, x), 4 if land(y, x) else 0, w(y, x), ra(y, x)])
                    for y in range(height) for x in range(width))


def write_map(path, *, width, height, players, city_states, name, description, world_size, speed, year,
              terrains, features, wonders, resources, tiles, improvements, units, techs, policies, buildings, promotions,
              unit_data, city_data, victories, options, scenario, flags=bytes(4)):
    """Write a .Civ5Map. tiles: tile_bytes(...); unit_data / city_data: the counted record tables; scenario: the team
    relations, influence, visibility, team, player and plot-ownership sections, concatenated. flags: the 4 bytes after the
    header (bit 1 of the first: let the game randomise resources)."""
    terr_b, feat_b, wond_b, res_b = strlist(terrains), strlist(features), strlist(wonders), strlist(resources)
    name_b, desc_b = name.encode() + b'\0', description.encode() + b'\0'
    world_b = world_size.encode().ljust(64, b'\0')
    lists = [strlist(l) for l in (improvements, units, techs, policies, buildings, promotions)]
    vict_b, opt_b = plist(victories), plist(options)
    assert len(tiles) == width * height * 8 and len(flags) == 4
    with open(path, 'wb') as f:
        f.write(struct.pack('<BIIB', 0x8C, width, height, players)); f.write(flags)
        f.write(struct.pack('<7I', len(terr_b), len(feat_b), len(wond_b), len(res_b), 0, len(name_b), len(desc_b)))
        f.write(terr_b + feat_b + wond_b + res_b + name_b + desc_b + struct.pack('<I', 64) + world_b)
        f.write(tiles)
        f.write(struct.pack('<64sIIIiBBBB9I', speed.encode(), 0, 0, 0, year, players, city_states, players + city_states, 0,
                            *map(len, lists), len(unit_data), 0, len(city_data)))
        f.write(struct.pack('<II', len(vict_b), len(opt_b)))
        f.write(b''.join(lists) + unit_data + city_data + vict_b + opt_b + scenario)


def md5(path):
    """The upper-case hex MD5 of a file, as .modinfo lists it."""
    with open(path, 'rb') as f: return hashlib.md5(f.read()).hexdigest().upper()


if __name__ == '__main__':
    for p in sys.argv[1:]:
        m = read_map(p)
        print(f"{m['name']}: {m['width']}x{m['height']}, {m['players']} players + {m['city_states']} city-states, {m['speed']}, year {m['year']}, "
              f"{m['city_count']} cities, {m['unit_count']} units, {len(m['techs'])} techs, {len(m['policies'])} policies, {len(m['buildings'])} buildings")
        print('  victories:', ', '.join(m['victories'])); print('  options:', ', '.join(m['options']))
