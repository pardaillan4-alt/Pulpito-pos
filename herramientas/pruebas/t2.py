from playwright.sync_api import sync_playwright
import sys
D = '/tmp/claude-0/-home-claude/e9c80a60-1caa-5490-bee4-0adf3888487b/scratchpad/p1'
SRC = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/pulpito-pos/index.html'
FAKE = open(D + '/fakefb.js').read()
WAKE = """window.__wl={req:0,rel:0};Object.defineProperty(navigator,'wakeLock',{configurable:true,value:{request(){__wl.req++;const h={};const s={released:false,release(){__wl.rel++;s.released=true;(h.release||[]).forEach(f=>f());return Promise.resolve()},addEventListener(e,f){(h[e]=h[e]||[]).push(f)}};return Promise.resolve(s)}}});"""
fails = []
def ck(c, m):
    print(('OK   ' if c else 'FALLA') + ' ' + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True)
    pg = ctx.new_page(); pg.add_init_script(FAKE); pg.add_init_script(WAKE)
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    dl = []; pg.on("dialog", lambda d: (dl.append(d.message), d.accept()))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300)
    # sin usuario: pantalla de NIP sin errores
    ck('NIP' in pg.inner_text('#app') or 'Usuario' in pg.inner_text('#app') or len(pg.inner_text('#app')) > 10, 'la pantalla de entrada se ve')
    ck(not pg.is_visible('#toast'), 'sin aviso al abrir')
    pg.evaluate("()=>{S.u={id:'a',nombre:'Jorge',rol:'admin'};S.us={a:S.u};S.v='mesas';draw()}")

    # cobro completo → aviso en Mesas
    pg.evaluate("()=>{const n=Date.now();S.lin=[{id:'c1',mesa:'6',txt:'1× Cóctel de camarón Grande',s:'Barra',t:8,at:n-6e5,done:true,ent:true,p:160,paid:false}];S.mesa='6';S.v='mesero';draw()}")
    pg.locator('button', has_text='Cobrar').first.click(); pg.wait_for_timeout(200)
    ck(pg.evaluate("S.v") == 'cobro', 'entra a cobrar')
    ck('class="alert"' not in pg.evaluate("document.getElementById('app').innerHTML.slice(0,800)"), 'cobro sin aviso viejo arriba')
    pg.locator('.cta.g', has_text='Cobrar').click(); pg.wait_for_timeout(250)
    ck(pg.evaluate("S.v") == 'mesas' and 'Cobrado Mesa 6' in pg.inner_text('#toast'), 'al cobrar regresa a Mesas con el aviso «Cobrado»')
    bt = pg.evaluate("Math.round(innerHeight-document.getElementById('toast').getBoundingClientRect().bottom)")
    ck(bt >= 80, f'en Mesas el aviso queda arriba del botón 💵 ({bt}px del borde)')

    # pendientes sin enviar al salir
    pg.evaluate("()=>{S.mesa='7';S.v='mesero';S.tk['7']=[{s:'Barra',t:2,c:'Bebidas',n:'Refresco',vi:0,ms:[],bar:true,q:1,p:32,txt:'1× Refresco Coca'}];draw()}")
    pg.locator('nav button[data-v="mas"]').click(); pg.wait_for_timeout(150)
    ck('sin enviar' in pg.inner_text('.sheet'), 'aviso de pendientes al salir del pedido')
    pg.locator('.sheet .cta', has_text='Salir sin enviar').click(); pg.wait_for_timeout(150)
    ck(pg.evaluate("S.v") == 'mas' and pg.locator('.mg').count() > 0, 'sale a Más (secciones)')
    pg.evaluate("()=>{S.mesa='7';S.v='mesero';draw()}")
    pg.locator('.pbar .pv').click(); pg.wait_for_timeout(120)
    pg.locator('.sheet button[aria-label="Quitar"]').first.click(); pg.wait_for_timeout(120)
    ck(pg.evaluate("S.tkv") == 0 and pg.locator('.sheet').count() == 0 and pg.locator('.pbar').count() == 0, 'quitar el último cierra la lista y la barra')

    # búsqueda + concepto personalizado + editar con cortesía (admin sin NIP)
    pg.evaluate("()=>{S.tk['7']=[];draw()}")
    pg.locator('#mqi').click(); pg.keyboard.type('refresco'); pg.wait_for_timeout(100)
    pg.locator('#mres .it').first.click(); pg.wait_for_timeout(300)
    pg.locator('.sheet .opt', has_text='Cortesía').click(); pg.wait_for_timeout(100)
    ck('cortesía' in pg.inner_text('.shf .cta'), 'el botón dice «cortesía» cuando no se cobra')
    pg.locator('.shf .cta').click(); pg.wait_for_timeout(200)
    ck(pg.evaluate("S.tk['7'][0].p===0&&S.tk['7'][0].cort=='Cortesía a cliente'"), 'cortesía agregada en $0')
    # la ventana de opciones: el reloj no la redibuja; esperar 2.2 s
    pg.evaluate("()=>{abrir(M.findIndex(x=>x.n=='Cerveza'))}"); pg.wait_for_timeout(2200)
    ck(pg.locator('.sheet .shx').count() == 1, 'la ventana sigue abierta (no la cierra el reloj)')
    pg.locator('.sheet button[aria-label="Cerrar"]').click(); pg.wait_for_timeout(100)
    ck(pg.locator('.sheet').count() == 0, 'la ✕ cierra la ventana')

    # cocina: el aviso sigue mientras el reloj redibuja; queda abajo; pantalla encendida
    pg.evaluate("()=>{const n=Date.now();S.lin=[{id:'q1',mesa:'2',txt:'1× Caldo de pescado',s:'Caldos',t:15,at:n-2e5,done:false,p:90,paid:false}];KSEEN=new Set(['q1']);S.v='cocina';draw()}")
    pg.wait_for_timeout(300)
    ck(pg.evaluate("__wl.req") == 1, 'pide dejar la pantalla encendida en Cocina')
    ck('Pantalla encendida' in pg.inner_text('.kbar'), f'cocina dice «Pantalla encendida» ({pg.inner_text(".kbar")!r})')
    pg.locator('.kb').first.click(); pg.wait_for_timeout(2300)
    ck(pg.is_visible('#toast') and 'Deshacer' in pg.inner_text('#toast'), 'el aviso con Deshacer sigue visible aunque Cocina se actualice cada segundo')
    bt = pg.evaluate("Math.round(innerHeight-document.getElementById('toast').getBoundingClientRect().bottom)")
    ck(bt < 40, f'en Cocina el aviso queda abajo, lejos de los botones ({bt}px)')
    ck(pg.evaluate("!!(AC&&AC.state=='running')"), 'el sonido quedó habilitado con el toque')
    pg.evaluate("()=>{S.v='mesas';draw()}"); pg.wait_for_timeout(200)
    ck(pg.evaluate("__wl.rel") == 1, 'al salir de Cocina la pantalla vuelve a lo normal')
    pg.evaluate("()=>{S.v='cocina';draw()}"); pg.wait_for_timeout(200)
    ck(pg.evaluate("__wl.req") == 2, 'al volver a Cocina la vuelve a pedir')
    pg.locator('.kbar .chip', has_text='Pantalla').click(); pg.wait_for_timeout(150)
    ck(pg.evaluate("CFG.kwl===false&&__wl.rel==2") and 'Pantalla normal' in pg.inner_text('.kbar'), 'se puede apagar la opción de pantalla encendida')
    pg.locator('.kbar .chip', has_text='Pantalla').click(); pg.wait_for_timeout(150)
    pg.locator('.kbar .chip', has_text='Sonido').click(); pg.wait_for_timeout(100)
    ck(pg.evaluate("CFG.ksnd") is False and 'Sonido: no' in pg.inner_text('.kbar'), 'se puede apagar el sonido')
    pg.evaluate("()=>{window.__d=0;window.ding=()=>{window.__d++};const q=__Q.find(q=>q.n=='lineas'&&q.w[0][0]=='paid');q.cb(__snap(S.lin.concat([{id:'q2',mesa:'9',txt:'1× Mojarra',s:'Fritos',t:15,at:Date.now(),done:false,paid:false,p:150}])))}")
    ck(pg.evaluate("window.__d") == 0, 'con el sonido apagado no suena')
    pg.locator('.kbar .chip', has_text='Sonido').click(); pg.wait_for_timeout(150)
    ck(pg.evaluate("CFG.ksnd") is True, 'se vuelve a prender el sonido')
    pg.evaluate("()=>{S.ks='Caldos';draw();const q=__Q.find(q=>q.n=='lineas'&&q.w[0][0]=='paid');q.cb(__snap(S.lin.concat([{id:'q3',mesa:'9',txt:'1× Filete empanizado',s:'Fritos',t:15,at:Date.now(),done:false,paid:false,p:150}])))}")
    ck(pg.evaluate("window.__d") == 1, 'una pantalla filtrada en Caldos no suena por un frito')
    pg.evaluate("()=>{S.ks='Todas';draw()}")

    # todas las pantallas de Más abren sin error
    subs = pg.evaluate("(()=>{S.v='mas';S.sub='';draw();return [...document.querySelectorAll('.mb')].map(b=>b.getAttribute('onclick').match(/'(\\w+)'/)[1])})()")
    for k in subs:
        e0 = len(errs)
        pg.evaluate(f"()=>{{masGo('{k}')}}"); pg.wait_for_timeout(150)
        ok = pg.evaluate("S.sub") == k and pg.locator('.mh').count() == 1 and len(errs) == e0
        ck(ok, f'Más › {k} abre bien')
        pg.evaluate("()=>{masGo('')}")
    pg.evaluate("()=>{S.v='mas';S.sub='exis';draw()}"); pg.wait_for_timeout(150)
    pg.evaluate("()=>{S.sub='';draw()}")
    # al recargar, Más abre en las secciones
    pg.evaluate("()=>{S.v='mas';S.sub='rep';draw()}"); pg.reload(); pg.wait_for_timeout(1200)
    pg.evaluate("()=>{S.u={id:'a',nombre:'Jorge',rol:'admin'};S.us={a:S.u};S.v='mas';draw()}"); pg.wait_for_timeout(150)
    ck(pg.locator('.mg').count() == 4, 'al abrir la app, Más empieza en las secciones')
    print('errores:', errs); print('diálogos:', dl)
    ck(not errs, 'sin errores de JavaScript')
    b.close()
print('\nFALLAS:', len(fails))
for f in fails: print(' -', f)
