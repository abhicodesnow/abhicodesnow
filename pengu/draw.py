#!/usr/bin/env python3
"""Draws pengu, the pixel penguin of this profile, as an animated SVG, under the real sky of where I live.

  python3 pengu/draw.py OUT_FOLDER     writes pengu.svg

PENGU_PLACE holds "latitude,longitude" and is kept as a secret. Without it, or without an answer, the sky is a plain one.
Only the standard library is needed."""
import json, math, os, random, sys, time, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOME = timezone(timedelta(hours=5, minutes=30))
W, H, GROUND, PX = 176, 50, 44, 5  # the scene in squares, and how big a square is

ART = """......KKKKKK......
....KKKKKKKKKK....
...KKKHHKKKKKKK...
...KKWWKKKKWWKK...
...KWWWWKKWWWWK...
...KWEEWKKWEEWK...
...KWEEWYYWEEWK...
...KKWWYYYYWWKK...
...KKKWOYYOWKKK...
..KKKKWWOOWWKKKK..
..KKRRRRRRRRRRKK..
.KKKRRRRRRRRRRKKK.
.KKKWWWWWWWRRKKKK.
KKKWWWWWWWWDRWKKKK
KKKWWWWWWWWDRWKKKK
KKKWWWWWWWWWWWWKKK
KK.KWWWWWWWWWWK.KK
...KKWWWWWWWWKK...
..OYYYYK..KYYYYO..
.OYYYYYO..OYYYYYO.""".split()
INK = {k: '#%02x%02x%02x' % v for k, v in {'K': (52, 56, 70), 'H': (104, 110, 130), 'W': (247, 236, 220), 'E': (24, 24, 32), 'Y': (255, 190, 70), 'O': (232, 142, 40), 'R': (226, 54, 48), 'D': (168, 32, 32), 'T': (120, 190, 255), 'B': (58, 150, 168), 'G': (255, 208, 84)}.items()}
EYES = {'shut': 'KWWWWKKWWWWK KWWWWKKWWWWK KEEEEYYEEEEK', 'happy': 'KWWWWKKWWWWK KWEEWKKWEEWK KEWWEYYEWWEK'}
HATS = {'headphones': (-2, '.....RRRRRRRR..... ....RR......RR.... ...RR........RR... ..RR..........RR.. ..R............R.. .RD............DR. .RD............DR. .RD............DR. .RD............DR. ..R............R..')}
WING = {1: [(16, 11), (17, 11), (18, 11), (16, 12), (17, 12), (18, 12), (19, 12)], 2: [(16, 10), (16, 9), (17, 9), (16, 8), (17, 8), (18, 8), (17, 7), (18, 7), (18, 6), (19, 6), (19, 5)]}
CLOUDS = ['.......CCCCC............ .....CCCCCCCCC..CCCC.... ..CCCCCCCCCCCCCCCCCCCC.. CCCCCCCCCCCCCCCCCCCCCCCC .CCCCCCCCCCCCCCCCCCCCCC.'.split(), '....CCCC...... ..CCCCCCCCCC.. CCCCCCCCCCCCCC .CCCCCCCCCCCC.'.split()]
UMBRELLA = '.............WW............. .........RRRRRRRRRR......... ......RRRRRWWWWWWRRRRR...... ....RRRRRRWWWWWWWWRRRRRR.... ..RRRRRRRRWWWWWWWWRRRRRRRR.. .RRRRRRRRWWWWWWWWWWRRRRRRRR. RRRR.RRRRWWWW.WWWWWRRRR.RRRR RR.....RR..W...W..RR.....RR.'.split()
CODES = {0: ('clear', 0, 'clear sky'), 1: ('clear', 0, 'mostly clear'), 2: ('clouds', 0, 'some clouds'), 3: ('clouds', 0, 'cloudy'), 45: ('fog', 0, 'foggy'), 48: ('fog', 0, 'freezing fog'), 51: ('rain', 0.3, 'light drizzle'), 53: ('rain', 0.4, 'drizzle'), 55: ('rain', 0.6, 'heavy drizzle'), 56: ('rain', 0.3, 'icy drizzle'), 57: ('rain', 0.6, 'icy drizzle'), 61: ('rain', 0.5, 'light rain'), 63: ('rain', 1, 'rain'), 65: ('rain', 2, 'heavy rain'), 66: ('rain', 0.5, 'icy rain'), 67: ('rain', 1.5, 'icy rain'), 71: ('snow', 0.6, 'light snow'), 73: ('snow', 1, 'snow'), 75: ('snow', 2, 'heavy snow'), 77: ('snow', 0.6, 'snow grains'), 80: ('rain', 0.7, 'light showers'), 81: ('rain', 1.2, 'showers'), 82: ('rain', 2, 'violent showers'), 85: ('snow', 1, 'snow showers'), 86: ('snow', 2, 'heavy snow showers'), 95: ('storm', 1.5, 'thunderstorm'), 96: ('storm', 1.5, 'storm with hail'), 99: ('storm', 2, 'storm with hail')}  # the weather service's numbers: (kind, how much, words)

