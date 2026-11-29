# Paquete 1 de mejoras: buscador, barra fija, ventana compacta, cocina por mesa,
# sonido + pantalla encendida, Más en secciones, avisos flotantes, menos lecturas.
import sys
P = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/pulpito-pos/index.html'
s = open(P, encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, n, old[:90])
    s = s.replace(old, new)

def cut(a, b, new):
    """Reemplaza desde el ancla a (incluida) hasta el ancla b (excluida)."""
    global s
    assert s.count(a) == 1, ('a', s.count(a), a[:80])
    i = s.find(a); j = s.find(b, i)
    assert j > i, ('b', b[:80])
    s = s[:i] + new + s[j:]

# ---------------------------------------------------------------- CSS
CSS = r'''.mq{position:relative;margin:2px 0 10px}.mq input{width:100%;margin:0;padding:12px 46px 12px 40px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:inherit;-webkit-appearance:none;appearance:none}.mq input:focus{outline:2px solid var(--acc);outline-offset:1px}.mq input::-webkit-search-cancel-button{-webkit-appearance:none;display:none}.mqi{position:absolute;left:13px;top:50%;transform:translateY(-50%);pointer-events:none;opacity:.75}#mqx{position:absolute;right:2px;top:50%;transform:translateY(-50%);border:0;background:none;color:var(--mut);font-size:18px;padding:10px 14px}.mqn{margin:0 2px 8px;font-size:14px}
.pbar{position:fixed;left:0;right:0;bottom:0;z-index:4;background:var(--card);border-top:3px double var(--rope);box-shadow:0 -4px 14px rgba(0,0,0,.18);padding:8px 14px calc(8px + env(safe-area-inset-bottom))}.pbar>div{max-width:692px;margin:auto;display:flex;gap:8px}.pv{flex:1;min-width:0;text-align:left;border:1px solid var(--line);background:var(--bg);border-radius:12px;padding:7px 12px;line-height:1.25}.pv b,.pv small{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.pv small{color:var(--mut)}.pe{flex:none;border:0;border-radius:12px;background:#c0392b;color:#fff;font-weight:700;font-size:18px;padding:0 18px;min-height:52px}
.sheet>.shx{display:flex;flex-direction:column;padding:0;overflow:hidden;margin:auto auto 0}.sheet>.shy{margin:auto auto 0;padding-bottom:calc(16px + env(safe-area-inset-bottom))}.shb{overflow:auto;padding:16px 16px 12px;min-height:0;flex:1 1 auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain}.shh{display:flex;gap:10px;align-items:flex-start;justify-content:space-between}.shh h1{font-size:21px;line-height:1.2}.shh .chip{flex:none;font-size:17px;padding:7px 13px}.sl{margin:14px 2px 6px;font-size:14px;color:var(--mut)}.og{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:6px}.og .opt{margin:0;min-height:50px;align-items:center;text-align:left;gap:6px;padding:9px 11px;line-height:1.2}.og .opt small{flex:none;font-weight:700;font-size:14px}.shf{display:flex;gap:10px;align-items:center;padding:10px 16px calc(10px + env(safe-area-inset-bottom));border-top:1px solid var(--line);background:var(--card);box-shadow:0 -4px 12px rgba(0,0,0,.12)}.shf .cta{margin:0;flex:1;font-size:17px;padding:14px 10px}.qty{display:flex;align-items:center;gap:4px;flex:none}.qty button{width:44px;height:44px;border-radius:50%;border:1px solid var(--line);background:var(--bg);font-size:22px;line-height:1;padding:0}.qty b{min-width:28px;text-align:center;font-size:20px}
.kbar{display:flex;gap:6px;flex-wrap:wrap;margin:-4px 0 2px}.kbar .chip{font-size:13.5px;padding:6px 10px}.k.kc{padding:0;overflow:hidden}.k.kx{box-shadow:0 0 0 3px #f2b705}.kh{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:10px 12px}.kh b{font-size:20px}.kl{display:flex;gap:10px;align-items:center;padding:10px 12px;border-top:1px dashed var(--line)}.kt{flex:1;min-width:0}.kt b{display:block;font-size:17px;line-height:1.25;overflow-wrap:anywhere}.kt small{display:block;color:var(--mut);margin-top:2px}.kl.late .kt small{color:var(--bad);font-weight:700}.kb{flex:none;min-width:86px;min-height:48px;border:0;border-radius:10px;background:var(--ok);color:var(--on);font-weight:700;font-size:16px}.kc>.cta.g{margin:0;border-radius:0;font-size:17px;padding:15px;color:var(--on)}.kn{display:inline-block;background:#f2b705;color:#111;border-radius:6px;padding:0 6px;font-size:12px;font-weight:700;margin-left:6px}
.mh{display:flex;align-items:center;gap:10px;margin:0 0 8px}.mh b{font:700 19px Georgia,serif}.mg h2{font:700 16px Georgia,serif;letter-spacing:.3px;margin:18px 2px 8px;color:var(--acc)}.mg:first-child h2{margin-top:2px}.mgr{display:grid;grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:8px}.mb{position:relative;display:flex;gap:10px;align-items:flex-start;text-align:left;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 10px;min-height:78px;color:var(--ink)}.mi{font-size:24px;line-height:1.1;flex:none}.mb b{display:block;font-size:15px;line-height:1.2}.mb.hb b{padding-right:26px}.mb small{display:block;color:var(--mut);font-size:13px;line-height:1.25;margin-top:3px}.bd{position:absolute;top:7px;right:7px;background:var(--bad);color:#fff;border-radius:10px;font-size:12px;font-weight:700;padding:1px 7px}
#toast{position:fixed;left:50%;bottom:calc(88px + env(safe-area-inset-bottom));transform:translateX(-50%);width:min(560px,calc(100% - 24px));z-index:30;display:flex;align-items:center;gap:6px;padding:8px 6px 8px 14px;border-radius:12px;background:var(--ink);color:var(--bg);box-shadow:0 8px 24px rgba(0,0,0,.35);font-size:15px;line-height:1.3}#toast[hidden]{display:none}body[data-v="cocina"] #toast,body[data-v="mas"] #toast,body[data-v="cobro"] #toast{bottom:calc(16px + env(safe-area-inset-bottom))}#toast.bad{background:#b3261e;color:#fff}#toast span{flex:1;min-width:0;padding:4px 0}#toast button{flex:none;border:0;border-radius:8px;padding:9px 12px;background:rgba(127,127,127,.28);color:inherit;font-weight:700}#toast .tx{background:none;font-size:17px;padding:9px 10px;opacity:.8}#toast.in{animation:tin .2s ease-out}@keyframes tin{from{opacity:0;transform:translate(-50%,12px)}to{opacity:1;transform:translate(-50%,0)}}@media (prefers-reduced-motion:reduce){#toast.in{animation:none}}'''
rep('</style><link rel="manifest"', CSS + '</style><link rel="manifest"')
rep('<main id="app"></main>', '<main id="app"></main><div id="toast" role="status" aria-live="polite" hidden></div>')

