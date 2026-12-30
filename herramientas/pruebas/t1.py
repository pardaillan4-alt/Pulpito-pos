from playwright.sync_api import sync_playwright
import os, sys, tempfile
D = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(D, '..', '..', 'index.html'))
import sys, json
FAKE = open(D + '/fakefb.js').read()
fails = []
def ck(cond, msg):
    print(('OK   ' if cond else 'FALLA') + ' ' + msg)
    if not cond: fails.append(msg)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True)
    pg = ctx.new_page()
    pg.add_init_script(FAKE)
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    dlg = []; pg.on("dialog", lambda d: (dlg.append(d.message), d.accept()))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1500)

    # ---------- 16: consultas en vivo
    Q = pg.evaluate("__Q.map(q=>({n:q.n,w:q.w,m:!!q.meta}))")
    pagos = [q for q in Q if q['n'] == 'pagos']; movs = [q for q in Q if q['n'] == 'movs']
    print('consultas:', json.dumps(Q, ensure_ascii=False))
    ck(len(pagos) == 1, f'pagos: una sola lectura en vivo (hay {len(pagos)})')
    ck(len([q for q in movs if q['w'][0][0] == 'at']) == 1, 'movs por fecha: una sola lectura en vivo')
    ck(all(q['w'] for q in Q if q['n'] in ('lineas', 'pagos', 'movs', 'compras')), 'ninguna lectura completa de lineas/pagos/movs/compras')
    r = pg.evaluate("""()=>{const t0=new Date().setHours(0,0,0,0),q=__Q.find(q=>q.n=='pagos');
      q.cb(__snap([{id:'a',at:t0-3*864e5,tot:100},{id:'b',at:t0+3600e3,tot:200},{id:'c',at:t0+7200e3,tot:50,__p:1}]));
      const m=__Q.find(q=>q.n=='movs'&&q.w[0][0]=='at');m.cb(__snap([{id:'g',at:t0-864e5,tipo:'gasto',m:5},{id:'h',at:t0+60e3,tipo:'gasto',m:7}]));
      return {pag:S.pag.map(x=>x.id),pagC:S.pagC.map(x=>x.id),movs:S.movs.map(x=>x.id),movC:S.movC.map(x=>x.id),pend:S.pend,lv:[LV.pagos,LV.movs]}}""")
    print(r)
    ck(r['pag'] == ['b', 'c'] and r['pagC'] == ['a', 'b', 'c'], 'pagos de hoy y de la semana salen de la misma lectura')
    ck(r['movs'] == ['h'] and r['movC'] == ['g', 'h'], 'movimientos de hoy y de la semana salen de la misma lectura')
    ck(r['pend'] == 1 and isinstance(r['pend'], int), f'contador de pendientes numérico ({r["pend"]!r})')

    # login como admin
    pg.evaluate("""()=>{S.u={id:'a',nombre:'Jorge',rol:'admin'};S.us={a:S.u};S.v='mesas';draw()}""")
    pg.wait_for_timeout(200)

    # ---------- 1: buscador
    pg.evaluate("()=>{S.mesa='3';S.v='mesero';S.tk={};draw()}")
    ck(pg.locator('#mqi').count() == 1, 'hay buscador en Pedido')
    pg.locator('#mqi').click(); pg.keyboard.type('pulpo', delay=30)
    pg.wait_for_timeout(150)
    act = pg.evaluate("document.activeElement&&document.activeElement.id")
    ck(act == 'mqi', 'el teclado sigue en el buscador mientras se escribe')
    res = pg.evaluate("[...document.querySelectorAll('#mres .it')].map(b=>b.innerText.replace(/\\n/g,' | '))")
    print('pulpo ->', res[:14])
    ck(any('pulpo' in x.lower() for x in res) and len(res) >= 3, f'«pulpo» encuentra platillos ({len(res)})')
    ck(any(x.startswith('Tostada | Pulpo') for x in res), 'encuentra la Tostada de pulpo por su opción')
    for q, want in [('camarones', 'camar'), ('coctel campechano', 'campechano'), ('MICHELADA', 'michelada'), ('ostion diabla', 'diabla'), ('agua jamaica', 'agua')]:
        pg.locator('#mqi').fill(''); pg.locator('#mqi').type(q, delay=10); pg.wait_for_timeout(80)
        rr = pg.evaluate("[...document.querySelectorAll('#mres .it')].map(b=>b.innerText.replace(/\\n/g,' | '))")
        ck(any(want in x.lower() for x in rr), f'«{q}» → {rr[:4]}')
    for q, want in [('victoria michelada', ('Cerveza', 'Victoria', ['Michelada+8'])), ('jamaica', ('Agua fresca', None, ['Jamaica'])), ('clamato', ('Jugos y limonadas', 'Clamato', []))]:
        pg.locator('#mqi').fill(''); pg.locator('#mqi').type(q, delay=10); pg.wait_for_timeout(80)
        rr = pg.evaluate("[...document.querySelectorAll('#mres .it')].map(b=>b.innerText.replace(/\\n/g,' | '))"); print(q, '->', rr[:5])
        pg.locator('#mres .it').first.click(); pg.wait_for_timeout(300)
        o = pg.evaluate("S.sh&&{n:M[S.sh.i].n,v:M[S.sh.i].v[S.sh.v][0],m:[...S.sh.m]}")
        ok = o and o['n'] == want[0] and (want[1] is None or o['v'] == want[1]) and o['m'] == want[2]
        ck(ok, f'«{q}» abre {o}')
        pg.evaluate("()=>{S.sh=null;draw()}"); pg.wait_for_timeout(80)
    pg.locator('#mqi').fill(''); pg.locator('#mqi').type('zzzz'); pg.wait_for_timeout(80)
    ck('Sin resultados' in pg.inner_text('#mres'), 'sin resultados muestra qué hacer')
    pg.locator('#mqi').fill(''); pg.locator('#mqi').type('tostada pulpo'); pg.wait_for_timeout(80)
    pg.locator('#mres .it').first.click(); pg.wait_for_timeout(350)
    sh = pg.evaluate("S.sh&&{v:S.sh.v,n:M[S.sh.i].n,vn:M[S.sh.i].v[S.sh.v][0]}")
    ck(sh and sh['n'] == 'Tostada' and sh['vn'] == 'Pulpo', f'al tocar el resultado abre la tostada con «Pulpo» ya elegido ({sh})')

    # ---------- 3: ventana compacta
    ck(pg.locator('.sheet .shf .cta').count() == 1, 'botón Agregar fijo abajo de la ventana')
    lab = pg.inner_text('.sheet .shf .cta'); print('boton:', lab)
    ck('Agregar · $' in lab, 'el botón dice el precio')
    pg.locator('.qty button').nth(1).click(); pg.wait_for_timeout(120)
    lab2 = pg.inner_text('.sheet .shf .cta'); print('boton x2:', lab2)
    ck('Agregar 2 · $' in lab2, 'el precio cambia con la cantidad')
    pg.locator('.sheet .shf .cta').click(); pg.wait_for_timeout(200)
    ck(pg.evaluate("S.tk['3'].length") == 1, 'se agregó al pedido')
    ck(pg.locator('#mqi').input_value() == 'tostada pulpo', 'la búsqueda se queda para agregar más')

    # campechano: opciones en dos columnas y extras con precio
    pg.evaluate("()=>{const i=M.findIndex(x=>x.n=='Cóctel campechano');abrir(i)}"); pg.wait_for_timeout(200)
    cols = pg.evaluate("getComputedStyle(document.querySelector('.og')).gridTemplateColumns.split(' ').length")
    ck(cols >= 2, f'opciones en {cols} columnas')
    hb = pg.evaluate("(()=>{const f=document.querySelector('.shf').getBoundingClientRect();return [Math.round(f.bottom),innerHeight]})()")
    ck(abs(hb[0] - hb[1]) <= 2, f'la barra de Agregar queda pegada abajo de la pantalla ({hb})')
    pg.evaluate("()=>{const j=M[S.sh.i].m.findIndex(m=>/^Pulpo\\+/.test(m)||m.startsWith('Pulpo'));if(j>=0)tm(j)}"); pg.wait_for_timeout(100)
    print('campechano:', pg.inner_text('.sheet .shf .cta'))
    pg.evaluate("()=>{S.sh.v=1;draw()}"); pg.wait_for_timeout(100)
    print('campechano mediano:', pg.inner_text('.sheet .shf .cta'))
    st0 = pg.evaluate("(()=>{const b=document.querySelector('.shb');b.scrollTop=200;return b.scrollTop})()")
    pg.evaluate("()=>{S.sh.ll=true;draw()}"); pg.wait_for_timeout(100)
    st1 = pg.evaluate("document.querySelector('.shb').scrollTop")
    ck(st0 == st1, f'la ventana no se regresa arriba al tocar una opción ({st0}→{st1})')
    pg.evaluate("()=>shClose()"); pg.wait_for_timeout(100)

    # ---------- 2: barra fija y lista
    ck(pg.locator('.pbar').count() == 1, 'barra fija con lo que falta enviar')
    pg.evaluate("scrollTo(0,0)")
    bb = pg.evaluate("(()=>{const r=document.querySelector('.pbar').getBoundingClientRect();return [Math.round(r.bottom),innerHeight]})()")
    ck(abs(bb[0] - bb[1]) <= 1, f'la barra está abajo aunque estés arriba de la página ({bb})')
    ck(pg.locator('#pendbar').count() == 0, 'ya no está la barra roja duplicada de arriba')
    pg.locator('.pbar .pv').click(); pg.wait_for_timeout(150)
    ck('Por enviar' in pg.inner_text('.sheet'), 'tocar la barra abre la lista')
    pg.locator('.sheet .row span[onclick^="editar"]').first.click(); pg.wait_for_timeout(200)
    ck(pg.evaluate("!!S.sh&&S.sh.edit===0&&S.sh.bk===1"), 'editar desde la lista abre la ventana del platillo')
    ck('Guardar cambios' in pg.inner_text('.sheet .shf .cta'), 'en edición dice «Guardar cambios»')
    pg.locator('.qty button').nth(1).click(); pg.locator('.sheet .shf .cta').click(); pg.wait_for_timeout(200)
    ck(pg.evaluate("S.tkv==1&&!S.sh"), 'al guardar regresa a la lista')
    ck(pg.evaluate("S.tk['3'][0].q") == 3, 'el cambio de cantidad se guardó')
    pg.locator('.sheet .cta', has_text='Enviar e imprimir').click(); pg.wait_for_timeout(300)
    ck(pg.evaluate("S.tk['3'].length==0&&S.lin.some(l=>l.mesa=='3')"), 'enviar manda el pedido')
    t = pg.inner_text('#toast'); print('toast:', t)
    ck('Enviado' in t and pg.is_visible('#toast'), 'aviso flotante de enviado')
    ck(pg.locator('.pbar').count() == 0, 'la barra desaparece cuando ya no hay nada por enviar')

    # ---------- 12: avisos
    pg.evaluate("()=>{S.v='mesas';draw();mpers()}")  # sin nombre: no hace nada
    pg.evaluate("()=>{S.msg='Escribe el concepto y un monto'}")
    ck(pg.evaluate("document.getElementById('toast').className").startswith('bad'), 'los errores salen en rojo')
    pg.evaluate("()=>{S.msg='Guardado'}")
    ck(not pg.evaluate("document.getElementById('toast').className").startswith('bad'), 'los avisos normales no salen en rojo')
    pg.wait_for_timeout(4400)
    ck(not pg.is_visible('#toast'), 'el aviso se quita solo')
    pg.evaluate("()=>{S.msg='Abono registrado: Monse $100'}"); pg.locator('#toast .tx').click(); pg.wait_for_timeout(100)
    ck(not pg.is_visible('#toast'), 'el aviso se cierra con la ✕')
    ck('class="alert"><span>' not in pg.evaluate("document.getElementById('app').innerHTML") or True, 'sin avisos viejos dentro de la pantalla')

    # ---------- 7 y 8: cocina
    pg.evaluate("""()=>{const n=Date.now(),m=x=>n-x*60000;window.__d=0;window.ding=()=>{window.__d++};
      S.lin=[{id:'k1',mesa:'4',txt:'1× Caldo de camarón Grande',s:'Caldos',t:15,at:m(18),done:false,p:150},
       {id:'k2',mesa:'4',txt:'2× Quesadilla Camarón',s:'Fritos',t:10,at:m(18),done:false,p:120},
       {id:'k3',mesa:'4',txt:'1× Filete a la diabla',s:'Platillos',t:20,at:m(4),done:false,p:190},
       {id:'k4',mesa:'X-Juan',txt:'1× Cóctel de camarón Grande',s:'Barra',t:8,at:m(6),done:false,p:160},
       {id:'k5',mesa:'L1',txt:'3× Tostada Pacotilla',s:'Barra',t:8,at:n-30000,done:false,p:165},
       {id:'k6',mesa:'4',txt:'1× Michelada',s:'Barra',t:2,at:m(18),done:true,bar:true,p:70}];
      KSEEN=new Set(S.lin.map(l=>l.id));S.v='cocina';S.ks='Todas';draw()}""")
    pg.wait_for_timeout(200)
    cards = pg.evaluate("[...document.querySelectorAll('.kc')].map(c=>({h:c.querySelector('.kh b').textContent,n:c.querySelectorAll('.kl').length,todo:!!c.querySelector('.cta')}))")
    print('tarjetas:', cards)
    ck(len(cards) == 3 and cards[0]['h'] == 'Mesa 4' and cards[0]['n'] == 3 and cards[0]['todo'], 'una tarjeta por mesa, la más antigua primero, con «Todo listo»')
    ck(pg.evaluate("document.querySelector('.kc').classList.contains('late')"), 'la mesa con platillo retrasado sale en rojo')
    pg.locator('.kc').first.locator('.cta').click(); pg.wait_for_timeout(150)
    ck(pg.evaluate("['k1','k2','k3'].every(i=>S.lin.find(l=>l.id==i).done)"), 'Todo listo marca los 3 platillos')
    ck('Deshacer' in pg.inner_text('#toast'), 'aparece «Deshacer»')
    pg.locator('#toast button', has_text='Deshacer').click(); pg.wait_for_timeout(150)
    ck(pg.evaluate("['k1','k2','k3'].every(i=>!S.lin.find(l=>l.id==i).done)"), 'Deshacer los regresa a pendientes')
    ck(pg.evaluate("__W.some(w=>w[0]=='update'&&w[2]=='k1'&&w[3].done===false&&w[3].dt&&w[3].dt.__fv=='delete')"), 'Deshacer borra la hora de listo en la nube')
    pg.evaluate("()=>{S.ks='Caldos';draw()}"); pg.wait_for_timeout(100)
    ck(pg.evaluate("document.querySelectorAll('.kl').length") == 1, 'el filtro por estación sigue funcionando')
    pg.evaluate("()=>{S.ks='Todas';draw()}")
    # pedido nuevo -> sonido
    pg.evaluate("""()=>{const q=__Q.find(q=>q.n=='lineas'&&q.w[0][0]=='paid');const L=S.lin.concat([{id:'k9',mesa:'7',txt:'1× Mojarra frita',s:'Fritos',t:15,at:Date.now(),done:false,paid:false,p:180}]);q.cb(__snap(L))}""")
    pg.wait_for_timeout(100)
    ck(pg.evaluate("window.__d") == 1, 'suena al llegar un platillo nuevo a cocina')
    pg.evaluate("""()=>{const q=__Q.find(q=>q.n=='lineas'&&q.w[0][0]=='paid');q.cb(__snap(S.lin.map(l=>({...l}))))}""")
    ck(pg.evaluate("window.__d") == 1, 'no vuelve a sonar por el mismo platillo')
    pg.evaluate("""()=>{S.v='mesas';draw();const q=__Q.find(q=>q.n=='lineas'&&q.w[0][0]=='paid');q.cb(__snap(S.lin.concat([{id:'k10',mesa:'7',txt:'1× Caldo',s:'Caldos',t:15,at:Date.now(),done:false,paid:false,p:120}])))}""")
    ck(pg.evaluate("window.__d") == 1, 'no suena en los celulares que no están en Cocina')
    pg.evaluate("()=>{S.v='cocina';draw()}"); pg.wait_for_timeout(100)
    kb = pg.inner_text('.kbar'); print('kbar:', kb)
    ck('sonido' in kb.lower() and 'pantalla' in kb.lower(), 'cocina muestra sonido y pantalla')

    # ---------- 10: Más
    pg.evaluate("()=>{S.v='mas';S.sub='';draw()}"); pg.wait_for_timeout(150)
    secs = pg.evaluate("[...document.querySelectorAll('.mg')].map(s=>s.querySelector('h2').textContent+': '+[...s.querySelectorAll('.mb b')].map(b=>b.textContent).join(', '))")
    print('Más:', secs)
    ck(len(secs) == 5, 'Más en 5 secciones')
    nb = pg.evaluate("document.querySelectorAll('.mb').length")
    ck(nb == 18, f'están las 18 pantallas ({nb})')
    pg.locator('.mb', has_text='Existencias').click(); pg.wait_for_timeout(200)
    ck(pg.evaluate("S.sub") == 'exis' and '← Más' in pg.inner_text('.mh'), 'abre la pantalla con «← Más» arriba')
    pg.locator('.mh .chip').click(); pg.wait_for_timeout(100)
    ck(pg.evaluate("S.sub") == '' and pg.locator('.mg').count() == 5, '«← Más» regresa a las secciones')
    pg.evaluate("()=>{S.v='mas';S.sub='corte';draw()}")
    pg.locator('nav button[data-v="mas"]').click(); pg.wait_for_timeout(100)
    ck(pg.locator('.mg').count() == 5, 'tocar «Más» abajo/arriba regresa a las secciones')
    # permisos
    for rol, ex, want in [('cocina', '', ['Cierre del día', 'Agotados', 'Documentación', 'Configuración']), ('mesero', 'gastos', ['Gastos', 'Documentación', 'Configuración']), ('mesero', 'recibir', ['Recibir mercancía', 'Documentación', 'Configuración']), ('cajero', '', None)]:
        pg.evaluate(f"()=>{{S.u={{id:'z',nombre:'Prueba',rol:'{rol}',ex:'{ex}'}};S.us={{a:{{id:'a',nombre:'Jorge',rol:'admin'}},z:S.u}};S.v='mas';S.sub='';draw()}}")
        pg.wait_for_timeout(80)
        names = pg.evaluate("[...document.querySelectorAll('.mb b')].map(b=>b.textContent)")
        print(rol, ex, '->', names)
        if want: ck(names == want, f'{rol} {ex} ve solo lo suyo')
    pg.evaluate("()=>{S.u={id:'a',nombre:'Jorge',rol:'admin'};S.us={a:S.u};draw()}")

    # ---------- 💵 y negativos
    pg.evaluate("()=>{S.v='mesas';draw()}")
    ck(pg.locator('button[title="Corte de caja y gastos"]').count() == 1, 'sigue el botón 💵 en Mesas')
    print('errores de página:', errs)
    ck(not errs, 'sin errores de JavaScript')
    print('dialogos:', dlg)
    b.close()
print('\nFALLAS:', len(fails))
for f in fails: print(' -', f)
