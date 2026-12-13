# v160/v164: Cocina al día y recuperación cuando Firebase se traba.
# v164: NUNCA se usa disableNetwork()/enableNetwork() (en Firestore 10.12 puede dejarlo trabado: «INTERNAL ASSERTION FAILED»).
# «🔄 Actualizar» reinicia la app; si Firebase se traba, la app se reinicia sola una vez y si se repite ofrece «Reparar este celular».
# «Primer uso» no sale en un celular que ya tenía usuarios. Aviso al mesero si su comanda no sale del celular en 10 s.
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
    pg = b.new_page(viewport={'width': 1024, 'height': 700}); pg.add_init_script(FAKE)
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    loads = []; pg.on("load", lambda: loads.append(1))
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300)
    pg.evaluate("localStorage.removeItem('fsrl')")
    SET = """()=>{window.__NET=[];DB.disableNetwork=()=>{__NET.push('off');return Promise.resolve()};DB.enableNetwork=()=>{__NET.push('on');return Promise.resolve()};
      S.us={k:{id:'k',nombre:'Coci',rol:'cocina'},m:{id:'m',nombre:'Luis',rol:'mesero'}};S.u=S.us.k;S.v='cocina';draw()}"""
    pg.evaluate(SET); pg.wait_for_timeout(200)
    ck(pg.locator('#ksync').count() == 1 and '🔄 Actualizar' in pg.inner_text('#ksync'), 'Cocina tiene el botón «🔄 Actualizar»')
    # nunca apaga/prende la red: ni al volver a la app, ni al regresar el internet, ni en Cocina
    pg.evaluate("document.dispatchEvent(new Event('visibilitychange'));window.dispatchEvent(new Event('online'));kVigila();kSrv({metadata:{fromCache:false}})")
    pg.wait_for_timeout(1500)
    ck(pg.evaluate("__NET.length") == 0, 'ya no apaga ni prende la conexión con Firebase (causa del error del 13 dic)')
    n0 = len(loads); pg.click('#ksync'); pg.wait_for_timeout(1500)
    ck(len(loads) == n0 + 1, '«🔄 Actualizar» reinicia la app')
    pg.wait_for_timeout(800); pg.evaluate(SET)
    # Firebase trabado: se reinicia sola una vez
    pg.evaluate("fsDead(new Error('nada que ver'))"); pg.wait_for_timeout(300)
    ck(pg.evaluate("FSD") == 0, 'un error normal no reinicia la app')
    n0 = len(loads)
    pg.evaluate("fsFail('movs/x','set',[{a:1}],new Error('FIRESTORE (10.12.2) INTERNAL ASSERTION FAILED: Unexpected state'))"); pg.wait_for_timeout(200)
    ck('Reiniciando la app' in pg.inner_text('body'), 'al trabarse Firebase avisa que reinicia la app')
    pg.wait_for_timeout(2200)
    ck(len(loads) == n0 + 1, 'y la reinicia sola')
    pg.wait_for_timeout(800)
    ck(pg.evaluate("JSON.parse(localStorage.getItem('fsq')||'[]').length") >= 1, 'el cambio que no se guardó queda para «Reintentar» después de reiniciar')
    pg.evaluate(SET)
    n0 = len(loads)
    pg.evaluate("window.dispatchEvent(new PromiseRejectionEvent('unhandledrejection',{promise:Promise.resolve(),reason:new Error('FIRESTORE (10.12.2) INTERNAL ASSERTION FAILED: Unexpected state')}))"); pg.wait_for_timeout(2500)
    ck(len(loads) == n0 and pg.evaluate("FSD") == 2, 'si se vuelve a trabar en menos de 3 min ya no reinicia en ciclo')
    ck('Reparar este celular' in pg.inner_text('#fsb'), 'y ofrece «🛠 Reparar este celular»')
    pg.evaluate("""()=>{window.__CP=[];const f=firebase.firestore();f.terminate=()=>{__CP.push('t');return Promise.resolve()};f.clearPersistence=()=>{__CP.push('c');return Promise.resolve()}}""")
    pg.locator('#fsb button', has_text='Reparar').click(); pg.wait_for_timeout(200)
    ck('Sí, reparar' in pg.inner_text('body'), '«Reparar» pide confirmación')
    n0 = len(loads); pg.get_by_role('button', name='Sí, reparar').click(); pg.wait_for_timeout(1500)
    ck(len(loads) == n0 + 1, 'al reparar borra la copia local y reinicia la app')
    pg.wait_for_timeout(800)
    # Primer uso
    pg.evaluate("()=>{S.us={};S.usL=1;S.u=null;USK=1;FSD=0;draw()}"); pg.wait_for_timeout(200)
    tx = pg.inner_text('#app')
    ck('Primer uso' not in tx and 'No se pudieron cargar los usuarios' in tx, 'un celular que ya tenía usuarios no ofrece «Primer uso»')
    pg.evaluate("()=>{USK=0;draw()}"); pg.wait_for_timeout(100)
    ck('Primer uso' in pg.inner_text('#app'), 'un celular nuevo sin usuarios en la nube sí ve «Primer uso»')
    # mesero
    pg.evaluate(SET)
    pg.evaluate("""()=>{S.u=S.us.m;S.v='mesero';S.mesa='3';S.tk['3']=[{txt:'1× Tostada Camarón',s:'Cocina',t:5,p:52,c:'Entradas',n:'Tostada',vi:0,q:1,ms:[]}];S.msg='';enviar();S.npd={l:1}}""")
    pg.wait_for_timeout(10600)
    ck('todavía no sale de este celular' in pg.inner_text('body'), 'avisa al mesero si su comanda no sale del celular en 10 s')
    pg.evaluate("""()=>{S.tk['3']=[{txt:'1× Tostada Camarón',s:'Cocina',t:5,p:52,c:'Entradas',n:'Tostada',vi:0,q:1,ms:[]}];S.msg='';enviar();S.npd={l:0}}""")
    pg.wait_for_timeout(10600)
    ck('todavía no sale de este celular' not in pg.inner_text('body'), 'si la comanda ya subió, no avisa')
    ck(not [e for e in errs if 'INTERNAL ASSERTION' not in e], 'sin errores de JavaScript ' + str(errs[:2]))
    b.close()
print('FALLAS:', len(fails))
