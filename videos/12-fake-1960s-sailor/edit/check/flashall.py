# flashall.py EDIT_DIR BUILD_DIR : runs the flash detection of render12.py on every film shot, three at a time
import sys, os; from multiprocessing import Pool
edit, b = sys.argv[1:3]; os.chdir(edit); sys.path.insert(0, edit); sys.argv = ['render12.py', b]; import render12 as R
def one(i):
    sh = R.SH[i]; f0, f1 = R.frames_of(sh); n = f1 - f0
    if sh['kind'] != 'film': return i, [], n
    return i, sorted(R.flashes(sh, n, R.cadence(sh, sh['t1'] - sh['t0']))), n
if __name__ == '__main__':
    f = lambda x: f'{int(x // 60)}:{x % 60:05.2f}'; k = 0
    with Pool(3) as p:
        for i, bad, n in p.imap(one, range(len(R.SH)), chunksize=2):
            if bad: k += 1; print(i, f(R.SH[i]['t0']), R.SH[i]['reel'], f(R.SH[i]['tin']), f'{len(bad)} of {n}:', bad)
    print(k, 'film shots with bad pictures (they are repaired while rendering)')
