// v182: contador de lecturas. Compara lo que cuenta cada celular con lo que cobra el Firestore de mentira: node herramientas/pruebas/t24.mjs [ruta/index.html]
import { Server, Client, code, run, setNow, NOW } from './sim.mjs';
import { fileURLToPath } from 'node:url'; import path from 'node:path';
const D = path.dirname(fileURLToPath(import.meta.url)), SRC = process.argv[2] || path.join(D, '..', '..', 'index.html'), C = code(SRC), M = 6e4; let fallas = 0;
const ck = (c, m) => { console.log((c ? 'OK   ' : 'FALLA') + ' ' + m); if (!c) fallas++ };
setNow(Date.parse('2027-01-03T11:30:00-06:00'));
const s = new Server(), b = new Client(s, 'semilla', C); await run(NOW + 6000);
const ins = b.ev$('INS.map((i,k)=>[i[4]||""+k,i[0],i[1]])'); b.kill(); for (const k in s.c) s.c[k].clear(); s.reads = {};
ins.forEach(([id, n, u]) => s.col('insumos').set(id, { n, u, q: 100, cu: 10, cat: 'Abarrotes' })); s.col('config').set('servdia', { d: '2027-01-03' }); s.col('config').set('ajustes', { r144: 1, pt: true });
for (const [id, nombre, rol] of [['a', 'Jorge', 'admin'], ['m', 'Luis', 'mesero'], ['k', 'Ana', 'cocina']]) s.col('usuarios').set(id, { id, nombre, rol });
for (let i = 0; i < 88; i++) s.col('recetas').set('r' + i, { k: 'Nada|' + i, ing: [] }); for (let i = 0; i < 200; i++) s.col('pagos').set('g' + i, { id: 'g' + i, at: NOW - 2 * 864e5, tot: 100, lids: [] });
const abre = async (n, u, v, disk) => { const c = new Client(s, n, C, disk); await run(NOW + 5000); c.ev$(`S.u=S.us.${u};S.v='${v}';draw()`); await run(NOW + 500); return c };
const dia = () => new Date(NOW - 8 * 36e5).toISOString().slice(0, 10), cobro = n => (s.reads[dia()] || { cl: {} }).cl[n] || 0, cta = c => c.ev$("((LCT.d[lcDia()]||{}).n)||0"), doc = () => ((s.col('config').get('lecturas') || {}).dias || {});
const cerca = (c, n, tol, m) => { const a = cta(c), r = cobro(n), d = r ? Math.abs(a - r) / r : 1; ck(d <= tol, `${m}: contó ${a}, cobrado ${r} (${(d * 100).toFixed(1)}%)`) };
const manda = (c, mesa, n, vi) => c.ev$(`{S.u=S.us.m;const m=M.find(x=>x.n=='${n}');S.mesa='${mesa}';S.tk['${mesa}']=[{txt:'1× ${n} '+m.v[${vi}][0],s:m.s,t:5,p:m.v[${vi}][1],c:m.c,n:m.n,vi:${vi},q:1,ms:[]}];enviar()}`);
let me = await abre('mesero', 'm', 'mesas'), co = await abre('cocina', 'k', 'cocina'), jo = await abre('jorge', 'a', 'mesas'); const T = [[me, 'mesero'], [co, 'cocina'], [jo, 'jorge']];
await run(NOW + 10000); T.forEach(([c, n]) => cerca(c, n, .03, 'al abrir, ' + n));
// un domingo de 8 horas: comandas, listos, cobros y pantallas de Más
for (let i = 0; i < 90; i++) { manda(me, String(1 + i % 20), 'Cóctel de camarón', 1); await run(NOW + 2 * M); co.ev$("S.lin.filter(l=>!l.done).forEach(l=>put(l.id,{done:true,dt:Date.now()}))"); await run(NOW + 2 * M);
  if (i % 3 == 2) me.ev$("{const m=S.lin[0]&&S.lin[0].mesa,L=S.lin.filter(l=>l.mesa==m);if(L.length){const id=uid();DB.collection('pagos').doc(id).set({id,at:Date.now(),mesa:m,tot:115,lids:L.map(l=>l.id)});L.forEach(l=>put(l.id,{paid:true}))}}");
  if (i % 15 == 10) { jo.ev$("S.u=S.us.a;S.v='mas';S.sub='exis';draw()"); await run(NOW + M); jo.ev$("S.u=S.us.a;S.sub='corte';draw()"); await run(NOW + M); jo.ev$("S.v='mesas';draw()") }
  if (i == 30) { me.hide(); await run(NOW + 45 * M); me.show() } if (i == 60) { me.hide(); await run(NOW + 8 * M); me.show() } await run(NOW + M) }