# ---- the sky ----
def weather():
    lat, lon = (round(float(x), 1) for x in os.environ['PENGU_PLACE'].split(','))
    url = f'https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,weather_code,cloud_cover,wind_speed_10m&daily=sunrise,sunset&timezone=auto&timeformat=unixtime&forecast_days=1'
    with urllib.request.urlopen(url, timeout=25) as answer: r = json.load(answer)
    c = r['current']
    kind, much, words = CODES.get(c['weather_code'], ('clouds', 0, 'cloudy')); return dict(kind=kind, much=much, words=words, warm=c['temperature_2m'], cover=c['cloud_cover'] / 100, wind=c['wind_speed_10m'], up=r['daily']['sunrise'][0], down=r['daily']['sunset'][0])

def plain_sky():
    morning = datetime.now(HOME).replace(hour=6, minute=30, second=0).timestamp()
    return dict(kind='clear', much=0, words='', warm=None, cover=.2, wind=5, up=morning, down=morning + 11 * 3600)

# ---- the picture ----
def blend(a, b, k): return '#' + ''.join(f'{round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k):02x}' for i in (1, 3, 5))

def squares(cells):
    """{(x, y): colour} as few paths: one for each colour, neighbours in a row joined."""
    runs = {}
    for (x, y), c in sorted(cells.items(), key=lambda i: (i[0][1], i[0][0])):
        row = runs.setdefault(c, [])
        if row and row[-1][1] == y and row[-1][0] + row[-1][2] == x: row[-1][2] += 1
        else: row.append([x, y, 1])
    return ''.join(f'<path fill="{c}" d="{"".join(f"M{x} {y}h{n}v1h-{n}z" for x, y, n in row)}"/>' for c, row in runs.items())

def picture(rows, colours): return {(x, y): colours[c] for y, r in enumerate(rows) for x, c in enumerate(r) if c != '.'}

def pose(eyes='open', wings=(0, 0), hat=None, umbrella=False):
    art = [list(r) for r in ART]
    if eyes in EYES:
        for y, r in enumerate(EYES[eyes].split()): art[4 + y][3:15] = r
    p = {(x, y): c for y, r in enumerate(art) for x, c in enumerate(r) if c != '.'}
    for side, up in enumerate(wings):
        if up:
            p = {(x, y): c for (x, y), c in p.items() if not (9 <= y <= 16 and (x > 15 if side else x < 2))}
            p.update({(x if side else 17 - x, y): 'K' for x, y in WING[up]})
    if hat in HATS: top, rows = HATS[hat]; p.update({(x, top + y): c for y, r in enumerate(rows.split()) for x, c in enumerate(r) if c != '.'})
    if umbrella: p.update({(18, y): 'O' for y in range(-6, 13)}); p.update({(x - 1, y - 13): c for y, r in enumerate(UMBRELLA) for x, c in enumerate(r) if c != '.'})
    return {k: INK[c] for k, c in p.items()}

