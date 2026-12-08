# Púlpito POS — reglas para trabajar en este repositorio

Este POS lo modifican **dos conversaciones de Claude** distintas (la del desarrollo de la app y la del curso de administración del restaurante). Para que ninguna borre las mejoras de la otra:

1. **Antes de cambiar cualquier cosa, trae la última versión de GitHub** (`git pull` o volver a descargar `index.html` y `sw.js` del repositorio). Nunca trabajes sobre una copia guardada de una conversación anterior.
2. **Haz los cambios sobre esa versión** y súbelos con un commit que diga claramente qué cambió.
3. **Sube el número de versión en `sw.js`** (`pulpito-vNN`) en cada cambio, para que los celulares tomen la actualización.
4. **Anota el cambio en `CAMBIOS.md`** (fecha, qué se hizo y desde qué conversación).
5. Si no puedes subir a GitHub tú mismo, entrega los archivos completos y pide que se suban **antes** de hacer otro cambio en la otra conversación.

## Funciones que dependen del curso de administración (no quitarlas)
- Estado de resultados en Reportes: el dinero sale solo de lo pagado (gastos de caja); las compras capturadas en inventario solo reparten cada «Pago de compra» entre categorías (`edoRes`). Así nada se cuenta dos veces.
- Categorías obligatorias de gasto en caja (`GCI`, `GCO`, `GPC`) y clasificación automática de gastos viejos (`gcat0`).
- Importar compras: pregunta cómo se pagó (caja / aparte / ya registrado en caja).
- Ingeniería de menú (`ingMenu`, `cLin`) y control de compras capturadas (`ctlC`).
- Cargo de opción por tamaño (`MODP`, `mpx`): campechano con pulpo al precio del cóctel de pulpo.
- Costo de servicio (v137): `SERV0`/`SERV`, `svList`, `svDesc`, `svDia`, `servBox`, `config/servicio`, `pagos.sv`, `cortes.res.sv`/`svd`. Lo de mesa, para llevar y aceite del día NO va en recetas; no quitarlo ni moverlo a recetas. `calibra_recetas.py` no lo cuenta como consumo de recetas (galletas, limón, aceite, desechables saldrán como faltante allí: es normal).
- Arreglo de inventario de desechables (v139): `INSFIX`/`insFix` (idempotente, solo admin). No quitarlo mientras haya celulares sin actualizar.
- Cortesías y consumo interno (`CTS`, campo `cort` en las líneas, sección `cortR` del reporte).
- Preparaciones con costo y caldo base automático en caldos (`PREP0`, `PREPC`, `prepCU`, `expP`, `CALDO0`, `CAPSU0`, `PAELLA0`, `SWAPP`, `SALSAS`/`salsaR`, `prepBox`), guarniciones por opción (`GUARM`, `guar`, `guarNota`, `ARROZ0`).

## Tercera conversación: análisis y reportes automáticos (desde 2026-11-23)
Hay una tercera conversación de Claude que **solo lee** los datos de Firestore para mandar a Jorge reportes y listas de compras automáticas. No modifica el POS salvo que Jorge lo pida (y entonces sigue estas mismas reglas).
- Usa un usuario de **solo lectura**: `guadalupepulpito@gmail.com`. En las reglas de Firestore tiene `allow read` (función `lector()`) y solo puede escribir el documento `config/ajrec` (ajuste de recetas, regla `match /config/ajrec { allow write: if lector(); }` publicada el 24 nov). **No quitar esas reglas** y no darle más permisos de escritura. Nadie del personal debe usar ese correo.
- Tareas programadas que leen Firestore: lista de compras para Central (domingo y jueves 8:00 a. m.) reporte semanal (lunes 7:38 a. m., que además corre `herramientas/calibra_recetas.py --aplicar`) y resumen diario (8:40 p. m.).
- **Cuota de Firestore:** el proyecto está en el plan gratuito (50,000 lecturas al día, compartidas por el POS y las tareas). El 2026-11-23 se agotó por lecturas completas de colecciones grandes (`lineas` tiene más de 6,500 documentos). Por eso: ningún cambio al POS ni ningún script debe leer colecciones completas de `lineas`, `pagos`, `movs` o `compras`; siempre filtrar por fecha (`where("at", ">=", ...)`) o por límite.
- La lista de compras usa la colección `conteos` (conteos físicos) y los gastos de caja de `movs` para detectar compras hechas como gasto. Si cambia la forma de guardar esos datos, avisar en este archivo.
- Desde v120 los conteos hechos en «🦐 Mariscos semanal» llevan `sem:true` en `conteos` (mismos campos por renglón). La lista de productos del conteo semanal está en `config/contsem`.
- Desde v121: ajuste de recetas por conteos físicos (`AJ0`, `AJ`, `ajR`, `costR`, `ajNota`, documento `config/ajrec`). **No quitarlo** y no aplicar el factor dos veces: `recDe` devuelve la receta tal cual; el factor se aplica solo en `ajR(expP(...))` al descontar y en `costR` para costos. La herramienta `herramientas/calibra_recetas.py` lo recalcula con los conteos.
- Desde v124: rendimiento de compra por insumo (`REND0`, `REND`, `rendDe` en `invAlta`; `config/ajrec.rend`). La compra guarda el peso comprado (`q`) y el rendimiento (`r`); lo que entra al inventario es `q × r`. No quitarlo.

