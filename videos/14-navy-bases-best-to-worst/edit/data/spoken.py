# Turns the script text into the words the narrator actually says (for alignment and subtitles).
import re
ONES='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS='_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split()
def n2(n):
    if n<20: return ONES[n]
    return TENS[n//10]+('' if n%10==0 else ' '+ONES[n%10])
def year(y):
    a,b=divmod(y,100)
    return n2(a)+' '+('hundred' if b==0 else ('oh '+ONES[b] if b<10 else n2(b)))
def decade(y):
    w=year(y).split(); last=w[-1]
    last = last[:-1]+'ies' if last.endswith('y') else last+'s'
    return ' '.join(w[:-1]+[last])
SUBS=[(r'\bU-S-M-C\b','U S M C'),(r'\bM14\b','M fourteen'),(r'\b41 for Freedom\b','forty one for Freedom'),(r'\bUSS\b','U S S'),(r'\b941\b','nine forty one'),(r'\bSR-71s\b','S R seventy ones'),(r'\bSR-71\b','S R seventy one'),(r'\bA-12s\b','A twelves'),(r'\bA-12\b','A twelve'),
      (r'\bU-2\b','U two'),(r'\bB-59\b','B fifty nine'),(r'\bF-K-R\b','F K R'),(r'\bU-S-S\b','U S S'),(r'\bJ58\b','J fifty eight'),(r'\bD\.C\.','D C'),(r'\bCIA\b','C I A'),(r'\bCIA\'s\b',"C I A's"),(r'\bRSO\b','R S O'),(r'\b8th\b','eighth'),(r'\b24th\b','twenty fourth'),(r'\b7\b','seven')]
def spoken(t):
    t=t.replace("CIA's","C I A's")
    for a,b in SUBS: t=re.sub(a,b,t)
    t=re.sub(r'\b((?:1[89]|20)\d\d)s\b',lambda m:decade(int(m.group(1))),t)
    t=re.sub(r'\b((?:1[89]|20)\d\d)\b',lambda m:year(int(m.group(1))),t)
    return t
def words(t):
    out=[]
    for m in re.finditer(r"[A-Za-z0-9][A-Za-z0-9'\-]*",spoken(t)):
        for w in m.group(0).lower().split('-'):
            w=w.strip("'")
            if w: out.append(w)
    return out
