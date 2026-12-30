// v180: lecturas a la medida. Corre el POS real en celulares simulados (sin navegador): node herramientas/pruebas/t23.mjs [ruta/index.html]
import { Server, Client, code, run, setNow, NOW } from './sim.mjs';
import { fileURLToPath } from 'node:url'; import path from 'node:path';
const D = path.dirname(fileURLToPath(import.meta.url)), SRC = process.argv[2] || path.join(D, '..', '..', 'index.html'), C = code(SRC), M = 6e4; let fallas = 0;
const ck = (c, m) => { console.log((c ? 'OK   ' : 'FALLA') + ' ' + m); if (!c) fallas++ };
setNow(Date.parse('2027-02-12T09:00:00-06:00'));
const s = new Server(), b = new Client(s, 'semilla', C); await run(NOW + 6000);
const ins = b.ev$('INS.map((i,k)=>[i[4]||""+k,i[0],i[1]])'); b.kill(); for (const k in s.c) s.c[k].clear(); s.reads = {};
ins.forEach(([id, n, u]) => s.col('insumos').set(id, { n, u, q: 100, cu: 10, cat: 'Abarrotes' })); s.col('config').set('servdia', { d: '2027-02-12' }); s.col('config').set('ajustes', { r144: 1, pt: true });
s.col('usuarios').set('a', { id: 'a', nombre: 'Jorge', rol: 'admin' }); s.col('usuarios').set('m', { id: 'm', nombre: 'Luis', rol: 'mesero' }); s.col('usuarios').set('k', { id: 'k', nombre: 'Ana', rol: 'cocina' });
for (let i = 0; i < 40; i++) s.col('recetas').set('r' + i, { k: 'Nada|' + i, ing: [] }); for (let i = 0; i < 60; i++) s.col('ci').set('v' + i, { n: 0 });
const abre = async (n, u, v, disk) => { const c = new Client(s, n, C, disk); await run(NOW + 5000); c.ev$(`S.u=S.us.${u};S.v='${v}';draw()`); await run(NOW + 500); return c };
const vivas = c => c.L.filter(l => l.on).map(l => l.lab), nL = f => { let t = 0; for (const d in s.reads) for (const k in s.reads[d].by) if (f(k)) t += s.reads[d].by[k]; return t }, tot = () => nL(() => true);
const q = id => s.col('insumos').get(id).q, idDe = n => ins.find(x => x[1] == n)[0];
const manda = (c, mesa, n, vi) => c.ev$(`{const m=M.find(x=>x.n=='${n}');S.mesa='${mesa}';S.tk['${mesa}']=[{txt:'1× ${n} '+m.v[${vi}][0],s:m.s,t:5,p:m.v[${vi}][1],c:m.c,n:m.n,vi:${vi},q:1,ms:[]}];enviar()}`);
let me = await abre('mesero', 'm', 'mesas'), co = await abre('cocina', 'k', 'cocina'), jo = await abre('jorge', 'a', 'mesas');
ck(![me, co, jo].some(c => vivas(c).includes('insumos') || vivas(c).includes('ventas de hoy')), 'en Mesas y Cocina nadie lee en vivo el inventario ni las ventas de hoy');
ck([me, co, jo].every(c => c.ev$('Object.keys(S.inv).length') == ins.length), 'un celular nuevo sí carga el inventario completo');
ck(nL(k => k.startsWith('ci')) <= 3, 'las cuentas ya cobradas (n:0) no se leen');
const p0 = q(idDe('Pacotilla')), v0 = nL(k => k == 'insumos · en vivo'); manda(me, '5', 'Cóctel de camarón', 1); await run(NOW + 2000); const gas = p0 - q(idDe('Pacotilla'));
ck(gas > 0.01, 'la comanda descuenta la pacotilla en la nube (' + gas.toFixed(3) + ')'); ck(nL(k => k == 'insumos · en vivo') == v0, 'y ese descuento no le cuesta lecturas a ningún celular');
ck(co.ev$('S.lin.length') == 1 && jo.ev$('S.lin.length') == 1, 'la comanda llega a Cocina y a los demás');
jo.ev$("S.v='mas';S.sub='exis';draw()"); await run(NOW + 1000);
ck(vivas(jo).includes('insumos') && Math.abs(jo.ev$("S.inv['Pacotilla'].q") - q(idDe('Pacotilla'))) < 0.002, 'al entrar a Existencias se ve la cantidad real'); manda(me, '6', 'Cóctel de camarón', 1); await run(NOW + 1000);
ck(Math.abs(jo.ev$("S.inv['Pacotilla'].q") - q(idDe('Pacotilla'))) < 0.002, 'y se mueve en vivo mientras está ahí');
jo.ev$("S.sub='corte';draw()"); await run(NOW + 1000); ck(vivas(jo).includes('ventas de hoy') && jo.ev$('LV.lineas') == 1 && jo.ev$('S.hoy.length') == 2, 'el corte tiene todas las ventas de hoy');
jo.ev$("S.v='mesas';draw()"); await run(NOW + 2 * M); ck(vivas(jo).includes('insumos'), 'salir un momento no corta la lectura'); await run(NOW + 4 * M); ck(!vivas(jo).includes('insumos') && !vivas(jo).includes('ventas de hoy') && !jo.ev$('LV.lineas'), 'a los 5 minutos de salir se suelta');
// receta cambiada en un celular llega a los demás
jo.ev$("S.v='mas';S.sub='recet';draw();saveRec('Cóctel de camarón|'+M.find(x=>x.n=='Cóctel de camarón').v[1][0],[['Pacotilla',0.5]])"); await run(NOW + 5000);
ck(JSON.stringify(me.ev$("S.rec['Cóctel de camarón|'+M.find(x=>x.n=='Cóctel de camarón').v[1][0]]")) == '[["Pacotilla",0.5]]', 'una receta corregida llega sola a los otros celulares'); const p1 = q(idDe('Pacotilla')); manda(me, '7', 'Cóctel de camarón', 1); await run(NOW + 1000);
ck(p1 - q(idDe('Pacotilla')) > 0.4, 'y la siguiente comanda descuenta con la receta nueva');
// insumo nuevo
jo.ev$("S.ni={n:'Kombu',u:'kg',c:'Abarrotes',v:7,cu:5}"); jo.ev$("{const id='xkombu',d={n:'Kombu',u:'kg',vida:7,q:10,comp:0,cu:5,cat:'Abarrotes',x:true};INS.push(['Kombu','kg',7,0,id]);S.inv.Kombu=d;DB.collection('insumos').doc(id).set(d)}"); jo.ev$("saveRec('Caldo de camarón|'+M.find(x=>x.n=='Caldo de camarón').v[0][0],[['Kombu',0.2]])"); await run(NOW + 6000);
manda(me, '8', 'Caldo de camarón', 0); await run(NOW + 1000); ck(q('xkombu') < 10, 'un insumo nuevo también se descuenta desde los otros celulares');
const lee1 = nL(k => k.startsWith('insumos')); jo.ev$("invRes({'Pacotilla':1},1)"); await run(NOW + 5000); ck(nL(k => k.startsWith('insumos')) - lee1 <= 1, 'mover existencias no hace que los demás vuelvan a leer');
// volver después de mucho rato
jo.ev$("S.v='mesas';draw()"); await run(NOW + 6 * M); me.hide(); await run(NOW + 60 * M); const a0 = tot(); me.show(); await run(NOW + 3000); console.log('     al volver después de una hora:', tot() - a0, 'lecturas'); ck(nL(k => k == 'insumos · al abrir') <= ins.length * 3, 'volver a Mesas no vuelve a leer el inventario');
// apagar la pantalla estando en Existencias
jo.ev$("S.v='mas';S.sub='exis';draw()"); await run(NOW + 500); jo.hide(); ck(!vivas(jo).includes('insumos'), 'al apagar la pantalla se suelta el inventario'); jo.show(); await run(NOW + 500);
// cerrar y abrir la app el mismo día: sale de lo guardado
const disk = me.disk; me.kill(); const r0 = nL(k => /^(insumos|recetas|productos)/.test(k)); me = await abre('mesero', 'm', 'mesas', disk); ck(nL(k => /^(insumos|recetas|productos)/.test(k)) == r0 && me.ev$('Object.keys(S.inv).length') == s.col('insumos').size, 'cerrar y abrir la app el mismo día no vuelve a leer inventario ni recetas'); ck(me.ev$("S.rec['Caldo de camarón|'+M.find(x=>x.n=='Caldo de camarón').v[0][0]][0][0]") == 'Kombu', 'y conserva las recetas corregidas');
// sin conexión
me.hide(); me.vis = 'visible'; me.doc.hidden = false; me.ev$("S.u=S.us.m"); const p2 = q(idDe('Pacotilla')); manda(me, '9', 'Cóctel de camarón', 1); await run(NOW + 1000); ck(q(idDe('Pacotilla')) == p2, 'sin internet la comanda espera'); me.show(); await run(NOW + 2000); ck(p2 - q(idDe('Pacotilla')) > 0.4 && co.ev$("S.lin.some(l=>l.mesa=='9')"), 'y al volver el internet llega a Cocina y descuenta una sola vez (' + (p2 - q(idDe('Pacotilla'))).toFixed(3) + ')');
// cuota agotada al abrir al día siguiente
await run(NOW + 24 * 60 * M); s.fail = true; const d2 = me.disk; me.kill(); me = await abre('mesero', 'm', 'mesas', d2).catch(e => null); ck(me && me.ev$('Object.keys(S.inv).length') == s.col('insumos').size, 'si se acabó la cuota, el celular sigue con el inventario guardado'); s.fail = false; me.ev$('draw()'); await run(NOW + 2 * M); me.ev$('draw()'); await run(NOW + 2000); ck(me.ev$('!!LVG.insumos'), 'y lo vuelve a pedir solo cuando ya hay cuota');
// anular con devolución
const p3 = q(idDe('Pacotilla')); me.ev$("invAn({n:'Cóctel de camarón',vi:1,q:1,ms:[],txt:'x'},true)"); await run(NOW + 1000); ck(q(idDe('Pacotilla')) > p3 + 0.4, 'anular con devolución regresa la mercancía');
const er = [me, co, jo].flatMap(c => c.err); ck(!er.length, 'sin errores ' + er.slice(0, 2).join(' | ')); console.log('FALLAS:', fallas); process.exit(fallas ? 1 : 0);
