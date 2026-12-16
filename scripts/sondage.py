#!/usr/bin/env python3
"""Récupère les radiosondages de Saint-Denis Gillot (OMM 61980) sur le site de l'université du Wyoming
et les enregistre dans data/sondages.json pour l'appli de seeing."""
import json, re, os, html, urllib.request, datetime as dt

ST = '61980'
OUT = 'data/sondages.json'
KEEP = 70                                  # environ un mois de sondages
EXTRA = ['2024-12-11T12', '2024-12-12T00']  # nuit de référence du 11/12/2024
UA = {'User-Agent': 'Mozilla/5.0 (seeing-app; github.com/CalteauR/Seeing-)'}

def get(u):
    import time, urllib.error
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as f:
                return f.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and k < 5:
                time.sleep(40 * (k + 1))   # serveur du Wyoming saturé : on réessaie
                continue
            raise

def urls(t):
    yield f"https://weather.uwyo.edu/wsgi/sounding?datetime={t:%Y-%m-%d}%20{t:%H}:00:00&id={ST}&type=TEXT:LIST"
    yield f"https://weather.uwyo.edu/cgi-bin/sounding?region=africa&TYPE=TEXT%3ALIST&YEAR={t:%Y}&MONTH={t:%m}&FROM={t:%d%H}&TO={t:%d%H}&STNM={ST}"

def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None

def parse(txt):
    for blk in re.findall(r'<pre[^>]*>(.*?)</pre>', txt, re.S | re.I):
        lines = html.unescape(re.sub(r'<[^>]+>', '', blk)).split('\n')
        hi = next((i for i, l in enumerate(lines) if 'PRES' in l and 'HGHT' in l), None)
        if hi is None:
            continue
        names = lines[hi].split()
        kn = 'SKNT' in names
        lv = []
        for l in lines[hi + 1:]:
            if not re.match(r'^\s*\d', l):
                continue
            parts = l.split()
            f = parts if len(parts) == len(names) else [l[i * 7:(i + 1) * 7].strip() for i in range(len(names))]
            d = dict(zip(names, f))
            p, z, dr = num(d.get('PRES')), num(d.get('HGHT')), num(d.get('DRCT'))
            sp = num(d.get('SKNT')) if kn else num(d.get('SPED'))
            if None in (p, z, dr, sp) or z > 18000:
                continue
            if kn:
                sp *= 0.514444
            lv.append([p, round(z), num(d.get('TEMP')), num(d.get('DWPT')), round(dr), round(sp, 1)])
        if len(lv) >= 8:
            return lv
    return None

STD = {1000, 925, 850, 700, 500, 400, 300, 250, 200, 150, 100}

def thin(lv):
    """Garde un point tous les 50 m environ (plus les niveaux standard) pour alléger le fichier."""
    out, last = [], -1e9
    for l in sorted(lv, key=lambda x: x[1]):
        if l[1] - last >= 50 or l[0] in STD:
            out.append(l)
            last = l[1]
    return out

def main():
    data = {'station': ST, 'name': 'Saint-Denis Gillot', 'soundings': []}
    if os.path.exists(OUT):
        try:
            data = json.load(open(OUT))
        except Exception:
            pass
    have = {s['t'][:13] for s in data['soundings']}
    now = dt.datetime.now(dt.timezone.utc)
    first = len(data['soundings']) == 0
    cands = []
    for back in range(0, 12 if first else 6):   # on revient chercher les sondages manqués des 6 derniers jours
        day = (now - dt.timedelta(days=back)).date()
        for hh in (12, 0):
            t = dt.datetime(day.year, day.month, day.day, hh, tzinfo=dt.timezone.utc)
            if t < now - dt.timedelta(hours=2):
                cands.append(t)
    cands += [dt.datetime.strptime(x, '%Y-%m-%dT%H').replace(tzinfo=dt.timezone.utc) for x in EXTRA]
    errors, tries = [], 0
    for t in cands:
        key = t.strftime('%Y-%m-%dT%H')
        if key in have or tries >= 10:
            continue
        tries += 1
        lv = None
        for u in urls(t):
            try:
                lv = parse(get(u))
                if lv:
                    break
                errors.append(f'{key}: pas de tableau ({u.split("?")[0]})')
            except Exception as e:
                errors.append(f'{key}: {type(e).__name__} {e}'[:160])
        if lv:
            data['soundings'].append({'t': key + ':00Z', 'lv': thin(lv)})
            have.add(key)
            print('ok', key, len(lv), 'niveaux')
    for snd in data['soundings']:
        snd['lv'] = thin(snd['lv'])
    data['soundings'].sort(key=lambda s: s['t'], reverse=True)
    extra = [s for s in data['soundings'] if s['t'][:13] in EXTRA]
    recent = [s for s in data['soundings'] if s['t'][:13] not in EXTRA][:KEEP]
    data['soundings'] = recent + extra
    data['updated'] = now.strftime('%Y-%m-%dT%H:%MZ')
    data['last_errors'] = errors[-12:]
    os.makedirs('data', exist_ok=True)
    json.dump(data, open(OUT, 'w'), separators=(',', ':'))
    print(len(data['soundings']), 'sondages en mémoire;', len(errors), 'erreurs')
    for e in errors[-12:]:
        print(' ', e)

main()