# ------------------------------------------- estado, avisos flotantes (12)
rep('sub:"agot"};let DB=null;',
    'sub:"",mq:"",tkv:0};let DB=null;'
    'let MSG="",MSGT=0,TNX=null,TACT=null,KSEEN=null,KC=[],AC=null,WL=null,WLP=0,WLF=0;'
    'Object.defineProperty(S,"msg",{get(){return MSG},set(v){MSG=v==null?"":String(v);const a=TNX;TNX=null;toast(a)},enumerable:true,configurable:true});')

# netPend usaba S.pd, que también usa el editor de procedimientos (se mezclaban números y texto)
rep('function netPend(k,s){S.pd=S.pd||{};S.pd[k]=s.docs.filter(d=>d.metadata.hasPendingWrites).length;S.pend=Object.values(S.pd).reduce((a,b)=>a+b,0);',
    'function netPend(k,s){S.npd=S.npd||{};S.npd[k]=s.docs.filter(d=>d.metadata.hasPendingWrites).length;S.pend=Object.values(S.npd).reduce((a,b)=>a+b,0);')

# ------------------------------------------- lecturas de Firebase (16)
rep('c.collection("pagos").where("at",">=",t0).onSnapshot({includeMetadataChanges:true},s=>{netPend("p",s);S.pag=s.docs.map(d=>d.data());ui()});c.collection("pagos").where("at",">=",t0-7*864e5).onSnapshot(s=>{S.pagC=s.docs.map(d=>d.data());LV.pagos=1;ui()});c.collection("movs").where("at",">=",t0-7*864e5).onSnapshot(s=>{S.movC=s.docs.map(d=>d.data());LV.movs=1;ui()});',
    'c.collection("pagos").where("at",">=",t0-7*864e5).onSnapshot({includeMetadataChanges:true},s=>{netPend("p",s);S.pagC=s.docs.map(d=>d.data());S.pag=S.pagC.filter(x=>x.at>=t0);LV.pagos=1;ui()});c.collection("movs").where("at",">=",t0-7*864e5).onSnapshot({includeMetadataChanges:true},s=>{netPend("m",s);S.movC=s.docs.map(d=>d.data());S.movs=S.movC.filter(x=>x.at>=t0);LV.movs=1;ui()});')
