# Paquete 4 (v130): aviso al mesero, agotados que se borran solos, recibir mercancía sin costo,
# cierre del día, pantallas más ligeras y resumen del día guardado en el corte.
from playwright.sync_api import sync_playwright
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(D, '..', '..', 'index.html'))
FAKE = open(D + '/fakefb.js').read()
EXTRA = """
Object.defineProperty(navigator,'vibrate',{configurable:true,value:function(p){(window.__vib=window.__vib||[]).push(p);return true}});
Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>window.__vis||'visible'});
"""
fails = []
def ck(c, m):
    print(('OK   ' if c else 'FALLA') + ' ' + m)
    if not c: fails.append(m)
USERS = "S.us={a:{id:'a',nombre:'Jorge',rol:'admin'},m1:{id:'m1',nombre:'Luis',rol:'mesero'},m2:{id:'m2',nombre:'Ana',rol:'mesero'},k1:{id:'k1',nombre:'Panzón',rol:'cocina'}};"
ADMIN = "()=>{" + USERS + "S.u=S.us.a;S.v='mesas';draw()}"
W = lambda pg: pg.evaluate("__W.map(w=>JSON.parse(JSON.stringify(w)))")
def toast(pg):
    return pg.evaluate("(()=>{const t=document.getElementById('toast');return t.hidden?'':t.innerText})()")
def lineas(pg, docs):
    pg.evaluate("(D)=>{const q=__Q.find(q=>q.n=='lineas'&&q.w.some(w=>w[0]=='paid'));q.cb(__snap(D))}", docs)
def nested(x):
    if isinstance(x, list):
        return any(isinstance(y, list) or nested(y) for y in x)
    if isinstance(x, dict):
        return any(nested(v) for v in x.values())
    return False

