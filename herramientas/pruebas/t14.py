# v147: sonido de Cocina más fuerte (tonos a elegir), repite si nadie toca la pantalla, marco que parpadea; tonos de meseros más fuertes.
from playwright.sync_api import sync_playwright
import os, sys
D = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(D, '..', '..', 'index.html'))
FAKE = open(D + '/fakefb.js').read()
fails = []
def ck(c, m):
    print(('OK   ' if c else 'FALLA') + ' ' + m)
    if not c: fails.append(m)
NUEVO = """id=>{const q=__Q.find(q=>q.n=='lineas'&&q.w[0][0]=='paid');q.cb(__snap(S.lin.concat([{id,mesa:'7',txt:'1× Mojarra frita',s:'Fritos',t:15,at:Date.now(),done:false,paid:false,p:180}])))}"""
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 962, 'height': 601}); pg.add_init_script(FAKE)
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300)
    # medición: los tonos nuevos suenan mucho más que el de antes y no se saturan
    m = pg.evaluate("""async()=>{const r={};for(const k of Object.keys(KSD)){const c=new OfflineAudioContext(1,44100*2.2,44100);kPlay(c,c.destination,k);const d=(await c.startRendering()).getChannelData(0);let pk=0,mx=0;const n=5512;for(let i=0;i<d.length;i++)pk=Math.max(pk,Math.abs(d[i]));for(let i=0;i+n<d.length;i+=1378){let e=0;for(let j=i;j<i+n;j++)e+=d[j]*d[j];mx=Math.max(mx,Math.sqrt(e/n))}r[k]=[pk,20*Math.log10(mx)]}return r}""")
    print('   tonos (pico, nivel dB):', {k: (round(v[0], 2), round(v[1], 1)) for k, v in m.items()})
    ck(all(v[0] <= 1.0 for v in m.values()), 'ningún tono se satura')
    ck(all(m[k][1] - m['suave'][1] >= 8 for k in m if k != 'suave'), 'los tonos nuevos suenan al menos 8 dB más que el de antes')
    pg.evaluate("""()=>{window.__d=[];window.ding=k=>{window.__d.push(k||'')};KREPMS=300;S.us={k1:{id:'k1',nombre:'Panzón',rol:'cocina'}};S.u=S.us.k1;
      const n=Date.now();S.lin=[{id:'x1',mesa:'4',txt:'1× Caldo de camarón',s:'Caldos',t:15,at:n-3e5,done:false,paid:false,p:150}];KSEEN=new Set(['x1']);S.v='cocina';S.ks='Todas';draw()}""")
    pg.wait_for_timeout(200)
    # 1) llega una comanda y nadie toca la pantalla: suena, parpadea y repite 2 veces
    pg.evaluate("(" + NUEVO + ")('x2')"); pg.wait_for_timeout(60)
    ck(len(pg.evaluate("__d")) == 1, 'suena al llegar la comanda')
    ck(pg.evaluate("document.body.classList.contains('kfl')"), 'parpadea el marco amarillo')
    pg.wait_for_timeout(900)
    ck(len(pg.evaluate("__d")) == 3, f'si nadie toca la pantalla repite 2 veces más ({len(pg.evaluate("__d"))})')
    pg.wait_for_timeout(500)
    ck(len(pg.evaluate("__d")) == 3, 'y ya no sigue sonando')
    pg.wait_for_timeout(2200)
    ck(not pg.evaluate("document.body.classList.contains('kfl')"), 'el marco se quita solo')
    # 2) si alguien toca la pantalla, deja de repetir
    pg.evaluate("__d.length=0"); pg.evaluate("(" + NUEVO + ")('x3')"); pg.wait_for_timeout(60)
    pg.mouse.click(500, 580); pg.wait_for_timeout(900)
    ck(len(pg.evaluate("__d")) == 1, 'al tocar la pantalla deja de repetir')
    # 3) opciones: sonar una vez y sin marco
    pg.get_by_role('button', name='🔊 Tono y volumen').click(); pg.wait_for_timeout(150)
    sh = pg.inner_text('.sheet')
    ck('Sonido de cocina' in sh and all(t in sh for t in ['Pitido fuerte', 'Despertador', 'Sirena', 'Suave (el de antes)']), 'la hoja muestra los 4 tonos')
    ck('botones de la tablet' in sh and 'bocina con cable' in sh, 'explica cómo subirle más (botones de volumen y bocina)')
    pg.evaluate("__d.length=0"); pg.get_by_role('button', name='⏰ Despertador').click(); pg.wait_for_timeout(150)
    ck(pg.evaluate("CFG.ksd") == 'desp' and pg.evaluate("__d") == ['desp'] and '"ksd":"desp"' in pg.evaluate("localStorage.getItem('pp')||''"), 'al tocar un tono suena y queda guardado en ese aparato')
    pg.get_by_role('button', name='Sonar una sola vez').click(); pg.get_by_role('button', name='Sin marco').click(); pg.wait_for_timeout(150)
    ck(pg.evaluate("CFG.krep===false&&CFG.kfl===false"), 'se puede elegir sonar una sola vez y sin marco')
    pg.locator('.sheet .cta').click(); pg.wait_for_timeout(150)
    ck(pg.locator('.sheet').count() == 0, '«Cerrar» cierra la hoja')
    pg.evaluate("__d.length=0"); pg.evaluate("(" + NUEVO + ")('x4')"); pg.wait_for_timeout(900)
    ck(len(pg.evaluate("__d")) == 1 and not pg.evaluate("document.body.classList.contains('kfl')"), f'con esas opciones suena una vez y no parpadea ({pg.evaluate("__d")}, {pg.evaluate("document.body.className")})')
    # 4) sonido apagado: nada
    pg.evaluate("()=>{CFG.ksnd=false;CFG.krep=true;CFG.kfl=true;__d.length=0;draw()}"); pg.evaluate("(" + NUEVO + ")('x5')"); pg.wait_for_timeout(700)
    ck(len(pg.evaluate("__d")) == 0 and 'Tono y volumen' not in pg.inner_text('.kbar'), 'con el sonido apagado no suena ni muestra el botón de tono')
    # 5) el sonido de verdad (sin simular) no truena, ni los de meseros
    pg.evaluate("()=>{delete window.ding}")
    ok = pg.evaluate("()=>{try{kPlay(new OfflineAudioContext(1,44100,44100),{connect(){}} ,'pitido')}catch(e){}try{Object.keys(LSD).forEach(k=>lDing(k));return true}catch(e){return String(e)}}")
    ck(ok is True, 'los tonos de meseros siguen funcionando')
    ck(not errs, 'sin errores de JavaScript ' + str(errs[:2]))
    b.close()
print('FALLAS:', len(fails))