rep('c.collection("movs").where("at",">=",t0).onSnapshot({includeMetadataChanges:true},s=>{netPend("m",s);S.movs=s.docs.map(d=>d.data());ui()});', '')
# aviso de pedido nuevo en cocina
rep('S.lin=s.docs.map(d=>({...d.data(),id:d.id}));ui()});', 'S.lin=s.docs.map(d=>({...d.data(),id:d.id}));kNew();ui()});')

# ------------------------------------------- Pedido: buscador (1) y barra fija (2)
MESERO = r'''function mesero(){
 const t=ticket(),tot=t.reduce((a,l)=>a+l.p,0);
 const ls=S.lin.filter(l=>l.done&&!l.ent&&l.mesa==S.mesa).map(l=>`<div class="alert"><span>Listo: ${l.txt}</span><button onclick="ent('${l.id}')">Entregado</button></div>`).join("");
 return `<div style="display:flex;gap:8px;align-items:center;margin-bottom:8px"><button class="chip" onclick="mesasBtn()">← Mesas</button><span style="flex:1;min-width:0;line-height:1.15"><b>${nm(S.mesa)}</b><br><small class="mut">${S.lin.filter(l=>!l.done&&l.mesa==S.mesa).length} en cocina</small></span>${can("cobrar")?`<button class="chip" style="flex:none;background:#f2b705;color:#111;font-weight:700;border-color:#f2b705;font-size:18px;padding:12px 18px" onclick="pagar()">Cobrar</button>`:""}</div>${ls}${cuForm()}<div class="mq"><span class="mqi" aria-hidden="true">🔍</span><input id="mqi" type="search" enterkeyhint="search" autocomplete="off" aria-label="Buscar platillo" placeholder="Buscar platillo (ej. pulpo, michelada)" value="${(S.mq||"").replace(/&/g,"&amp;").replace(/"/g,"&quot;").replace(/</g,"&lt;")}" oninput="mqIn(this.value)"><button id="mqx" aria-label="Borrar búsqueda" ${S.mq?"":"hidden"} onclick="mqX()">✕</button></div><div id="mres">${menuH()}</div>${pedido()}${t.length?pBar(t,tot):""}`}
const stem=w=>w.length>4&&/[nrlds]es$/.test(w)?w.slice(0,-2):w.length>3&&w.endsWith("s")?w.slice(0,-1):w;
function mBusca(q){const W=q.split(" ").filter(Boolean).map(stem),R=[],G=[],mc={},has=h=>W.every(w=>h.includes(w));M.forEach(x=>(x.m||[]).forEach(m=>{const k=nrm(mp(m)[0]);mc[k]=(mc[k]||0)+1}));
 M.forEach((x,i)=>{const n=nrm(x.n),h=n+" "+nrm(x.c),V=x.v.length>1?x.v.map(v=>nrm(v[0])):[],Mo=(x.m||[]).map(m=>nrm(mp(m)[0]));if(has(h)){R.push({i,s:n.startsWith(W[0])?3:2});return}
  let hit=0;V.forEach((v,j)=>{if(v&&has(h+" "+v)){R.push({i,j,s:1.5});hit=1}});if(hit)return;
  Mo.forEach((m,k)=>{const L=mc[m]>=3?G:R;if(has(h+" "+m)){L.push({i,k,s:1});return}V.forEach((v,j)=>{if(v&&has(h+" "+v+" "+m))L.push({i,j,k,s:1.2})})})});
 return (R.length?R:G).sort((a,b)=>b.s-a.s||a.i-b.i).slice(0,40)}
const sgn=e=>(e>0?"+":"−")+pr(Math.abs(e));
function menuH(){const q=nrm(S.mq);
 if(!q){const ch=CAT.map(c=>`<button class="chip ${S.f==c?"on":""}" onclick="S.f='${c}';draw()">${c}</button>`).join(""),g=M.map((x,i)=>[x,i]).filter(([x])=>x.c==S.f).map(([x,i])=>{const a=S.ag.has(x.n)||x.v.every(v=>S.ag.has(x.n+"|"+v[0]));
  return `<button class="it ${a?"ag":""}" ${a?"disabled":""} onclick="abrir(${i})"><b>${x.n}</b><small>desde ${pr(Math.min(...x.v.map(v=>v[1])))}${isBar(x)?"":" · "+x.t+" min"}</small>${a?"<small>Agotado</small>":""}</button>`}).join("");return `<div class="chips">${ch}</div><div class="grid">${g}</div>`}
 const R=mBusca(q),e=S.mq.trim().replace(/&/g,"&amp;").replace(/</g,"&lt;");
 if(!R.length)return `<div class="tk" style="margin-top:0"><b>Sin resultados para «${e}»</b><p class="mut" style="margin:6px 0 0">Prueba con otra palabra (ej. «camarón», «coca») o usa ➕ Concepto personalizado.</p></div>`;
 return `<p class="mqn mut">${R.length==40?"Primeros 40 resultados":R.length+" resultado"+(R.length>1?"s":"")}</p><div class="grid">${R.map(({i,j,k})=>{const x=M[i],v=j!=null?x.v[j]:null,m=k!=null?x.m[k]:null,a=S.ag.has(x.n)||(v?S.ag.has(x.n+"|"+v[0]):x.v.every(w=>S.ag.has(x.n+"|"+w[0])))||!!(m&&S.ag.has(x.n+"#"+m)),ps=x.v.map(w=>w[1]).filter(p=>p>0),lo=ps.length?Math.min(...ps):0,ex=m?mpx(x.n,j!=null?j:0,m)[1]:0,pz=v?pr(v[1]+ex):m?(ex?sgn(ex):""):(new Set(ps).size>1?"desde ":"")+pr(lo);
  return `<button class="it ${a?"ag":""}" ${a?"disabled":""} onclick="abrir(${i},${j!=null?j:"null"},${k!=null?k:"null"})"><b>${x.n}</b><small>${[v?v[0]:"",m?mp(m)[0]:"",pz].filter(Boolean).join(" · ")}</small>${a?"<small>Agotado</small>":""}</button>`}).join("")}</div>`}
function mqIn(v){S.mq=v;const r=document.getElementById("mres");if(r)r.innerHTML=menuH();const x=document.getElementById("mqx");if(x)x.hidden=!v}
function mqX(){S.mq="";draw();const e=document.getElementById("mqi");if(e)e.focus()}
const pBar=(t,tot)=>`<div class="pbar"><div><button class="pv" onclick="S.tkv=1;draw()"><b>🧾 ${t.length} por enviar</b><small>${pr(tot)} · ver y cambiar ▴</small></button><button class="pe" onclick="enviar(1)">📨 Enviar</button></div></div>`;
function tkS(){const t=ticket(),tot=t.reduce((a,l)=>a+l.p,0);
 return `<div class="sheet" onclick="if(event.target==this){S.tkv=0;draw()}"><div class="shy"><div class="shh"><div><h1>Por enviar</h1><p class="mut" style="margin:4px 0 0">${nm(S.mesa)} · todavía no llega a cocina</p></div><button class="chip" aria-label="Cerrar" onclick="S.tkv=0;draw()">✕</button></div>${t.map((l,j)=>`<div class="row" style="align-items:center"><span style="flex:1;cursor:pointer" onclick="editar(${j},1)">${l.txt} <small class="mut">✏️</small></span><span style="white-space:nowrap">${pr(l.p)} <button class="chip" aria-label="Quitar" onclick="quitar(${j})">✕</button></span></div>`).join("")}<p class="mut" style="margin:6px 0">✏️ Toca un renglón para cambiarlo.</p><div class="row"><b>Total</b><b>${pr(tot)}</b></div><button class="cta" style="background:#c0392b;color:#fff;font-size:18px" onclick="enviar(1)">📨 Enviar e imprimir comanda</button><button class="cta" style="background:var(--mut);color:#fff" onclick="S.tkv=0;draw()">Seguir agregando</button></div></div>`}
'''
cut('function mesero(){\n', 'function abrir(i){', MESERO)
rep('function abrir(i){const x=M[i];S.sh={i,v:Math.max(0,x.v.findIndex(v=>!S.ag.has(x.n+"|"+v[0]))),q:1,m:new Set()};draw()}',
    'function abrir(i,j,k){const x=M[i],ok=t=>x.v[t]&&!S.ag.has(x.n+"|"+x.v[t][0]),m=k!=null&&x.m?x.m[k]:null;S.sh={i,v:j!=null&&ok(j)?j:Math.max(0,x.v.findIndex((v,t)=>ok(t))),q:1,m:new Set(m&&!S.ag.has(x.n+"#"+m)?[m]:[])};draw()}')

