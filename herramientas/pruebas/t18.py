# v160: Cocina al día. Botón «🔄 Actualizar» (reconecta con Firebase), reconexión sola al volver a la app, al regresar el internet
# y en Cocina si en 4 min no llegó nada del servidor; aviso al mesero si su comanda no sale del celular en 10 s.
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
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300)
    pg.evaluate("""()=>{window.__NET=[];DB.disableNetwork=()=>{__NET.push('off');return Promise.resolve()};DB.enableNetwork=()=>{__NET.push('on');return Promise.resolve()};
      S.us={k:{id:'k',nombre:'Coci',rol:'cocina'},m:{id:'m',nombre:'Luis',rol:'mesero'}};S.u=S.us.k;S.v='cocina';draw()}""")
    pg.wait_for_timeout(200)
    ck(pg.locator('#ksync').count() == 1 and '🔄 Actualizar' in pg.inner_text('#ksync'), 'Cocina tiene el botón «🔄 Actualizar»')
    pg.click('#ksync'); pg.wait_for_timeout(200)
    ck(pg.evaluate("__NET.join()") == 'off,on', 'el botón corta y vuelve a abrir la conexión con la nube')
    pg.evaluate("kSrv({metadata:{fromCache:false}})"); pg.wait_for_timeout(150)
    ck('Cocina al día' in pg.inner_text('body'), 'avisa «Cocina al día» cuando llega la respuesta del servidor')
    pg.evaluate("kSrv({metadata:{fromCache:true}})"); pg.wait_for_timeout(100)
    # sin respuesta del servidor en 11 s: aviso
    pg.evaluate("__NET.length=0;KRC=0;S.msg='';draw();kSync()"); pg.wait_for_timeout(12200)
    ck('No llega la información de la nube' in pg.inner_text('body'), 'si no responde la nube en 11 s, avisa que se revise el WiFi')
    # vigilancia en Cocina
    pg.evaluate("__NET.length=0;KRC=0;KSRV=Date.now()-300000;KLR=Date.now()-300000;kVigila()"); pg.wait_for_timeout(100)
    ck(pg.evaluate("__NET.join()") == 'off,on', 'en Cocina reconecta sola si en 4 min no llegó nada del servidor')
    pg.evaluate("__NET.length=0;kVigila();kVigila()"); pg.wait_for_timeout(100)
    ck(pg.evaluate("__NET.length") == 0, 'no reconecta otra vez enseguida (espera otros 4 min)')
    pg.evaluate("__NET.length=0;KRC=0;KSRV=Date.now();KLR=Date.now()-300000;kVigila()"); pg.wait_for_timeout(100)
    ck(pg.evaluate("__NET.length") == 0, 'si llegan datos del servidor no reconecta')
    pg.wait_for_timeout(1300)
    ck(pg.evaluate("__NET.length") == 0, 'el reloj de cada segundo no reconecta de más')
    # al volver a la app
    pg.evaluate("__NET.length=0;KRC=0;KHID=Date.now()-20000;document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(150)
    ck(pg.evaluate("__NET.join()") == 'off,on', 'al volver a la app después de 15 s reconecta')
    pg.evaluate("__NET.length=0;KRC=0;KHID=Date.now()-3000;document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(150)
    ck(pg.evaluate("__NET.length") == 0, 'una salida corta (3 s) no reconecta')
    pg.evaluate("__NET.length=0;KRC=0;window.dispatchEvent(new Event('online'))"); pg.wait_for_timeout(1100)
    ck(pg.evaluate("__NET.join()") == 'off,on', 'al regresar el internet reconecta')
    # error al reconectar: no se queda trabado
    pg.evaluate("__NET.length=0;KRC=0;DB.disableNetwork=()=>Promise.reject(new Error('x'));resinc(0)"); pg.wait_for_timeout(150)
    ck(pg.evaluate("KRC") == 0 and pg.evaluate("__NET.join()") == 'on', 'si falla al cortar, vuelve a abrir la conexión y no se traba')
    # mesero: comanda que no sale del celular
    pg.evaluate("""()=>{S.u=S.us.m;S.v='mesero';S.mesa='3';S.tk['3']=[{txt:'1× Tostada Camarón',s:'Cocina',t:5,p:52,c:'Entradas',n:'Tostada',vi:0,q:1,ms:[]}];S.msg='';enviar();S.npd={l:1}}""")
    pg.wait_for_timeout(10600)
    ck('todavía no sale de este celular' in pg.inner_text('body'), 'avisa al mesero si su comanda no sale del celular en 10 s')
    pg.evaluate("""()=>{S.tk['3']=[{txt:'1× Tostada Camarón',s:'Cocina',t:5,p:52,c:'Entradas',n:'Tostada',vi:0,q:1,ms:[]}];S.msg='';enviar();S.npd={l:0}}""")
    pg.wait_for_timeout(10600)
    ck('todavía no sale de este celular' not in pg.inner_text('body'), 'si la comanda ya subió, no avisa')
    ck(not errs, 'sin errores de JavaScript ' + str(errs[:2]))
    b.close()
print('FALLAS:', len(fails))
