"""Generates the figures of this write-up with the Python standard library only.
usage: python make_assets.py
Writes banner.svg, prints-1200.svg, log-anatomy.svg, three-doors.svg, clock.svg, trail.svg.
The log lines are the ones visible in the screenshots. Field numbers, regex captures, the time differences, the grid size
and the converted timestamp are computed here and checked with assert against the values written in the write-up.
Palette: a light snowfield (frost white and ice blue) with spruce green, boot red and lantern amber."""
import datetime
import html
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SANS = "'Segoe UI','Helvetica Neue',Arial,sans-serif"
MONO = "Consolas,'SFMono-Regular','Courier New',monospace"
SN1, SN2 = '#f7fbff', '#d6e6f4'
INK, MUTE, DIM = '#10263a', '#4b6479', '#8aa0b3'
ICE, SPRUCE, RED, AMBER = '#3b8fd9', '#1e7a5a', '#d6453d', '#e8962a'
CARD, NAVY, PALE, LINE = '#ffffff', '#0f2538', '#e8f1f9', '#b9cde0'
TRACK = '#7da5c8'
MK = {ICE: 'ic', SPRUCE: 'sp', RED: 'rd', AMBER: 'am', MUTE: 'mu'}

# ---- the log lines as they appear in the screenshots
L1 = '2026-07-28T10:24:36.798886+00:00 cort-srv sshd[1059]: Failed password for invalid user it-admin from 192.168.130.54 port 49902 ssh2'
L2 = '2026-07-28T10:24:36.837897+00:00 cort-srv sshd[1062]: Failed password for invalid user it-admin from 192.168.130.54 port 49910 ssh2'
L3 = '2026-07-28T10:24:36.841178+00:00 cort-srv sshd[1061]: Failed password for invalid user it-admin from 192.168.130.54 port 49903 ssh2'
ACC = '2026-07-28T10:27:29.630578+00:00 cort-srv sshd[2036]: Accepted password for it-support from 192.168.130.54 port 50260 ssh2'
REAL_FORM = 'x Failed password for it-support from 1.2.3.4 port 1 ssh2'      # only used to test the second grep pass


def ts(line):
    return datetime.datetime.fromisoformat(line.split(' ')[0])


# ---- checks against the write-up
assert 40 * 30 == 1200
F = L1.split(' ')
NF = len(F)
assert NF == 14
assert (F[NF - 1], F[NF - 3]) == ('ssh2', 'port')                        # awk '{print $NF, $(NF-2)}' printed "ssh2 port"
assert F[NF - 4] == '192.168.130.54'                                     # the address is $(NF-3), field 11
assert re.search(r'(?<=from )[0-9.]+', L1).group(0) == '192.168.130.54'
USER_RE = r'(?<=for )(?:invalid user )?([a-zA-Z0-9_-]+)(?= from)'
assert re.search(USER_RE, L1).group(1) == 'it-admin'
assert re.search(USER_RE, REAL_FORM).group(1) == 'it-support'
assert 'invalid user' in L1 and 'invalid user' not in REAL_FORM          # grep -v keeps only the real account
assert re.search(r'(?<=for )[a-zA-Z0-9_-]+(?= from)', REAL_FORM).group(0) == 'it-support'
TOTAL = (ts(ACC) - ts(L1)).total_seconds()
assert round(TOTAL, 6) == 172.831692
BURST2 = round((ts(L2) - ts(L1)).total_seconds() * 1000, 3)
BURST3 = round((ts(L3) - ts(L1)).total_seconds() * 1000, 3)
assert (BURST2, BURST3) == (39.011, 42.292)
PIDS = [int(re.search(r'sshd\[(\d+)\]', x).group(1)) for x in (L1, L2, L3)]
PORTS = [int(re.search(r'port (\d+)', x).group(1)) for x in (L1, L2, L3)]
assert PIDS == [1059, 1062, 1061] and PIDS != sorted(PIDS)               # logged out of pid order: connections in parallel
assert PORTS == [49902, 49910, 49903]
ANSWER_TS = ts(ACC).strftime('%Y-%m-%d %H:%M:%S')
assert ANSWER_TS == '2026-07-28 10:27:29'
MINS, SECS = divmod(TOTAL, 60)


def esc(s):
    return html.escape(str(s), quote=False)