# ------------------------------------------- ventana de opciones compacta (3)
SHEET = r'''function sheet(){if(S.np)return npS();if(S.cg)return cgS();if(S.pq)return pqS();if(S.dv)return dvS();if(S.card)return cardS();if(S.az)return azs();if(!S.sh)return S.tkv&&S.v=="mesero"&&ticket().length?tkS():"";
 const x=M[S.sh.i],sh=S.sh,v=x.v[sh.v]||x.v[0],ms=[...sh.m].map(m=>mpx(x.n,sh.v,m)),pp=(v[1]+ms.reduce((a,m)=>a+m[1],0))*sh.q,ag=k=>S.ag.has(k);
 return `<div class="sheet" onclick="if(event.target==this)shClose()"><div class="shx"><div class="shb"><div class="shh"><div><h1>${x.n}</h1><p class="mut" style="margin:4px 0 0">${isBar(x)?"Sale de barra, no pasa por cocina":"Se prepara en "+x.s+" · "+x.t+" min"}</p></div><button class="chip" aria-label="Cerrar" onclick="shClose()">✕</button></div>
 ${x.v.length>1||x.v[0][0]?`<div class="og" style="margin-top:12px">${x.v.map((w,j)=>`<button class="opt ${sh.v==j?"on":""}" ${ag(x.n+"|"+w[0])?'disabled style="opacity:.4"':""} onclick="S.sh.v=${j};draw()"><span>${w[0]||"Normal"}${ag(x.n+"|"+w[0])?" (agotado)":""}</span><small>${pr(w[1])}</small></button>`).join("")}</div>`:""}
 ${x.m?`<p class="sl">Preparación y extras</p><div class="og">`+x.m.map((m,j)=>`<button class="opt ${sh.m.has(m)?"on":""}" ${ag(x.n+"#"+m)?'disabled style="opacity:.4"':""} onclick="tm(${j})"><span>${mp(m)[0]}${ag(x.n+"#"+m)?" (agotado)":""}</span><small>${(e=>e?sgn(e):"")(mpx(x.n,sh.v,m)[1])}</small></button>`).join("")+`</div>`:""}
 <div class="og" style="margin-top:12px"><button class="opt ${sh.ll?"on":""}" onclick="S.sh.ll=!S.sh.ll;draw()"><span>🥡 Para llevar</span></button><button class="opt ${sh.ct?"on":""}" onclick="S.sh.ct=S.sh.ct?'':'Cortesía a cliente';draw()"><span>🎁 Cortesía / consumo interno</span><small>${sh.ct?"$0":""}</small></button></div>${sh.ct?`<div class="chips" style="margin-top:6px">${CTS.map(t=>`<button class="chip ${sh.ct==t?"on":""}" onclick="S.sh.ct='${t}';draw()">${t}</button>`).join("")}</div><p class="mut" style="margin:0">No se cobra, pero descuenta inventario y queda en el reporte. Requiere NIP de administrador.</p>`:""}<input class="num" style="width:100%;margin-top:10px;font-size:16px" placeholder="Comentarios (ej. bien cocido, sin picante)" value="${(sh.c||"").replace(/"/g,"&quot;")}" oninput="S.sh.c=this.value"></div>
 <div class="shf"><div class="qty"><button aria-label="Uno menos" onclick="S.sh.q=Math.max(1,S.sh.q-1);draw()">−</button><b>${sh.q}</b><button aria-label="Uno más" onclick="S.sh.q++;draw()">+</button></div><button class="cta" onclick="agregar()">${sh.edit!=null?"Guardar cambios":"Agregar"+(sh.q>1?" "+sh.q:"")} · ${sh.ct?"cortesía":pr(pp)}</button></div></div></div>`}
function shClose(){const bk=S.sh&&S.sh.bk;S.sh=null;if(bk&&ticket().length)S.tkv=1;draw()}
'''
cut('function sheet(){', 'function tm(j){', SHEET)
rep('const put0=l=>{const T=ticket();if(ed!=null&&T[ed])T[ed]=l;else T.push(l)};',
    'const bk=S.sh.bk,put0=l=>{const T=ticket();if(ed!=null&&T[ed])T[ed]=l;else T.push(l);if(bk)S.tkv=1};')