## Convenciones de la app (desde v127-v129, chat de desarrollo)
- ⚠ **Insumos (`INS` + `NEWI`): NUNCA insertar ni quitar renglones a la mitad.** El documento de cada insumo fijo en `insumos` es su POSICIÓN en la lista (`dk=k=>INS[k][4]||""+k`). Un insumo nuevo va SIEMPRE al final de `NEWI`, de preferencia con su propio id en la posición 4 (ej. `["Valle mango","pz",180,0,"vmango"]`). Para dejar de usar uno, márcalo `off` desde la app; no lo borres de la lista. `t11.py` revisa el orden (v142 rompió esto y v144 lo arregló).
- Avisos: asignar `S.msg="..."` muestra un aviso flotante abajo que se quita solo (los que empiezan con «No », «Escribe», «⚠»… salen en rojo). No pintar `S.msg` dentro de las pantallas. Aviso con botón: `toastA(texto,"Deshacer",fn)`.
- Confirmaciones: no usar `confirm()`. Usar `if(!okc("¿…?","Sí, …",()=>miFuncion(args)))return;` o `pide(mensaje,"Sí, …",fn,{no,fnNo,bad})`.
- Firebase: `fsGuard` envuelve las escrituras y lecturas en vivo; si algo se rechaza (permiso, cuota, dato no válido) sale aviso rojo con «Reintentar» y una franja arriba. No guardar listas dentro de listas (Firestore las rechaza): usar objetos, como `config/fijos` → `{l:[{n,m}]}`.
- Pagos y movimientos: una sola lectura en vivo de 7 días (`S.pagC`, `S.movC`); `S.pag` y `S.movs` son el filtro de hoy. No agregar otra lectura de lo mismo.
- Pantallas largas: `fold(clave,título,subtítulo,()=>contenido)` arma secciones plegables (estado en `S.op`); en Recetas, `S.rx` guarda qué tarjetas están abiertas.
- Pruebas: `herramientas/pruebas/` (ver su README). Antes de subir un cambio grande, correr `t1.py` a `t16.py`; deben terminar con «FALLAS: 0».
- Ramas: se trabaja solo en `main`. La rama `paquete-1` es una copia vieja del 29 nov (ya incluida en `main`); ignórala. Se puede borrar desde GitHub.

