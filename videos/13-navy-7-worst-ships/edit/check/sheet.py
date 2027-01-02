# sheet.py OUT.jpg COLS FOLDER_OR_FILES... : pictures side by side with their file name
import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
out, cols, *fs = sys.argv[1:]; cols = int(cols); L = []
for f in fs: L += sorted(glob.glob(os.path.join(f, '*.jpg'))) if os.path.isdir(f) else [f]
w = 1960 // cols; h = w * 9 // 16; s = Image.new('RGB', (cols * w, -(-len(L) // cols) * h)); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15); d = ImageDraw.Draw(s)
for i, f in enumerate(L):
    x, y = (i % cols) * w, (i // cols) * h; s.paste(Image.open(f).convert('RGB').resize((w - 4, h - 4), Image.LANCZOS), (x, y)); d.text((x + 6, y + 4), os.path.basename(f)[:-4], font=F, fill=(255, 230, 60), stroke_width=2, stroke_fill=(0, 0, 0))
s.save(out, quality=90)
