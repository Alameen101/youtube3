# flashall.py EDIT_DIR BUILD_DIR : runs the flash detection of render12.py on every shot, four at a time
import sys, os; from multiprocessing import Pool
edit, b = sys.argv[1:3]; os.chdir(edit); sys.path.insert(0, edit); sys.argv = ['render12.py', b]; import render12 as R
def one(i):
    sh = R.SH[i]; f0, f1 = R.frames_of(sh); n = f1 - f0; out = []
    for q in R.pieces(sh): c = R.cadence(q, sh['t1'] - sh['t0']); out += sorted(R.flashes(q, n, c))
    return i, out, n
if __name__ == '__main__':
    f = lambda x: f'{int(x // 60)}:{x % 60:05.2f}'
    with Pool(4) as p:
        for i, bad, n in p.imap(one, range(len(R.SH)), chunksize=4):
            if bad: print(i, f(R.SH[i]['t0']), R.SH[i]['reel'], f(R.SH[i]['tin']), f'{len(bad)} of {n}:', bad)