rep('function editar(j){const l=ticket()[j];', 'function editar(j,bk){const l=ticket()[j];')
rep(',ct:l.cort||"",edit:j};draw()}', ',ct:l.cort||"",edit:j,bk:bk?1:0};S.tkv=0;draw()}')
rep('function quitar(j){ticket().splice(j,1);draw()}', 'function quitar(j){ticket().splice(j,1);if(!ticket().length)S.tkv=0;draw()}')
rep('S.tk[S.mesa]=[];\n if(p)salida(cDoc(S.mesa,t));draw()}',
    'S.tk[S.mesa]=[];S.tkv=0;S.mq="";if(t.length)S.msg="📨 Enviado · "+nm(S.mesa)+" · "+t.length+(t.length>1?" productos":" producto");\n if(p)salida(cDoc(S.mesa,t));draw()}')

# ------------------------------------------- cocina por mesa (7) + sonido y pantalla (8)
rep('lis=id=>{put(id,{done:true,dt:Date.now()});draw()};',
    'lis=id=>{const l=S.lin.find(x=>x.id==id);put(id,{done:true,dt:Date.now()});toastA("✓ Listo: "+(l?l.txt:"platillo"),"Deshacer",()=>desL([id]));draw()};')
COCINA = r'''function cocina(){const ch=["Todas",...ST].map(c=>`<button class="chip ${S.ks==c?"on":""}" onclick="S.ks='${c}';draw()">${c}</button>`).join(""),now=Date.now(),tt=s=>Math.floor(s/60)+":"+String(s%60).padStart(2,"0"),G=[];
 S.lin.filter(l=>!l.done&&!l.bar&&(S.ks=="Todas"||l.s==S.ks)).sort((a,b)=>a.at-b.at).forEach(l=>{let g=G.find(x=>x.m==l.mesa);if(!g)G.push(g={m:l.mesa,L:[]});g.L.push(l)});KC=G.map(g=>g.L.map(l=>l.id));
 return `<div class="chips">${ch}</div>${kBar()}`+(G.length?G.map((g,k)=>{const s0=Math.floor((now-g.L[0].at)/1000),late=g.L.some(l=>now-l.at>l.t*6e4),multi=g.L.some(l=>l.at-g.L[0].at>6e4),nw=g.L.some(l=>now-l.at<9e4);
  return `<div class="k kc${late?" late":""}${nw?" kx":""}"><div class="kh"><b>${nm(g.m)}</b><span class="t">${tt(s0)}</span></div>${g.L.map(l=>{const s=Math.floor((now-l.at)/1000),lt=s>l.t*60;return `<div class="kl${lt?" late":""}"><div class="kt"><b>${l.txt}</b><small>${[S.ks=="Todas"?l.s:"",multi?"hace "+Math.floor(s/60)+" min":"","meta "+l.t+" min",lt?"retrasado":""].filter(Boolean).join(" · ")}${s<90?'<span class="kn">Nuevo</span>':""}</small></div><button class="kb" onclick="lis('${l.id}')">Listo</button></div>`}).join("")}${g.L.length>1?`<button class="cta g" onclick="lisK(${k})">✓ Todo listo (${g.L.length})</button>`:""}</div>`}).join(""):'<p class="mut">Sin pedidos pendientes. Las bebidas no pasan por cocina.</p>')}
function lisK(k){const ids=(KC[k]||[]).filter(id=>{const l=S.lin.find(x=>x.id==id);return l&&!l.done});if(!ids.length)return;const t=Date.now(),l0=S.lin.find(x=>x.id==ids[0]);ids.forEach(id=>put(id,{done:true,dt:t}));toastA("✓ "+nm(l0.mesa)+": "+ids.length+" platillos listos","Deshacer",()=>desL(ids));draw()}
function desL(ids){let n=0;ids.forEach(id=>{const l=S.lin.find(x=>x.id==id);if(!l||!l.done||l.ent)return;n++;l.done=false;delete l.dt;DB&&DB.collection("lineas").doc(id).update({done:false,dt:firebase.firestore.FieldValue.delete()}).catch(()=>{})});if(n)S.msg="Regresado a pendientes: "+n+(n>1?" platillos":" platillo");draw()}
function kBar(){const on=CFG.ksnd!==false,run=!!(AC&&AC.state=="running"),w=CFG.kwl!==false;return `<div class="kbar"><button class="chip${on&&run?" on":""}" ${on&&!run?'style="background:#f2b705;color:#111;border-color:#f2b705;font-weight:700"':""} onclick="ksTog()">${!on?"🔕 Sonido: no":run?"🔔 Sonido: sí":"🔔 Activar sonido"}</button><button class="chip${w&&WL?" on":""}" onclick="kwTog()">${!w?"💤 Pantalla normal":WL?"🔆 Pantalla encendida":navigator.wakeLock&&!WLF?"🔆 Dejar pantalla encendida":"🔅 Sin control de pantalla"}</button></div>`}
function ksTog(){const on=CFG.ksnd!==false,run=!!(AC&&AC.state=="running");CFG.ksnd=!(on&&run);svc();if(CFG.ksnd){acOn();setTimeout(ding,80)}draw()}
function kwTog(){CFG.kwl=!(CFG.kwl!==false&&WL);WLF=0;svc();wlSet();draw()}
function acOn(){try{if(!AC){const C=window.AudioContext||window.webkitAudioContext;if(!C)return null;AC=new C()}if(AC.state=="suspended"){const r=AC.resume();if(r&&r.then)r.then(()=>{if(S.v=="cocina")ui()},()=>{})}return AC}catch(e){return null}}
function ding(){try{navigator.vibrate&&navigator.vibrate([220,100,220])}catch(e){}const a=acOn();if(!a)return;try{const t=a.currentTime+.03;[[988,0],[784,.2],[988,.55],[784,.75]].forEach(([f,d])=>{const o=a.createOscillator(),g=a.createGain();o.type="triangle";o.frequency.value=f;g.gain.setValueAtTime(.0001,t+d);g.gain.exponentialRampToValueAtTime(.7,t+d+.02);g.gain.exponentialRampToValueAtTime(.0001,t+d+.45);o.connect(g);g.connect(a.destination);o.start(t+d);o.stop(t+d+.5)})}catch(e){}}
function kNew(){const P=S.lin.filter(l=>!l.done&&!l.bar);if(!KSEEN){KSEEN=new Set(P.map(l=>l.id));return}const nv=P.filter(l=>!KSEEN.has(l.id));if(!nv.length)return;nv.forEach(l=>KSEEN.add(l.id));if(S.u&&S.v=="cocina"&&CFG.ksnd!==false&&document.visibilityState=="visible"&&nv.some(l=>S.ks=="Todas"||l.s==S.ks))ding()}
function wlSet(){const want=!!(S.u&&S.v=="cocina"&&CFG.kwl!==false&&document.visibilityState=="visible");if(want&&!WL&&!WLP&&!WLF&&navigator.wakeLock){WLP=1;navigator.wakeLock.request("screen").then(w=>{WLP=0;WL=w;w.addEventListener("release",()=>{if(WL===w)WL=null});if(S.v=="cocina")ui()}).catch(()=>{WLP=0;WLF=1})}else if(!want&&WL){const w=WL;WL=null;try{w.release()}catch(e){}}}
document.addEventListener("click",()=>{if(S.v=="cocina"&&CFG.ksnd!==false&&!(AC&&AC.state=="running"))acOn()},true);
document.addEventListener("visibilitychange",()=>{if(document.visibilityState=="visible")WLF=0;wlSet()});
'''
cut('function cocina(){', 'function tgOld(', COCINA)

