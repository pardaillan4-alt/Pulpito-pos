# v183: el camarón para caldo se cuenta crudo y cocido; lo cocido se convierte a crudo.
from playwright.sync_api import sync_playwright
import os, sys
D = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(D, '..', '..', 'index.html'))
FAKE = open(D + '/fakefb.js').read()
fails = []
def ck(c, m):
    print(('OK   ' if c else 'FALLA') + ' ' + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 400, 'height': 800}); pg.add_init_script(FAKE)
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300)
    pg.evaluate("()=>{S.us={a:{id:'a',nombre:'Jorge',rol:'admin'}};S.u=S.us.a;S.v='mas';S.sub='conteo';draw()}"); pg.wait_for_timeout(150)
    h = pg.evaluate("cntIn('Camarón para caldo')")
    ck('Crudo' in h and 'Cocido' in h and 'cocido kg × 1.25 = crudo' in h, 'pide crudo y cocido')
    pg.evaluate("cntSet2('Camarón para caldo','c',2);cntSet2('Camarón para caldo','p',4)")
    ck(pg.evaluate("S.cnt['Camarón para caldo']") == 7, '2 kg crudo + 4 kg cocido = 7 kg crudo')
    ck('Preparado' in pg.evaluate("cntIn('Marlin')"), 'el marlin sigue diciendo Preparado')
    ck(not errs, 'sin errores ' + str(errs[:2]))
    b.close()
print('FALLAS:', len(fails))