def draw(sky, now=None):
    now = now or time.time(); rnd = random.Random(7); hour = datetime.fromtimestamp(now, HOME).hour; hat = 'headphones'
    night = not sky['up'] <= now < sky['down']; wet = sky['kind'] in ('rain', 'storm'); asleep = 1 <= hour < 6; grey = min(.9, sky['cover'] * .75 + .3 * wet); glow = max(0, 1 - min(abs(now - sky['up']), abs(now - sky['down'])) / 4500) * (1 - sky['cover'] * .6) * (not wet)
    top, low = ('#0b1026', '#27305a') if night else ('#264a80', '#86b2d6'); top, low = (blend(c, '#1a1d28' if night else '#5c606c', grey) for c in (top, low)); low = blend(low, '#fa8c48', glow); style, body = [], []
    move = lambda name, frames, rule: (style.append(f'@keyframes {name}{{{frames}}}.{name}{{animation:{name} {rule}}}'), name)[1]
    body.append(''.join(f'<rect y="{y}" width="{W}" height="2.1" fill="{blend(top, low, (y / GROUND) ** 1.3)}"/>' for y in range(0, GROUND, 2)))
    if night:
        for part, (a, b) in enumerate(((1, .35), (.3, 1))):  # two groups of stars take turns
            stars = {(rnd.randrange(W), rnd.randrange(30)): '#faeecd' if rnd.random() < .3 else '#a9aec8' for _ in range(int(26 * (1 - sky['cover'] * .8)))}
            body.append(f'<g class="{move(f"star{part}", f"50%{{opacity:{b}}}", "5s ease-in-out infinite")}" opacity="{a}">{squares(stars)}</g>')
    if not wet:
        k = ((now - sky['down']) % 86400 / (86400 - sky['down'] + sky['up'])) if night else (now - sky['up']) / (sky['down'] - sky['up']); cx, cy = int(W * (.36 + .56 * k)), int(28 - 19 * math.sin(math.pi * min(1, max(0, k))))
        body.append(squares({(cx + x, cy + y): '#faeecd' if night else '#ffc25c' for x in range(-5, 6) for y in range(-5, 6) if x * x + y * y <= 26 and not (night and (x + 3) ** 2 + (y + 1.5) ** 2 <= 21)}))
    n = round(sky['cover'] * 7) + 2 * wet
    for i in range(n):
        rows = CLOUDS[i % 2]; white = '#565262' if wet or night else blend('#ffffff', '#9a9aa6', grey); cells = {(x, y): blend(white, '#000000', .2) if y == len(rows) - 1 else white for (x, y) in picture(rows, {'C': white})}; long = 170 - 12 * (i % 4) - min(60, sky['wind']); begin = (i * 53 + 17) % (W + 30) / (W + 30)
        body.append(f'<g class="cloud" style="transform:translateX({(W + 30) * begin - 26:.0f}px);animation-duration:{long:.0f}s;animation-delay:-{long * begin:.0f}s"><g transform="translate(0 {1 + i * 5 % 13})">{squares(cells)}</g></g>')
    if n: style.append(f'@keyframes cloud{{from{{transform:translateX(-26px)}}to{{transform:translateX({W + 4}px)}}}}.cloud{{animation:cloud 150s linear infinite}}')
    land = {}
    for x in range(W):
        for y in range(int(GROUND - 9 - 4 * math.sin(x / 21 + 1) - 2 * math.sin(x / 8)), GROUND + 1): land[x, y] = '#3a3148' if night else '#5b4d63'
    hills = squares(land); body.append(hills)
    if sky['kind'] == 'storm':
        x, bolt = 118, {}
        for y in range(8, GROUND - 5): x += round(math.sin(y * 1.7 + 2) * 1.2); bolt[x, y] = bolt[x + 1, y] = '#fff6be'
        body.append(f'<g class="{move("bolt", "0%,91%,93%,95%,100%{opacity:0}92%,94%{opacity:1}", "7s step-end infinite")}" opacity="0"><rect width="{W}" height="{GROUND}" fill="#fff" opacity=".18"/>{squares(bolt)}</g>')
    snow = {(x, y): '#eef0f8' if y < GROUND + 2 + round(math.sin(x / 13) * .8) else '#c4ccde' for x in range(W) for y in range(GROUND + round(math.sin(x / 13) * .6), H)}
    body.append(squares({k: blend(c, '#1c2444', .35) for k, c in snow.items()} if night else snow))
    def bank(i, y, high):
        half = 26 + i * 17 % 22; cells = {(x, yy): blend('#8a8692', '#c9c6d0', i % 3 / 3) for yy in range(-high, high + 1) for x in range(-int(half * math.sqrt(1 - (yy / (high + 1)) ** 2) + 3 * math.sin(yy * 2.1 + i)), int(half * math.sqrt(1 - (yy / (high + 1)) ** 2)))}
        body.append(f'<g transform="translate({i * 47 % W} {y})" opacity=".8"><g class="fog" style="animation-delay:-{i * 7}s">{squares(cells)}</g></g>')
    if sky['kind'] == 'fog':
        style.append('@keyframes fog{50%{transform:translateX(26px)}}.fog{animation:fog 40s ease-in-out infinite}')
        for i in range(7): bank(i, GROUND - 6 - i * 11 % 24, 1 + i % 3)

    left, base = 22, GROUND - 18
    if asleep: poses = [(pose('shut', (0, 1 if wet else 0), hat, wet), None)]
    else:
        still = (0, 1 if wet else 0); other = lambda up: (up, 1) if wet else (0, up)  # it waves with the wing that doesn't hold the umbrella
        # out of 8 seconds: standing, a blink, waving
        poses = [(pose('open', still, hat, wet), '0%{opacity:1}38%{opacity:0}40%{opacity:1}60%{opacity:0}'), (pose('shut', still, hat, wet), '0%{opacity:0}38%{opacity:1}40%{opacity:0}'),
                 (pose('happy', other(2), hat, wet), '0%{opacity:0}60%{opacity:1}65%{opacity:0}70%{opacity:1}75%{opacity:0}80%{opacity:1}85%{opacity:0}90%{opacity:1}95%{opacity:0}'), (pose('happy', other(1), hat, wet), '0%{opacity:0}65%{opacity:1}70%{opacity:0}75%{opacity:1}80%{opacity:0}85%{opacity:1}90%{opacity:0}95%{opacity:1}')]
    body.append(squares({(left + x, GROUND + 2): '#a9b2cb' for x in range(1, 17)}))
    for i, (cells, frames) in enumerate(poses): body.append(f'<g transform="translate({left} {base})"' + (f' class="{move(f"pose{i}", frames, "8s step-end infinite")}" opacity="{int(i == 0)}"' if frames else '') + f'>{squares(cells)}</g>')
    if sky['kind'] == 'fog': bank(3, GROUND - 1, 3)
    if wet or sky['kind'] == 'snow':
        for part in range(2):  # each layer is drawn twice, one above the other, so that it falls without an end
            drops = {}
            for _ in range(round((46 if wet else 34) * sky['much'])):
                x, y = rnd.randrange(W), rnd.randrange(GROUND)
                if wet and left - 5 < x < left + 28: continue
                for a in range(2 if wet else 1): drops[x, y + a] = '#7fa6e0' if wet else '#f4f6ff'
            fall = (.75 if wet else 6) + part * (.25 if wet else 3); body.append(f'<g class="{move(f"fall{part}", f"from{{transform:translateY(-{GROUND}px)}}to{{transform:translateY(0)}}", f"{fall}s linear infinite")}">{squares(drops)}{squares({(x, y + GROUND): c for (x, y), c in drops.items()})}</g>')
        body.append(squares({k: (blend(c, '#1c2444', .35) if night else c) for k, c in snow.items() if k[1] > GROUND + 1}))
    words = 'zzz… it’s late here' if asleep else 'Hello, world!'; bx, by = (left + (31 if wet else 24)) * PX, (base + 1) * PX; wide = 26 + len(words) * 10.2
    outside = f'{sky["warm"]:.0f}°C, {sky["words"]}' if sky['warm'] is not None else ''; full, high = W * PX, H * PX
    title = f'pengu, a pixel penguin, {"asleep" if asleep else "waving"} in the snow' + (f'. Outside: {outside}' if outside else '')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {full} {high}" width="{full}" height="{high}" role="img" aria-labelledby="t"><title id="t">{title}</title>
