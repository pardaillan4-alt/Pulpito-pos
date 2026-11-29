from playwright.sync_api import sync_playwright
import os, sys, tempfile
D = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(D, '..', '..', 'index.html'))
import sys, base64
FAKE = open(D + '/fakefb.js').read()
fails = []
def ck(c, m):
    print(('OK   ' if c else 'FALLA') + ' ' + m)
    if not c: fails.append(m)
ADMIN = "()=>{S.u={id:'a',nombre:'Jorge',rol:'admin'};S.us={a:S.u};S.v='mesas';draw()}"
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, accept_downloads=True)
    pg = ctx.new_page(); pg.add_init_script(FAKE)
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    nat = []; pg.on("dialog", lambda d: (nat.append(d.message), d.accept()))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300); pg.evaluate(ADMIN); pg.wait_for_timeout(300)
    dlg = lambda: pg.evaluate("S.cfm&&{m:S.cfm.m,ok:S.cfm.ok,no:S.cfm.no}")
    def si(): pg.locator('.cfm .cta').first.click(); pg.wait_for_timeout(120)
    def no(): pg.locator('.cfm .cfn').click(); pg.wait_for_timeout(120)

    # ---------- 18: detalles
    ck(pg.evaluate("pr(-100)") == '-$100' and pg.evaluate("p2(-249.5)") == '-$249.5' and pg.evaluate("pr(75)") == '$75', 'negativos como «-$100»')
    pg.evaluate("()=>{const n=Date.now();S.lin=[{id:'l1',mesa:'2',txt:'1× Tostada Pulpo',s:'Barra',t:5,at:n-6e5,done:true,p:65,paid:false}];draw()}")
    ck('1 listo' in pg.inner_text('#app') and '1 listos' not in pg.inner_text('#app'), '«1 listo» en singular')

    # ---------- 4: menú limpio y Más pedidos
    pg.evaluate("()=>{S.mesa='3';S.v='mesero';S.f='Entradas';S.tk={};draw()}"); pg.wait_for_timeout(100)
    txt = pg.inner_text('#mres')
    ck(' min' not in txt and 'desde $0' not in txt, 'las tarjetas ya no traen minutos ni «desde $0»')
    ck(pg.locator('.chip', has_text='Más pedidos').count() == 0, 'sin ventas todavía no sale «Más pedidos»')
    pg.evaluate("""()=>{const n=Date.now();S.pagC=[{id:'p1',at:n-864e5,mesa:'4',tot:500,det:[{t:'3× Cerveza Victoria · Michelada',p:165},{t:'1× Cóctel campechano Grande · Pulpo',p:165},{t:'2× Tostada Pulpo',p:130}]},
      {id:'p2',at:n-3600e3,mesa:'5',tot:300,det:[{t:'2× Cerveza Corona',p:94},{t:'1× Orden de dos pescaditos',p:56},{t:'1× Concepto raro',p:50}]},{id:'p3',at:n-60e3,mesa:'6',tot:99,anul:true,det:[{t:'9× Agua fresca Vaso · Jamaica',p:315}]}];draw()}""")
    pg.wait_for_timeout(100)
    ck(pg.locator('.chip', has_text='Más pedidos').count() == 1, 'aparece la categoría «⭐ Más pedidos»')
    pg.locator('.chip', has_text='Más pedidos').click(); pg.wait_for_timeout(120)
    top = pg.evaluate("[...document.querySelectorAll('#mres .it b')].map(b=>b.textContent)")
    print('más pedidos:', top)
    ck(top[:2] == ['Cerveza', 'Tostada'] and 'Orden de dos pescaditos' in top and 'Agua fresca' not in top, 'ordenados por lo más vendido (sin ventas anuladas ni conceptos raros)')

    # ---------- 5: botones peligrosos aparte + 13 confirmación del POS
    pg.evaluate("()=>{const n=Date.now();S.lin=[{id:'a1',mesa:'3',txt:'1× Caldo de pescado',s:'Caldos',t:15,at:n-6e5,done:false,p:90,paid:false},{id:'a2',mesa:'3',txt:'2× Refresco Coca',s:'Barra',t:1,at:n-6e5,done:true,bar:true,p:64,paid:false}];S.v='mesero';S.mesa='3';draw()}")
    dz = pg.evaluate("(()=>{const z=document.querySelector('.dz');if(!z)return null;const r=[...document.querySelectorAll('.chip')].find(b=>/Reimprimir todo/.test(b.textContent));return {sep:z.getBoundingClientRect().top-r.getBoundingClientRect().bottom,txt:z.textContent}})()")
    ck(dz and 'Anular todo' in dz['txt'] and dz['sep'] > 8, f'«Anular todo» va aparte, lejos de Reimprimir ({dz})')
    pg.locator('.dz .chip').click(); pg.wait_for_timeout(120)
    d = dlg(); print('diálogo:', d)
    ck(d and 'TODO el pedido' in d['m'] and d['ok'] == 'Sí, anular todo', 'pregunta con ventana del POS')
    no(); ck(not dlg() and pg.evaluate("S.lin.length") == 2 and not pg.evaluate("!!S.dv"), 'Cancelar no anula nada')
    pg.locator('.dz .chip').click(); pg.wait_for_timeout(100); si()
    ck(pg.evaluate("!!S.dv&&S.dv.k=='todo'"), 'Sí, anular todo → pregunta si regresa al inventario')
    pg.evaluate("()=>{S.dv=null;draw()}")
    # tickets
    pg.evaluate("()=>{const n=Date.now();S.pag=[{id:'t1',mesa:'8',at:n-3e5,tot:291,pp:29,met:'Efectivo',lids:['x1'],u:'a',det:[{t:'1× Filete',p:262}]}];S.td='';S.v='mas';S.sub='tick';draw()}"); pg.wait_for_timeout(100)
    ck(pg.locator('.chip', has_text='Anular venta').count() == 0, 'en Tickets «Anular venta» ya no está a la vista')
    pg.locator('button[aria-label="Más acciones de este cobro"]').click(); pg.wait_for_timeout(100)
    ck(pg.locator('.dz .chip', has_text='Anular venta').count() == 1 and pg.locator('.dz .chip', has_text='Reabrir mesa').count() == 1, '«⋯» muestra Reabrir mesa y Anular venta aparte')
    pg.locator('.dz .chip', has_text='Anular venta').click(); pg.wait_for_timeout(100)
    d = dlg(); ck(d and 'Mesa 8' in d['m'] and '$291' in d['m'], f'pregunta con mesa e importe ({d and d["m"][:60]!r})')
    si(); ck(pg.evaluate("!!S.dv&&S.dv.k=='venta'"), 'luego pregunta por el inventario, como antes')
    pg.evaluate("()=>{S.dv=null;draw()}")

    # ---------- 13: todas las confirmaciones
    def prueba(nom, prep, accion, hecho):
        pg.evaluate(prep); pg.wait_for_timeout(80)
        pg.evaluate(accion); pg.wait_for_timeout(100)
        d = dlg()
        if not d: return ck(False, f'{nom}: no salió la ventana')
        no(); antes = pg.evaluate(hecho)
        pg.evaluate(accion); pg.wait_for_timeout(100); si(); despues = pg.evaluate(hecho)
        ck(not antes and despues, f'{nom}: «{d["ok"]}» / Cancelar')
    prueba('Desmarcar todas', "()=>{S.lin=[{id:'c1',mesa:'6',txt:'1× Pulpo',s:'Platillos',t:9,at:Date.now(),done:true,p:200,paid:false}];S.mesa='6';S.v='mesas';pagar()}", "()=>selTodo(false)", "S.cb.sel.size==0")
    prueba('Quitar producto del cobro', "()=>{S.cb.sel=new Set(['c1']);draw()}", "()=>ts('c1')", "!S.cb.sel.has('c1')")
    prueba('Dar de baja (merma)', "()=>{S.inv['Limón']={n:'Limón',q:3,cu:30,comp:Date.now()};S.v='mas';S.sub='inv';draw()}", "()=>baja('Limón')", "S.inv['Limón'].q==0")
    prueba('Quitar concepto', "()=>{}", "()=>quitaIns('Limón')", "!!(S.inv['Limón']||{}).off")
    pg.evaluate("()=>restauraIns('Limón')")
    prueba('Quitar clasificador', "()=>{ICATS.push('Prueba');}", "()=>quitaCat('Prueba')", "!ICATS.includes('Prueba')")
    prueba('Ajustar conteo', "()=>{S.cnt={'Limón':1.5}}", "()=>cntAplica()", "S.inv['Limón'].q==1.5")
    prueba('Quitar gasto', "()=>{S.movs.push({id:'g9',at:Date.now(),tipo:'gasto',c:'Hielo',m:80,u:'a'});S.v='mas';S.sub='corte';draw()}", "()=>delMov('g9')", "!S.movs.some(x=>x.id=='g9')")
    prueba('Quitar gasto fijo', "()=>{FIJOS.push(['Prueba',10])}", "()=>fijoDel(FIJOS.length-1)", "!FIJOS.some(f=>f[0]=='Prueba')")
    prueba('Restablecer plano', "()=>{S.pl={ver:4,t:{'1':{x:1,y:1}},d:{}}}", "()=>plReset()", "Object.keys(S.pl.t).length==0")
    prueba('Sumar a mesa abierta', "()=>{const n=Date.now();S.lin=[{id:'m1',mesa:'1',txt:'1× A',s:'Barra',t:1,at:n,done:true,p:10,paid:false},{id:'m2',mesa:'2',txt:'1× B',s:'Barra',t:1,at:n,done:true,p:10,paid:false}];S.mesa='1';S.v='mesero';draw()}", "()=>moverMesa('2')", "S.lin.every(l=>l.mesa=='2')")
    prueba('Reabrir corte', "()=>{S.cortes=[{id:'k1',at:Date.now()-3600e3,ef:100}];S.v='mas';S.sub='corte';draw()}", "()=>reabrir()", "!!S.cortes[0].reab")
    prueba('Quitar aviso de no guardado', "()=>{FSQ=[{p:'agot/1',o:'set',a:[{n:'x'}],w:'sin permiso',t:Date.now()}];fsBan()}", "()=>fsClr()", "FSQ.length==0")
    # borrar compra: dos preguntas
    pg.evaluate("()=>{S.inv['Limón']={n:'Limón',q:5,cu:30,comp:Date.now()};S.cm={l:[{_id:'cp1',n:'Limón',q:2,c:60,at:Date.now()}]};S.v='mas';S.sub='compras';draw()}")
    pg.evaluate("()=>delCm('cp1')"); pg.wait_for_timeout(100); si()
    d = dlg(); ck(d and 'descontar' in d['m'].lower() and d['no'].startswith('No, dejar'), f'borrar compra pregunta si descuenta existencias ({d})')
    pg.locator('.cfm .cfn').click(); pg.wait_for_timeout(120)
    ck(pg.evaluate("S.cm.l.length") == 0 and pg.evaluate("S.inv['Limón'].q") == 5, '«No, dejar las existencias» borra la compra sin tocar existencias')
    ck(not nat, f'ya no sale ninguna ventanita del navegador ({nat})')

    # ---------- 17: respaldo
    pg.evaluate("()=>{CFG.bk=0;svc();S.v='mas';S.sub='';draw()}"); pg.wait_for_timeout(100)
    ck(pg.locator('.bkc').count() == 1 and 'pendiente' in pg.inner_text('.bkc'), 'Más muestra «Respaldo semanal pendiente» al administrador')
    pg.evaluate("""()=>{const n=Date.now();S.pagC=[{id:'p1',at:n-864e5,mesa:'4',tot:500,pp:50,met:'Efectivo',u:'a',det:[{t:'3× Cerveza Victoria · Michelada',p:165},{t:'1× Cóctel campechano Grande',p:285}]},{id:'p2',at:n-3600e3,mesa:'X-Juan',tot:300,pp:0,met:'Mixto',tj:200,ef:100,u:'a',det:[{t:'2× Cerveza Corona',p:94}]}];
      S.movC=[{id:'g1',at:n-7200e3,tipo:'gasto',c:'Hielo <grande> & "frío"',m:80,u:'a',cat:'Hielo y agua'}];S.cortes=[{id:'k1',at:n-864e5,u:'a',fo:500,ef:900,esp:1400,co:1390,dif:-10,n:3}];
      INSs().slice(0,20).forEach((i,k)=>S.inv[i[0]]={n:i[0],q:k%5==0?-1:3+k,cu:10+k,comp:n-864e5});}""")
    b64 = pg.evaluate("""async()=>{const b=xlsxB(respaldoH()),a=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<a.length;i++)s+=String.fromCharCode(a[i]);return btoa(s)}""")
    open(os.path.join(tempfile.gettempdir(), 'respaldo-prueba.xlsx'), 'wb').write(base64.b64decode(b64))
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(tempfile.gettempdir(), 'respaldo-prueba.xlsx'))
    print('hojas:', wb.sheetnames)
    ck(wb.sheetnames == ['Resumen', 'Cobros', 'Platillos vendidos', 'Caja', 'Cortes', 'Inventario', 'Costos del menú', 'Recetas', 'Gastos fijos'], 'el Excel abre con sus 9 hojas')
    ws = wb['Cobros']; hdr = [c.value for c in ws[1]]
    ck(hdr[:4] == ['Fecha', 'Hora', 'Mesa', 'Sin propina'] and ws['A1'].font.b and ws.max_row == 3, 'Cobros con encabezado en negritas y 2 cobros')
    ck(ws['D2'].value == 450 and isinstance(ws['D2'].value, (int, float)), 'los importes son números (se pueden sumar)')
    ck(wb['Caja']['D2'].value == 'Hielo <grande> & "frío"', 'textos con símbolos se guardan bien')
    ck(wb['Cortes']['M2'].value == -10, 'la diferencia del corte queda en negativo')
    ck(wb['Platillos vendidos'].max_row == 4 and wb['Recetas'].max_row > 100 and wb['Inventario'].max_row > 10, 'trae platillos vendidos, recetas e inventario')
    ck(pg.evaluate("""async()=>{const b=xlsxB(respaldoH());const s=await xlsxLee(await b.arrayBuffer());return Array.isArray(s)?s.length:Object.keys(s||{}).length}""") >= 1, 'el propio lector de Excel del POS también lo abre')
    with pg.expect_download() as dl:
        pg.locator('.bkc .chip', has_text='Descargar').click()
    ck(dl.value.suggested_filename.startswith('respaldo-pulpito-') and dl.value.suggested_filename.endswith('.xlsx'), f'descarga {dl.value.suggested_filename}')
    pg.wait_for_timeout(200)
    ck(pg.locator('.bkc').count() == 0, 'ya hecho el respaldo, el aviso desaparece de Más')
    pg.evaluate("()=>{S.sub='conf';draw()}"); pg.wait_for_timeout(100)
    ck('hoy' in pg.inner_text('.bkc'), 'en Configuración dice cuándo fue el último respaldo')
    print('errores:', errs)
    ck(not errs, 'sin errores de JavaScript')
    b.close()
print('\nFALLAS:', len(fails))
for f in fails: print(' -', f)
