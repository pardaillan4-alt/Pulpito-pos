from playwright.sync_api import sync_playwright
import sys, os
D = '/tmp/claude-0/-home-claude/e9c80a60-1caa-5490-bee4-0adf3888487b/scratchpad/p1'
SRC = '/home/claude/pulpito-pos/index.html'
SC = int(sys.argv[1]) if len(sys.argv) > 1 else 1
OUT = D + ('/hd' if SC > 1 else '/sh'); os.makedirs(OUT, exist_ok=True)
FAKE = open(D + '/fakefb.js').read()
SEED = """()=>{S.u={id:'a',nombre:'Jorge',rol:'admin'};S.us={a:S.u};const n=Date.now(),m=x=>n-x*60000;
 S.lin=[{id:'k1',mesa:'4',txt:'1× Caldo de camarón Grande',s:'Caldos',t:15,at:m(18),done:false,p:150,paid:false},
  {id:'k2',mesa:'4',txt:'2× Quesadilla Camarón',s:'Fritos',t:10,at:m(18),done:false,p:46,paid:false},
  {id:'k3',mesa:'4',txt:'1× Filete a la diabla',s:'Platillos',t:20,at:m(4),done:false,p:190,paid:false},
  {id:'k4',mesa:'X-Juan',txt:'1× Cóctel de camarón Grande',s:'Barra',t:8,at:m(6),done:false,p:160,paid:false},
  {id:'k5',mesa:'L1',txt:'3× Tostada Pacotilla · «una sin aguacate»',s:'Barra',t:8,at:n-30000,done:false,p:165,paid:false},
  {id:'k6',mesa:'4',txt:'1× Cerveza Victoria · Michelada',s:'Barra',t:2,at:m(18),done:true,bar:true,ent:true,p:55,paid:false},
  {id:'k7',mesa:'3',txt:'1× Cóctel campechano Mediano',s:'Barra',t:8,at:m(9),done:true,dt:m(2),p:115,paid:false}];
 KSEEN=new Set(S.lin.map(l=>l.id));S.ag=new Set(['Mojarra|Grande','Pata de mula']);
 S.pag=[{id:'p1',mesa:'5',at:m(90),tot:560,pp:60,met:'Efectivo'}];S.tk={};S.v='mesas';draw()}"""

def page(b, dark=False):
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=SC, has_touch=True, is_mobile=True, color_scheme='dark' if dark else 'light')
    pg = ctx.new_page(); pg.add_init_script(FAKE)
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300); pg.evaluate(SEED); pg.wait_for_timeout(200)
    return pg, errs

with sync_playwright() as p:
    b = p.chromium.launch()
    for dark in (False, True):
        t = 'n' if dark else 'd'
        pg, errs = page(b, dark)
        # Pedido con búsqueda y barra fija
        pg.evaluate("()=>{S.mesa='3';S.v='mesero';const iC=M.findIndex(x=>x.n=='Cerveza'),iT=M.findIndex(x=>x.n=='Tostada');S.tk['3']=[{s:'Barra',t:2,c:'Bebidas',n:'Cerveza',vi:0,ms:['Michelada'],bar:true,q:2,p:110,txt:'2× Cerveza Victoria · Michelada'},{s:'Barra',t:8,c:'Entradas',n:'Tostada',vi:2,ms:[],bar:false,q:1,p:65,txt:'1× Tostada Pulpo'}];draw();scrollTo(0,0)}")
        pg.wait_for_timeout(150); pg.screenshot(path=f'{OUT}/{t}1_pedido.png')
        pg.locator('#mqi').click(); pg.keyboard.type('pulpo'); pg.wait_for_timeout(150)
        pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}/{t}2_buscar.png')
        # ventana de opciones
        pg.evaluate("()=>{S.mq='';const i=M.findIndex(x=>x.n=='Cóctel campechano');abrir(i);S.sh.v=1;S.sh.m=new Set(M[i].m.filter(m=>/^Pulpo\\+|^Sin cilantro/.test(m)));draw()}")
        pg.wait_for_timeout(200); pg.screenshot(path=f'{OUT}/{t}3_opciones.png')
        pg.evaluate("()=>{const i=M.findIndex(x=>x.n=='Pescadito');abrir(i);S.sh.m=new Set(['Con arroz+9']);S.sh.q=2;draw()}")
        pg.wait_for_timeout(200); pg.screenshot(path=f'{OUT}/{t}3b_opciones.png')
        pg.evaluate("()=>{S.sh=null;S.tkv=1;draw()}"); pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}/{t}4_lista.png')
        pg.evaluate("()=>{S.tkv=0;draw();S.msg='📨 Enviado · Mesa 3 · 2 productos'}"); pg.wait_for_timeout(300)
        pg.screenshot(path=f'{OUT}/{t}5_aviso.png')
        # cocina
        pg.evaluate("()=>{S.msg='';S.v='cocina';S.ks='Todas';draw();scrollTo(0,0)}"); pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}/{t}6_cocina.png')
        pg.locator('.kc').first.locator('.cta').click(); pg.wait_for_timeout(250)
        pg.screenshot(path=f'{OUT}/{t}7_cocina_listo.png')
        pg.locator('#toast button', has_text='Deshacer').click(); pg.wait_for_timeout(150)
        # Más
        pg.evaluate("()=>{S.msg='';S.inv['Pulpo']={n:'Pulpo',q:-1.2};S.v='mas';S.sub='';draw();scrollTo(0,0)}"); pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}/{t}8_mas.png', full_page=True)
        pg.evaluate("()=>{masGo('corte')}"); pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}/{t}9_mas_corte.png')
        pg.evaluate("()=>{S.msg='Escribe concepto y monto'}"); pg.wait_for_timeout(250)
        pg.screenshot(path=f'{OUT}/{t}10_error.png')
        pg.evaluate("()=>{S.msg='';S.v='mesas';draw();scrollTo(0,0)}"); pg.wait_for_timeout(200)
        pg.screenshot(path=f'{OUT}/{t}11_mesas.png')
        print(t, 'errores:', errs)
    b.close()