def T(x, y, s, size=14, fill=INK, weight='normal', anchor='start', fam=SANS, op=1):
    return ('<text x="%.1f" y="%.1f" font-family="%s" font-size="%s" font-weight="%s" fill="%s" fill-opacity="%s" '
            'text-anchor="%s">%s</text>') % (x, y, fam, size, weight, fill, op, anchor, esc(s))


def M(x, y, s, size=12, fill=INK, weight='normal', anchor='start', op=1):
    return T(x, y, s, size, fill, weight, anchor, MONO, op)


def R(x, y, w, h, fill='none', stroke=None, sw=1.2, rx=10, op=1, extra=''):
    st = ' stroke="%s" stroke-width="%s"' % (stroke, sw) if stroke else ''
    return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s" fill-opacity="%s"%s %s/>' % (x, y, w, h, rx, fill, op, st, extra)


def L(x1, y1, x2, y2, stroke, sw=1.5, dash=None, op=1, extra=''):
    d = ' stroke-dasharray="%s"' % dash if dash else ''
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s" stroke-opacity="%s"%s stroke-linecap="round" %s/>' % (x1, y1, x2, y2, stroke, sw, op, d, extra)


def P(d, fill='none', stroke=None, sw=1.5, op=1, extra=''):
    st = ' stroke="%s" stroke-width="%s"' % (stroke, sw) if stroke else ''
    return '<path d="%s" fill="%s" fill-opacity="%s"%s stroke-linecap="round" stroke-linejoin="round" %s/>' % (d, fill, op, st, extra)


def C(cx, cy, r, fill='none', stroke=None, sw=1.2, op=1):
    st = ' stroke="%s" stroke-width="%s"' % (stroke, sw) if stroke else ''
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity="%s"%s/>' % (cx, cy, r, fill, op, st)


def pill(x, y, w, h, label, color, tc='#ffffff', size=12):
    return R(x, y, w, h, color, None, 0, h / 2) + M(x + w / 2, y + h / 2 + size * 0.36, label, size, tc, 'bold', 'middle')


def mark(i, color):
    return ('<marker id="%s" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker>') % (i, color)


PRINT_DEF = ('<g id="pr"><path d="M -6.5,-15 C -8,-9 -7,-1 -4.2,3 C -2.5,5.4 2.5,5.4 4.2,3 C 7,-1 8,-9 6.5,-15 C 4.5,-19.5 -4.5,-19.5 -6.5,-15 Z"/>'
             '<path d="M -3.8,8.5 C -4.6,12.5 -2.8,16 0,16 C 2.8,16 4.6,12.5 3.8,8.5 C 2.8,6.8 -2.8,6.8 -3.8,8.5 Z"/></g>')


def boot(cx, cy, scale=1.0, rot=0, fill=TRACK, op=1, flip=False):
    sx = -scale if flip else scale
    return '<use href="#pr" transform="translate(%.1f %.1f) rotate(%.1f) scale(%.3f %.3f)" fill="%s" fill-opacity="%s"/>' % (cx, cy, rot, sx, scale, fill, op)


def svg(w, h, body, title):
    marks = '\n'.join(mark(MK[c], c) for c in MK)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">\n'
            '<defs>\n<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>\n'
            '<radialGradient id="glow"><stop offset="0" stop-color="%s" stop-opacity="0.75"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>\n'
            '<pattern id="dots" width="30" height="30" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.3" fill="#8fb3d1" fill-opacity="0.35"/></pattern>\n'
            '<clipPath id="all"><rect width="%d" height="%d" rx="18"/></clipPath>\n%s\n%s\n</defs>\n'
            '<g clip-path="url(#all)">\n<rect width="%d" height="%d" fill="url(#bg)"/><rect width="%d" height="%d" fill="url(#dots)"/>\n%s\n</g>\n</svg>\n') % (
        w, h, w, h, esc(title), SN1, SN2, AMBER, AMBER, w, h, marks, PRINT_DEF, w, h, w, h, body)


def save(name, w, h, body, title):
    with open(os.path.join(HERE, name), 'w', encoding='utf-8', newline='\n') as f:
        f.write(svg(w, h, ''.join(body) if isinstance(body, list) else body, title))


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
    y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
    dx = 3 * u * u * (p1[0] - p0[0]) + 6 * u * t * (p2[0] - p1[0]) + 3 * t * t * (p3[0] - p2[0])
    dy = 3 * u * u * (p1[1] - p0[1]) + 6 * u * t * (p2[1] - p1[1]) + 3 * t * t * (p3[1] - p2[1])
    return x, y, math.degrees(math.atan2(dy, dx)) + 90


