# Downloads the Navy films of Video 11 from the U.S. National Archives (about 5.2 GB) and checks their size.
# Usage: python3 get_film.py FILM_DIR          files that are already there and complete stay as they are
import sys, os, subprocess
from concurrent.futures import ThreadPoolExecutor
URL = 'https://catalog.archives.gov/medialz/mopix/428/'
FILM = {'75243': ('MN/428-mn-11046h', 284074773), '83179': ('NPC/428-npc-28467', 129698537), '83185': ('NPC/428-npc-28475', 133747929), '83290': ('NPC/428-npc-30431', 204558050), '83560': ('NPC/428-npc-31773', 100056136),
        '83563': ('NPC/428-npc-31776', 94625015), '83577': ('NPC/428-npc-31806', 192308751), '83619': ('NPC/428-npc-32002', 161713147), '83682': ('NPC/428-npc-32369', 108053107), '83920': ('NPC/428-npc-33536', 148950412),
        '83921': ('NPC/428-npc-33537', 93380505), '84044': ('NPC/428-npc-34311', 182448644), '84047': ('NPC/428-npc-34314', 142922572), '84170': ('NPC/428-npc-34697', 180735422), '84407': ('NPC/428-npc-35221', 211157283),
        '84431': ('NPC/428-npc-35269', 182074486), '84440': ('NPC/428-npc-35290', 160695030), '84574': ('NPC/428-npc-35572', 179244552), '84905': ('NPC/428-npc-36313', 181736934), '85280': ('NPC/428-npc-37034', 112126174),
        '85681': ('NPC/428-npc-38247', 172653092), '85696': ('NPC/428-npc-38266', 179806148), '85867': ('NPC/428-npc-38796', 186956225), '85961': ('NPC/428-npc-39039', 166115209), '86050': ('NPC/428-npc-39237', 116668868),
        '86054': ('NPC/428-npc-39245', 185069892), '86168': ('NPC/428-npc-39538', 144914982), '86204': ('NPC/428-npc-39621', 187520008), '86240': ('NPC/428-npc-39696', 133898716), '86603': ('NPC/428-npc-40689', 165983738),
        '86610': ('NPC/428-npc-40696', 200841359), '87858': ('NPC/428-npc-44961', 110698443), '87955': ('NPC/428-npc-45547', 49348173), '87988': ('NPC/428-npc-45723', 146757222)}
def ok(p, n): return os.path.exists(p) and os.path.getsize(p) == n
def one(k):
    f, n = FILM[k]; p = os.path.join(sys.argv[1], k + '.mp4')
    if not ok(p, n): subprocess.run(['curl', '-sSfL', '--retry', '4', '-C', '-', '-o', p, URL + f + '.mp4'])
    return k, ok(p, n)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    with ThreadPoolExecutor(3) as ex: bad = [k for k, good in ex.map(one, FILM) if not good]
    print(f'{len(FILM) - len(bad)} of {len(FILM)} films complete' + (f'; not complete: {bad}' if bad else '')); sys.exit(bool(bad))
