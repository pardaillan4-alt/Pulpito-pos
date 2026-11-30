from playwright.sync_api import sync_playwright
import os, sys, tempfile
D = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(D, '..', '..', 'index.html'))
import sys
NM = os.environ.get('FIREBASE_NM', os.path.join(D, 'node_modules', 'firebase')) + '/'
AUTH = "firebase.auth=function(){return{onAuthStateChanged:function(f){setTimeout(function(){f({uid:'x',email:'prueba@x'})},0);return function(){}},signOut:function(){return Promise.resolve()}}};"
def ruta(r):
    u = r.request.url
    if 'firebase-app-compat.js' in u: return r.fulfill(path=NM + 'firebase-app-compat.js', content_type='application/javascript')
    if 'firebase-firestore-compat.js' in u: return r.fulfill(path=NM + 'firebase-firestore-compat.js', content_type='application/javascript')
    if 'firebase-auth-compat.js' in u: return r.fulfill(body=AUTH, content_type='application/javascript')
    if u.startswith('http'): return r.abort()
    return r.continue_()
PASOS = [
 ('pedido y enviar', "()=>{S.mesa='4';S.v='mesero';draw();abrir(M.findIndex(x=>x.n=='Cóctel campechano'));S.sh.m.add(M[S.sh.i].m[0]);agregar();abrir(M.findIndex(x=>x.n=='Cerveza'));agregar();enviar(0)}"),
 ('cocina listo y deshacer', "()=>{const l=S.lin.find(l=>!l.done);lis(l.id);desL([l.id]);lisK(0)}"),
 ('agotado', "()=>{const i=M.findIndex(x=>x.n=='Pata de mula');tg(i);tg(i)}"),
 ('mover mesa', "()=>{S.mesa='4';moverMesa('5')}"),
 ('sin avisos', "()=>{togAv('5')}"),
 ('cobrar', "()=>{S.mesa='5';pagar();cobrar()}"),
 ('gasto', "()=>{S.cj={f:'',c:'',d:{},x:'',t:'gasto',n:'Hielo',m:'80',g:(typeof GCO!='undefined'&&GCO[0])||(typeof GCI!='undefined'&&GCI[0])||'Otros'};addMov()}"),
 ('préstamo', "()=>{S.cj={f:'',c:'',d:{},x:'',t:'prestamo',e:'Luis',n:'',m:'100'};addMov()}"),
 ('compra', "()=>{S.fi={n:'Limón',q:'2',c:'60',pago:'caja'};comprar()}"),
 ('conteo', "()=>{S.cnt={'Limón':1.5};cntAplica()}"),
 ('merma', "()=>{baja('Limón')}"),
 ('receta', "()=>{S.rc={c:'Cócteles',k:'Cóctel de camarón|Chico',i:'Limón',q:'0.02'};addIng('Cóctel de camarón|Chico',0,'Cóctel de camarón')}"),
 ('ajuste ticket', "()=>{setSet('pt',!S.set.pt)}"),
 ('gasto fijo', "()=>{S.nf='Gas';S.nfm='500';fijoAdd();fijoSet(0,1,3100);fijoDel(FIJOS.length-1)}"),
 ('usuario y permiso', "()=>{saveU({id:'u2',nombre:'Monse',rol:'cajero',h:'x'});setEx('u2','gastos',true)}"),
 ('plano', "()=>{plSave()}"),
 ('recibir sin costo (v130)', "()=>{S.rcb={n:'Pulpo',q:'5'};recOk()}"),
 ('poner costo (v130)', "()=>{const p=pcL()[0];S.pcf={[p.id]:{c:'900',pago:'aparte'}};pcCosto(p.id)}"),
 ('quitar lo recibido (v130)', "()=>{S.rcb={n:'Limón',q:'1'};recOk();pcQuita(pcL()[0].id)}"),
 ('compra sin costo e importar (v130)', "()=>{S.fi={n:'Limón',q:'2',c:'',pago:'caja'};comprar();S.imp={rows:[{sh:'Verdura',raw:'LIMON',q:2,c:30,on:true,i:'Limón',f:1,k:'limon',n:'Limón'},{sh:'Verdura',raw:'CEBOLLA',q:1,c:20,on:true,i:'Cebolla',f:1,k:'cebolla',n:'Cebolla'}],fecha:new Date().toISOString().slice(0,10),file:'prueba.xlsx',pago:'caja'};impPanel();impReg0()}"),
 ('agotado con hora y todo disponible (v130)', "()=>{const i=M.findIndex(x=>x.n=='Pata de mula');tg(i);tgm(M.findIndex(x=>x.n=='Agua fresca'),0);agTodo()}"),
 ('cierre del día (v130)', "()=>{cieTog('gas');cieTog('basura');cieTog('gas');cieFin()}"),
 ('corte con resumen (v130)', "()=>{S.cj={f:'500',c:'',d:{'200':1},x:'',t:'gasto',n:'',m:'',mo:'prueba de motivo'};S.cgOk=1;corteC()}"),
 ('motivo después del corte (v130)', "()=>{S.v='mas';S.sub='cierre';const c=cieCorte();if(c){c.dif=-20;draw();const e=document.getElementById('cmot');if(e){e.value='faltó el hielo';cieMot()}}}"),
 ('comanda: no imprimir y enviar (v131)', "()=>{setSet('com','no');S.mesa='6';S.v='mesero';draw();abrir(M.findIndex(x=>x.n=='Cerveza'));agregar();enviar(1);setSet('com','todo')}"),
 ('aviso ntfy: guardar canal del usuario (v132)', "()=>{S.us=S.us||{};S.us.a=S.us.a||S.u;ntOn('a');S.ntu='';draw()}"),
 ('corte', "()=>{S.cgOk=1;corteC()}"),
]
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 390, 'height': 844})
    pg.route("**/*", ruta)
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("dialog", lambda d: d.accept())
    pg.goto("file://" + SRC)
    pg.wait_for_function("typeof DB!=='undefined'&&DB!==null", timeout=30000); pg.wait_for_timeout(1500)
    pg.evaluate("()=>{S.u={id:'a',nombre:'Jorge',rol:'admin'};S.us={a:S.u};S.v='mesas';draw()}")
    malos = []
    for nom, js in PASOS:
        e0 = len(errs)
        try:
            pg.evaluate(js); pg.wait_for_timeout(150); pg.evaluate("()=>{let k=0;while(typeof S.cfm!='undefined'&&S.cfm&&k++<5)cfmR(1)}"); pg.wait_for_timeout(150)
            r = pg.evaluate("FSQ.map(f=>f.p+' '+f.w)")
        except Exception as ex:
            r = ['EXC ' + str(ex)[:160]]
        nuevo = errs[e0:]
        ok = not r and not nuevo
        print(('OK   ' if ok else 'FALLA') + ' ' + nom, '' if ok else (r, nuevo))
        if not ok: malos.append(nom)
        pg.evaluate("()=>{FSQ=[];fsSave();fsBan()}")
    print('escrituras en cola local:', pg.evaluate("S.pend"))
    b.close()
print('\nFALLAS:', len(malos), malos)
