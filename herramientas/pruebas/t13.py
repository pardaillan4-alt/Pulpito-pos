# v146: Cocina en dos columnas en pantallas anchas (tablet de 8" acostada).
from playwright.sync_api import sync_playwright
import os, sys
D = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(D, '..', '..', 'index.html'))
FAKE = open(D + '/fakefb.js').read()
fails = []
def ck(c, m):
    print(('OK   ' if c else 'FALLA') + ' ' + m)
    if not c: fails.append(m)
COLS = """(()=>{const c=[...document.querySelectorAll('.kcol')];return c.map(x=>[...x.querySelectorAll('.kh b')].map(b=>b.textContent))})()"""
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 962, 'height': 601}); pg.add_init_script(FAKE)
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300)
    pg.evaluate("""()=>{S.us={k1:{id:'k1',nombre:'Panzón',rol:'cocina'}};S.u=S.us.k1;CFG.ntq=1;CFG.lnq=1;const n=Date.now(),L=(id,m,txt,min)=>({id,mesa:m,txt,s:'Cocina',t:15,at:n-min*6e4,p:100,paid:false,u:'k1'});
      S.lin=[L('a1','4','1× Cóctel de camarón Grande',12),L('a2','4','1× Tostada de pulpo',12),L('a3','4','1× Filete empanizado',12),
             L('b1','7','1× Caldo de camarón',9),L('c1','2','1× Aguachile verde',6),L('d1','9','1× Mojarra frita',3),L('d2','9','1× Arroz',3)];
      KSEEN=new Set(S.lin.map(l=>l.id));S.v='cocina';S.ks='Todas';draw()}""")
    pg.wait_for_timeout(200)
    C = pg.evaluate(COLS)
    print('   columnas:', C)
    ck(len(C) == 2 and all(C), 'en la tablet acostada salen dos columnas con comandas en los dos lados')
    ck(pg.evaluate("document.body.classList.contains('kw')") and pg.evaluate("document.getElementById('app').getBoundingClientRect().width") > 850, 'usa todo el ancho de la pantalla')
    ck(C[0][0] == 'Mesa 4', 'la comanda más vieja va arriba a la izquierda')
    orden = ['Mesa 4', 'Mesa 7', 'Mesa 2', 'Mesa 9']
    ck(all([x for x in orden if x in col] == col for col in C), 'en cada columna, la más vieja arriba')
    ck('2 columnas' in pg.inner_text('.kbar'), 'el botón dice «2 columnas»')
    # terminar un platillo no cambia de lado a nadie
    pg.evaluate("()=>{S.lin.find(l=>l.id=='a1').done=true;draw()}"); pg.wait_for_timeout(100)
    ck(pg.evaluate(COLS) == C, 'al marcar un platillo listo nadie cambia de lado')
    # llega una mesa nueva: entra del lado con menos y no mueve a las demás
    pg.evaluate("()=>{S.lin.push({id:'e1',mesa:'11',txt:'1× Quesadilla de camarón',s:'Cocina',t:15,at:Date.now(),p:90,paid:false,u:'k1'});draw()}"); pg.wait_for_timeout(100)
    C2 = pg.evaluate(COLS)
    ck([[x for x in c if x != 'Mesa 11'] for c in C2] == C and sum(c.count('Mesa 11') for c in C2) == 1 and 'Mesa 11' == [c for c in C2 if 'Mesa 11' in c][0][-1], 'la mesa nueva entra abajo de un lado y las demás no se mueven')
    # «Todo listo» de una tarjeta de la derecha marca esa mesa y no otra
    der = C2[1]
    if 'Mesa 9' in der:
        pg.locator('.kcol').nth(1).locator('.k', has_text='Mesa 9').get_by_role('button', name='✓ Todo listo (2)').click()
    else:
        pg.locator('.k', has_text='Mesa 9').get_by_role('button', name='✓ Todo listo (2)').click()
    pg.wait_for_timeout(300)
    ck(pg.evaluate("['d1','d2'].every(i=>S.lin.find(l=>l.id==i).done)&&!S.lin.find(l=>l.id=='b1').done"), '«Todo listo» marca solo los platillos de esa mesa')
    C3 = pg.evaluate(COLS)
    ck(all([x for x in c] == [x for x in c2 if x != 'Mesa 9'] for c, c2 in zip(C3, C2)), 'al terminar una mesa, las demás se quedan de su lado')
    # si un lado se queda vacío, pasan a él las más nuevas del otro
    pg.evaluate("()=>{const n=Date.now();S.lin=S.lin.filter(l=>!l.done);S.lin.push({id:'f1',mesa:'12',txt:'1× Ceviche',s:'Cocina',t:15,at:n-1000,p:90,paid:false,u:'k1'},{id:'f2',mesa:'13',txt:'1× Coctel campechano',s:'Cocina',t:15,at:n-500,p:90,paid:false,u:'k1'});draw()}")
    pg.wait_for_timeout(100)
    C4 = pg.evaluate(COLS); izq = C4[0]
    pg.evaluate("()=>{const izq=new Set(%s);S.lin.forEach(l=>{if(izq.has(nm(l.mesa)))l.done=true});draw()}" % str(izq))
    pg.wait_for_timeout(100)
    C5 = pg.evaluate(COLS)
    print('   antes:', C4, ' después de terminar la izquierda:', C5)
    ck(all(C5) and len(sum(C5, [])) == len(C4[1]), 'si se acaba un lado, pasan a él las comandas más nuevas del otro')
    ck(C5[1] == C4[1][:len(C5[1])], 'las más viejas no se mueven')
    # cambiar a una columna desde el botón
    pg.get_by_role('button', name='▥ 2 columnas').click(); pg.wait_for_timeout(200)
    ck(pg.locator('.kcols').count() == 0 and '1 columna' in pg.inner_text('.kbar') and not pg.evaluate("document.body.classList.contains('kw')"), '«▥ 2 columnas» cambia a una columna en ese celular')
    pg.get_by_role('button', name='▤ 1 columna').click(); pg.wait_for_timeout(200)
    ck(pg.locator('.kcols').count() == 1, 'y se puede regresar a dos')
    # automático: tablet parada o celular → una columna
    pg.evaluate("()=>{delete CFG.kcols;svc()}")
    pg.set_viewport_size({'width': 601, 'height': 962}); pg.wait_for_timeout(500)
    ck(pg.locator('.kcols').count() == 0, 'con la tablet parada (601 px) queda en una columna')
    pg.set_viewport_size({'width': 962, 'height': 601}); pg.wait_for_timeout(500)
    ck(pg.locator('.kcols').count() == 1, 'al acostarla otra vez regresan las dos columnas')
    pg.set_viewport_size({'width': 390, 'height': 844}); pg.wait_for_timeout(500)
    ck(pg.locator('.kcols').count() == 0 and 'columna' not in pg.inner_text('.kbar'), 'en el celular sigue igual que antes (una columna, sin botón)')
    pg.set_viewport_size({'width': 962, 'height': 601}); pg.wait_for_timeout(500)
    pg.evaluate("()=>{S.v='mesas';draw()}"); pg.wait_for_timeout(100)
    ck(not pg.evaluate("document.body.classList.contains('kw')"), 'las demás pantallas conservan su ancho normal')
    ck(not errs, 'sin errores de JavaScript ' + str(errs[:2]))
    b.close()
print('FALLAS:', len(fails))
