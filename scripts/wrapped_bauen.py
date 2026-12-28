#!/usr/bin/env python3
"""Baut die Wrapped-Seiten: minx/spieler/index.html (Übersicht) und
minx/spieler/<name>/index.html (Story) aus daten/statistiken.json.

Aufruf (im Repo-Wurzelverzeichnis):  python3 scripts/wrapped_bauen.py
Der Exporter auf dem Server sollte dieses Skript nach jedem Export laufen lassen.
"""
import json, html, os, sys, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATEN = os.path.join(ROOT, 'daten', 'statistiken.json')
VORLAGE = os.path.join(ROOT, 'minx', 'wrapped-vorlage.html')
ZIEL = os.path.join(ROOT, 'minx', 'spieler')

DE = {
    # Blöcke
    'stone': 'Stein', 'netherrack': 'Netherrack', 'sand': 'Sand', 'dirt': 'Erde', 'sandstone': 'Sandstein',
    'magma block': 'Magmablock', 'oak leaves': 'Eichenlaub', 'gravel': 'Kies', 'cobblestone': 'Bruchstein',
    'deepslate': 'Tiefenschiefer', 'oak log': 'Eichenstamm', 'birch log': 'Birkenstamm', 'snow block': 'Schneeblock',
    'grass block': 'Grasblock', 'nether quartz ore': 'Netherquarzerz', 'coal ore': 'Steinkohleerz', 'iron ore': 'Eisenerz',
    # Items
    'paper': 'Papier', 'gold nugget': 'Goldklumpen', 'firework rocket': 'Feuerwerksrakete', 'bone meal': 'Knochenmehl',
    'oak planks': 'Eichenbretter', 'iron ingot': 'Eisenbarren', 'cherry planks': 'Kirschbretter', 'dark oak planks': 'Schwarzeichenbretter',
    'stick': 'Stöcke', 'torch': 'Fackeln', 'bread': 'Brot', 'arrow': 'Pfeile',
    # Mobs
    'warden': 'Warden', 'skeleton': 'Skeleton', 'zombie': 'Zombie', 'creeper': 'Creeper', 'enderman': 'Enderman',
    'spider': 'Spinne', 'piglin': 'Piglin', 'drowned': 'Ertrunkener', 'piglin brute': 'Piglin-Barbar', 'bogged': 'Bogged',
    'ravager': 'Verwüster', 'blaze': 'Lohe', 'witch': 'Hexe', 'chicken': 'Huhn', 'cow': 'Kuh', 'sheep': 'Schaf',
}
DIST = {'fuss': 'zu Fuß', 'elytra': 'Elytra', 'schwimmen': 'Schwimmen', 'boot': 'Boot', 'minecart': 'Minecart', 'pferd': 'Pferd & Co.'}


def de(name):
    return DE.get(name, name.replace('_', ' ').capitalize())


def e(s):
    return html.escape(str(s), quote=True)


def zahl(wert, dec=0, einheit=''):
    return ('<div class="zahl"><b data-wert="%s" data-dec="%d">0</b>%s</div>'
            % (('%g' % wert), dec, ('<em>%s</em>' % einheit) if einheit else ''))


def balken(paar, dec=0):
    if not paar:
        return ''
    max_ = max(v for _, v in paar) or 1
    zeilen = ''.join(
        '<div class="zeile"><span class="n">%s</span><span class="w">%s</span>'
        '<span class="t"><i data-w="%.1f"></i></span></div>'
        % (e(n), f1(v) if dec else fi(v), max(3, 100 * v / max_))
        for n, v in paar)
    return '<div class="balken">%s</div>' % zeilen


def f1(v):
    return format(v, ',.1f').replace(',', 'X').replace('.', ',').replace('X', '.')


def fi(v):
    return format(int(round(v)), ',d').replace(',', '.')


