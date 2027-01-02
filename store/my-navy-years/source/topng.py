# renders to PNG for the page layout: python3 topng.py NAME[:exposure] ...
import sys, os
sys.dont_write_bytecode = True
from tone import tone, D
for a in sys.argv[1:]:
    n, _, ev = a.partition(':'); im = tone(n, float(ev or 1.42)); im.save(D + n + '.png'); print(n, im.size)