# ================================================================ banner: a trail to the cabin
def banner():
    W, H = 1200, 440
    b = []
    # far mountains and snow ground
    b.append(P('M 520,300 L 640,200 L 720,262 L 830,150 L 960,262 L 1060,196 L 1200,290 L 1200,440 L 520,440 Z', '#c4d9ec', None, 0))
    b.append(P('M 520,330 L 600,276 L 700,320 L 800,262 L 900,318 L 1010,268 L 1120,322 L 1200,296 L 1200,440 L 520,440 Z', '#dbe9f5', None, 0))
    b.append(P('M 500,440 L 500,352 C 700,318 880,350 1200,330 L 1200,440 Z', '#ffffff', None, 0))
    b.append(P('M 500,352 C 700,318 880,350 1200,330', 'none', LINE, 2))
    # pines
    for (x, y, s) in ((640, 372, 1.15), (700, 392, 0.8), (1090, 352, 1.1), (1148, 376, 0.85), (1040, 392, 0.7)):
        b.append(R(x - 3 * s, y, 6 * s, 14 * s, '#5b4636', None, 0, 1))
        for k in range(3):
            w = (30 - k * 7) * s
            yy = y - k * 17 * s
            b.append(P('M %.1f,%.1f L %.1f,%.1f L %.1f,%.1f Z' % (x - w, yy + 4, x, yy - 20 * s, x + w, yy + 4), SPRUCE, None, 0))
            b.append(P('M %.1f,%.1f L %.1f,%.1f L %.1f,%.1f Z' % (x - w * 0.55, yy - 8 * s, x, yy - 20 * s, x + w * 0.55, yy - 8 * s), '#ffffff', None, 0, 0.9))
    # the cabin (the server)
    cx, cy = 900, 345
    b.append(C(cx + 10, cy - 24, 80, 'url(#glow)', None, 0, 0.55))
    b.append(P('M %d,%d L %d,%d L %d,%d L %d,%d Z' % (cx + 56, cy - 58, cx + 92, cy - 70, cx + 92, cy + 2, cx + 56, cy + 12), '#5c3b26', None, 0))
    b.append(R(cx - 56, cy - 58, 112, 70, '#8a5a3c', None, 0, 2))
    for k in range(1, 7):
        b.append(L(cx - 56, cy - 58 + k * 10, cx + 56, cy - 58 + k * 10, '#6e452c', 1.2, None, 0.7))
    b.append(P('M %d,%d L %d,%d L %d,%d L %d,%d Z' % (cx - 70, cy - 58, cx, cy - 106, cx + 70, cy - 58, cx + 62, cy - 52), '#2b4257', None, 0))
    b.append(P('M %d,%d L %d,%d L %d,%d L %d,%d Z' % (cx + 70, cy - 58, cx, cy - 106, cx + 12, cy - 112, cx + 92, cy - 70), '#1f3346', None, 0))
    b.append(P('M %d,%d L %d,%d L %d,%d Z' % (cx - 70, cy - 58, cx, cy - 106, cx + 70, cy - 58), '#ffffff', None, 0, 0.85))
    b.append(R(cx + 28, cy - 118, 14, 30, '#6e452c', None, 0, 1))
    b.append(R(cx + 24, cy - 122, 22, 7, '#ffffff', None, 0, 3))
    b.append(R(cx - 40, cy - 40, 32, 28, '#ffd68a', None, 0, 2))
    b.append(L(cx - 24, cy - 40, cx - 24, cy - 12, '#6e452c', 2)); b.append(L(cx - 40, cy - 26, cx - 8, cy - 26, '#6e452c', 2))
    b.append(R(cx + 8, cy - 42, 26, 54, '#4a2f1d', None, 0, 2))
    b.append(C(cx + 28, cy - 14, 2.2, AMBER))
    b.append(R(cx - 58, cy + 12, 150, 8, '#ffffff', None, 0, 4))
    for i in range(3):
        b.append('<circle cx="%d" cy="%d" r="%d" fill="#ffffff" fill-opacity="0.7"><animate attributeName="cy" values="%d;%d" dur="%ss" repeatCount="indefinite"/>'
                 '<animate attributeName="fill-opacity" values="0.7;0" dur="%ss" repeatCount="indefinite"/></circle>' % (cx + 35 + i * 6, cy - 130, 6 + i * 2, cy - 128, cy - 190, 3 + i, 3 + i))
    # the trail of prints
    p0, p1, p2, p3 = (560, 424), (690, 330), (760, 430), (cx + 22, cy + 28)
    n = 17
    for i in range(n):
        t = i / (n - 1)
        x, y, rot = bez(p0, p1, p2, p3, t)
        off = 8 if i % 2 == 0 else -8
        x += off * math.cos(math.radians(rot)); y += off * math.sin(math.radians(rot))
        last = i == n - 1
        b.append(boot(x, y, 0.62 + 0.28 * t, rot, RED if last else TRACK, 1 if last else 0.45 + 0.5 * t, i % 2 == 0))
    # snow
    for i in range(30):
        x = 500 + (i * 137) % 700
        r = 1.6 + (i % 3) * 0.8
        dur = 7 + (i % 5) * 1.3
        b.append('<circle cx="%d" cy="0" r="%.1f" fill="#ffffff" fill-opacity="0.95"><animateTransform attributeName="transform" type="translate" from="0 -20" to="%d 470" dur="%.1fs" begin="-%.1fs" repeatCount="indefinite"/></circle>' % (x, r, -16 - (i % 4) * 6, dur, (i * 0.9) % dur))
    # text
    b.append(T(60, 142, 'FOOTPRINTS', 62, INK, '800'))
    b.append(T(60, 208, 'IN THE SNOW', 62, ICE, '800'))
    b.append(T(62, 252, 'TRYHACKME  /  ADVENT OF CYBER 2026, DAY 16', 13, INK, 'bold'))
    b.append(T(62, 278, 'One IP, three usernames, 1200 failed logins and one that worked', 14.5, MUTE))
    b.append(pill(60, 306, 104, 30, '7 SHOTS', ICE, '#ffffff', 12))
    b.append(pill(174, 306, 138, 30, '1200 FAILURES', RED, '#ffffff', 12))
    b.append(pill(322, 306, 96, 30, '1 REAL USER', SPRUCE, '#ffffff', 12))
    b.append(M(62, 412, 'exploitcartel', 13, DIM, 'bold'))
    save('banner.svg', W, H, b, 'A trail of boot prints across snow that ends at a cabin with a lit window, the last print in red')