def karten_fuer(name, st, stand):
    h = st.get('playtime_h') or 0
    dist = sorted((DIST.get(k, k.capitalize()), v) for k, v in (st.get('distanz') or {}).items() if v > 0)
    liebling = dist[-1] if dist else None
    top_crafted = st.get('top_crafted') or []
    kb = st.get('top_killed_by') or []
    k = []
    k.append(
        '<img class="head" src="https://mc-heads.net/avatar/%s/200" alt="">'
        '<div class="label">Minx Wrapped</div>%s<div class="unter">auf dem Server</div>'
        '<div class="detail">%s km gereist &middot; %s Blöcke abgebaut &middot; %s Mobs besiegt</div>'
        % (urllib.parse.quote(name), zahl(h, 1, 'Stunden'), f1(st.get('distance_km', 0)), fi(st.get('mined', 0)), fi(st.get('mob_kills', 0))))
    k.append(
        '<div class="label">Abgebaut</div>%s<div class="unter">Blöcke</div>'
        '<div class="detail">%s pro Stunde</div>%s'
        % (zahl(st.get('mined', 0)), f1(st['mined'] / h) if h else '&ndash;', balken([(de(n), v) for n, v in (st.get('top_mined') or [])[:4]])))
    k.append(
        '<div class="label">Gereist</div>%s<div class="unter">Kilometer</div>'
        '<div class="detail">%s</div>%s'
        % (zahl(st.get('distance_km', 0), 1), ('Am liebsten %s &ndash; %s km' % (liebling[0], f1(liebling[1]))) if liebling else '', balken(dist[::-1][:4], 1)))
    k.append(
        '<div class="label">Besiegt</div>%s<div class="unter">Mobs</div>'
        '<div class="detail">bei %s eigenen Toden</div>%s'
        % (zahl(st.get('mob_kills', 0)), fi(st.get('deaths', 0)), balken([(de(n), v) for n, v in kb[:4]])))
    k.append(
        '<div class="label">Gecraftet</div>%s<div class="unter">Items</div>'
        '<div class="detail">%s</div>%s'
        % (zahl(st.get('crafted', 0)), ('Liebling: %s' % de(top_crafted[0][0])) if top_crafted else '', balken([(de(n), v) for n, v in top_crafted[:4]])))
    spalten = [('Sprünge', st.get('jumps', 0), 0), ('Spieler besiegt', st.get('player_kills', 0), 0),
               ('Fische gefangen', st.get('fish_caught', 0), 0), ('Totems verbraucht', st.get('totems', 0), 0)]
    k.append('<div class="label">Weiter auch</div><div class="spalten">%s</div>' % ''.join(
        '<div class="spalte"><div class="k">%s</div><div class="g"><b data-wert="%d" data-dec="0">0</b>%s</div></div>'
        % (a, int(round(v)), ('<em>%s</em>' % u) if u else '') for a, v, u in spalten))
    k.append(
        '<div class="label">Das war&rsquo;s</div><div class="ende">%s<em>%s h &middot; %s Blöcke &middot; %s km</em></div>'
        '<div class="detail">Stand %s &middot; <a href="/minx/spieler/" style="border-bottom:1px solid #fff">Alle Spieler</a></div>'
        % (e(name), f1(h), fi(st.get('mined', 0)), f1(st.get('distance_km', 0)), e(stand)))
    return k


def main():
    daten = json.load(open(DATEN, encoding='utf-8'))
    vorlage = open(VORLAGE, encoding='utf-8').read()
    stand = daten.get('aktualisiert', '')
    liste = sorted(daten.get('spieler', []), key=lambda p: -(p['stats'].get('playtime_h') or 0))
    zeilen = []
    for i, p in enumerate(liste):
        name, st = p['name'], p['stats']
        karten = karten_fuer(name, st, stand)
        zusammen = '%s Stunden auf dem Minx Server' % f1(st.get('playtime_h') or 0)
        ordner = os.path.join(ZIEL, name)
        os.makedirs(ordner, exist_ok=True)
        seite = (vorlage.replace('__NAME_URL__', urllib.parse.quote(name))
                        .replace('__SUMMARY__', e(zusammen))
                        .replace('__DATA__', json.dumps({'name': name, 'karten': [{'html': k} for k in karten]}, ensure_ascii=False))
                        .replace('__NAME__', e(name)))
        open(os.path.join(ordner, 'index.html'), 'w', encoding='utf-8').write(seite)
        zeilen.append('<a class="z" href="/minx/spieler/%s/"><span class="r">%s</span><img src="%s" alt="" loading="lazy">'
                      '<span class="n">%s</span><span class="w">%s<small>Stunden</small></span><span class="pfeil">&rarr;</span></a>'
                      % (urllib.parse.quote(name), '%02d' % (i + 1), 'https://mc-heads.net/avatar/%s/96' % urllib.parse.quote(name),
                         e(name), f1(st.get('playtime_h') or 0)))
    uebersicht = UEBERSICHT.replace('__STAND__', e(stand)).replace('__ZEILEN__', ''.join(zeilen))
    os.makedirs(ZIEL, exist_ok=True)
    open(os.path.join(ZIEL, 'index.html'), 'w', encoding='utf-8').write(uebersicht)
    print('Wrapped gebaut: %d Spieler, Stand %s' % (len(liste), stand))