# ------------------------------------------- avisos flotantes (12)
TOAST = r'''function toast(a){const e=document.getElementById("toast");clearTimeout(MSGT);TACT=null;if(!e)return;if(!MSG){e.hidden=true;e.innerHTML="";return}
 const bad=/^(⚠|❌|No |Escribe|Elige|Revisa|Captura|Falló|Nombre (vacío|y )|El (abono|NIP|archivo)|Esta (mesa|pantalla)|Ese platillo|Un sabor|Tu usuario|Para sumar|En pago mixto|Mesa no|Sin conexión|Ya existe|Configura|Huella no)/.test(MSG)||/no se pudo|no pude|falló|obligatori/i.test(MSG);
 TACT=a||null;e.className=bad?"bad":"";e.innerHTML=`<span>${MSG}</span>${a?`<button onclick="tAct()">${a.t}</button>`:""}<button class="tx" aria-label="Cerrar aviso" onclick="S.msg=''">✕</button>`;e.hidden=false;void e.offsetWidth;e.classList.add("in");
 MSGT=setTimeout(()=>{S.msg=""},a?8000:bad?9000:Math.min(12000,4000+MSG.length*45))}
function tAct(){const a=TACT;S.msg="";if(a&&a.f)a.f()}
const toastA=(m,t,f)=>{TNX={t,f};S.msg=m};
'''
# ------------------------------------------- «Más» en secciones (10)
MAS = r'''const MAS=[["Caja",[["corte","💵"],["tick","🧾"],["fact","📄"]]],["Inventario",[["inv","📦"],["exis","📊"],["conteo","⚖️"],["compras","🛒"],["agot","🚫"]]],["Reportes y costos",[["rep","📈"],["recet","🍤"],["rcosto","💲"]]],["Ajustes",[["usu","👥"],["impr","🖨️"],["conf","⚙️"]]]],
MASD={corte:"Gastos, nómina, préstamos y corte del día",gastos:"Anotar gastos, nómina y entradas",tick:"Cobros del día: reimprimir o anular",fact:"Clientes y ventas por facturar",inv:"Registrar o importar compras",exis:"Cuánto hay de cada insumo",conteo:"Contar lo que hay y ajustar",compras:"Lo comprado por producto y día",agot:"Marcar lo que se acabó hoy",rep:"Ventas, utilidad y más vendidos",recet:"Ingredientes, costo y margen",rcosto:"Costo y margen de todo el menú",usu:"Personal, NIP y permisos",impr:"Impresora y app de tarjeta",conf:"Modo día o noche"},
nNeg=()=>{try{return INSs().filter(i=>{const d=S.inv[i[0]];return d&&!d.off&&(+d.q||0)<0}).length}catch(e){return 0}};
function masGo(k){S.sub=k;draw();scrollTo(0,0)}
function masH(T){const f=k=>T.find(x=>x[0]==k),ng=f("inv")?nNeg():0;return MAS.map(([s,L])=>{const B=L.filter(([k])=>f(k));return B.length?`<section class="mg"><h2>${s}</h2><div class="mgr">${B.map(([k,ic])=>{const d=k=="corte"&&!can("corte")?MASD.gastos:k=="conf"&&S.u.rol=="admin"?"Modo día o noche y gastos fijos":MASD[k],bd=k=="agot"?S.ag.size:k=="inv"&&ng?"⚠ "+ng:"";
 return `<button class="mb${bd?" hb":""}" onclick="masGo('${k}')"><span class="mi" aria-hidden="true">${ic}</span><span><b>${f(k)[1]}</b><small>${d}</small></span>${bd?`<span class="bd">${bd}</span>`:""}</button>`}).join("")}</div></section>`:""}).join("")}
function mas(){const T=[["agot","Agotados","agot"],["inv","Inventario","inventario"],["exis","Existencias","existencias"],["conteo","Conteo físico","inventario"],["compras","Compras","inventario"],["recet","Recetas y costos","inventario"],["rcosto","Reporte de costos","inventario"],["rep","Reportes","reportes"],["tick","Tickets","reimprimir"],["impr","Impresora","impr"],["corte",can("corte")?"Corte de caja":"Gastos",can("corte")?"corte":"gastos"],["fact","Facturas","facturas"],["usu","Usuarios","usuarios"],["conf","Configuración",""]].filter(x=>!x[2]||can(x[2])),cur=T.find(x=>x[0]==S.sub);if(!cur)return masH(T);
 return `<div class="mh"><button class="chip" onclick="masGo('')">← Más</button><b>${cur[1]}</b></div>`+({compras:cmpTab,agot,inv,rep,impr,tick,usu,corte,fact,exis,recet,conf,conteo,rcosto})[S.sub]()}
'''
cut('function mas(){const T=[[', 'const view=()=>', TOAST + MAS)
# el mas() viejo (línea 536) ya no se usaba: el de abajo lo reemplazaba
cut('function mas(){const t=[["agot","Agotados"]', 'const PERM=', '')