## Datos nuevos desde v130 (paquete 4, chat de desarrollo)
- `compras` puede traer `pc:true` con `c:0`: mercancía **recibida sin costo** (pantalla «Recibir mercancía» o compra con costo vacío). La cantidad (`q`, `r`) ya entró al inventario en `at` (hora de llegada), así que `calibra_recetas.py` la cuenta bien. Al poner el costo se actualiza ese mismo documento (`c`) y se borra `pc`; el gasto «Pago de compra» se crea en ese momento en `movs` como siempre. Para sumar costos, ignorar los que tengan `pc:true`. Lectura en vivo: `compras where pc==true` (solo los pendientes).
- `agot`: cada documento es `{n, at, u}` (hora y quién lo marcó). Lo de antes de las 5:00 de hoy ya no cuenta y el POS lo borra solo.
- `cortes.res`: resumen del periodo del corte (desde el corte anterior): `v` venta de platillos, `pt` cobrado con propina, `ef`, `tj`, `pp`, `ds`, `nc` cuentas, `an` anuladas, `ct` cortesías (valor), `np` se fue sin pagar, `ga` gastos (también los pagados aparte), `no` nómina, `gc:[{c,m}]` gastos por categoría, `vc:[{c,q,p}]` por categoría del menú, `pl:[{n,c,q,p}]` por platillo, `hr:[{h,q,p}]` por hora del pedido, `vu:[{u,q,p}]` por quien tomó la orden, `a` inicio del periodo, `d` día (AAAA-MM-DD, el día cambia a las 5:00). Sirve para reportes de mes o año sin leer `lineas` ni `pagos`; los cortes con `reab` no cuentan. `cortes.mot`: motivo de la diferencia de caja.
- `config/cierre`: lista del cierre del día `{d:"AAAA-MM-DD", k:{paso:{u,at}}, fin:{u,at,f}}` (`f` = pasos que faltaron al terminar).
- Reportes: Mes y Año ya no leen todas las ventas; salen de `cortes.res`. El estado de resultados, la ingeniería de menú y las cortesías siguen en «📊 Ver detalle completo» (mismas funciones `edoRes`, `ingMenu`, `cortR`, `ctlC`).
- Avisos por celular en `CFG` (localStorage `pp`): `lst` (`mias`/`todas`/`no`), `lsn` (sonido), `lnq` (ya se preguntó por notificaciones), `lu` (último usuario del celular).
- Desde v131: `config/ajustes.com` decide si se imprime la comanda al enviar (`todo` o sin definir / `beb` solo bebidas / `no`). Usar `comM()`; `enviar(1)` ya lo respeta y `rcom` (reimprimir) imprime siempre.
- Desde v132 (prueba): `usuarios.nt` es el canal secreto de ntfy.sh de cada usuario; el celular que marca «Listo» le manda ahí el aviso (`ntQ`). Es un servicio externo gratuito; no guardar el canal en el código.
- Desde v133: el aviso «Listo» (en la app y por ntfy) va a todos los meseros, no solo a quien tomó la orden. Tono por celular en `CFG.lsd`.
- Desde v141: factores MEDIDOS fijos (`FIX0`, `FIX`, `ajMix`, `config/ajrec.fix`; Pacotilla ×1.176 por el líquido de la bolsa). Se combinan con `AJ`; la calibración automática no los modifica. No quitarlos.
- Desde v143: «Por entregar» en Mesas (`porEnt`, `entL`, `llevo`, `entM`). Campos nuevos en `lineas`: `llv` (id del mesero que dijo «Yo lo llevo»), `llva` (hora), `enta` y `entu` (hora y quién marcó «Entregado» desde esa tarjeta). Son opcionales; lo viejo sigue funcionando sin ellos.
- Desde v145: arreglo del inventario del 4 dic (`r144Calc`, `r144Box`, `r144Ok`, `S.invD` = nombre de cada documento de `insumos`). `config/ajustes.r144` = ya se hizo. El conteo de ese arreglo va en `conteos` con `rep:144`. `lineas` y `pagos` nuevos llevan `vr:145`. Puede quedar un documento `insumos/88` llamado «(sobrante 88)» con `off:true`: no es un insumo, ignorarlo.
- Desde v146: Cocina en dos columnas en pantallas anchas (`kCols`, `kAsig`, `KCOL`, clase `kw` en `body`). `CFG.kcols` = 1 o 2 por aparato (sin definir = automático, 2 desde 700 px de ancho).
- Desde v147: sonido de Cocina con tonos a elegir (`KSD`, `kPlay(ctx,salida,tono)`, `ding(tono)`, `kAlerta`, `kFlash`, hoja `ksS`). Por aparato: `CFG.ksd` (tono; sin definir = `pitido`), `CFG.krep` (false = no repetir), `CFG.kfl` (false = sin marco). Las pruebas cambian `window.ding` para contar y `KREPMS` para no esperar 15 s. Los tonos de meseros (`LSD`/`lDing`) pasan por un limitador, no por el compresor de fábrica.
- Desde v148: regresar a cocina un «Listo» (`kRev(ids)` sin confirmación, `kRevQ(ids)` con confirmación, lista `kRecL`, hoja `krvS`; solo lo no entregado y marcado en la última hora). Campos nuevos en `lineas`: `rvu` y `rva` (quién y cuándo lo regresó a cocina); al regresar se borran `dt`, `llv` y `llva`. `toastA(texto,botón,fn,ms)` acepta duración (Cocina usa 15 s).
- Desde v152: cambiar forma de pago de un cobro (`mpAbre`, `mpBox`, `mpQ`), solo si el cobro es posterior al último corte sin `reab`. Campo nuevo `pagos.mch` = {de, a, u, at} (último cambio); `met`, `ef`, `tj` quedan con lo corregido.