UEBERSICHT = '''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Minx Wrapped – alle Spieler</title>
<meta name="description" content="Wrapped-Stories aller Spieler auf dem Minx Minecraft-Server: Spielzeit, Blöcke, gereiste Kilometer.">
<link rel="canonical" href="https://bobbobinson007.github.io/minx/spieler/">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#000000">
<meta name="robots" content="index, follow">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">
<style>
  :root{--weiss:#fff;--grau:#9a9a9a;--linie:rgba(255,255,255,.18);--sans:"Inter",ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;
    --serif:"Instrument Serif","Times New Roman",Georgia,serif}
  *{box-sizing:border-box;margin:0;padding:0}
  html{background:#000}
  body{background:#000;color:var(--weiss);font-family:var(--sans);-webkit-font-smoothing:antialiashed}
  body{background:#000 center/cover fixed no-repeat}
  body::before{content:"";position:fixed;inset:0;background:rgba(0,0,0,.72)}
  .wrap{position:relative;max-width:1100px;margin:0 auto;padding:40px clamp(20px,5vw,64px) 60px;min-height:100vh;display:flex;flex-direction:column}
  a{color:inherit;text-decoration:none}
  .brand{font-family:var(--serif);font-style:italic;font-size:28px;line-height:1}
  .brand small{font-family:var(--sans);font-style:normal;font-size:12px;color:var(--grau);margin-left:10px;letter-spacing:.06em}
  .kopf{margin:clamp(40px,10vh,110px) 0 48px;display:grid;grid-template-columns:1fr auto;gap:24px;align-items:end}
  h1{font-family:var(--serif);font-weight:400;font-size:clamp(52px,10vw,132px);line-height:.9;letter-spacing:-.02em}
  h1 em{display:block;font-size:.36em;margin-top:18px;color:#e6e6e6}
  .kopf p{color:var(--grau);font-size:15px;max-width:300px}
  .liste{border-top:1px solid var(--weiss)}
  .z{display:grid;grid-template-columns:52px 72px 1fr auto 28px;gap:20px;align-items:center;padding:14px 4px;border-bottom:1px solid var(--linie);transition:background .2s,padding-left .25s}
  .z:hover{background:rgba(255,255,255,.07);padding-left:16px}
  .z .r{color:var(--grau);font-variant-numeric:tabular-nums}
  .z img{width:64px;height:64px;image-rendering:pixelated;filter:grayscale(1);transition:filter .35s}
  .z:hover img{filter:none}
  .z .n{font-size:clamp(20px,2.6vw,30px);font-weight:500;word-break:break-word}
  .z .w{font-family:var(--serif);font-size:clamp(24px,3vw,36px);text-align:right}
  .z .w small{font-family:var(--sans);font-size:12px;color:var(--grau);display:block}
  .z .pfeil{opacity:0;transition:opacity .2s,transform .25s}
  .z:hover .pfeil{opacity:1;transform:translateX(6px)}
  footer{margin-top:auto;padding-top:48px;display:flex;flex-wrap:wrap;gap:12px 26px;justify-content:space-between;font-size:13px;color:var(--grau)}
  footer a:hover{color:#fff}
  @media(max-width:640px){.z{grid-template-columns:48px 1fr auto 24px}.z .r{display:none}}
</style>
</head>
<body style="background-image:url('/galerie/hintergrund/ZickZackBoss_Base.jpg')">
<div class="wrap">
  <a class="brand" href="/minx/">minx<small>Wrapped</small></a>
  <div class="kopf">
    <h1>Wrapped<em>Jeder Spieler, sein Jahr auf minx – als Story mit Musik.</em></h1>
    <p>Zeile anklicken öffnet die Story.<br>Stand __STAND__</p>
  </div>
  <div class="liste">__ZEILEN__</div>
  <footer><span>minx – Vanilla Survival</span><a href="/minx/">&larr; zurück zum Server</a></footer>
</div>
<script src="/audio/ton.js"></script>
</body>
</html>
'''

if __name__ == '__main__':
    main()