# ================================================================ 1200 prints
def prints_1200():
    W, H = 1000, 610
    b = [T(40, 50, '1200 FAILURES, ONE SOURCE', 22, INK, '800'),
         T(40, 74, 'each boot print below is one Failed password line in /var/log/auth.log.1', 13, MUTE)]
    b.append(R(30, 94, 584, 472, CARD, LINE, 1.6, 14))
    cols, rows = 40, 30
    for r in range(rows):
        for c in range(cols):
            x = 54 + c * 14.0
            y = 118 + r * 15.0
            b.append(boot(x, y, 0.42, (-7 if (r + c) % 2 else 7), TRACK, 0.85, c % 2 == 1))
    b.append(M(322, 586, '40 x 30 = %d prints' % (cols * rows), 12, MUTE, 'normal', 'middle'))
    stats = [('1200', 'Failed password lines', 'grep ... | wc -l', RED),
             ('1', 'source IP address', '192.168.130.54', ICE),
             ('3', 'usernames tried', 'it-admin  it-backup  it-support', AMBER),
             ('1', 'account that exists', 'it-support', SPRUCE)]
    for i, (big, lab, sub, col) in enumerate(stats):
        y = 94 + i * 88
        b.append(R(640, y, 320, 76, CARD, col, 2, 12))
        b.append(T(660, y + 50, big, 40, col, '800'))
        b.append(T(660 + 18 + len(big) * 25, y + 30, lab, 14, INK, 'bold'))
        b.append(M(660 + 18 + len(big) * 25, y + 52, sub, 10.5, MUTE))
    b.append(R(640, 456, 320, 110, '#fdf0ef', RED, 2, 12))
    b.append(boot(672, 506, 1.1, 8, RED))
    b.append(T(700, 490, 'and one different line', 14, INK, 'bold'))
    b.append(M(700, 512, 'Accepted password for it-support', 10.5, RED, 'bold'))
    b.append(M(700, 532, 'first one at ' + ANSWER_TS, 10.5, MUTE))
    b.append(M(700, 550, '(shown in Figure 10)', 10.5, MUTE))
    save('prints-1200.svg', W, H, b, 'A grid of 1200 boot prints, one for every failed password line, with the counts of IP addresses, usernames and real accounts')


