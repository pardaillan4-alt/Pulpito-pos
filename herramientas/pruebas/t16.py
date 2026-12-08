# v152: cambiar la forma de pago de un cobro en Tickets (solo del corte abierto).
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
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 390, 'height': 844}); pg.add_init_script(FAKE)
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300)
    pg.evaluate("""()=>{S.us={a:{id:'a',nombre:'Jorge',rol:'admin'}};S.u=S.us.a;const n=Date.now();
      S.cortes=[{id:'c1',at:n-3*36e5,esp:0}];
      S.pag=[{id:'p1',mesa:'4',tot:500,pp:50,met:'Efectivo',at:n-6e5,lids:['x']},{id:'p0',mesa:'2',tot:300,pp:0,met:'Efectivo',at:n-4*36e5,lids:['y']}];S.pagC=S.pag.map(x=>({...x}));
      S.v='mas';masGo('tick');draw()}""")
    pg.wait_for_timeout(200)
    ef0 = pg.evaluate("cmp().P?cmp().P.length:null") if False else None
    pg.locator('.row', has_text='Mesa 4').get_by_role('button', name='Más acciones de este cobro').click(); pg.wait_for_timeout(100)
    pg.get_by_role('button', name='💳 Cambiar forma de pago').click(); pg.wait_for_timeout(100)
    ck('¿Cómo se pagó de verdad?' in pg.inner_text('#app'), 'muestra las opciones de pago')
    pg.locator('.tka').get_by_role('button', name='💳 Tarjeta').click(); pg.wait_for_timeout(100)
    pg.evaluate("__W.length=0")
    pg.get_by_role('button', name='Guardar forma de pago').click(); pg.wait_for_timeout(150)
    ck('De: Efectivo' in pg.inner_text('body') and 'A: Tarjeta' in pg.inner_text('body'), 'pide confirmación con antes y después')
    pg.get_by_role('button', name='Sí, cambiar').click(); pg.wait_for_timeout(250)
    w = pg.evaluate("__W.map(x=>JSON.parse(JSON.stringify(x)))")
    u = [x for x in w if x[1] == 'pagos' and x[2] == 'p1']
    ck(u and u[0][3]['met'] == 'Tarjeta' and u[0][3]['mch']['de'] == 'Efectivo' and u[0][3]['mch']['u'] == 'a', 'guarda la nueva forma de pago y quién la cambió')
    ck(pg.evaluate("S.pag.find(x=>x.id=='p1').met=='Tarjeta'&&S.pagC.find(x=>x.id=='p1').met=='Tarjeta'") and pg.evaluate("efP(S.pagC.find(x=>x.id=='p1'))") == 0, 'el corte ya lo cuenta como tarjeta (no como efectivo)')
    ck('antes Efectivo' in pg.inner_text('#app'), 'el ticket muestra que se corrigió')
    # mixto
    pg.locator('.row', has_text='Mesa 4').get_by_role('button', name='Más acciones de este cobro').click(); pg.wait_for_timeout(100)
    pg.get_by_role('button', name='💳 Cambiar forma de pago').click(); pg.wait_for_timeout(100)
    pg.locator('.tka').get_by_role('button', name='🔀 Mixto').click(); pg.wait_for_timeout(100)
    pg.get_by_role('button', name='Guardar forma de pago').click(); pg.wait_for_timeout(150)
    ck('Escribe cuánto fue con tarjeta' in pg.evaluate("document.getElementById('toast').innerText"), 'en mixto pide la parte de tarjeta')
    pg.locator('.tka input').fill('200'); pg.locator('.tka input').dispatch_event('change'); pg.wait_for_timeout(300)
    pg.get_by_role('button', name='Guardar forma de pago').click(); pg.wait_for_timeout(150); pg.get_by_role('button', name='Sí, cambiar').click(); pg.wait_for_timeout(250)
    ck(pg.evaluate("(()=>{const x=S.pagC.find(x=>x.id=='p1');return x.met=='Mixto'&&x.tj==200&&x.ef==300&&efP(x)==300})()"), 'mixto: 200 tarjeta y 300 efectivo')
    # cobro de un corte ya cerrado
    pg.locator('.row', has_text='Mesa 2').get_by_role('button', name='Más acciones de este cobro').click(); pg.wait_for_timeout(100)
    pg.get_by_role('button', name='💳 Cambiar forma de pago').click(); pg.wait_for_timeout(100)
    ck('corte cerrado' in pg.inner_text('#app') and pg.get_by_role('button', name='Guardar forma de pago').count() == 0, 'no deja cambiar cobros de un corte ya cerrado')
    ck(not errs, 'sin errores de JavaScript ' + str(errs[:2]))
    b.close()
print('FALLAS:', len(fails))
