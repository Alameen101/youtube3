# punches the holes for the spiral into the page pictures: closed (binding left), left page (binding right), right page (binding left)
import sys, os
from PIL import Image, ImageDraw
T = os.path.dirname(os.path.abspath(__file__)) + '/tex/'; W, H, PITCH, EDGE, R = 2.159, 2.794, .0635, .040, .0185        # decimeters
def punch(src, dst, side):
    im = Image.open(T + src + '.png').convert('RGB'); k = im.width / W; big = Image.new('L', (int(.09 * k) * 4, im.height * 4), 0); d = ImageDraw.Draw(big); n = int((H - .06) / PITCH); y0 = (H - (n - 1) * PITCH) / 2
    for i in range(n): y = (y0 + i * PITCH) * k * 4; x = EDGE * k * 4; r = R * k * 4; d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    m = big.resize((big.width // 4, big.height // 4), Image.LANCZOS); m = m if side == 'left' else m.transpose(Image.FLIP_LEFT_RIGHT)
    im.paste(Image.new('RGB', m.size, (14, 15, 18)), (0 if side == 'left' else im.width - m.width, 0), m); im.save(T + dst + '.png'); return n, y0
print(punch('page01', 't_cover', 'left')); punch('hand18', 't_left18', 'right'); punch('hand19', 't_right19', 'left'); punch('hand26', 't_left26', 'right'); punch('page27', 't_right27', 'left'); punch('page44', 't_left44', 'right'); punch('page45', 't_right45', 'left')