T.forEach(([c, n]) => cerca(c, n, .08, 'tras el domingo simulado, ' + n));
await run(NOW + 31 * M); const d = doc()[dia()] || {}, sum = Object.values(d).reduce((a, x) => a + x.n, 0), tot = T.reduce((a, [, n]) => a + cobro(n), 0);
ck(Object.keys(d).length == 3, 'los tres celulares dejaron su cuenta en la nube'); ck(Math.abs(sum - tot) / tot < .08, `la suma en la nube es ${sum} y lo cobrado ${tot}`);
ck(Object.values(d).every(x => x.r && x.w >= 0 && Math.abs(Object.values(x.h).reduce((a, b) => a + b, 0) - x.n) < 1), 'trae el puesto, las escrituras y las lecturas por hora'); ck(!/Luis|Ana|Jorge/.test(JSON.stringify(doc())), 'no lleva nombres');
// lo que cuesta el contador
const av = s.ch.filter(x => x[1] == 'config' && x[2] == 'lecturas').length; console.log('     avisos del contador en el día:', av, '· lecturas que cuestan:', av * 3); ck(av * 3 < tot * .05, 'el contador cuesta menos del 5% de lo que se lee');
const av0 = av; await run(NOW + 6 * 60 * M); const av1 = s.ch.filter(x => x[1] == 'config' && x[2] == 'lecturas').length; ck(av1 - av0 <= 12, 'con el local cerrado casi no manda nada (' + (av1 - av0) + ' avisos en 6 h)');
// cerrar la app y abrirla a los 10 min no vuelve a contar todo
const disk = me.disk; me.kill(); await run(NOW + 10 * M); const x0 = JSON.parse(disk.ls.lct || '{}'), c0 = cobro('mesero'), n0 = ((x0.d || {})[dia()] || { n: 0 }).n; me = await abre('mesero', 'm', 'mesas', disk); T[0][0] = me; await run(NOW + 5000); console.log('     al reabrir a los 10 min: contó', cta(me) - n0, 'cobrado', cobro('mesero') - c0); ck(Math.abs((cta(me) - n0) - (cobro('mesero') - c0)) <= 15, 'reabrir a los 10 minutos se cuenta como lo cobra Firestore');
// cambio de día: la cuota se renueva a las 2 a. m. de México
await run(Date.parse('2027-01-04T03:10:00-06:00')); const ay = '2027-01-03', sa = Object.values(doc()[ay] || {}).reduce((a, x) => a + x.n, 0), ta = s.reads[ay].tot - (s.reads[ay].cl.semilla || 0); ck(jo.ev$(`!LCT.d['${ay}']`) && Math.abs(sa - ta) / ta < .02, `al renovarse la cuota queda el total de ayer (${sa} de ${ta} cobradas) y empieza de cero`);
// sin internet, sin cuota y con el celular viejo
const p0 = me.ev$('FSQ.length'); s.fail = true; me.ev$("lcMas(500);LCT.e=0;lcManda(0)"); await run(NOW + 2000); s.fail = false; ck(me.ev$('FSQ.length') == p0, 'si falla el contador no sale aviso rojo');
me.ev$("LCT={d:{},s:{},r:{}};localStorage.setItem=()=>{throw new Error('lleno')};lcMas(3);lcGuarda();lcManda(0)"); manda(me, '9', 'Cóctel de camarón', 1); await run(NOW + 2000); ck(co.ev$("S.lin.some(l=>l.mesa=='9')"), 'con la memoria del celular llena el POS sigue tomando comandas');
// días viejos se borran
const c9 = s.col('config').get('lecturas'); c9.dias['2026-12-20'] = { x: { n: 1 } }; await run(Date.parse('2027-01-05T12:00:00-06:00')); manda(me, '3', 'Cóctel de camarón', 1); jo.ev$('lcMas(50);LCT.e=0;lcManda(0)'); await run(NOW + 2000); ck(!('2026-12-20' in doc()), 'las cuentas de hace más de dos semanas se borran solas');
const er = T.flatMap(([c]) => c.err); ck(!er.length, 'sin errores ' + er.slice(0, 2).join(' | ')); console.log('FALLAS:', fallas); process.exit(fallas ? 1 : 0);
