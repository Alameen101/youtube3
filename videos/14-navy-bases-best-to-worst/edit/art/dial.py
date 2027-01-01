# The face of the ship's barometer (our own drawing): python3 dial.py OUT.svg
import sys, math
def pt(a, r, c=1000): t = math.radians(a - 90); return c + r * math.cos(t), c + r * math.sin(t)
s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2000 2000"><defs><radialGradient id="f"><stop offset="0" stop-color="#f6efdb"/><stop offset=".8" stop-color="#efe5c9"/><stop offset="1" stop-color="#d9c99f"/></radialGradient></defs><circle cx="1000" cy="1000" r="1000" fill="url(#f)"/>']
s.append('<circle cx="1000" cy="1000" r="948" fill="none" stroke="#1c1a16" stroke-width="7"/><circle cx="1000" cy="1000" r="846" fill="none" stroke="#1c1a16" stroke-width="5"/>')
for i in range(0, 121):                                   # 28 to 31 inches, 240 degrees from left below to right below
    a = -150 + i * 2.5; big = i % 40 == 0; mid = i % 20 == 0; five = i % 4 == 0; r0 = 846; r1 = 948 if big else 920 if mid else 900 if five else 874
    (x, y), (u, v) = pt(a, r0), pt(a, r1); s.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{u:.1f}" y2="{v:.1f}" stroke="#1c1a16" stroke-width="{11 if big or mid else 6 if five else 3}"/>')
for k, n in enumerate(('28', '29', '30', '31')): x, y = pt(-150 + k * 100, 760); s.append(f'<text x="{x:.0f}" y="{y + 44:.0f}" font-family="playfair-display" font-weight="700" font-size="124" text-anchor="middle" fill="#1c1a16">{n}</text>')
WORDS = [('STORMY', -124, '#9d1c16'), ('RAIN', -69, '#1c1a16'), ('CHANGE', 0, '#1c1a16'), ('FAIR', 69, '#1c1a16'), ('VERY DRY', 124, '#1c1a16')]
for w, a, c in WORDS:
    low = abs(a) > 100; r = 590; d = 66; (x, y), (u, v) = (pt(a + d, r + 74), pt(a - d, r + 74)) if low else (pt(a - d, r), pt(a + d, r)); i = w.split()[0]
    s.append(f'<path id="p{i}" d="M {x:.1f} {y:.1f} A {r + 74 if low else r} {r + 74 if low else r} 0 0 {0 if low else 1} {u:.1f} {v:.1f}" fill="none"/><text font-family="playfair-display" font-weight="700" font-size="{128 if len(w) < 8 else 116}" letter-spacing="9" fill="{c}" text-anchor="middle"><textPath href="#p{i}" startOffset="50%">{w}</textPath></text>')
s.append('<text x="1000" y="1330" font-family="playfair-display" font-weight="700" font-size="64" letter-spacing="12" text-anchor="middle" fill="#1c1a16">SHIP’S BAROMETER</text>')
star = ' '.join(f'{pt(k * 22.5, (330 if k % 4 == 0 else 190 if k % 2 == 0 else 78))[0]:.0f},{pt(k * 22.5, (330 if k % 4 == 0 else 190 if k % 2 == 0 else 78))[1]:.0f}' for k in range(16))
s.append(f'<polygon points="{star}" fill="#1b3350" opacity=".16"/></svg>'); open(sys.argv[1], 'w').write(''.join(s))
