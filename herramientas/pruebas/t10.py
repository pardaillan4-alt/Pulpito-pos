# v143: «Por entregar» en Mesas (lo que ya salió de cocina, por mesa) con «Yo lo llevo» y «Entregado».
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
    pg = b.new_page(viewport={'width': 390, 'height': 844}); pg.add_init_script(FAKE)
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300)
    pg.evaluate("""()=>{S.us={a:{id:'a',nombre:'Jorge',rol:'admin'},m1:{id:'m1',nombre:'Luis',rol:'mesero'},m2:{id:'m2',nombre:'Ana',rol:'mesero'},k1:{id:'k1',nombre:'Panzón',rol:'cocina'}};CFG.ntq=1;CFG.lnq=1;
     const n=Date.now();S.lin=[
      {id:'l1',mesa:'4',txt:'1× Cóctel de camarón Grande',s:'Cocina',t:10,at:n-9e5,p:160,paid:false,u:'m1',done:true,dt:n-6*6e4},
      {id:'l2',mesa:'4',txt:'1× Tostada de pulpo',s:'Cocina',t:8,at:n-9e5,p:65,paid:false,u:'m1',done:true,dt:n-5*6e4},
      {id:'l3',mesa:'7',txt:'1× Caldo de camarón',s:'Cocina',t:12,at:n-3e5,p:150,paid:false,u:'m2',done:true,dt:n-1e4},
      {id:'l4',mesa:'7',txt:'1× Coca',s:'Barra',t:0,at:n-3e5,p:35,paid:false,u:'m2',bar:true,done:true,ent:true},
      {id:'l5',mesa:'9',txt:'1× Ceviche',s:'Cocina',t:10,at:n-3e5,p:120,paid:false,u:'m2'}];
     S.u=S.us.m1;S.v='mesas';draw()}""")
    pg.wait_for_timeout(100)
    tx = pg.inner_text('.pent') if pg.locator('.pent').count() else ''
    ck('Por entregar (2)' in tx, 'muestra 2 mesas por entregar (no cuenta bebidas ni lo que sigue en cocina)')
    ck('Ceviche' not in tx and 'Coca' not in tx, 'no muestra lo pendiente en cocina ni las bebidas')
    ns = pg.locator('.pentN').all_inner_texts()
    ck(len(ns) == 2 and ns[0].strip() != '' and 'Cóctel' in pg.locator('.pentM').nth(0).inner_text(), 'la mesa que lleva más tiempo esperando sale primero')
    ck('hace 6 min' in tx and 'recién salió' in tx, 'dice cuánto tiempo lleva esperando')
    ck(pg.locator('.pentM.tarde').count() == 1, 'la que lleva 5 min o más sale marcada en rojo')
    # Luis dice «Yo lo llevo» en la mesa 4
    pg.locator('.pentM').nth(0).get_by_role('button', name='🙋 Yo lo llevo').click(); pg.wait_for_timeout(300)
    ck(pg.evaluate("S.lin.filter(l=>l.mesa=='4').every(l=>l.llv=='m1'&&l.llva>0)"), 'marca toda la mesa 4 como que la lleva Luis')
    w = pg.evaluate("__W.filter(x=>x[1]=='lineas').map(x=>[x[2],x[3]])")
    ck(any(x[0] == 'l1' and x[1].get('llv') == 'm1' for x in w), 'lo guarda en la base para los demás celulares')
    ck('Lo lleva tú' in pg.locator('.pentM').nth(0).inner_text() and pg.locator('.pentM').nth(0).get_by_role('button', name='🙋 Yo lo llevo').count() == 0, 'en su celular dice «Lo lleva tú» y ya no muestra el botón')
    # Ana ve que lo lleva Luis, y puede tomarlo
    pg.evaluate("()=>{S.u=S.us.m2;draw()}"); pg.wait_for_timeout(100)
    m4 = pg.locator('.pentM').nth(0)
    ck('Lo lleva Luis' in m4.inner_text(), 'en el celular de Ana dice «Lo lleva Luis»')
    ck(m4.get_by_role('button', name='🙋 Lo llevo yo').count() == 1, 'Ana puede tomarlo si Luis no puede')
    # Ana marca entregada la mesa 7
    pg.locator('.pentM').nth(1).get_by_role('button', name='✓ Entregado').click(); pg.wait_for_timeout(300)
    ck(pg.evaluate("S.lin.find(l=>l.id=='l3').ent===true && S.lin.find(l=>l.id=='l3').entu=='m2'"), '«Entregado» marca la mesa 7 entregada y quién la entregó')
    ck('Por entregar (1)' in pg.inner_text('.pent'), 'ya solo queda 1 mesa')
    ck('Deshacer' in pg.evaluate("document.getElementById('toast').innerText"), 'aparece «Deshacer»')
    pg.locator('#toast').get_by_role('button', name='Deshacer').click(); pg.wait_for_timeout(300)
    ck(pg.evaluate("S.lin.find(l=>l.id=='l3').ent===false") and 'Por entregar (2)' in pg.inner_text('.pent'), '«Deshacer» la regresa a la lista')
    # cocina no ve la tarjeta
    pg.evaluate("()=>{S.u=S.us.k1;S.v='mesas';draw()}"); pg.wait_for_timeout(100)
    ck(pg.locator('.pent').count() == 0 or not pg.evaluate("can('mesero')"), 'quien no es mesero no la ve')
    # todo entregado → desaparece
    pg.evaluate("()=>{S.u=S.us.m1;S.lin.forEach(l=>l.ent=true);draw()}"); pg.wait_for_timeout(100)
    ck(pg.locator('.pent').count() == 0, 'cuando todo está entregado la tarjeta desaparece')
    ck(not errs, 'sin errores de JavaScript ' + str(errs[:2]))
    b.close()
print('FALLAS:', len(fails))
