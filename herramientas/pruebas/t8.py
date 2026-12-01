# v131: imprimir o no la comanda al enviar el pedido (Más › Impresora › «Comanda al enviar el pedido»).
from playwright.sync_api import sync_playwright
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(D, '..', '..', 'index.html'))
FAKE = open(D + '/fakefb.js').read()
fails = []
def ck(c, m):
    print(('OK   ' if c else 'FALLA') + ' ' + m)
    if not c: fails.append(m)
USERS = "S.us={a:{id:'a',nombre:'Jorge',rol:'admin'},m1:{id:'m1',nombre:'Luis',rol:'mesero'}};"
# pide un caldo (cocina) y una cerveza (bebida) en la mesa 4
PEDIDO = "()=>{S.mesa='4';S.v='mesero';S.tk['4']=[];draw();abrir(M.findIndex(x=>x.n=='Caldo de camarón'));agregar();abrir(M.findIndex(x=>x.n=='Cerveza'));agregar();draw()}"
SOLO_COCINA = "()=>{S.mesa='5';S.v='mesero';S.tk['5']=[];draw();abrir(M.findIndex(x=>x.n=='Caldo de camarón'));agregar();draw()}"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 390, 'height': 844}); pg.add_init_script(FAKE)
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300)
    pg.evaluate("()=>{" + USERS + "S.u=S.us.a;S.v='mesas';window.__P=[];window.salida=function(d){__P.push(JSON.stringify(d))};draw()}")
    partes = lambda: [('COCINA' if '*** COCINA ***' in d else '') + ('BEBIDAS' if '*** BEBIDAS ***' in d else '') for d in pg.evaluate("__P")]

    # 1. como siempre: imprime cocina y bebidas
    ck(pg.evaluate("comM()") == 'todo', 'sin ajuste guardado, se imprime como siempre')
    pg.evaluate(PEDIDO); pg.evaluate("()=>{S.tkv=1;draw()}")
    ck('📨 Enviar e imprimir comanda' in pg.inner_text('.sheet'), 'el botón dice «Enviar e imprimir comanda»')
    pg.evaluate("__P.length=0;enviar(1)")
    ck(partes() == ['COCINABEBIDAS'], f'imprime la comanda de cocina y la de bebidas ({partes()})')

    # 2. pantalla de Impresora: el administrador elige
    pg.evaluate("()=>{S.v='mas';S.sub='impr';draw()}")
    tx = pg.inner_text('#app')
    ck('Comanda al enviar el pedido' in tx and 'pantalla Cocina' in tx, 'Más › Impresora tiene «Comanda al enviar el pedido»')
    pg.evaluate("__W.length=0"); pg.get_by_role('button', name='🚫 No imprimir', exact=True).click(); pg.wait_for_timeout(100)
    w = pg.evaluate("__W.map(x=>JSON.parse(JSON.stringify(x)))")
    ck(w and w[0][1] == 'config' and w[0][2] == 'ajustes' and w[0][3].get('com') == 'no', 'se guarda para todos los celulares (config/ajustes)')
    ck('on' in pg.get_attribute("button:has-text('🚫 No imprimir')", 'class'), 'queda marcado «No imprimir»')

    # 3. no imprimir
    pg.evaluate(PEDIDO); pg.evaluate("()=>{S.tkv=1;draw()}")
    ck('📨 Enviar sin imprimir' in pg.inner_text('.sheet'), 'el botón dice «Enviar sin imprimir»')
    pg.evaluate("__P.length=0;enviar(1)")
    ck(partes() == [] and pg.evaluate("S.lin.filter(l=>l.mesa=='4').length") >= 2, 'envía el pedido a cocina sin imprimir nada')
    ck('Enviado' in pg.evaluate("document.getElementById('toast').innerText"), 'avisa «Enviado»')
    pg.evaluate("__P.length=0;S.mesa='4';rcom(0)")
    ck(len(partes()) == 1, '«Reimprimir última comanda» sigue imprimiendo si se necesita')
    # también desde el aviso de «sin enviar»
    pg.evaluate(SOLO_COCINA); pg.evaluate("()=>{__P.length=0;S.pq={f:'mesas'};pqGo(1)}")
    ck(partes() == [] and not pg.evaluate("(S.tk['5']||[]).length"), 'desde el aviso «sin enviar» tampoco imprime')

    # 4. solo bebidas
    pg.evaluate("()=>{S.v='mas';S.sub='impr';draw()}")
    pg.get_by_role('button', name='🥤 Solo bebidas', exact=True).click(); pg.wait_for_timeout(80)
    pg.evaluate(PEDIDO); pg.evaluate("()=>{S.tkv=1;draw()}")
    ck('📨 Enviar e imprimir bebidas' in pg.inner_text('.sheet'), 'con bebidas en el pedido dice «Enviar e imprimir bebidas»')
    pg.evaluate("__P.length=0;enviar(1)")
    ck(partes() == ['BEBIDAS'], f'solo imprime la comanda de bebidas ({partes()})')
    pg.evaluate(SOLO_COCINA); pg.evaluate("()=>{S.tkv=1;draw()}")
    ck('📨 Enviar sin imprimir' in pg.inner_text('.sheet'), 'si no hay bebidas dice «Enviar sin imprimir»')
    pg.evaluate("__P.length=0;enviar(1)")
    ck(partes() == [], 'y no imprime una hoja vacía')

    # 5. otro usuario solo lo ve
    pg.evaluate("()=>{S.us.c1={id:'c1',nombre:'Monse',rol:'cajero'};S.u=S.us.c1;S.v='mas';S.sub='impr';draw()}")
    tx = pg.inner_text('#app')
    ck('solo se imprimen las bebidas' in tx and 'solo el administrador lo cambia' in tx and pg.locator("button:has-text('🚫 No imprimir')").count() == 0, 'la cajera ve cómo está, pero solo el administrador lo cambia')
    pg.evaluate("()=>{S.u=S.us.a;setSet('com','todo')}")
    ck(pg.evaluate("comM()") == 'todo', 'se puede regresar a imprimir todo')
    # 6. pantalla encendida en Mesas (v136, por celular)
    pg.evaluate("()=>{S.u=S.us.a;S.v='mas';S.sub='conf';draw()}")
    ck('Pantalla encendida (este celular)' in pg.inner_text('#app'), 'Configuración tiene «Pantalla encendida»')
    ck(not pg.evaluate("(S.v='mesas',wlWant())"), 'por omisión en Mesas no la deja encendida')
    pg.evaluate("()=>{S.v='mas';S.sub='conf';draw()}")
    pg.locator('.row', has_text='En Mesas, Pedido y Cobrar').get_by_role('button').click(); pg.wait_for_timeout(80)
    ck(pg.evaluate("CFG.mwl") is True and pg.evaluate("(S.v='mesas',wlWant())") and pg.evaluate("(S.v='mesero',wlWant())") and not pg.evaluate("(S.v='mas',wlWant())"), 'al activarla, Mesas, Pedido y Cobrar dejan la pantalla encendida (Más no)')
    ck(pg.evaluate("(S.v='cocina',wlWant())"), 'Cocina sigue igual')
    ck(not errs, f'sin errores de página {errs}')
    b.close()
print('\nFALLAS:', len(fails), fails)