# ================================================================ the anatomy of one line
def log_anatomy():
    W, H = 1000, 660
    b = [T(40, 50, 'ONE LOG LINE, THREE WAYS TO CUT IT', 22, INK, '800'),
         T(40, 74, 'the first line of grep "Failed password" ... | head -n 3, split into the fields that awk sees', 13, MUTE)]
    cw = 7.5
    pos = {}

    def row(fields, y, x0, tint):
        x = x0
        for num, txt in fields:
            w = len(txt) * cw + 16
            col = PALE
            stroke = LINE
            if num == 9:
                col, stroke = '#fff3dd', AMBER
            if num == 11:
                col, stroke = '#e3f4ec', SPRUCE
            if num in (12, 14):
                col, stroke = '#fdeceb', RED
            if num in (7, 8):
                col, stroke = '#e4f0fb', ICE
            b.append(R(x, y, w, 34, col, stroke, 1.8, 8))
            b.append(M(x + w / 2, y + 22, txt, 12, INK, 'bold', 'middle'))
            b.append(M(x + w / 2, y - 6, '$%d' % num, 10, MUTE, 'bold', 'middle'))
            pos[num] = (x + w / 2, y + 34)
            x += w + 6
        return x

    fa = [(1, F[0]), (2, F[1]), (3, F[2])]
    fb = [(i + 1, F[i]) for i in range(3, 14)]
    end_a = row(fa, 128, 40, 0)
    row(fb, 220, 40, 0)
    b.append(M(end_a + 8, 128 + 22, '<- timestamp (ISO 8601, UTC), host and process id', 10.5, DIM))
    b.append(M(40, 194, 'what happened, to whom, from where:', 10.5, DIM))
    # panels
    pw, gap, y0, ph = 290, 25, 330, 290
    panels = [
        (40, SPRUCE, 11, 'THE ADDRESS', "grep -oP '(?<=from )[0-9.]+'",
         ['look behind for "from ",', 'then take digits and dots'], re.search(r'(?<=from )[0-9.]+', L1).group(0),
         'awk field $11, which is $(NF-3)'),
        (40 + pw + gap, AMBER, 9, 'THE USERNAME', "(?<=for )(invalid user )?\\K\n[a-zA-Z0-9_-]+(?= from)",
         ['"for " before it, the words "invalid', 'user " optional and dropped by \\K,', 'the name, then " from" after it'], re.search(USER_RE, L1).group(1),
         'awk field $9'),
        (40 + 2 * (pw + gap), RED, 14, 'THE AWK TRY (SHOT 2)', "awk '{print $NF, $(NF-2)}'",
         ['$NF is the last field,', '$(NF-2) is two before it'], '%s %s' % (F[NF - 1], F[NF - 3]),
         'fields $14 and $12: off by one'),
    ]
    for x, col, num, head, cmd, expl, out, foot in panels:
        b.append(R(x, y0, pw, ph, CARD, col, 2, 14))
        b.append(M(x + 14, y0 + 26, head, 11.5, col, 'bold'))
        ly = y0 + 54
        for k, ln in enumerate(cmd.split('\n')):
            b.append(M(x + 14, ly + k * 18, ln, 10.5, INK, 'bold'))
        ly += 18 * len(cmd.split('\n')) + 10
        for k, ln in enumerate(expl):
            b.append(T(x + 14, ly + k * 18, ln, 12, MUTE))
        oy = y0 + ph - 96
        b.append(R(x + 14, oy, pw - 28, 40, NAVY, None, 0, 8))
        b.append(M(x + pw / 2, oy + 25, out, 14, '#ffffff', 'bold', 'middle'))
        b.append(T(x + 14, y0 + ph - 28, foot, 12, col, 'bold'))
        # connector
        px, py = pos[num]
        if num == 14:
            px = (pos[14][0] + pos[12][0]) / 2
        b.append(L(px, py + 2, x + pw / 2, y0 - 2, col, 1.6, '4 4', 0.9))
    b.append(M(500, 640, 'the address is field 11: awk printed ssh2 and port because it counted from the wrong end', 11, MUTE, 'normal', 'middle'))
    save('log-anatomy.svg', W, H, b, 'One failed password log line split into its fields with three ways of cutting it: the address, the username and a wrong awk attempt')


