# v173: descuento de inventario por comanda con restas (FieldValue.increment).
# Se suma lo de todos los platillos de la comanda y cada insumo se guarda UNA vez con «resta X»; descuenta lo mismo que antes.
# Anular con devolución, costo de servicio y «Quitar recibido» también restan/suman. Una resta que falla queda para «Reintentar».
from playwright.sync_api import sync_playwright
import os, sys, json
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
    # inventario de prueba: todos los insumos con 100
    pg.evaluate("""()=>{const docs=INS.map((i,k)=>({id:i[4]||String(k),n:i[0],u:i[1],q:100}));__Q.find(q=>q.n=='insumos').cb(__snap(docs));
      S.us={a:{id:'a',nombre:'Jorge',rol:'admin'}};S.u=S.us.a;S.v='mesero';S.mesa='5';draw()}""")
    pg.wait_for_timeout(300)
    ck(pg.evaluate("Object.keys(S.inv).length") > 50, 'inventario de prueba cargado')
    L = """[{txt:'1× Cóctel de camarón Grande',s:'Barra',t:5,p:115,c:'Cócteles',n:'Cóctel de camarón',vi:1,q:1,ms:[]},
      {txt:'2× Cóctel de camarón Chico',s:'Barra',t:5,p:150,c:'Cócteles',n:'Cóctel de camarón',vi:0,q:2,ms:[]},
      {txt:'1× Tostada Camarón',s:'Barra',t:5,p:52,c:'Entradas',n:'Tostada',vi:0,q:1,ms:['Diabla']},
      {txt:'1× Quesadilla Pescado',s:'Fritos',t:8,p:23,c:'Entradas',n:'Quesadilla',vi:1,q:1,ms:[]}]"""
    # lo que descontaba el método anterior (platillo por platillo)
    exp = pg.evaluate("(L)=>{const o={};L.forEach(l=>{const it=M.find(x=>x.n==l.n);ajR(expP(recDe(it,l.vi||0,l.ms))).forEach(([i,q])=>{if(!S.inv[i])return;o[i]=+((o[i]||0)+q*(l.q||1)).toFixed(6)})});return o}", None) if False else None
    exp = pg.evaluate("()=>{const L=" + L + ",o={};L.forEach(l=>{const it=M.find(x=>x.n==l.n);ajR(expP(recDe(it,l.vi||0,l.ms))).forEach(([i,q])=>{if(!S.inv[i]||INS.findIndex(x=>x[0]==i)<0)return;o[i]=(o[i]||0)+q*(l.q||1)})});return o}")
    ck('Pacotilla' in exp and len(exp) >= 3, 'la comanda de prueba usa pacotilla y otros insumos (' + str(len(exp)) + ')')
    pg.evaluate("()=>{__W.length=0;S.tk['5']=" + L + ";enviar()}"); pg.wait_for_timeout(250)
    W = pg.evaluate("__W.map(x=>JSON.parse(JSON.stringify(x)))")
    ins = [x for x in W if x[1] == 'insumos']
    ids = [x[2] for x in ins]
    ck(len(ins) == len(exp) and len(set(ids)) == len(ids), 'cada insumo se guarda UNA sola vez por comanda (' + str(len(ins)) + ' escrituras para ' + str(len(exp)) + ' insumos)')
    ck(all(x[0] == 'update' and set(x[3].keys()) == {'q'} and x[3]['q'].get('__fv') == 'increment' for x in ins), 'cada escritura es una resta (increment), no la cantidad final')
    name = pg.evaluate("()=>{const o={};INS.forEach((i,k)=>o[i[4]||String(k)]=i[0]);return o}")
    got = {name[x[2]]: -x[3]['q']['n'] for x in ins}
    ck(all(abs(got.get(k, 0) - v) < 1e-6 for k, v in exp.items()), 'descuenta exactamente lo mismo que el método anterior')
    pac = [x for x in ins if name[x[2]] == 'Pacotilla']
    ck(pac and abs(-pac[0][3]['q']['n'] - exp['Pacotilla']) < 1e-6, 'la pacotilla de 3 cócteles y la tostada va junta en una sola resta (' + str(round(exp['Pacotilla'], 3)) + ' kg)')
    loc = pg.evaluate("()=>S.inv['Pacotilla'].q")
    ck(abs(loc - round(100 - exp['Pacotilla'], 3)) < 1e-6, 'la existencia en el celular baja al momento')
    ck(len([x for x in W if x[1] == 'lineas']) == 4, 'las 4 líneas llegan a cocina como siempre')
    # lo que llega de la nube con decimales de la suma se redondea
    pg.evaluate("()=>{const docs=INS.map((i,k)=>({id:i[4]||String(k),n:i[0],u:i[1],q:i[0]=='Pacotilla'?9.472000000000001:100}));__Q.find(q=>q.n=='insumos').cb(__snap(docs))}"); pg.wait_for_timeout(100)
    ck(pg.evaluate("S.inv['Pacotilla'].q") == 9.472, 'la existencia que llega de la nube se redondea (9.472000000000001 → 9.472)')
    # anular con devolución: suma
    pg.evaluate("()=>{__W.length=0;invAn({n:'Cóctel de camarón',vi:1,q:1,ms:[],txt:'x'},true)}"); pg.wait_for_timeout(100)
    W = pg.evaluate("__W.map(x=>JSON.parse(JSON.stringify(x)))")
    ck(W and all(x[3]['q']['__fv'] == 'increment' and x[3]['q']['n'] > 0 for x in W if x[1] == 'insumos'), 'anular con «regresar al inventario» suma con increment')
    # costo de servicio
    pg.evaluate("()=>{__W.length=0;svDesc([['Servilletas',0.002],['Servilletas',0.001],['Pacotilla',0.01]])}"); pg.wait_for_timeout(100)
    W = pg.evaluate("__W.map(x=>JSON.parse(JSON.stringify(x)))")
    s_ins = [x for x in W if x[1] == 'insumos']
    ck(all(x[3]['q']['__fv'] == 'increment' and x[3]['q']['n'] < 0 for x in s_ins) and len(set(x[2] for x in s_ins)) == len(s_ins), 'el costo de servicio también resta, una vez por insumo')
    # una resta que falla queda para «Reintentar» y se repite igual
    pg.evaluate("()=>{FSQ=[];fsSave();__W.length=0;window.__FAIL={n:1,code:'unavailable'};S.tk['5']=[{txt:'1× Cóctel de camarón Chico',s:'Barra',t:5,p:75,c:'Cócteles',n:'Cóctel de camarón',vi:0,q:1,ms:[]}];enviar()}"); pg.wait_for_timeout(250)
    q = pg.evaluate("JSON.parse(localStorage.getItem('fsq')||'[]')")
    fi = [f for f in q if f['p'].startswith('insumos/')]
    ck(fi and fi[0].get('a') and fi[0]['a'][0]['q'].get('__inc') is not None, 'la resta que falló queda guardada en el celular para «Reintentar»')
    inc = fi[0]['a'][0]['q']['__inc'] if fi else None
    pg.evaluate("()=>{__W.length=0;window.__FAIL=null;fsRetry()}"); pg.wait_for_timeout(200)
    W = pg.evaluate("__W.map(x=>JSON.parse(JSON.stringify(x)))")
    rw = [x for x in W if x[1] == 'insumos' and fi and x[2] == fi[0]['p'].split('/')[1]]
    ck(rw and rw[0][3]['q']['__fv'] == 'increment' and abs(rw[0][3]['q']['n'] - inc) < 1e-9, '«Reintentar» repite la misma resta (' + str(inc) + ')')
    ck('No se puede reintentar' not in pg.inner_text('body'), 'no dice «no se puede reintentar»')
    # compra: suma con increment (merge), no cantidad final
    pg.evaluate("()=>{__W.length=0;invAlta('Limón',2,60,Date.now())}"); pg.wait_for_timeout(100)
    W = pg.evaluate("__W.map(x=>JSON.parse(JSON.stringify(x)))")
    ci = [x for x in W if x[1] == 'insumos']
    ck(ci and ci[0][0] == 'set' and ci[0][3]['q'].get('__fv') == 'increment' and ci[0][3]['q']['n'] > 0, 'una compra suma al inventario con increment')
    ck(not errs, 'sin errores de JavaScript ' + str(errs[:2]))
    b.close()
print('FALLAS:', len(fails))
