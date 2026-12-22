# v174: salsas y preparaciones agotadas. Al marcar «Salsa diabla» se bloquean todas las opciones que la llevan
# (Camarones/Pulpo/Filete/Mojarra «Diabla», Ostiones a la diabla, Orden de salsa diabla…); no se pueden agregar;
# la página web también las ve agotadas; «Ya hay» las libera; cocina tiene el atajo.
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
    pg = b.new_page(viewport={'width': 400, 'height': 800}); pg.add_init_script(FAKE)
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300)
    pg.evaluate("()=>{S.us={c:{id:'c',nombre:'Coci',rol:'cocina'}};S.u=S.us.c;S.v='mas';S.sub='agot';draw()}"); pg.wait_for_timeout(150)
    tx = pg.inner_text('#app')
    ck('Salsas y preparaciones' in tx, 'en Agotados sale la sección «Salsas y preparaciones»')
    pg.get_by_text('Salsas y preparaciones').click(); pg.wait_for_timeout(100)
    tx = pg.inner_text('#app')
    ck('Salsa diabla' in tx and 'Salsa Veracruz' in tx and 'Ajo dorado' in tx, 'lista Salsa diabla, Salsa Veracruz y Ajo dorado')
    i = pg.evaluate("AGPL.indexOf('※ Salsa diabla')")
    pg.evaluate(f"__W.length=0;tgp({i})"); pg.wait_for_timeout(100)
    ck(pg.evaluate("!!S.cfm"), 'pide confirmar y dice qué se bloquea')
    ck('Camarones · Diabla' in pg.inner_text('body'), 'la confirmación lista «Camarones · Diabla»')
    pg.evaluate("cfmR(1)"); pg.wait_for_timeout(150)
    W = pg.evaluate("__W.map(x=>JSON.parse(JSON.stringify(x)))")
    ag = [x for x in W if x[1] == 'agot']
    ck(ag and ag[0][0] == 'set' and ag[0][3]['n'] == '※ Salsa diabla' and ag[0][2] == 'p-Salsa_diabla', 'se guarda en agot como «※ Salsa diabla» (doc p-Salsa_diabla)')
    blk = pg.evaluate("[...S.ag]")
    for k in ['Camarones#Diabla', 'Pulpo#Diabla', 'Filete#Diabla', 'Mojarra#Diabla', 'Ostiones|A la diabla', 'Tostada#Diabla+15']:
        ck(k in blk, 'bloquea ' + k)
    ck('Camarones#Ajillo' not in blk and 'Filete|Veracruz' not in blk, 'no bloquea lo que no lleva salsa diabla')
    ck(pg.evaluate("S.agD.size") == 1, 'en la lista de agotados queda 1 (la salsa), no cada opción')
    ck('Salsa diabla agotada' in pg.inner_text('body'), 'avisa «Salsa diabla agotada · N opciones bloqueadas»')
    # el mesero no puede agregar Camarones a la diabla
    pg.evaluate("()=>{const i=M.findIndex(x=>x.n=='Camarones');S.v='mesero';S.mesa='5';S.tk['5']=[];abrir(i);S.sh.m=new Set([M[i].m.find(m=>m=='Diabla')]);agregar()}"); pg.wait_for_timeout(100)
    ck(pg.evaluate("(S.tk['5']||[]).length") == 0, 'no se puede agregar Camarones a la diabla')
    pg.evaluate("()=>{S.sh=null;const i=M.findIndex(x=>x.n=='Camarones');abrir(i);S.sh.m=new Set(['Ajillo']);agregar()}"); pg.wait_for_timeout(100)
    ck(pg.evaluate("(S.tk['5']||[]).length") == 1, 'Camarones al ajillo sí se puede')
    ost = pg.evaluate("()=>{const x=M.find(x=>x.n=='Ostiones');return x.v.map(v=>[v[0],S.ag.has(x.n+'|'+v[0])])}")
    ck(any(a for n, a in ost if 'diabla' in n) and any(not a for n, a in ost if 'diabla' not in n), 'Ostiones: solo «A la diabla» queda agotado')
    web = pg.evaluate("()=>{const o=webMenu();const c=o.it.find(x=>x.n=='Camarones');return (c.m||[]).filter(m=>m.a).map(m=>m.l)}")
    ck('Diabla' in web, 'la página de pedidos por internet también la ve agotada')
    # pantalla y liberar
    pg.evaluate("()=>{S.v='mas';S.sub='agot';S.sh=null;draw()}"); pg.wait_for_timeout(100)
    tx = pg.inner_text('#app')
    ck('Agotado ahora (1)' in tx and 'bloquea:' in tx, 'en «Agotado ahora» sale la salsa con lo que bloquea')
    pg.evaluate("agQuita('※ Salsa diabla')"); pg.wait_for_timeout(100)
    ck(pg.evaluate("S.ag.size") == 0 and 'Ya hay Salsa diabla' in pg.inner_text('body'), '«Ya hay» libera todo')
    # se lee de la nube y se borra a las 5:00
    pg.evaluate("()=>{agLee(__snap([{id:'p-Salsa_Veracruz',n:'※ Salsa Veracruz',at:Date.now(),u:'c'}]));draw()}"); pg.wait_for_timeout(100)
    ck(pg.evaluate("S.ag.has('Filete|Veracruz')&&S.ag.has('Mojarra#Veracruz+15')"), 'lo marcado en otro celular bloquea aquí (Filete Veracruz, Mojarra Veracruz)')
    pg.evaluate("()=>{agLee(__snap([{id:'p-Salsa_Veracruz',n:'※ Salsa Veracruz',at:Date.now()-2*864e5,u:'c'}]));draw()}"); pg.wait_for_timeout(100)
    ck(not pg.evaluate("S.ag.has('Filete|Veracruz')"), 'al día siguiente (5:00) vuelve a estar disponible')
    # v175: una preparación dentro de otra no bloquea (el ajo dorado va en la salsa diabla, pero hay aparte)
    pg.evaluate("()=>{agLee(__snap([{id:'p-Ajo_dorado',n:'※ Ajo dorado',at:Date.now(),u:'c'}]));draw()}"); pg.wait_for_timeout(100)
    ck(pg.evaluate("S.ag.has('Camarones#Mojo')&&S.ag.has('Filete#Mojo')"), 'ajo dorado agotado bloquea lo «al mojo»')
    ck(pg.evaluate("!S.ag.has('Camarones#Diabla')&&!S.ag.has('Ostiones|A la diabla')"), 'ajo dorado agotado NO bloquea la diabla (la salsa ya hecha sí hay)')
    pg.evaluate("()=>{agLee(__snap([]));draw()}")
    # Cocina tiene atajo
    pg.evaluate("()=>{S.v='cocina';S.sub='';draw()}"); pg.wait_for_timeout(100)
    ck('🚫 Agotados' in pg.inner_text('#app'), 'en Cocina hay botón «🚫 Agotados»')
    ck(not errs, 'sin errores de JavaScript ' + str(errs[:2]))
    b.close()
print('FALLAS:', len(fails))
