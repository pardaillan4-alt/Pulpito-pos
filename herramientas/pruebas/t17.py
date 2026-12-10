# v154: pedidos por internet. El POS publica el menú (publico/menu), la página /pedir/ arma y manda el pedido (pedidosweb)
# y el POS lo acepta (va a cocina como pedido con nombre para llevar) o lo rechaza. Todo lo que escribe el cliente se limpia.
from playwright.sync_api import sync_playwright
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(D, '..', '..', 'index.html'))
PED = os.path.normpath(os.path.join(os.path.dirname(SRC), 'pedir', 'index.html'))
FAKE = open(D + '/fakefb.js').read()
fails = []
def ck(c, m):
    print(('OK   ' if c else 'FALLA') + ' ' + m)
    if not c: fails.append(m)
def anidadas(o):
    if isinstance(o, list): return any(isinstance(x, list) or anidadas(x) for x in o)
    if isinstance(o, dict): return any(anidadas(v) for v in o.values())
    return False
PFAKE = """
window.__ADD=[];window.__CB={};window.__LAST=null;
(function(){const db={collection:n=>({doc:id=>({onSnapshot:(cb,err)=>{__CB[n+'/'+id]=cb;setTimeout(()=>cb(n=='publico'?(window.__MENU?{exists:true,data:()=>JSON.parse(JSON.stringify(window.__MENU))}:{exists:false,data:()=>null}):{exists:true,data:()=>({...window.__LAST,est:'nuevo'})}),0);return()=>{}}}),
 add:x=>{__ADD.push(JSON.parse(JSON.stringify(x)));window.__LAST=x;return Promise.resolve({id:'w1'})}})};
 Object.defineProperty(window,'firebase',{configurable:true,get:()=>({initializeApp(){},firestore:()=>db}),set(){}})})();
"""
with sync_playwright() as p:
    b = p.chromium.launch()
    # ---------- POS: publica el menú ----------
    pg = b.new_page(viewport={'width': 390, 'height': 844}); pg.add_init_script(FAKE)
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300)
    pg.evaluate("""()=>{S.us={a:{id:'a',nombre:'Jorge',rol:'admin'},m:{id:'m',nombre:'Luis',rol:'mesero'}};S.u=S.us.a;S.v='mas';draw()}""")
    pg.wait_for_timeout(200)
    ck('Pedidos por internet' in pg.inner_text('#app'), 'el administrador ve «Pedidos por internet» en Más')
    pg.evaluate("__W.length=0;WPUB='';webPub()"); pg.wait_for_timeout(100)
    ck(not [x for x in pg.evaluate("__W") if x[1] == 'publico'], 'no publica nada mientras no se encienda')
    pg.evaluate("masGo('web')"); pg.wait_for_timeout(100)
    pg.get_by_role('button', name='✓ Sí, recibir pedidos').click(); pg.wait_for_timeout(150)
    ck(pg.evaluate("S.set.web===true"), 'se enciende desde Más › Pedidos por internet')
    pg.evaluate("AGD['Tostada|Pulpo']={at:Date.now(),u:'a'};S.ag.add('Tostada|Pulpo');__W.length=0;WPUB='';webPub()"); pg.wait_for_timeout(150)
    w = [x for x in pg.evaluate("__W.map(x=>JSON.parse(JSON.stringify(x)))") if x[1] == 'publico' and x[2] == 'menu']
    ck(len(w) == 1, 'publica el menú en publico/menu')
    MN = w[0][3] if w else {}
    names = [x['n'] for x in MN.get('it', [])]
    ck(MN.get('on') is True and 'Tostada' in names and 'Cerveza' not in names and 'Vino' not in names, 'menú encendido, sin cerveza ni vino')
    t = next((x for x in MN.get('it', []) if x['n'] == 'Tostada'), {})
    ck(any(v['l'] == 'Pulpo' and v['a'] for v in t.get('v', [])) and any(m['l'] == 'Diabla' and m['p'] == 15 for m in t.get('m', [])), 'lleva agotados y extras con precio (Diabla +15)')
    r = next((x for x in MN.get('it', []) if x['n'] == 'Refresco'), {})
    ck(not any(m['l'] == 'Empleado' for m in r.get('m', [])), 'no publica el descuento de empleado')
    ck(not anidadas(MN), 'sin listas dentro de listas (Firestore las rechaza)')
    pg.evaluate("__W.length=0;webPub()"); pg.wait_for_timeout(100)
    ck(not [x for x in pg.evaluate("__W") if x[1] == 'publico'], 'no vuelve a escribir si nada cambió')
    # ---------- página del cliente ----------
    MN2 = dict(MN); MN2['h'] = ['00:00', '23:59']
    c = b.new_page(viewport={'width': 390, 'height': 844}); c.add_init_script(PFAKE); c.add_init_script('window.__MENU=' + json.dumps(MN2))
    c.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    cerr = []; c.on("pageerror", lambda e: cerr.append(str(e)))
    c.goto("file://" + PED); c.wait_for_timeout(700)
    ck('Tostada' in c.inner_text('#app') and 'Abierto' in c.inner_text('#est'), 'la página carga el menú y dice que está abierto')
    c.locator('.it', has_text='Tostada').first.click(); c.wait_for_timeout(100)
    ck(c.get_by_role('radio', name='Pulpo · agotado').is_disabled(), 'lo agotado no se puede elegir')
    c.get_by_role('radio', name='Camarón').click(); c.locator('#ov .op', has_text='Diabla').click()
    c.get_by_role('button', name='Uno más').click(); c.wait_for_timeout(50)
    ck('Agregar · $134' in c.inner_text('#ov'), 'precio con extra y cantidad: 2 × (52 + 15) = $134')
    c.locator('#cm').fill('bien <b>dorada</b>'); c.get_by_role('button', name='Agregar · $134').click(); c.wait_for_timeout(100)
    c.locator('.it', has_text='Cóctel campechano').click(); c.wait_for_timeout(50)
    c.get_by_role('radio', name='Grande').click(); c.locator('#ov .ops .op', has_text='Pulpo').first.click(); c.wait_for_timeout(50)
    ck('Agregar · $165' in c.inner_text('#ov'), 'campechano grande con pulpo: 115 + 50 = $165 (igual que el POS)')
    c.get_by_role('button', name='Agregar · $165').click(); c.wait_for_timeout(100)
    ck('Ver mi pedido (3)' in c.inner_text('#ov') and '$299' in c.inner_text('#ov'), 'barra del pedido: 3 cosas, $299')
    c.get_by_role('button', name='Ver mi pedido (3)').click(); c.wait_for_timeout(100)
    ck(c.locator('#env').is_disabled(), 'no deja enviar sin nombre y WhatsApp')
    c.locator('#nom').fill('Ana <script>'); c.locator('#tel').fill('55 1234 5678')
    c.locator('#nota').fill('<img src=x onerror=alert(1)> sin picante'); c.wait_for_timeout(50)
    ck(not c.locator('#env').is_disabled(), 'con nombre y 10 dígitos ya deja enviar')
    c.locator('#env').click(); c.wait_for_timeout(300)
    A = c.evaluate("__ADD")
    d = A[0] if A else {}
    ck(len(A) == 1 and d.get('est') == 'nuevo' and d.get('tel') == '5512345678' and d.get('tot') == 299 and len(d.get('it', [])) == 2, 'manda el pedido a pedidosweb')
    ck('<' not in d.get('nom', '') + d.get('nota', '') + ''.join(x.get('c', '') for x in d.get('it', [])), 'limpia lo que escribió el cliente')
    ck(set(d.keys()) <= {'at', 'est', 'nom', 'tel', 'hr', 'nota', 'it', 'tot', 'v'}, 'solo campos que permiten las reglas')
    ck('Recibimos tu pedido' in c.inner_text('#app'), 'muestra «Recibimos tu pedido» mientras espera')
    c.evaluate("__CB['pedidosweb/w1']({exists:true,data:()=>({...__LAST,est:'ok',tp:299})})"); c.wait_for_timeout(100)
    ck('¡Pedido aceptado!' in c.inner_text('#app'), 'el cliente ve en vivo que se aceptó')
    c.reload(); c.wait_for_timeout(600)
    ck('Recibimos tu pedido' in c.inner_text('#app') or '¡Pedido aceptado!' in c.inner_text('#app'), 'si recarga la página sigue viendo su pedido')
    # cerrado
    c2 = b.new_page(viewport={'width': 390, 'height': 844}); c2.add_init_script(PFAKE); MN3 = dict(MN); MN3['on'] = False
    c2.add_init_script('window.__MENU=' + json.dumps(MN3)); c2.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    c2.goto("file://" + PED); c2.wait_for_timeout(600)
    ck('no estamos recibiendo pedidos' in c2.inner_text('#app') and 'Cerrado' in c2.inner_text('#est'), 'apagado: enseña el menú pero avisa que no recibe pedidos')
    ck(not cerr, 'página sin errores de JavaScript ' + str(cerr[:2]))
    # ---------- POS: recibe, acepta y rechaza ----------
    o1 = dict(d); o1['id'] = 'w1'
    o2 = {'id': 'w2', 'at': 1, 'est': 'nuevo', 'nom': 'Beto', 'tel': '5511112222', 'hr': '15:30', 'nota': '', 'it': [{'n': 'Pulpo', 'vi': 0, 'ms': ['Diabla'], 'q': 1, 'c': ''}], 'tot': 200, 'v': 1}
    o1x = dict(o1); o1x['nom'] = 'Ana<img src=x onerror=alert(9)>'
    pg.evaluate("o=>{WEBS=o;o.forEach(p=>WEBD[p.id]=p);S.ag.delete('Tostada|Pulpo');S.v='mesas';draw()}", [o1x, o2]); pg.wait_for_timeout(150)
    tx = pg.inner_text('#app')
    ck('Pedidos por internet · 2 por aceptar' in tx and 'Recoge a las 15:30' in tx and '$299' in tx, 'aparece arriba en Mesas con hora y total')
    ck(pg.locator('#app img[src=x]').count() == 0, 'el nombre del cliente no puede meter código en el POS')
    pg.evaluate("S.u=S.us.m;draw()"); pg.wait_for_timeout(100)
    ck('Pedidos por internet' not in pg.inner_text('#app'), 'un mesero no lo ve (solo quien hace caja)')
    pg.evaluate("S.u=S.us.a;draw()"); pg.wait_for_timeout(100); pg.evaluate("o=>{WEBS=o;__W.length=0;draw()}", [o1x, o2]); pg.wait_for_timeout(100)
    pg.get_by_role('button', name='✓ Aceptar y mandar a cocina').first.click(); pg.wait_for_timeout(100)
    ck('Sí, a cocina' in pg.inner_text('body'), 'pide confirmación antes de mandar a cocina')
    pg.get_by_role('button', name='Sí, a cocina').click(); pg.wait_for_timeout(250)
    W = pg.evaluate("__W.map(x=>JSON.parse(JSON.stringify(x)))")
    L = [x[3] for x in W if x[1] == 'lineas' and x[0] == 'set']
    ck(len(L) == 2 and all('PARA LLEVAR' in l['txt'] for l in L) and pg.evaluate("(L)=>L.every(l=>svLl(l))", L), 'manda 2 platillos a cocina, para llevar')
    ck(L and L[0]['mesa'].startswith('X-📲 Ana') and '<' not in L[0]['mesa'] and '<' not in ''.join(l['txt'] for l in L), 'pedido con nombre «📲 Ana», sin código')
    ck(sum(l['p'] for l in L) == 299 and any('Diabla' in l['ms'] for l in L), 'precios calculados por el POS ($299) y extras guardados')
    ck(any('NOTA: ' in l['txt'] and 'sin picante' in l['txt'] for l in L), 'la nota va a la comanda')
    U = [x for x in W if x[1] == 'pedidosweb' and x[2] == 'w1']
    ck(U and U[0][3]['est'] == 'ok' and U[0][3]['u'] == 'a', 'marca el pedido como aceptado (quién y cuándo)')
    pg.get_by_role('button', name='✕ Rechazar').click(); pg.wait_for_timeout(100); pg.get_by_role('button', name='Sí, rechazar').click(); pg.wait_for_timeout(200)
    W = pg.evaluate("__W.map(x=>JSON.parse(JSON.stringify(x)))")
    ck([x for x in W if x[1] == 'pedidosweb' and x[2] == 'w2' and x[3].get('est') == 'no'], 'rechazar marca est:no')
    ck('Pedidos por internet' not in pg.inner_text('#app'), 'la tarjeta se quita cuando ya no hay pendientes')
    ck(not errs, 'POS sin errores de JavaScript ' + str(errs[:2]))
    b.close()
print('FALLAS:', len(fails))