# ------------------------------------------- quitar los avisos dentro de las pantallas
rep('${S.msg?`<div class="alert"><span>${S.msg}</span><button onclick="S.msg=\'\';draw()">OK</button></div>`:""}', '', 2)
rep('${S.msg?`<p style="color:var(--bad);font-weight:700;margin:6px 0">${S.msg}</p>`:""}', '')
assert '${S.msg' not in s, 'queda un aviso dentro de una pantalla'

# ------------------------------------------- navegación y redibujo
rep('const view=()=>{if(!S.u)return login();', 'const view=()=>{if(S.v!="mesero"){S.tkv=0;S.mq=""}if(!S.u)return login();')
rep('function draw(){fixU();shareUse();const y=scrollY,so=document.querySelector(".sheet>div"),st=so?so.scrollTop:0,',
    'function shSc(){return document.querySelector(".sheet .shb")||document.querySelector(".sheet>div")}\nfunction draw(){fixU();shareUse();const y=scrollY,so=shSc(),st=so?so.scrollTop:0,')
rep('const n2=document.querySelector(".sheet>div");if(n2)n2.scrollTop=st;guarda()}', 'const n2=shSc();if(n2)n2.scrollTop=st;document.body.dataset.v=S.u?S.v:"";guarda();wlSet()}')
rep('{S.pq={f:v};return draw()}S.v=v;draw()});', '{S.pq={f:v};return draw()}const ch=S.v!=v||v=="mas";if(v=="mas")S.sub="";S.v=v;draw();if(ch)scrollTo(0,0)});')
rep('else{S.v=f||"mesas";draw()}}', 'else{S.v=f||"mesas";if(f=="mas")S.sub="";draw();scrollTo(0,0)}}')
rep('''onclick="S.v='mas';S.sub='corte';draw()">💵</button>''', '''onclick="S.v='mas';S.sub='corte';draw();scrollTo(0,0)">💵</button>''')
rep('||/checkbox|radio|file|date/.test(t.type))return;HOLD2=1;', '||/checkbox|radio|file|date|search/.test(t.type))return;HOLD2=1;')

open(P, 'w', encoding='utf-8').write(s)
print('ok', len(s))
