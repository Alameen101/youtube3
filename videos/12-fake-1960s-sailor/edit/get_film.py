# Downloads the films of Video 12 from the U.S. National Archives and checks their size.
# Usage: python3 get_film.py FILM_DIR          files that are already there and complete stay as they are
# (of the long film 40019773 only the first minute is needed; it is fetched whole, about 300 MB)
import sys, os, subprocess
from concurrent.futures import ThreadPoolExecutor
URL = 'https://catalog.archives.gov/medialz/'
FILM = {'22813': ('mopix/111/adc/111-adc-9048', 178484624), '22992': ('mopix/111/adc/111-adc-9227', 120666840), '75356': ('mopix/428/NPC/428-npc-122', 166858208),
        '83018': ('mopix/428/NPC/428-npc-27370', 151985936), '83451': ('mopix/428/NPC/428-npc-31559', 178836656), '83455': ('mopix/428/NPC/428-npc-31563', 142507712),
        '83505': ('mopix/428/NPC/428-npc-31618', 174576608), '83612': ('mopix/428/NPC/428-npc-31939', 160885408), '83781': ('mopix/428/NPC/428-npc-32973', 96700152),
        '84390': ('mopix/428/NPC/428-npc-35169', 156174560), '84393': ('mopix/428/NPC/428-npc-35172', 140050096), '84574': ('mopix/428/NPC/428-npc-35572', 179244552),
        '84853': ('mopix/428/NPC/428-npc-36234', 188884464), '86050': ('mopix/428/NPC/428-npc-39237', 116668868), '86191': ('mopix/428/NPC/428-npc-39600', 140041392),
        '86624': ('mopix/428/NPC/428-npc-40732', 189292528), '86669': ('mopix/428/NPC/428-npc-40889', 181301952), '87016': ('mopix/428/NPC/428-npc-41819', 170668336),
        '87091': ('mopix/428/NPC/428-npc-42057', 132324664), '87637': ('mopix/428/NPC/428-npc-43960', 168173312), '40019773': ('presidential-libraries/reagan/rr-whtv/5730544/11-11-1984-150', 302119200)}
def ok(p, n): return os.path.exists(p) and os.path.getsize(p) == n
def one(k):
    f, n = FILM[k]; p = os.path.join(sys.argv[1], k + '.mp4')
    if not ok(p, n): subprocess.run(['curl', '-sSfL', '--retry', '4', '-C', '-', '-o', p, URL + f + '.mp4'])
    return k, ok(p, n)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    with ThreadPoolExecutor(3) as ex: bad = [k for k, good in ex.map(one, FILM) if not good]
    print(f'{len(FILM) - len(bad)} of {len(FILM)} films complete' + (f'; not complete: {bad}' if bad else '')); sys.exit(bool(bad))
