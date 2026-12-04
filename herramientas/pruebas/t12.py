# v145: arreglo del inventario por el error de v142 (y v98): lugares 58-87 con otro nombre y lo movido desde las 8:39.
from playwright.sync_api import sync_playwright
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(D, '..', '..', 'index.html'))
FAKE = open(D + '/fakefb.js').read()
T0 = 1796395140000
fails = []
def ck(c, m):
    print(('OK   ' if c else 'FALLA') + ' ' + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 390, 'height': 844}); pg.add_init_script(FAKE)
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300)
    # inventario en la nube: todos en su lugar menos el 70 (le cayó Cilantro) y un sobrante 88 (Jamón)
    info = pg.evaluate("""()=>{const A=new Set(INS.slice(59,88).map(i=>i[0]));
      let it=null,x=null;for(const m of M){try{const r=ajR(expP(recDe(m,0,[])));const f=r.find(([i])=>A.has(i)&&INS.findIndex(j=>j[0]==i)<86);if(f){it=m;x=f[0];break}}catch(e){}}
      const docs=INS.slice(0,88).map((i,k)=>({id:String(k),n:i[0],q:5,u:i[1]})).filter(d=>d.id!='70');
      docs.push({id:'70',n:'Cilantro',q:1.5,u:'kg'});docs.push({id:'88',n:'Jamón',q:2,u:'kg'});
      const q=__Q.find(q=>q.n=='insumos');q.cb(__snap(docs));
      S.us={a:{id:'a',nombre:'Jorge',rol:'admin'},m1:{id:'m1',nombre:'Luis',rol:'mesero'}};S.u=S.us.a;S.set={pt:true,logo:true};
      S.hoy=[{id:'h1',mesa:'1',n:it.n,txt:'1× '+it.n,at:"""+str(T0)+"""+600000,p:100,q:1},{id:'h0',mesa:'2',n:it.n,txt:'1× '+it.n,at:"""+str(T0)+"""-600000,p:100,q:1}];
      S.v='mesas';draw();const k=INS.findIndex(j=>j[0]==x);return {it:it.n,x,k,vec:INS[k+1][0]}}""")
    print('   platillo de prueba:', info)
    pg.wait_for_timeout(300)
    ck('Falta revisar el inventario por el error de esta mañana' in pg.inner_text('#app'), 'el administrador ve el aviso arriba en Mesas')
    L = pg.evaluate("r144Calc()")
    ck(info['x'] in L['need'], f"pide contar {info['x']} (se vendió desde las 8:39 y su descuento se fue a otro lugar)")
    ck(info['vec'] in L['need'], f"pide contar {info['vec']} (su registro recibió el descuento de {info['x']})")
    ck(any(m['id'] == '70' and m['deb'] == 'Jícama' and m['n'] == 'Cilantro' for m in L['mal']), 'detecta que el lugar de Jícama quedó con el nombre de Cilantro')
    ck('Jícama' in L['need'] and 'Cilantro' in L['need'], 'pide contar Jícama y Cilantro')
    ck(L['orf'] == ['88'], 'detecta el registro sobrante 88')
    ck('Pulpo' not in L['need'] and 'Fresca' not in L['need'], 'no pide contar lo que no se movió')
    L2 = pg.evaluate("(()=>{const h=S.hoy;S.hoy=h.map(l=>({...l,vr:145}));const r=r144Calc();S.hoy=h;return r})()")
    ck(info['x'] not in L2['need'] and 'Jícama' in L2['need'], 'lo vendido con la versión corregida (vr) no pide conteo; el lugar con otro nombre sí')
    # el mesero no lo ve
    pg.evaluate("()=>{S.u=S.us.m1;draw()}"); pg.wait_for_timeout(100)
    ck('Falta revisar el inventario' not in pg.inner_text('#app'), 'el mesero no ve el aviso')
    pg.evaluate("()=>{S.u=S.us.a;draw()}"); pg.wait_for_timeout(100)
    pg.get_by_role('button', name='Revisar').click(); pg.wait_for_timeout(300)
    ck(pg.locator('.r144').count() == 1 and 'Arreglar el inventario' in pg.inner_text('.r144'), '«Revisar» abre Inventario con la lista para contar')
    n_in = pg.locator('.r144 input').count()
    ck(n_in == len(L['need']), f'un renglón por insumo ({n_in})')
    # sin contar Jícama no deja guardar (hay que rehacer su registro)
    pg.evaluate("__W.length=0"); pg.get_by_role('button', name='Guardar conteo y arreglar').click(); pg.wait_for_timeout(300)
    ck('Falta contar: Jícama' in pg.evaluate("document.getElementById('toast').innerText") and pg.evaluate("__W.length") == 0, 'si falta Jícama avisa y no guarda nada')
    vals = {n: (i + 1) * 1.25 for i, n in enumerate(L['need'])}
    for n, v in vals.items():
        pg.get_by_label(n, exact=True).fill(str(v)); pg.get_by_label(n, exact=True).dispatch_event('change')
    pg.wait_for_timeout(300)
    pg.get_by_role('button', name='Guardar conteo y arreglar').click(); pg.wait_for_timeout(200)
    ck(pg.locator('.sheet, .cfm, [role=dialog]').count() >= 1 or 'Sí, guardar' in pg.inner_text('body'), 'pide confirmación')
    pg.get_by_role('button', name='Sí, guardar').click(); pg.wait_for_timeout(400)
    W = pg.evaluate("__W.map(x=>JSON.parse(JSON.stringify(x)))")
    ins = [w for w in W if w[1] == 'insumos']
    w70 = [w for w in ins if w[2] == '70' and w[0] == 'set']
    ck(w70 and w70[0][3]['n'] == 'Jícama' and abs(w70[0][3]['q'] - vals['Jícama']) < 1e-9 and w70[0][3].get('h') == [], 'rehace el registro 70 como Jícama con lo contado')
    w88 = [w for w in ins if w[2] == '88']
    ck(w88 and w88[0][3]['n'].startswith('(sobrante') and w88[0][3]['q'] == 0, 'el registro sobrante 88 se deja en cero y con otro nombre')
    print('   para contar:', L['need'])
    k = info['k']; wx = [w for w in ins if w[2] == str(k) and 'q' in (w[3] or {})]
    ck(wx and abs(wx[-1][3]['q'] - vals[info['x']]) < 1e-9 and 'n' not in wx[-1][3], f"{info['x']} queda con lo contado en su propio registro ({k})")
    wc = [w for w in ins if w[2] == '69' and 'q' in (w[3] or {})]
    ck(wc and abs(wc[-1][3]['q'] - vals['Cilantro']) < 1e-9, 'Cilantro queda con lo contado en su registro (69)')
    co = [w for w in W if w[1] == 'conteos' and w[0] == 'add']
    ck(co and co[0][3].get('rep') == 144 and len(co[0][3]['rows']) == len(L['need']), 'guarda el conteo marcado rep:144')
    aj = [w for w in W if w[1] == 'config' and w[2] == 'ajustes']
    ck(aj and aj[-1][3].get('r144', {}).get('n') == len(L['need']), 'queda marcado como hecho para todos (config/ajustes.r144)')
    ck(pg.locator('.r144').count() == 0, 'la lista desaparece')
    pg.evaluate("()=>{S.v='mesas';draw()}"); pg.wait_for_timeout(100)
    ck('Falta revisar el inventario' not in pg.inner_text('#app'), 'y el aviso en Mesas también')
    # caso sin nada que arreglar
    pg.evaluate("""()=>{S.set={pt:true,logo:true};S.hoy=[];S.r144x=[];const docs=INS.slice(0,88).map((i,k)=>({id:String(k),n:i[0],q:5}));__Q.find(q=>q.n=='insumos').cb(__snap(docs));S.v='mas';S.sub='inv';draw()}""")
    pg.wait_for_timeout(300)
    ck('No se movió ninguna existencia' in pg.inner_text('#app'), 'si no se movió nada lo dice')
    pg.evaluate("__W.length=0"); pg.get_by_role('button', name='Listo', exact=True).first.click(); pg.wait_for_timeout(200)
    ck(any(w[1] == 'config' and w[3].get('r144') for w in pg.evaluate("__W.map(x=>JSON.parse(JSON.stringify(x)))")), '«Listo» lo marca como revisado')
    ck(not errs, 'sin errores de JavaScript ' + str(errs[:2]))
    b.close()
print('FALLAS:', len(fails))
