# v148: corregir un «Listo» de cocina después del «Deshacer» (con confirmación), aviso a meseros por ntfy, «Deshacer» de 15 s.
from playwright.sync_api import sync_playwright
import os, sys
D = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(D, '..', '..', 'index.html'))
FAKE = open(D + '/fakefb.js').read()
NET = "window.__N=[];const _f=window.fetch;window.fetch=function(u,o){if(String(u).startsWith('https://ntfy.sh/')){__N.push({u:decodeURIComponent(String(u)),b:o&&o.body});return Promise.resolve({ok:true})}return _f.apply(this,arguments)};"
fails = []
def ck(c, m):
    print(('OK   ' if c else 'FALLA') + ' ' + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 962, 'height': 601}); pg.add_init_script(FAKE); pg.add_init_script(NET)
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300)
    pg.evaluate("""()=>{window.ding=()=>{};S.us={k1:{id:'k1',nombre:'Panzón',rol:'cocina'},m1:{id:'m1',nombre:'Luis',rol:'mesero',nt:'canal-luis'},m2:{id:'m2',nombre:'Ana',rol:'mesero',nt:'canal-ana'}};S.u=S.us.k1;
      const n=Date.now(),L=(id,m,txt,o)=>Object.assign({id,mesa:m,txt,s:'Cocina',t:15,at:n-20*6e4,p:100,paid:false,u:'m1'},o||{});
      S.lin=[L('a1','4','1× Cóctel de camarón Grande',{done:true,dt:n-3*6e4,llv:'m1',llva:n-6e4}),L('a2','4','2× Tostada de pulpo',{done:true,dt:n-3*6e4}),
             L('b1','7','1× Caldo de camarón',{done:true,dt:n-10*6e4}),L('c1','2','1× Filete empanizado',{done:true,dt:n-5*6e4,ent:true}),
             L('d1','9','1× Coca',{bar:true,done:true,ent:true,dt:n-6e4}),L('e1','5','1× Mojarra frita',{done:true,dt:n-2*36e5}),L('f1','11','1× Aguachile verde')];
      KSEEN=new Set(S.lin.map(l=>l.id));S.v='cocina';S.ks='Todas';draw()}""")
    pg.wait_for_timeout(150)
    ck('Corregir un listo' in pg.inner_text('.kbar'), 'en Cocina sale «↺ Corregir un listo»')
    pg.get_by_role('button', name='↺ Corregir un listo').click(); pg.wait_for_timeout(150)
    sh = pg.inner_text('.sheet')
    ck('Mesa 4' in sh and 'Mesa 7' in sh, 'muestra lo marcado listo en la última hora que no se ha entregado')
    ck('Filete' not in sh and 'Coca' not in sh and 'Mojarra' not in sh and 'Aguachile' not in sh, 'no muestra lo entregado, las bebidas, lo de hace más de una hora ni lo pendiente')
    ck(sh.index('Mesa 4') < sh.index('Mesa 7'), 'lo más reciente va primero')
    # cancelar no cambia nada
    pg.evaluate("__W.length=0")
    pg.locator('.krv', has_text='Mesa 7').get_by_role('button', name='↺ Regresar').click(); pg.wait_for_timeout(150)
    ck('¿Regresar a cocina?' in pg.inner_text('.sheet') and 'Caldo de camarón' in pg.inner_text('.sheet'), 'pide confirmación diciendo qué platillo y de qué mesa')
    pg.get_by_role('button', name='Cancelar').click(); pg.wait_for_timeout(150)
    ck(pg.evaluate("S.lin.find(l=>l.id=='b1').done===true&&__W.length==0"), 'si cancela no cambia nada')
    ck(pg.locator('.krv').count() == 2, 'y regresa a la lista')
    # regresar un platillo
    pg.locator('.krv', has_text='Mesa 7').get_by_role('button', name='↺ Regresar').click(); pg.wait_for_timeout(150)
    pg.get_by_role('button', name='Sí, regresar a cocina').click(); pg.wait_for_timeout(300)
    w = pg.evaluate("__W.map(x=>JSON.parse(JSON.stringify(x)))")
    u = [x for x in w if x[1] == 'lineas' and x[2] == 'b1' and x[0] == 'update']
    ck(u and u[0][3]['done'] is False and u[0][3]['dt'].get('__fv') == 'delete' and u[0][3]['rvu'] == 'k1' and u[0][3]['rva'] > 0, 'regresa el platillo a pendiente en la nube y guarda quién lo regresó')
    ck('Regresó a cocina: Mesa 7 (1 platillo)' in pg.evaluate("document.getElementById('toast').innerText"), 'avisa «Regresó a cocina»')
    ck(pg.locator('.krv').count() == 1 and pg.locator('.krv', has_text='Mesa 7').count() == 0, 'la hoja sigue abierta para corregir otra mesa')
    N = pg.evaluate("__N")
    ck(len(N) == 2 and all('No está listo: Mesa 7' in x['u'] for x in N) and all('Caldo de camarón' in x['b'] for x in N), 'avisa por ntfy a los meseros que no está listo')
    # regresar toda la mesa (y se quita el «Yo lo llevo»)
    pg.evaluate("__N.length=0;__W.length=0")
    pg.get_by_role('button', name='↺ Regresar toda la mesa').click(); pg.wait_for_timeout(150)
    ck('Cóctel de camarón Grande, 2× Tostada de pulpo' in pg.inner_text('.sheet'), 'la confirmación lista los platillos de la mesa')
    pg.get_by_role('button', name='Sí, regresar a cocina').click(); pg.wait_for_timeout(300)
    w = pg.evaluate("__W.map(x=>JSON.parse(JSON.stringify(x)))")
    ck(pg.evaluate("['a1','a2'].every(i=>!S.lin.find(l=>l.id==i).done)"), 'regresa toda la mesa')
    ua = [x for x in w if x[2] == 'a1' and x[0] == 'update']
    ck(ua and ua[0][3]['llv'].get('__fv') == 'delete', 'quita el «Yo lo llevo» de esa mesa')
    ck('No hay platillos listos sin entregar' in pg.inner_text('.sheet'), 'si ya no queda nada lo dice')
    pg.locator('.sheet .cta').click(); pg.wait_for_timeout(150)
    tx = pg.inner_text('#app')
    ck('Mesa 7' in tx and 'Caldo de camarón' in tx and 'Mesa 4' in tx and 'Cóctel de camarón' in tx, 'los platillos regresados vuelven a salir en Cocina')
    ck('Corregir un listo' not in pg.inner_text('.kbar'), 'el botón se quita cuando no hay nada que corregir')
    # «Deshacer» de cocina: dura 15 s y no avisa por ntfy si fue rápido
    pg.evaluate("__N.length=0")
    pg.locator('.k', has_text='Mesa 11').get_by_role('button', name='Listo').click(); pg.wait_for_timeout(9500)
    ck('Deshacer' in pg.evaluate("document.getElementById('toast').hidden?'':document.getElementById('toast').innerText"), '«Deshacer» sigue a los 9 s (ahora dura 15 s)')
    pg.locator('#toast').get_by_role('button', name='Deshacer').click(); pg.wait_for_timeout(300)
    ck(pg.evaluate("!S.lin.find(l=>l.id=='f1').done"), '«Deshacer» regresa el platillo')
    N = pg.evaluate("__N")
    ck(len(N) == 4 and sum('Listo: Mesa 11' in x['u'] for x in N) == 2 and sum('No está listo: Mesa 11' in x['u'] for x in N) == 2, 'si ya se había avisado «Listo», también avisa que no está listo')
    ck(not errs, 'sin errores de JavaScript ' + str(errs[:2]))
    b.close()
print('FALLAS:', len(fails))
