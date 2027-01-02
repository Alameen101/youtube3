# types example answers into the real keyboard version (page 26) with the engine of Chrome, saves it, and makes a picture of the page
import sys, os, subprocess, pikepdf, pypdfium2 as pdfium, pypdfium2.raw as R
src, out = sys.argv[1:3]
A = {'Name': 'Kelly', 'Rate': 'MMC', 'What we called the chief when nobody listened': 'the Voice', 'The first order I got': '"Take that hat off. No. Put it back on. Straight."', 'The sentence the chief said every day': '"Who told you to stop?"', 'How could you tell that the chief was angry?': 'He got quiet.',
     'When did the chief stand up for you?': 'The night I overslept my watch. He told the officer it was his mistake. It wasn\'t.', 'What did you learn there that you still use?': 'Do it right, then you do it once.', 'If the chief walked in right now, what would you say?': 'I would stand up first.'}
pdf = pdfium.PdfDocument(src); pdf.init_forms(); env = pdf.formenv.raw; page = pdf[25]; done = 0
with pikepdf.open(src) as q: F = [(str(a.TU), [float(x) for x in a.Rect]) for a in q.pages[25].obj.Annots if a.Subtype == '/Widget']
for tip, (x0, y0, x1, y1) in F:
    if tip not in A: continue
    R.FORM_OnLButtonDown(env, page, 0, x0 + 8, (y0 + y1) / 2); R.FORM_OnLButtonUp(env, page, 0, x0 + 8, (y0 + y1) / 2)
    for ch in A[tip]: R.FORM_OnChar(env, page, ord(ch), 0)
    R.FORM_ForceToKillFocus(env); done += 1
pdf.save(out + '/typed26.pdf'); subprocess.run(['pdftoppm', '-r', '230', '-png', '-f', '26', '-l', '26', '-singlefile', out + '/typed26.pdf', out + '/tex/typed26'], check=True); print('typed', done, 'of', len(A))
