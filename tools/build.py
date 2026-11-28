#!/usr/bin/env python3
"""Build one or more scenarios end to end, with a progress line per step.

  python3 tools/build.py russia-1918                 art, text, map, checks, package, copy into the game's MODS folder
  python3 tools/build.py russia-1918 spain-1936      several in a row
  python3 tools/build.py all                         every scenario under src/
  options:  --no-art      skip art/build_art.py (the mod folder keeps the textures built last time)
            --screens     also redraw the publishing images (publish/make_screens.py)
            --no-install  do not copy the mod into MODS

Steps, each run only when the scenario has it: art/build_art.py, text/build_text.py, gen_*.py (the map, which also copies
ui/ and the art into mod/ and writes the .modinfo), ui/build_policy_screen.py and build_mod.py (Arcanum), luac -p on ui/*.lua, tools/city_spacing.py
--check, tools/pack_civ5mod.py (dist/<Title> (v N).civ5mod), publish/make_screens.py, and the copy of mod/<Title> (v N) into
MODS (older versions of the same mod there are removed). The output of every step goes to dist/logs/<scenario>.log; when a
step fails its last lines are shown and the build stops.
"""
import glob, os, re, shutil, subprocess, sys, threading, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
MODS = os.environ.get('CIV5_MODS') or os.path.expanduser("~/Library/Application Support/Sid Meier's Civilization 5/MODS")
LOGS = os.path.join(ROOT, 'dist', 'logs')
TTY = sys.stdout.isatty()


def mod_folder(src):
    """The newest mod/<Title> (v N) folder of a scenario, or None."""
    best = None
    for path in glob.glob(os.path.join(src, 'mod', '* (v *)')):
        m = re.search(r' \(v (\d+)\)$', path)
        if m and os.path.isdir(path) and (best is None or int(m.group(1)) > best[0]):
            best = (int(m.group(1)), path)
    return best[1] if best else None


def steps(slug, art, screens, install):
    """[(label, command or callable)] for one scenario."""
    src = os.path.join(ROOT, 'src', slug)
    out = []
    if art and os.path.exists(os.path.join(src, 'art', 'build_art.py')):
        out.append(('art', [PY, 'art/build_art.py']))
    if os.path.exists(os.path.join(src, 'text', 'build_text.py')):
        out.append(('text', [PY, 'text/build_text.py']))
    for gen in sorted(glob.glob(os.path.join(src, 'gen_*.py'))):
        out.append(('map', [PY, os.path.basename(gen)]))
    if os.path.exists(os.path.join(src, 'ui', 'build_policy_screen.py')):      # Arcanum: its policy screen, from the installed game's UI files
        out.append(('policy', [PY, 'ui/build_policy_screen.py']))
    if os.path.exists(os.path.join(src, 'build_mod.py')):
        out.append(('mod', [PY, 'build_mod.py', '--no-install']))
    lua = sorted(glob.glob(os.path.join(src, 'ui', '*.lua')))
    if lua and shutil.which('luac'):
        out.append(('lua', ['luac', '-p'] + lua))
    out.append(('spacing', [PY, os.path.join(ROOT, 'tools', 'city_spacing.py'), '--check', src]))
    folder = mod_folder(src)
    if folder and glob.glob(os.path.join(folder, '*.modinfo')):
        out.append(('package', [PY, os.path.join(ROOT, 'tools', 'pack_civ5mod.py'), src]))
        if install:
            out.append(('install', lambda: copy_to_mods(src)))
    if screens and os.path.exists(os.path.join(src, 'publish', 'make_screens.py')):
        out.append(('screens', [PY, 'publish/make_screens.py']))
    return src, out


def copy_to_mods(src):
    folder = mod_folder(src)
    title = re.sub(r' \(v \d+\)$', '', os.path.basename(folder))
    os.makedirs(MODS, exist_ok=True)
    for old in glob.glob(os.path.join(MODS, glob.escape(title) + ' (v *)')):
        shutil.rmtree(old)
    shutil.copytree(folder, os.path.join(MODS, os.path.basename(folder)))
    return f'{os.path.basename(folder)} -> MODS\n'


def run(label, cmd, cwd, log, n, total):
    """Run one step with a ticking progress line; returns (ok, seconds)."""
    head = f'  [{n}/{total}] {label:<8}'
    done = threading.Event(); t0 = time.time()

    def tick():
        while not done.wait(0.5):
            if TTY: print(f'\r{head} {time.time() - t0:5.0f}s', end='', flush=True)
    th = threading.Thread(target=tick, daemon=True); th.start()
    try:
        if callable(cmd):
            log.write(cmd()); ok = True
        else:
            log.write(f'$ {" ".join(cmd)}\n'); log.flush()
            ok = subprocess.run(cmd, cwd=cwd, stdout=log, stderr=subprocess.STDOUT).returncode == 0
    except Exception as e:
        log.write(f'{e}\n'); ok = False
    done.set(); th.join()
    dt = time.time() - t0
    print(f'\r{head} {dt:5.1f}s  {"ok" if ok else "FAILED"}', flush=True)
    return ok, dt


def build(slug, art, screens, install):
    src, plan = steps(slug, art, screens, install)
    if not os.path.isdir(src):
        print(f'{slug}: no such scenario in src/'); return False
    os.makedirs(LOGS, exist_ok=True)
    log_path = os.path.join(LOGS, f'{slug}.log')
    print(f'{slug}: {len(plan)} steps (log: {os.path.relpath(log_path, ROOT)})')
    t0 = time.time()
    with open(log_path, 'w') as log:
        for n, (label, cmd) in enumerate(plan, 1):
            log.write(f'\n===== {label} =====\n'); log.flush()
            ok, _ = run(label, cmd, src, log, n, len(plan))
            if not ok:
                log.flush()
                tail = open(log_path, errors='replace').read().splitlines()[-20:]
                print('\n'.join('      | ' + line for line in tail))
                print(f'{slug}: stopped at "{label}"')
                return False
    print(f'{slug}: done in {time.time() - t0:.0f}s')
    return True


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        raise SystemExit(__doc__)
    if args == ['all']:
        args = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'src', '*')) if os.path.isdir(p))
    art, screens, install = '--no-art' not in sys.argv, '--screens' in sys.argv, '--no-install' not in sys.argv
    failed = [slug for slug in args if not build(slug.strip('/').split('/')[-1], art, screens, install)]
    if failed:
        raise SystemExit(f'failed: {", ".join(failed)}')


if __name__ == '__main__':
    main()
