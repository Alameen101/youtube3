# Video 8 thumbnails: the owner's ChatGPT pictures (December 2026) with Claude's words in the winning style
# (red corner tag, tall narrow capitals, one yellow word). These pictures are AI-made, so the tag says "1960s",
# not "REAL FOOTAGE". Usage: python3 -I thumb8_gpt.py THUMB_DIR
import sys, os
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from thumb8 import tag, block, WHITE, YELLOW, TW, TH

def load(path):
    im = Image.open(path).convert('RGB')
    return im.resize((TW, int(im.height * TW / im.width)), Image.LANCZOS).crop((0, 0, TW, TH))

def left_shade(im, x1, dark):
    a = np.asarray(im).astype(np.float32); xs = np.arange(TW)
    m = np.clip((x1 - xs) / x1, 0, 1) ** 0.8 * dark
    return Image.fromarray((a * (1 - m)[None, :, None]).astype(np.uint8))

def soften(im, box, r=9):
    """blur a small area with feathered edges (used to make a made-up hull number unreadable, so the picture
    doesn't name a real ship)"""
    from PIL import ImageDraw
    blurred = im.filter(ImageFilter.GaussianBlur(r))
    mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).ellipse(box, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(14))
    return Image.composite(blurred, im, mask)

def main(d):
    src = os.path.join(d, 'chatgpt_source')
    # A: smiling sailor in front of the ship, blue sky on the left
    im = left_shade(load(f'{src}/gpt_77.png'), 700, 0.55)
    im = tag(im, '1960s • U.S. NAVY')
    im = block(im, [([('WERE YOU A', WHITE)], 140), ([('TIN CAN', YELLOW)], 175), ([('SAILOR?', WHITE)], 175)], 40, 120)
    im.save(f'{d}/thumbnail_GPT1_tin_can_sailor.jpg', quality=93)
    # B: sailor in his rack, dark corridor on the left
    im = left_shade(load(f'{src}/gpt_78.png'), 640, 0.45)
    im = tag(im, '1960s • U.S. NAVY')
    im = block(im, [([('REMEMBER', WHITE)], 165), ([('YOUR ', WHITE), ('RACK?', YELLOW)], 165)], 40, 190)
    im.save(f'{d}/thumbnail_GPT2_your_rack.jpg', quality=93)
    # C: wet sailor, destroyer bow in heavy seas; the invented hull number "731" is softened (731 was a real ship)
    im = load(f'{src}/gpt_79.png')
    im = soften(im, (640, 330, 735, 470), 7)
    im = left_shade(im, 640, 0.6)
    im = tag(im, '1960s • U.S. NAVY')
    im = block(im, [([('COULD YOU', WHITE)], 150), ([('SURVIVE A', WHITE)], 150), ([('TIN CAN?', YELLOW)], 175)], 40, 130)
    im.save(f'{d}/thumbnail_GPT3_survive_a_tin_can.jpg', quality=93)

if __name__ == '__main__':
    main(sys.argv[1])
