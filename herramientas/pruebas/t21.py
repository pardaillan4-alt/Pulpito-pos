# v177: «Mover mesa» mueve solo la cuenta elegida (mesas divididas); casilla para moverlas todas.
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
    pg.evaluate("()=>{S.us={a:{id:'a',nombre:'Ana',rol:'admin'}};S.u=S.us.a}")
    SET = """()=>{const n=Date.now(),l=(id,mesa,p)=>({id,mesa,txt:'1× '+id,s:'Barra',t:1,at:n,done:false,p,paid:false});
      S.lin=[l('a','2',10),l('b','2.2',20)];S.hoy=S.lin.map(x=>({...x}));S.tk={};S.ci={};S.cx={};S.mvA=false;S.v='mesero';S.cfm=null;S.sh=null}"""
    mesas = lambda: pg.evaluate("Object.fromEntries(S.lin.map(l=>[l.id,l.mesa]))")
    def pon(m): pg.evaluate(SET); pg.evaluate(f"()=>{{S.mesa='{m}';draw()}}"); pg.wait_for_timeout(80); pg.get_by_role('button', name='↔ Mover mesa').click(); pg.wait_for_timeout(80)
    def toca(n): pg.locator('#app .tk button.chip').get_by_text(n, exact=True).click(); pg.wait_for_timeout(120)
    pon('2'); tx = pg.inner_text('#app')
    ck('Solo se mueve esta cuenta' in tx and 'Mover todas las cuentas de Mesa 2' in tx, 'avisa que solo se mueve la cuenta abierta')
    toca('Mesa 4'); ck(mesas() == {'a': '4', 'b': '2.2'}, f'mueve solo «Mesa 2» ({mesas()})')
    ck(pg.evaluate("S.mesa") == '4', 'se queda viendo la cuenta movida')
    pon('2.2'); toca('Mesa 5'); ck(mesas() == {'a': '2', 'b': '5'}, f'mueve solo la «cuenta 2» ({mesas()})')
    pon('2.2'); toca('Mesa 2'); ck(pg.evaluate("!!S.cfm"), 'juntar con «Mesa 2» pide confirmar')
    pg.evaluate("cfmR(1)"); pg.wait_for_timeout(100); ck(mesas() == {'a': '2', 'b': '2'}, f'vuelve a juntar las cuentas ({mesas()})')
    pon('2'); toca('Mesa 2 · cuenta 2'); pg.evaluate("cfmR(1)"); pg.wait_for_timeout(100)
    ck(mesas() == {'a': '2.2', 'b': '2.2'}, f'sumar a la otra cuenta ({mesas()})')
    pon('2'); pg.locator('#app button.chip', has_text='Mover todas las cuentas').click(); pg.wait_for_timeout(80); toca('Mesa 4')
    ck(mesas() == {'a': '4', 'b': '4.2'}, f'con la casilla se mueven todas ({mesas()})')
    # cuenta impresa y pedido sin enviar van solo con la cuenta movida
    pg.evaluate(SET); pg.evaluate("()=>{S.mesa='2';S.ci={'2':1,'2.2':2,'4':0};S.tk={'2':[{txt:'x',p:1}],'2.2':[{txt:'y',p:1}]};moverMesa('4')}")
    r = pg.evaluate("[S.ci['4'],S.ci['2'],S.ci['2.2'],(S.tk['4']||[]).length,(S.tk['2.2']||[]).length,(S.tk['2']||[]).length]")
    ck(r == [1, None, 2, 1, 1, 0], f'cuenta impresa y pedido sin enviar siguen a su cuenta ({r})')
    ck(not errs, 'sin errores de página ' + str(errs[:3]))
    b.close()
print('FALLAS:', len(fails))