# ================================================================ three doors
def door(x, y, label, kind):
    g = []
    w, h = 170, 230
    wood, dark = ('#9fb2c4', '#7f93a6') if kind == 'closed' else ('#a8683c', '#7a4a29')
    g.append(R(x - 12, y - 12, w + 24, h + 24, '#ffffff', LINE, 2, 6))
    g.append(R(x, y, w, h, wood, None, 0, 3))
    if kind == 'open':
        g.append(R(x, y, w, h, '#fff1c9', None, 0, 3))
        g.append(C(x + w / 2, y + h / 2, 110, 'url(#glow)', None, 0, 0.7))
        g.append(P('M %d,%d L %d,%d L %d,%d L %d,%d Z' % (x, y, x + 62, y + 14, x + 62, y + h - 14, x, y + h), wood, None, 0))
        g.append(C(x + 52, y + 118, 4, '#ffd68a'))
    else:
        for (px, py, pw, ph) in ((x + 18, y + 18, 60, 88), (x + 92, y + 18, 60, 88), (x + 18, y + 124, 60, 88), (x + 92, y + 124, 60, 88)):
            g.append(R(px, py, pw, ph, dark, None, 0, 3, 0.55))
        g.append(C(x + w - 22, y + 118, 5, '#5b6d7e'))
        g.append(P('M %d,%d L %d,%d L %d,%d L %d,%d Z' % (x - 12, y + 70, x + w + 12, y + 28, x + w + 12, y + 50, x - 12, y + 92), '#b78a58', None, 0, 0.0))
    g.append(R(x - 12, y + h + 12, w + 24, 12, '#ffffff', None, 0, 6))
    if kind == 'open':
        g.append(P('M %d,%d L %d,%d L %d,%d L %d,%d Z' % (x + 18, y + h + 24, x + w - 18, y + h + 24, x + w - 4, y + h + 40, x + 4, y + h + 40), AMBER, None, 0, 0.9))
        g.append(M(x + w / 2, y + h + 36, 'WELCOME', 9.5, '#ffffff', 'bold', 'middle'))
    g.append(R(x + 10, y - 50, w - 20, 28, INK, None, 0, 6))
    g.append(M(x + w / 2, y - 31, label, 13, '#ffffff', 'bold', 'middle'))
    return ''.join(g)


def three_doors():
    W, H = 1000, 650
    b = [T(40, 50, 'THREE NAMES, ONE REAL DOOR', 22, INK, '800'),
         T(40, 74, 'sshd writes "invalid user" when the name does not exist on the machine, and that decides which door is worth knocking on', 13, MUTE)]
    xs = [95, 415, 735]
    names = [('it-admin', 'closed'), ('it-backup', 'closed'), ('it-support', 'open')]
    for x, (n, kind) in zip(xs, names):
        b.append(door(x, 150, n, kind))
    for x in xs[:2]:
        b.append('<g transform="rotate(-9 %d 262)">' % (x + 85) + R(x + 8, 244, 154, 38, '#fdeceb', RED, 3, 4) + M(x + 85, 269, 'invalid user', 16, RED, 'bold', 'middle') + '</g>')
    cap = [('Failed password for invalid user it-admin', RED), ('Failed password for invalid user it-backup', RED), ('Failed password for it-support', SPRUCE)]
    for x, (txt, col) in zip(xs, cap):
        lines = txt.split(' for ')
        b.append(M(x + 85, 440, 'Failed password for', 11, col, 'bold', 'middle'))
        b.append(M(x + 85, 458, lines[1], 11, col, 'bold', 'middle'))
    # the two passes
    b.append(T(40, 506, 'HOW THE LIST GETS NARROWED', 14, INK, 'bold'))
    boxes = [(40, 150, 'auth.log.1', '1200 Failed password', ICE), (310, 170, 'pass 1', 'names with -oP and \\K, sort -u', AMBER),
             (605, 110, 'result 1', '3 distinct names', INK), (765, 195, 'pass 2', 'grep -v "invalid user" first', SPRUCE)]
    y = 522
    for x, w, head, sub, col in boxes:
        b.append(R(x, y, w, 70, CARD, col, 2, 10))
        b.append(M(x + 12, y + 24, head, 12, col, 'bold'))
        b.append(M(x + 12, y + 48, sub, 10.5, INK))
    for a, c in ((190, 310), (480, 605), (715, 765)):
        b.append(L(a + 2, y + 35, c - 4, y + 35, MUTE, 2, None, 1, 'marker-end="url(#mu)"'))
    b.append(R(765, 600, 195, 36, '#e3f4ec', SPRUCE, 2, 10))
    b.append(M(862, 623, 'it-support only', 13, SPRUCE, 'bold', 'middle'))
    save('three-doors.svg', W, H, b, 'Three doors labelled with the targeted usernames, two stamped invalid user and one with a lit window, and the two grep passes that narrow the list')