<style>text{{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace}}.sky{{font-size:16px;font-weight:700}}.say{{font-size:17px;font-weight:700;fill:#1c1f2a}}{"".join(style)}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<clipPath id="card"><rect width="{full}" height="{high}" rx="14"/></clipPath><clipPath id="scene"><rect width="{W}" height="{H}"/></clipPath>
<g clip-path="url(#card)"><rect width="{full}" height="{high}" fill="#151821"/><g transform="scale({PX})" clip-path="url(#scene)" shape-rendering="crispEdges">{"".join(body)}</g>
<path d="M{bx + 8} {by}h{wide - 16:.0f}v5h5v5h3v22h-3v5h-5v5h-{wide - 16:.0f}v-5h-5v-5h-3v-5h-10v-5h5v-5h5v-7h3v-5h5z" fill="#f7ecdc"/><text x="{bx + 13}" y="{by + 27}" class="say">{words}</text>
{f'<text x="{full - 18}" y="28" text-anchor="end" class="sky" fill="#fff" stroke="#151821" stroke-width="3" paint-order="stroke">{outside}</text>' if outside else ''}</g></svg>
'''

def main():
    try: sky = weather()
    except Exception as e: sky = plain_sky(); print(f'::warning::no weather ({type(e).__name__}): drawing a plain sky')  # never the address: it holds the place
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); (out / 'pengu.svg').write_text(draw(sky), encoding='utf-8')

if __name__ == '__main__': main()
