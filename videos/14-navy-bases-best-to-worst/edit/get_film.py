# Downloads the films of Video 14 from the U.S. National Archives and checks their size.
# Usage: python3 get_film.py FILM_DIR          files that are already there and complete stay as they are
import sys, os, subprocess
from concurrent.futures import ThreadPoolExecutor
URL = 'https://catalog.archives.gov/medialz/'
FILM = {'2954': ('mopix/018/CS/18-cs-53-r1', 162841173),
        '2955': ('mopix/018/CS/18-cs-53-r2', 35342666),          # our own name for the second part of record 2954
        '78850': ('mopix/428/NPC/428-npc-10182', 144887889),
        '85523': ('mopix/428/NPC/428-npc-37718', 158347621),
        '32670': ('mopix/111/lc/111-lc-54315', 375168770),
        '84630': ('mopix/428/NPC/428-npc-35694', 193575012),
        '84497': ('mopix/428/NPC/428-npc-35424', 122432535),
        '85769': ('mopix/428/NPC/428-npc-38436', 179081469),
        '84406': ('mopix/428/NPC/428-npc-35196', 127379259),
        '83701': ('mopix/428/NPC/428-npc-32421', 139529940),
        '86825': ('mopix/428/NPC/428-npc-41193', 121531407),
        '83987': ('mopix/428/NPC/428-npc-34008', 164527291),
        '85387': ('mopix/428/NPC/428-npc-37226', 171908372),
        '84469': ('mopix/428/NPC/428-npc-35348', 165065508),
        '87961': ('mopix/428/NPC/428-npc-45560', 138667529),
        '80066': ('mopix/428/NPC/428-npc-15535', 189839549),
        '87299': ('mopix/428/NPC/428-npc-42634', 138850955),
        '83263': ('mopix/428/NPC/428-npc-29038', 162265884),
        '86353': ('mopix/428/NPC/428-npc-40046', 168783770),
        '85272': ('mopix/428/NPC/428-npc-37017', 183828105),
        '86672': ('mopix/428/NPC/428-npc-40892', 196412008),
        '85461': ('mopix/428/NPC/428-npc-37479', 178045971)}
def ok(p, n): return os.path.exists(p) and os.path.getsize(p) == n
def one(k):
    f, n = FILM[k]; p = os.path.join(sys.argv[1], k + '.mp4')
    if not ok(p, n): subprocess.run(['curl', '-sSfL', '--retry', '4', '-C', '-', '-o', p, URL + f + '.mp4'])
    return k, ok(p, n)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    with ThreadPoolExecutor(3) as ex: bad = [k for k, good in ex.map(one, FILM) if not good]
    print(f'{len(FILM) - len(bad)} of {len(FILM)} films complete' + (f'; not complete: {bad}' if bad else '')); sys.exit(bool(bad))
