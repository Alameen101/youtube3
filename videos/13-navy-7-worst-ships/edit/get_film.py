# Downloads the films of Video 13 from the U.S. National Archives and checks their size.
# Usage: python3 get_film.py FILM_DIR          files that are already there and complete stay as they are
# The three photographs of the Pueblo crew come from the same archive (catalog numbers 428-N-1140182 family, 428-N-1140133 crew, 428-KN-18014 thumbs);
# save them as family.jpg, crew.jpg and thumbs.jpg in a folder and give it to the render as PHOTO_DIR.
import sys, os, subprocess
from concurrent.futures import ThreadPoolExecutor
URL = 'https://catalog.archives.gov/medialz/'
FILM = {'83019': ('mopix/428/NPC/428-npc-27371', 129505816), '91942': ('mopix/fc-fc/fc-fc-1658', 102073395), '75544': ('mopix/428/NPC/428-npc-492', 137203780),
        '84767': ('mopix/428/NPC/428-npc-36010', 92128385), '86702': ('mopix/428/NPC/428-npc-40922', 82001364), '86683': ('mopix/428/NPC/428-npc-40903', 125196264),
        '86673': ('mopix/428/NPC/428-npc-40893', 174561802), '86706': ('mopix/428/NPC/428-npc-40926', 159254674), '86678': ('mopix/428/NPC/428-npc-40898', 151094935),
        '23929': ('mopix/111/adc/111-adc-10167', 132323503), '86521': ('mopix/428/NPC/428-npc-40440', 188969370), '84434': ('mopix/428/NPC/428-npc-35274', 78054671),
        '80601': ('mopix/428/NPC/428-npc-17088', 125900981), '86142': ('mopix/428/NPC/428-npc-39437', 126593157), '85180': ('mopix/428/NPC/428-npc-36827', 181647335),
        '84619': ('mopix/428/NPC/428-npc-35666', 206996574), '87416': ('mopix/428/NPC/428-npc-43209', 146555370), '87783': ('mopix/428/NPC/428-npc-44703', 204792753),
        '79357': ('mopix/428/NPC/428-npc-12553', 161687133), '85031': ('mopix/428/NPC/428-npc-36582', 197292272), '83920': ('mopix/428/NPC/428-npc-33536', 148950412),
        '84415': ('mopix/428/NPC/428-npc-35244', 146042321), '84410': ('mopix/428/NPC/428-npc-35224', 202489442), '84581': ('mopix/428/NPC/428-npc-35606', 181814600),
        '80444': ('mopix/428/NPC/428-npc-16660', 164143569), '85617': ('mopix/428/NPC/428-npc-38105', 183926803), '85118': ('mopix/428/NPC/428-npc-36711', 125938844),
        '86839': ('mopix/428/NPC/428-npc-41259', 146668832), '86625': ('mopix/428/NPC/428-npc-40733', 186045732), '85655': ('mopix/428/NPC/428-npc-38195', 74042380),
        '32934': ('mopix/111/lc/111-lc-54692', 300467953), '32932': ('mopix/111/lc/111-lc-54690', 334370864), '86848': ('mopix/428/NPC/428-npc-41277', 90554647)}
def ok(p, n): return os.path.exists(p) and os.path.getsize(p) == n
def one(k):
    f, n = FILM[k]; p = os.path.join(sys.argv[1], k + '.mp4')
    if not ok(p, n): subprocess.run(['curl', '-sSfL', '--retry', '4', '-C', '-', '-o', p, URL + f + '.mp4'])
    return k, ok(p, n)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    with ThreadPoolExecutor(3) as ex: bad = [k for k, good in ex.map(one, FILM) if not good]
    print(f'{len(FILM) - len(bad)} of {len(FILM)} films complete' + (f'; not complete: {bad}' if bad else '')); sys.exit(bool(bad))