with sync_playwright() as p:
    b = p.chromium.launch()
    def nueva(w=390):
        ctx = b.new_context(viewport={'width': w, 'height': 844}, has_touch=True, is_mobile=True)
        pg = ctx.new_page(); pg.add_init_script(FAKE); pg.add_init_script(EXTRA)
        pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file://" + SRC); pg.wait_for_timeout(1300); pg.evaluate(ADMIN); pg.wait_for_timeout(300)
        return pg, errs

    # =============================================================== 1. aviso al mesero
    pg, errs = nueva()
    pg.evaluate("()=>{S.u=S.us.m1;CFG.lst='mias';S.v='mesas';S.msg='';draw()}")
    now = pg.evaluate("Date.now()")
    L = lambda i, mesa, u, done=False, **k: dict(id=i, mesa=mesa, txt='1× Cóctel de camarón Grande' if i != 'l2' else '1× Tostada de pulpo', s='Cocina', t=10, at=now - 5 * 60000, p=160, paid=False, u=u, done=done, **k)
    base = [L('l1', '4', 'm1'), L('l2', '4', 'm1'), L('l3', '7', 'm2')]
    lineas(pg, base); pg.wait_for_timeout(100)
    lineas(pg, [L('l1', '4', 'm1', True, dt=now), L('l2', '4', 'm1', True, dt=now), L('l3', '7', 'm2', True, dt=now)])
    pg.wait_for_timeout(300)
    ck(toast(pg) == '', 'espera un momento por si cocina marca varios (no avisa de inmediato)')
    pg.wait_for_timeout(1500)
    t = toast(pg); print('aviso:', t)
    ck('Listo en cocina · Mesa 4' in t and 'Tostada de pulpo' in t and 'Cóctel de camarón' in t, 'avisa a Luis de sus dos platillos de la Mesa 4 en un solo aviso')
    ck('Mesa 7' not in t, 'no le avisa de la Mesa 7 (la pidió Ana)')
    ck(len(pg.evaluate("window.__vib||[]")) == 1, 'vibra una vez')
    pg.get_by_role('button', name='Ver mesa', exact=True).click(); pg.wait_for_timeout(200)
    ck(pg.evaluate("S.v") == 'mesero' and pg.evaluate("S.mesa") == '4', '«Ver mesa» abre la Mesa 4')
    ck('Entregado' in pg.inner_text('#app') and 'Listo:' in pg.inner_text('#app'), 'en la mesa se ve «Listo» con botón «Entregado»')
    # lo marcado en este mismo celular no avisa
    pg.evaluate("()=>{S.msg='';window.__vib=[]}")
    cur = [L('l1', '4', 'm1', True, dt=now), L('l2', '4', 'm1', True, dt=now), L('l3', '7', 'm2', True, dt=now), L('l4', '5', 'm1')]
    lineas(pg, cur); pg.wait_for_timeout(100)
    cur2 = cur[:3] + [L('l4', '5', 'm1', True, dt=now, __p=True)]
    lineas(pg, cur2); pg.wait_for_timeout(1700)
    ck(toast(pg) == '' and not pg.evaluate("(window.__vib||[]).length"), 'si se marcó listo en este mismo celular no avisa')
    # si cocina se arrepiente (Deshacer) antes del aviso, no avisa
    cur3 = cur[:3] + [L('l4', '5', 'm1', True, dt=now), L('l5', '5', 'm1')]
    lineas(pg, cur3); pg.wait_for_timeout(50)
    lineas(pg, cur3[:4] + [L('l5', '5', 'm1', True, dt=now)]); pg.wait_for_timeout(400)
    lineas(pg, cur3[:4] + [L('l5', '5', 'm1', False)]); pg.wait_for_timeout(1600)
    ck(toast(pg) == '', 'si cocina usa «Deshacer» enseguida, no avisa')
    # «Todo» y «No avisar»
    pg.evaluate("()=>{CFG.lst='todas';S.msg=''}")
    s4 = cur3[:4] + [L('l5', '5', 'm1', False), L('l6', '8', 'm2')]
    lineas(pg, s4); pg.wait_for_timeout(50)
    lineas(pg, s4[:5] + [L('l6', '8', 'm2', True, dt=now)]); pg.wait_for_timeout(1700)
    ck('Mesa 8' in toast(pg), 'con «Todo, de todas las mesas» avisa también lo de otros')
    pg.evaluate("()=>{CFG.lst='no';S.msg=''}")
    s5 = s4[:5] + [L('l6', '8', 'm2', True, dt=now), L('l7', '9', 'm1')]
    lineas(pg, s5); pg.wait_for_timeout(50)
    lineas(pg, s5[:6] + [L('l7', '9', 'm1', True, dt=now)]); pg.wait_for_timeout(1700)
    ck(toast(pg) == '', 'con «No avisar» no avisa')
    pg.evaluate("()=>{CFG.lst='mias';S.msg=''}")
    # con platillos sin enviar en la mesa actual, primero pregunta
    pg.evaluate("()=>{S.mesa='2';S.v='mesero';S.tk['2']=[{txt:'1× Refresco',p:32,s:'Barra',t:1,bar:true,n:'Refresco'}];draw()}")
    s6 = s5[:6] + [L('l7', '9', 'm1', True, dt=now), L('l8', '10', 'm1')]
    lineas(pg, s6); pg.wait_for_timeout(50)
    lineas(pg, s6[:7] + [L('l8', '10', 'm1', True, dt=now)]); pg.wait_for_timeout(1700)
    ck('Mesa 10' in toast(pg), 'avisa aunque esté en otra mesa')
    pg.get_by_role('button', name='Ver mesa', exact=True).click(); pg.wait_for_timeout(200)
    ck(pg.evaluate("S.pq&&S.pq.f") == 'm:10' and 'sin enviar' in pg.inner_text('.sheet'), 'si hay algo sin enviar, primero pregunta (no se pierde el pedido)')
    pg.evaluate("pqGo(0)"); pg.wait_for_timeout(150)
    ck(pg.evaluate("S.mesa") == '10' and pg.evaluate("S.v") == 'mesero' and pg.evaluate("S.tk['2'].length") == 1, '«Salir sin enviar» abre la Mesa 10 y lo de la Mesa 2 se queda guardado')
    # con la app en otra pantalla del celular: se guarda y avisa al volver
    pg.evaluate("()=>{S.msg='';window.__vis='hidden'}")
    s7 = s6[:7] + [L('l8', '10', 'm1', True, dt=now), L('l9', '11', 'm1')]
    lineas(pg, s7); pg.wait_for_timeout(50)
    lineas(pg, s7[:8] + [L('l9', '11', 'm1', True, dt=now)]); pg.wait_for_timeout(1700)
    ck(toast(pg) == '' and pg.evaluate("LPEND.includes('l9')"), 'con la app en segundo plano guarda el aviso')
    pg.evaluate("()=>{window.__vis='visible';document.dispatchEvent(new Event('visibilitychange'))}"); pg.wait_for_timeout(700)
    ck('Mesa 11' in toast(pg), 'al volver a la app sale el aviso')
    # con la app bloqueada: avisa después de entrar con su NIP
    pg.evaluate("()=>{S.msg='';S.u=null;draw()}")
    s8 = s7[:8] + [L('l9', '11', 'm1', True, dt=now), L('l10', '12', 'm1')]
    lineas(pg, s8); pg.wait_for_timeout(50)
    lineas(pg, s8[:9] + [L('l10', '12', 'm1', True, dt=now)]); pg.wait_for_timeout(1700)
    ck(toast(pg) == '', 'bloqueada no muestra nada')
    pg.evaluate("()=>{S.u=S.us.m1;S.v='mesas';draw()}"); pg.wait_for_timeout(400)
    ck('Mesa 12' in toast(pg), 'al entrar con su NIP le sale el aviso pendiente')
    # ajustes en Impresora
    pg.evaluate("()=>{S.u=S.us.a;S.v='mas';S.sub='impr';draw()}"); pg.wait_for_timeout(150)
    tx = pg.inner_text('#app')
    ck('Avisos de platillos listos (este celular)' in tx and 'Solo lo que yo pedí' in tx and 'Probar' in tx, 'en Impresora se elige cómo avisar en este celular')
    pg.get_by_role('button', name='No avisar', exact=True).click(); pg.wait_for_timeout(100)
    ck(pg.evaluate("CFG.lst") == 'no', 'el ajuste se guarda')
    pg.get_by_role('button', name='Solo lo que yo pedí', exact=True).click()
    ck(not errs, f'sin errores de página {errs}')
    pg.context.close()

    # =============================================================== 2. agotados
    pg, errs = nueva()
    i = pg.evaluate("M.findIndex(x=>x.n=='Pata de mula')")
    pg.evaluate(f"()=>{{__W.length=0;tg({i})}}")
    w = W(pg)
    ck(w and w[0][0] == 'set' and w[0][1] == 'agot' and w[0][3]['n'] == 'Pata de mula' and w[0][3]['u'] == 'a' and abs(w[0][3]['at'] - pg.evaluate('Date.now()')) < 5000, 'al marcar agotado guarda quién y a qué hora')
    pg.evaluate("()=>{S.v='mas';S.sub='agot';draw()}"); pg.wait_for_timeout(100)
    tx = pg.inner_text('#app')
    ck('Agotado ahora (1)' in tx and 'Agotado desde' in tx and 'Jorge' in tx, 'la pantalla muestra lo agotado arriba, desde qué hora y quién')
    ck('5:00 todo vuelve a estar disponible' in tx, 'explica que cada mañana se borra solo')
    pg.evaluate("__W.length=0"); pg.get_by_role('button', name='Ya hay', exact=True).click(); pg.wait_for_timeout(100)
    w = W(pg)
    ck(w and w[0][0] == 'delete' and w[0][2] == str(i) and not pg.evaluate("S.ag.size"), '«Ya hay» lo vuelve a poner disponible')
    d0 = pg.evaluate("dia0()")
    pg.evaluate("__W.length=0")
    pg.evaluate("(d0)=>{const q=__Q.find(q=>q.n=='agot');q.cb(__snap([{id:'5',n:'Pata de mula',at:Date.now(),u:'k1'},{id:'6',n:'Tostada',at:d0-3600e3,u:'a'},{id:'7',n:'Mojarra|Grande'}]))}", d0)
    pg.wait_for_timeout(100)
    ag = pg.evaluate("[...S.ag].sort()"); w = W(pg)
    ck(ag == ['Mojarra|Grande', 'Pata de mula'], f'lo de ayer ya no cuenta como agotado ({ag})')
    ck(['delete', 'agot', '6', None] in [x[:3] + [None] for x in w], 'borra de la base lo de ayer')
    mig = [x for x in w if x[0] == 'set' and x[2] == '7']
    ck(mig and mig[0][3].get('at', 0) > 0, 'a lo que estaba sin hora le pone la hora de hoy (se borrará mañana)')
    pg.evaluate("()=>{S.v='mas';S.sub='agot';draw()}"); pg.wait_for_timeout(100)
    ck('Panzón' in pg.inner_text('#app') and 'Mojarra · Grande' in pg.inner_text('#app'), 'muestra quién lo marcó y el nombre bonito de la variante')
    pg.evaluate("()=>{AGD['Pata de mula'].at=dia0()-1000;__W.length=0;agRevisa()}")
    ck(not pg.evaluate("S.ag.has('Pata de mula')") and any(x[0] == 'delete' and x[2] == '5' for x in W(pg)), 'al pasar las 5:00 de la mañana se quita solo')
    pg.evaluate("()=>{S.v='mas';S.sub='agot';draw()}"); pg.wait_for_timeout(80)
    pg.get_by_role('button', name='Todo disponible', exact=True).click(); pg.wait_for_timeout(100)
    ck(pg.evaluate("!!S.cfm"), '«Todo disponible» pide confirmar')
    pg.evaluate("__W.length=0;cfmR(1)"); pg.wait_for_timeout(100)
    ck(not pg.evaluate("S.ag.size") and any(x[0] == 'delete' and x[2] == '7' for x in W(pg)), 'y deja todo disponible')
    ck(not errs, f'sin errores de página {errs}')
    pg.context.close()

    # =============================================================== 3. recibir mercancía
    pg, errs = nueva()
    pg.evaluate("()=>{S.v='mas';S.sub='';draw()}")
    ck('Recibir mercancía' in pg.inner_text('#app'), 'Más › Inventario tiene «Recibir mercancía»')
    pg.evaluate("masGo('recibir')"); pg.wait_for_timeout(100)
    tx = pg.inner_text('#app')
    ck('¿Qué llegó?' in tx and 'Pulpo' in tx and 'Pacotilla' in tx and 'Al recibir mariscos' in tx, 'la pantalla tiene los mariscos de siempre y los pasos de recepción')
    q0 = pg.evaluate("(S.inv['Pulpo']||{}).q||0")
    pg.locator('.chip', has_text='Pulpo').first.click(); pg.wait_for_timeout(80)
    pg.fill('#rcq', '5'); pg.evaluate("__W.length=0")
    pg.get_by_role('button', name='📥 Registrar lo que llegó').click(); pg.wait_for_timeout(150)
    w = W(pg); rr = pg.evaluate("rendDe('Pulpo')")
    cp = [x for x in w if x[1] == 'compras']
    ck(cp and cp[0][0] == 'set' and cp[0][3]['pc'] is True and cp[0][3]['c'] == 0 and cp[0][3]['q'] == 5, 'guarda la compra como «por costear» (cantidad sí, costo pendiente)')
    q1 = pg.evaluate("S.inv['Pulpo'].q")
    ck(abs(q1 - (q0 + 5 * rr)) < 1e-6, f'entra al inventario en ese momento ({q0} → {q1}, rendimiento {rr})')
    ck('📥 Recibido: 5 kg de Pulpo' in toast(pg), 'avisa lo recibido')
    tx = pg.inner_text('#app')
    ck('Por costear (1)' in tx and 'Guardar costo' in tx, 'aparece en «Por costear»')
    pid = cp[0][2]
    pg.evaluate("()=>{S.sub='';draw()}"); pg.wait_for_timeout(80)
    ck(pg.evaluate("[...document.querySelectorAll('.mb')].find(b=>b.textContent.includes('Recibir')).querySelector('.bd').textContent") == '1', 'el botón de Más muestra cuántas faltan de costo')
    pg.evaluate("masGo('recibir')")
    pg.get_by_role('button', name='Guardar costo').click(); pg.wait_for_timeout(100)
    ck('Escribe el costo' in toast(pg), 'sin costo no guarda y lo dice')
    pg.fill('.pcf input', '900'); pg.evaluate("__W.length=0")
    pg.get_by_role('button', name='Guardar costo').click(); pg.wait_for_timeout(150)
    w = W(pg)
    up = [x for x in w if x[1] == 'compras' and x[2] == pid]
    ck(up and up[0][3]['c'] == 900 and up[0][3]['pc'] == {'__fv': 'delete'}, 'al poner el costo se actualiza la misma compra (no se crea otra)')
    ins = [x for x in w if x[1] == 'insumos' and x[0] == 'update']
    ck(ins and 'h' in ins[0][3] and 'cu' in ins[0][3] and 'q' not in ins[0][3], 'actualiza el costo del insumo sin volver a sumar cantidad')
    g = [x for x in w if x[1] == 'movs']
    ck(g and g[0][3]['tipo'] == 'gasto' and g[0][3]['m'] == 900 and g[0][3]['cat'] == pg.evaluate("GPC") and not g[0][3].get('fc'), 'registra el gasto «Pago de compra» de la caja')
    ck('Por costear' not in pg.inner_text('#app'), 'ya no aparece en «Por costear»')
    # quitar una recepción hecha por error
    pg.evaluate("()=>{S.rcb={n:'Limón',q:'3'};recOk()}"); pg.wait_for_timeout(80)
    lq0 = pg.evaluate("S.inv['Limón'].q"); pid2 = pg.evaluate("pcL()[0].id")
    pg.get_by_role('button', name='Quitar', exact=True).click(); pg.wait_for_timeout(80)
    ck(pg.evaluate("!!S.cfm"), '«Quitar» pide confirmar')
    pg.evaluate("__W.length=0;cfmR(1)"); pg.wait_for_timeout(100)
    w = W(pg)
    ck(abs(pg.evaluate("S.inv['Limón'].q") - (lq0 - 3 * pg.evaluate("rendDe('Limón')"))) < 1e-6 and any(x[0] == 'delete' and x[2] == pid2 for x in w), 'quitar resta del inventario y borra la recepción')
    # compra del día sin costo en Inventario
    pg.evaluate("()=>{__W.length=0;S.fi={n:'Limón',q:'2',c:'',pago:'caja'};comprar()}"); pg.wait_for_timeout(100)
    w = W(pg)
    ck(any(x[1] == 'compras' and x[3].get('pc') for x in w) and not any(x[1] == 'movs' for x in w), 'en Inventario, una compra sin costo también queda «por costear» y sin gasto')
    ck('Recibido sin costo' in toast(pg), 'y lo explica')
    pg.evaluate("()=>{S.sub='inv';draw()}"); pg.wait_for_timeout(80)
    ck('Por costear (1)' in pg.inner_text('#app') and 'Déjalo vacío' in pg.inner_text('#app'), 'Inventario muestra lo «por costear» y explica dejar el costo vacío')
    # importar el Excel: reconoce lo ya recibido
    pg.evaluate("()=>{S.rcb={n:'Pulpo',q:'4.8'};recOk()}"); pg.wait_for_timeout(80)
    hoy = pg.evaluate("new Date().toISOString().slice(0,10)")
    pp0 = pg.evaluate("S.inv['Pulpo'].q"); pl0 = pg.evaluate("S.inv['Limón'].q")
    pg.evaluate("(f)=>{S.imp={rows:[{sh:'Mariscos',raw:'PULPO',q:5,c:180,on:true,i:'Pulpo',f:1,k:'pulpo',n:'Pulpo'},{sh:'Verdura',raw:'LIMON',q:2,c:30,on:true,i:'Limón',f:1,k:'limon',n:'Limón'},{sh:'Verdura',raw:'CEBOLLA',q:3,c:20,on:true,i:'Cebolla',f:1,k:'cebolla',n:'Cebolla'}],fecha:f,file:'compra lunes.xlsx',pago:'caja'};S.sub='inv';draw()}", hoy)
    pg.wait_for_timeout(120)
    tx = pg.inner_text('#app')
    ck(tx.count('Ya se recibió sin costo') == 2, 'en la importación marca los dos renglones que ya se recibieron')
    ck('La nota dice 5 kg y se recibieron 4.8 kg' in tx, 'avisa la diferencia entre la nota y lo pesado')
    ck(pg.evaluate("S.imp.rows[0].rc.length") == 1 and pg.evaluate("S.imp.rows[1].rc.length") == 1 and not pg.evaluate("S.imp.rows[2].rc"), 'los marca solos (cebolla no tiene nada pendiente)')
    pg.evaluate("__W.length=0;impReg0()"); pg.wait_for_timeout(150)
    w = W(pg)
    adds = [x for x in w if x[0] == 'add' and x[1] == 'compras']
    ck([x[3]['n'] for x in adds] == ['Cebolla'], f'solo la cebolla se registra como compra nueva ({[x[3]["n"] for x in adds]})')
    sets = [x for x in w if x[1] == 'compras' and x[0] == 'set']
    ck(sorted(x[3]['c'] for x in sets) == [60, 900], f'a lo ya recibido solo le pone el costo de la nota ({[x[3]["c"] for x in sets]})')
    ck(abs(pg.evaluate("S.inv['Pulpo'].q") - pp0) < 1e-6 and abs(pg.evaluate("S.inv['Limón'].q") - pl0) < 1e-6, 'el pulpo y el limón no se suman dos veces al inventario')
    g = [x for x in w if x[1] == 'movs']
    ck(len(g) == 1 and g[0][3]['m'] == 1020, f'un solo gasto por el total de la nota ({[x[3]["m"] for x in g]})')
    ck('solo se les puso el costo' in toast(pg), f'el aviso lo explica ({toast(pg)!r})')
    ck(not pg.evaluate("pcN()"), 'ya no queda nada por costear')
    # se puede desmarcar: entonces sí se suma
    pg.evaluate("()=>{S.rcb={n:'Pulpo',q:'2'};recOk()}")
    pg.evaluate("(f)=>{S.imp={rows:[{sh:'Mariscos',raw:'PULPO',q:3,c:180,on:true,i:'Pulpo',f:1,k:'pulpo',n:'Pulpo'}],fecha:f,file:'otra.xlsx',pago:'aparte'};S.sub='inv';draw()}", hoy)
    pg.wait_for_timeout(80)
    pg.locator('.chip', has_text='✓ 2 kg').click(); pg.wait_for_timeout(80)
    ck('Sin marcar: se suma como compra nueva' in pg.inner_text('#app'), 'se puede desmarcar si es otra compra')
    pg.evaluate("__W.length=0;impReg0()"); pg.wait_for_timeout(100)
    ck(any(x[0] == 'add' and x[1] == 'compras' and x[3]['n'] == 'Pulpo' for x in W(pg)) and pg.evaluate("pcN()") == 1, 'desmarcado: se registra como compra nueva y lo recibido sigue por costear')
    # compras: etiqueta «costo pendiente»
    pg.evaluate("()=>{S.cm={a:0,b:Date.now(),l:[{_id:'x1',n:'Pulpo',q:2,c:0,pc:true,at:Date.now(),por:'a'}]};S.sub='compras';draw()}"); pg.wait_for_timeout(80)
    ck('costo pendiente' in pg.inner_text('#app'), 'en Compras se ve «costo pendiente»')
    # permiso
    pg.evaluate("()=>{S.u=S.us.k1;S.v='mas';S.sub='';draw()}")
    ck('Recibir' not in pg.inner_text('#app'), 'cocina no recibe mercancía si no tiene el permiso')
    pg.evaluate("()=>{S.us.k1.ex='recibir';S.u=S.us.k1;draw()}")
    ck('Recibir mercancía' in pg.inner_text('#app'), 'con el permiso «Recibir mercancía» ya puede')
    pg.evaluate("masGo('recibir')"); pg.wait_for_timeout(80)
    ck('Guardar costo' not in pg.inner_text('#app') and 'El encargado de compras le pone el costo' in pg.inner_text('#app'), 'quien solo recibe no ve costos')
    ck(not errs, f'sin errores de página {errs}')
    pg.context.close()

    # =============================================================== 4. cierre del día
    pg, errs = nueva()
    pg.evaluate("()=>{S.lin=[{id:'o1',mesa:'3',txt:'1× Cerveza',p:45,at:Date.now()-3e5,done:true,bar:true,ent:true,paid:false,u:'a'}];S.v='mas';S.sub='';draw()}")
    ck('Cierre del día' in pg.inner_text('#app'), 'Más › Caja tiene «Cierre del día»')
    pg.evaluate("masGo('cierre')"); pg.wait_for_timeout(120)
    tx = pg.inner_text('#app')
    print(tx[:700])
    ck('Sistema y caja' in tx and 'Cocina' in tx and 'Local' in tx and 'Cerrar el gas' in tx and 'Cerrar puertas y candados' in tx, 'tiene los pasos del manual: sistema y caja, cocina y local')
    ck('1 mesa abierta: Mesa 3' in tx and 'Falta contar el efectivo' in tx, 'revisa solo las mesas abiertas y el corte')
    tot = pg.evaluate("cieEst().tot"); ok0 = pg.evaluate("cieEst().ok")
    pg.evaluate("__W.length=0"); pg.check('#ck_gas'); pg.wait_for_timeout(100)
    w = W(pg)
    ck(w and w[0][1] == 'config' and w[0][2] == 'cierre' and 'gas' in w[0][3]['k'] and w[0][3]['k']['gas']['u'] == 'a', 'palomear guarda quién lo hizo (se ve en todos los celulares)')
    ck('✓ Jorge' in pg.inner_text('#app') and pg.evaluate("cieEst().ok") == ok0 + 1, 'se ve quién y a qué hora, y sube el avance')
    pg.evaluate("__W.length=0"); pg.check('#ck_basura'); pg.wait_for_timeout(80)
    w = W(pg)
    ck(w and list(w[0][3].keys()) == ['k'] and list(w[0][3]['k'].keys()) == ['basura'], 'el segundo paso solo agrega lo suyo (no borra lo de otros)')
    pg.evaluate("__W.length=0"); pg.uncheck('#ck_gas'); pg.wait_for_timeout(80)
    w = W(pg)
    ck(w and w[0][3]['k']['gas'] == {'__fv': 'delete'}, 'se puede despalomear')
    pg.get_by_role('button', name='🌙 Terminar el cierre').click(); pg.wait_for_timeout(100)
    m = pg.evaluate("S.cfm&&S.cfm.m") or ''
    ck('Faltan' in m and '• Contar el efectivo y hacer el corte' in m, 'al terminar con pendientes, dice cuáles faltan')
    pg.evaluate("__W.length=0;cfmR(1)"); pg.wait_for_timeout(100)
    w = W(pg)
    ck(w and w[0][3].get('fin', {}).get('u') == 'a', 'guarda que se terminó el cierre, quién y cuántos faltaron')
    ck('Cierre terminado a las' in pg.inner_text('#app'), 'muestra el cierre terminado')
    # diferencia en el corte sin motivo
    pg.evaluate("()=>{S.cortes=[{id:'c9',at:Date.now()-6e4,u:'a',dif:-50,esp:1000,co:950}];S.lin=[];draw()}"); pg.wait_for_timeout(80)
    tx = pg.inner_text('#app')
    ck('Diferencia de -$50 sin motivo' in tx and pg.locator('#cmot').count() == 1, 'si el corte tuvo diferencia sin motivo, lo pide')
    pg.fill('#cmot', 'Faltó anotar el hielo'); pg.evaluate("__W.length=0")
    pg.get_by_role('button', name='Guardar motivo').click(); pg.wait_for_timeout(350)
    w = W(pg)
    ck(w and w[0][1] == 'cortes' and w[0][2] == 'c9' and w[0][3] == {'mot': 'Faltó anotar el hielo'}, 'el motivo se guarda en el corte')
    ck('motivo: Faltó anotar el hielo' in pg.inner_text('#app'), 'y se ve en la lista')
    # día nuevo: empieza vacío
    pg.evaluate("()=>{S.cie={d:'2020-01-01',k:{gas:{u:'a',at:1}},fin:{u:'a',at:1,f:0}};draw()}")
    ck(pg.evaluate("cieEst().ok") < pg.evaluate("cieEst().tot") and 'Cierre terminado' not in pg.inner_text('#app'), 'cada día empieza la lista desde cero')
    pg.evaluate("__W.length=0"); pg.check('#ck_luces'); pg.wait_for_timeout(80)
    w = W(pg)
    ck(w and set(w[0][3].keys()) == {'d', 'k'} and list(w[0][3]['k'].keys()) == ['luces'], 'el primer paso del día reemplaza la lista de ayer')
    # cocina ve el cierre
    pg.evaluate("()=>{S.u=S.us.k1;S.v='mas';S.sub='cierre';draw()}"); pg.wait_for_timeout(80)
    tx = pg.inner_text('#app')
    ck('Cerrar el gas' in tx and 'Hacer el corte' not in tx, 'cocina ve la lista pero no el botón del corte')
    ck(not errs, f'sin errores de página {errs}')
    pg.context.close()

    # =============================================================== 5. pantallas más ligeras
    pg, errs = nueva()
    pg.evaluate("()=>{S.u=S.us.k1;S.lin=[{id:'k1',mesa:'4',txt:'1× Caldo de camarón',s:'Cocina',t:12,at:Date.now()-65e3,p:150,paid:false,u:'m1'}];S.v='cocina';draw();window.__nd=0;const d=window.draw;window.draw=function(){window.__nd++;return d.apply(this,arguments)}}")
    t1 = pg.inner_text('.kh .t'); pg.wait_for_timeout(2300); t2 = pg.inner_text('.kh .t')
    nd = pg.evaluate("window.__nd")
    ck(t1 != t2, f'el reloj de cocina sigue avanzando cada segundo ({t1} → {t2})')
    ck(nd == 0, f'sin redibujar toda la pantalla cada segundo ({nd} veces en 2.3 s)')
    pg.evaluate("()=>{LDR=Date.now()-16000}"); pg.wait_for_timeout(1200)
    ck(pg.evaluate("window.__nd") >= 1, 'cada 15 s sí redibuja (para «retrasado» y «Nuevo»)')
    pg.evaluate("()=>{S.u=S.us.a;S.v='mesas';window.draw.call(window);window.__nd=0}"); pg.wait_for_timeout(2300)
    ck(pg.evaluate("window.__nd") == 0, 'Mesas tampoco se redibuja cada segundo')
    pg.evaluate("()=>{LDR=Date.now()-21000}"); pg.wait_for_timeout(1200)
    ck(pg.evaluate("window.__nd") >= 1, 'Mesas se actualiza cada 20 s')
    ck(not errs, f'sin errores de página {errs}')
    pg.context.close()

    # =============================================================== 6. resumen del día en el corte
    pg, errs = nueva()
    pg.evaluate("()=>{S.v='mas';S.sub='corte';draw()}"); pg.wait_for_timeout(120)  # v180: S.hoy se lee al entrar al corte
    pg.evaluate("""()=>{const n=Date.now(),h=36e5;S.cortes=[];
      S.hoy=[{id:'l1',n:'Cóctel de camarón',c:'Cócteles',txt:'1× Cóctel de camarón Grande',p:250,at:n-3.5*h,u:'m1',paid:true},
             {id:'l2',n:'Cerveza',c:'Bebidas',txt:'2× Cerveza Victoria',p:110,at:n-3.4*h,u:'m1',paid:true},
             {id:'l3',n:'Caldo de camarón',c:'Caldos',txt:'1× Caldo de camarón',p:180,at:n-2.5*h,u:'m2',paid:true},
             {id:'l4',n:'Tostada',c:'Entradas',txt:'1× Tostada de pulpo',p:0,po:65,cort:'Cortesía a cliente',at:n-2.5*h,u:'m2',paid:true},
             {id:'l5',n:'Tostada',c:'Entradas',txt:'1× Tostada de pulpo',p:65,at:n-1*h,u:'m2',paid:true,np:true,npa:n-0.5*h}];
      S.pagC=[{id:'p1',mesa:'4',at:n-3*h,tot:396,pp:36,ds:0,sub:360,met:'Efectivo',lids:['l1','l2']},{id:'p2',mesa:'6',at:n-2*h,tot:180,pp:0,ds:0,sub:180,met:'Tarjeta',lids:['l3','l4']},{id:'p3',mesa:'8',at:n-1.5*h,tot:99,pp:0,met:'Efectivo',lids:[],anul:true}];S.pag=S.pagC.slice();
      S.movC=[{id:'g1',at:n-1*h,tipo:'gasto',c:'Hielo',m:80,cat:'Bebidas'},{id:'g2',at:n-0.9*h,tipo:'gasto',c:'Gas',m:500,fc:true,cat:'Gas'},{id:'g3',at:n-0.8*h,tipo:'nomina',c:'Sueldo Luis',m:300}];S.movs=S.movC.slice();
      S.cj={f:'1000',c:'',d:{},x:'',t:'gasto',n:'',m:''};S.v='mas';S.sub='corte';draw()}""")
    pg.evaluate("()=>{__W.length=0;S.cgOk=1;corteC()}"); pg.wait_for_timeout(150)
    w = W(pg)
    ct = [x for x in w if x[1] == 'cortes']
    ck(ct and ct[0][0] == 'set' and 'res' in ct[0][3], 'el corte guarda el resumen del día')
    r = ct[0][3]['res'] if ct else {}
    print('res:', json.dumps(r, ensure_ascii=False)[:600])
    ck(r.get('v') == 540 and r.get('pt') == 576 and r.get('ef') == 396 and r.get('tj') == 180 and r.get('pp') == 36 and r.get('nc') == 2, 'ventas, cobrado, efectivo, tarjeta, propinas y cuentas cuadran')
    ck(r.get('ct') == 65 and r.get('np') == 65 and r.get('an') == 99, 'cortesías, «se fue sin pagar» y anuladas aparte')
    ck(r.get('ga') == 580 and r.get('no') == 300 and sorted((x['c'], x['m']) for x in r.get('gc', [])) == [('Bebidas', 80), ('Gas', 500)], 'gastos por categoría (también lo pagado aparte) y nómina')
    pl = {x['n']: (x['q'], x['p']) for x in r.get('pl', [])}
    ck(pl.get('Cerveza') == (2, 110) and pl.get('Cóctel de camarón') == (1, 250) and 'Tostada' not in pl, f'platillos vendidos con cantidad (sin cortesías) {pl}')
    vu = {x['u']: x['p'] for x in r.get('vu', [])}
    ck(vu == {'m1': 360, 'm2': 180}, f'ventas por quien tomó la orden {vu}')
    ck(sum(x['p'] for x in r.get('hr', [])) == 540 and sum(x['p'] for x in r.get('vc', [])) == 540, 'por hora y por categoría suman lo vendido')
    ck(not nested(ct[0][3]) and 'undefined' not in json.dumps(ct[0][3]), 'sin listas dentro de listas ni datos vacíos (Firestore lo aceptaría)')
    t = toast(pg)
    ck('Corte cerrado' in t and 'Seguir con el cierre' in t, 'al cerrar el corte ofrece seguir con el cierre del día')
    pg.get_by_role('button', name='🌙 Seguir con el cierre').click(); pg.wait_for_timeout(100)
    ck(pg.evaluate("S.sub") == 'cierre', 'y lo abre')
    # motivo de la diferencia en el corte
    pg.evaluate("()=>{S.cortes=[];S.cj={f:'1000',c:'',d:{'500':2},x:'',t:'gasto',n:'',m:''};S.sub='corte';draw()}"); pg.wait_for_timeout(80)
    ck(pg.locator('input[placeholder^="Motivo de la diferencia"]').count() == 1, 'con diferencia en el conteo pide el motivo')
    pg.fill('input[placeholder^="Motivo de la diferencia"]', 'Se pagó el gas con caja')
    pg.evaluate("()=>{__W.length=0;S.cgOk=1;corteC()}"); pg.wait_for_timeout(100)
    ct = [x for x in W(pg) if x[1] == 'cortes']
    ck(ct and ct[0][3].get('mot') == 'Se pagó el gas con caja', 'el motivo queda guardado en el corte')
    # compras sin costo antes del corte
    pg.evaluate("()=>{S.cpc=[{id:'pc1',n:'Pulpo',q:5,c:0,pc:true,at:Date.now()}];S.cg=0;S.cgOk=0;corteC()}"); pg.wait_for_timeout(100)
    tx = pg.inner_text('.sheet') if pg.locator('.sheet').count() else ''
    ck('compra recibida sin costo' in tx and 'Poner costo' in tx, 'antes del corte avisa las compras recibidas sin costo')
    pg.evaluate("()=>{S.cg=0;S.cpc=[];draw()}")
    ck(not errs, f'sin errores de página {errs}')
    pg.context.close()

    # =============================================================== 7. reportes de mes y año rápidos
    pg, errs = nueva()
    pg.evaluate("""()=>{const n=Date.now(),d=864e5,R=(v,nc)=>({v,pt:v*1.05,ef:v*.6,tj:v*.45,pp:v*.05,ds:0,nc,an:0,ct:20,np:0,ga:300,no:200,gc:[{c:'Bebidas',m:100},{c:'Gas',m:200}],vc:[{c:'Cócteles',q:5,p:v*.6},{c:'Bebidas',q:9,p:v*.4}],pl:[{n:'Cóctel de camarón',c:'Cócteles',q:5,p:v*.6},{n:'Cerveza',c:'Bebidas',q:9,p:v*.4}],hr:[{h:14,q:8,p:v*.7},{h:15,q:6,p:v*.3}],vu:[{u:'m1',q:10,p:v}],a:0,d:'x',ver:1});
      const dd=new Date();const ini=new Date(dd.getFullYear(),dd.getMonth(),1).getTime();
      S.cortes=[{id:'k1',at:Math.max(ini+6*36e5,n-2*d),u:'a',res:R(5000,20)},{id:'k2',at:Math.max(ini+7*36e5,n-1*d),u:'a',dif:0},{id:'k3',at:Math.max(ini+8*36e5,n-1.5*d),u:'a',res:R(9999,9),reab:{at:1,u:'a'}}];S.pagC=[];S.pag=[];S.movC=[];S.movs=[];
      S.rg={t:'mes',o:0,d1:'',d2:''};S.rp=null;S.v='mas';S.sub='rep';draw()}""")
    pg.wait_for_timeout(400)
    tx = pg.inner_text('#app')
    print(tx[:900])
    ck(pg.evaluate("S.rp&&S.rp.rs") == 1, 'el mes se arma con los resúmenes de los cortes')
    ck('1 día sin resumen guardado' in tx and 'Completar resúmenes' in tx, 'avisa los días viejos sin resumen y ofrece completarlos')
    ck('$5,000' in tx or '$5000' in tx, 'suma la venta de los días con resumen')
    ck('9999' not in tx and '$9,999' not in tx, 'no cuenta los cortes reabiertos')
    ck('Ventas por hora del pedido' in tx and 'Ventas por quien tomó la orden' in tx and 'Luis' in tx, 'muestra horas con más venta y ventas por mesero')
    ck('📊 Ver detalle completo' in tx, 'ofrece el detalle completo del mes')
    rec = pg.evaluate("[...document.querySelectorAll('#app div')].find(d=>d.textContent=='Recibos')")
    nrec = pg.evaluate("(()=>{const e=[...document.querySelectorAll('#app div')].find(d=>/^\\d+$/.test(d.textContent)&&d.nextSibling&&String(d.nextSibling.textContent).startsWith('Recibos'));return e?+e.textContent:null})()")
    ck(nrec == 20, f'la gráfica cuenta las cuentas cobradas, no los días ({nrec})')
    lecturas = pg.evaluate("__Q.length")
    pg.evaluate("__W.length=0")
    pg.get_by_role('button', name='Completar resúmenes').click(); pg.wait_for_timeout(100)
    ck(pg.evaluate("!!S.cfm") and 'registros de la cuota' in (pg.evaluate("S.cfm.m") or ''), 'antes de completar dice cuántas lecturas gasta')
    pg.evaluate("cfmR(1)"); pg.wait_for_timeout(400)
    w = W(pg)
    ck(any(x[1] == 'cortes' and x[2] == 'k2' and 'res' in x[3] for x in w), 'completa el resumen del corte viejo')
    ck('Resúmenes completados: 1 día' in toast(pg), 'y lo avisa')
    pg.get_by_role('button', name='📊 Ver detalle completo').click(); pg.wait_for_timeout(400)
    tx = pg.inner_text('#app')
    ck(pg.evaluate("!!(S.rp&&S.rp.l)") and 'Estado de resultados' in tx and '⚡ Ver resumen rápido' in tx, 'el detalle del mes sigue igual (estado de resultados) y se puede regresar al rápido')
    pg.get_by_role('button', name='Año', exact=True).click(); pg.wait_for_timeout(400)
    tx = pg.inner_text('#app')
    ck(pg.evaluate("S.rp&&S.rp.rs") == 1 and 'Ver detalle completo' not in tx and 'elige un mes' in tx, 'el año siempre es rápido (el detalle es por mes)')
    pg.get_by_role('button', name='Hoy', exact=True).click(); pg.wait_for_timeout(400)
    ck(pg.evaluate("!!(S.rp&&S.rp.l)") and not pg.evaluate("S.rp.rs"), 'Hoy sigue con el reporte de siempre')
    ck(not errs, f'sin errores de página {errs}')
    pg.context.close()
    b.close()
print('\nFALLAS:', len(fails), fails)
