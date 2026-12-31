# linear light to a normal picture: python3 tone.py NAME OUT.jpg [exposure]
import sys, os, numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)) + '/out/'
def tone(name, ev=1.0):
    a = np.load(D + name + '.npy').astype(np.float32) * ev; a = np.maximum(a - .022, 0) / .978; k = .82; a = np.where(a > k, k + (1 - k) * np.tanh((a - k) / (1 - k) * .75), a)            # soft shoulder
    a = np.clip(a, 0, 1); a = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); return Image.fromarray((a * 255 + .5).astype(np.uint8))
if __name__ == '__main__': tone(sys.argv[1], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0).save(sys.argv[2], quality=93, subsampling=0)