# ================================================================ the clock
def clock():
    W, H = 1000, 640
    b = [T(40, 50, 'HOW LONG THE DOOR HELD', 22, INK, '800'),
         T(40, 74, 'from the first failed line in the file to the first accepted password, on one axis', 13, MUTE)]
    t0 = datetime.datetime.fromisoformat('2026-07-28T10:24:00+00:00')
    x0, x1, ay = 70, 930, 230
    span = 240.0

    def X(dt):
        return x0 + (dt - t0).total_seconds() / span * (x1 - x0)

    xa, xb = X(ts(L1)), X(ts(ACC))
    b.append(R(40, 112, 920, 224, CARD, LINE, 1.6, 14))
    b.append(L(x0, ay, x1, ay, MUTE, 2.4))
    for k in range(0, 241, 30):
        x = x0 + k / span * (x1 - x0)
        b.append(L(x, ay - 6, x, ay + 6, MUTE, 1.6))
        b.append(M(x, ay + 26, '10:2%d:%02d' % (4 + k // 60, k % 60), 10.5, MUTE, 'normal', 'middle'))
    n = 22
    for i in range(n):
        x = xa + 26 + i * (xb - xa - 52) / (n - 1)
        b.append(boot(x, ay - 22, 0.5, 90, TRACK, 0.35 + 0.45 * i / n, i % 2 == 0))
    b.append(L(xa, ay, xa, 150, ICE, 2.4))
    b.append(C(xa, ay, 8, ICE, '#ffffff', 2.5))
    b.append(M(xa + 8, 150, 'first Failed password', 11.5, ICE, 'bold'))
    b.append(M(xa + 8, 168, '10:24:36.798886', 11.5, INK, 'bold'))
    b.append(L(xb, ay, xb, 150, RED, 2.4))
    b.append(C(xb, ay, 8, RED, '#ffffff', 2.5))
    b.append(M(xb - 8, 150, 'first Accepted password', 11.5, RED, 'bold', 'end'))
    b.append(M(xb - 8, 168, '10:27:29.630578', 11.5, INK, 'bold', 'end'))
    b.append(P('M %.1f,%d L %.1f,%d L %.1f,%d L %.1f,%d' % (xa, ay + 40, xa, ay + 52, xb, ay + 52, xb, ay + 40), 'none', INK, 1.8))
    b.append(T((xa + xb) / 2, ay + 74, '%d min %.2f s' % (MINS, SECS), 26, INK, '800', 'middle'))
    b.append(M((xa + xb) / 2, ay + 94, '= %.6f seconds, computed from the two timestamps' % TOTAL, 11, MUTE, 'normal', 'middle'))
    # burst
    b.append(R(40, 342, 440, 266, CARD, ICE, 2, 14))
    b.append(M(56, 368, 'THE FIRST THREE LINES (SHOT 4)', 11.5, ICE, 'bold'))
    heads = [('sshd pid', 60), ('port', 170), ('after the first line', 270)]
    for t, x in heads:
        b.append(M(x, 398, t, 10, DIM, 'bold'))
    rowsd = list(zip(PIDS, PORTS, [0.0, BURST2, BURST3]))
    for i, (pid, port, dt) in enumerate(rowsd):
        y = 410 + i * 40
        b.append(R(52, y, 416, 32, PALE, None, 0, 8))
        b.append(M(60, y + 21, '[%d]' % pid, 13, INK, 'bold'))
        b.append(M(170, y + 21, str(port), 13, INK, 'bold'))
        b.append(M(270, y + 21, '+%.3f ms' % dt, 13, ICE if dt else MUTE, 'bold'))
    b.append(T(56, 548, 'Three lines in %.3f ms, and the pids come out as 1059,' % BURST3, 12.5, INK, 'bold'))
    b.append(T(56, 568, '1062, 1061: several connections were running at', 12.5, INK, 'bold'))
    b.append(T(56, 588, 'once, as a threaded tool such as Hydra does.', 12.5, INK, 'bold'))
    # conversion strip
    b.append(R(500, 342, 460, 266, CARD, RED, 2, 14))
    b.append(M(516, 368, 'FROM LOG LINE TO THE ANSWER FORMAT', 11.5, RED, 'bold'))
    raw = ACC.split(' ')[0]
    date, rest = raw.split('T')
    clock_s, frac_tz = rest[:8], rest[8:]
    frac, tz = frac_tz[:7], frac_tz[7:]
    assert date + ' ' + clock_s == ANSWER_TS and frac == '.630578' and tz == '+00:00'
    segs = [(date, ICE, 'date'), ('T', MUTE, 'space'), (clock_s, SPRUCE, 'time'), (frac, DIM, 'dropped'), (tz, DIM, 'UTC, dropped')]
    x = 520
    cwid = 8.2
    for txt, col, lab in segs:
        w = len(txt) * cwid + 8
        b.append(R(x, 392, w, 30, PALE, col, 1.8, 6))
        b.append(M(x + w / 2, 412, txt, 13, INK, 'bold', 'middle'))
        b.append(M(x + w / 2, 440, lab, 9, col if col != MUTE else MUTE, 'normal', 'middle'))
        x += w + 4
    b.append(L(710, 462, 710, 490, MUTE, 2, None, 1, 'marker-end="url(#mu)"'))
    b.append(R(560, 498, 300, 44, NAVY, None, 0, 10))
    b.append(M(710, 527, ANSWER_TS, 18, '#ffffff', 'bold', 'middle'))
    b.append(T(516, 574, 'YYYY-MM-DD HH:MM:SS, as the question asks', 12, MUTE))
    save('clock.svg', W, H, b, 'A time axis from the first failed login to the first accepted password, the burst of the first three lines and the conversion of the timestamp')


# ================================================================ the trail of answers
def trail():
    W, H = 1000, 800
    b = [T(40, 50, 'THE TRAIL OF ANSWERS', 22, INK, '800'),
         T(40, 74, 'seven answers, one after another, ending at the moment the password was accepted', 13, MUTE)]
    st = [('TASK 2', 'UID of the analyst account', '1002', ICE), ('TASK 3', 'tool used for brute force', 'hydra', ICE),
          ('TASK 4', 'was the server under attack?', 'Yea', ICE), ('TASK 4', 'attacker IP address', '192.168.130.54', AMBER),
          ('TASK 4', 'usernames, alphabetical', 'it-admin, it-backup, it-support', AMBER), ('TASK 4', 'the account that exists', 'it-support', SPRUCE),
          ('TASK 4', 'first accepted login', ANSWER_TS, RED)]
    y0, dy = 140, 96
    pts = []
    for i in range(7):
        pts.append((500 + (-70 if i % 2 == 0 else 70), y0 + i * dy))
    for i in range(6):
        (xa, ya), (xb, yb) = pts[i], pts[i + 1]
        ang = math.degrees(math.atan2(yb - ya, xb - xa)) + 90
        for k in range(1, 5):
            t = k / 5
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
            off = 7 if k % 2 else -7
            x += off * math.cos(math.radians(ang - 90)); y += off * math.sin(math.radians(ang - 90))
            b.append(boot(x, y, 0.7, ang, TRACK, 0.65, k % 2 == 1))
    for i, ((x, y), (task, q, ans, col)) in enumerate(zip(pts, st)):
        b.append(C(x, y, 24, '#ffffff', col, 3))
        b.append(boot(x, y, 0.78, 0, col, 1, i % 2 == 1))
        left = i % 2 == 0
        cx = 40 if left else 600
        b.append(R(cx, y - 36, 360, 72, CARD, col, 2, 12))
        b.append(M(cx + 16, y - 14, task, 10.5, col, 'bold'))
        b.append(T(cx + 16, y + 6, q, 12.5, MUTE))
        b.append(M(cx + 16, y + 26, ans, 14 if len(ans) < 24 else 12.5, INK, 'bold'))
        ex = cx + 360 if left else cx
        b.append(L(ex, y, x + (-26 if left else 26) * -1, y, col, 1.6, '3 4', 0.8))
    b.append(R(40, 760, 920, 1, LINE, None, 0, 0))
    b.append(M(500, 786, 'all seven answers are in the table at the end of the write-up', 11, DIM, 'normal', 'middle'))
    save('trail.svg', W, H, b, 'A zigzag trail of boot prints linking seven answer cards, from the UID of the analyst account to the first accepted login')


if __name__ == '__main__':
    banner()
    prints_1200()
    log_anatomy()
    three_doors()
    clock()
    trail()
    print('ok')
