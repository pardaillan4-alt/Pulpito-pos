# Registro de cambios

## v185 (2026-12-31, canal director-de-ia, hilo del costeo): receta de la ensalada verde
- «Orden de › Ensalada verde» ($85) ya tiene receta, con la que pasó Jorge y gramos ESTIMADOS por porción: lechuga 0.25 pz, jitomate 90 g, pepino 60 g, aguacate 80 g, jícama 80 g, naranja 60 g, piña de lata 0.3 (3 rebanadas) y nuez 10 g. Corregir al pesar en Recetas y costos.

## v184 (2026-12-31, canal director-de-ia, hilo del costeo): el agua fresca siempre lleva sabor
- Pedido: Vaso, Jarra 1 lt y Jarra 2 lt de Agua fresca ya no se agregan sin sabor (aviso «Elige el sabor del agua»). La Botella de agua sigue igual, sin sabor.
- `recDe`: si una línea de agua fresca llega sin sabor (líneas viejas o pedidos por internet), descuenta y costea el promedio de las 4 tandas en lugar del «Jarabe de sabor», que ya no se usa. Así el Reporte de costos ya no marca el agua a $1.93.

## v183 (2026-12-31, chat de desarrollo)
- Conteo físico: «Camarón para caldo» pide Crudo y Cocido; lo cocido se convierte a crudo con la preparación «※ Camarón para caldo cocido» (1 kg crudo rinde 0.8 kg cocido, ESTIMADO; corregir en Recetas y costos › Preparaciones).

## v182 — 2026-12-30 (canal director-de-sistemas): contador de lecturas de Firestore
- Cada celular cuenta lo que lee y escribe en Firestore y deja su total del día en `config/lecturas`. Sirve para el informe de cada domingo (pedido de Jorge) sin activar facturación en Google.
- No cambia ninguna pantalla. No lleva nombres ni ventas: solo totales, por hora y por puesto (mesero, cocina, admin).
- Manda su cuenta como máximo cada 30 min y solo si subió 25 lecturas o más; al apagar la pantalla, cada 10 min.
- Prueba nueva `t24.mjs`: compara la cuenta con lo que cobra el Firestore de mentira en un domingo simulado. `sim.mjs` ahora también da `docChanges()`.

## v181 — 2026-12-30 (canal director-de-sistemas): Documentación en Más
- Botón nuevo «📚 Documentación» en Más (pedido de Jorge): manual, recetario, puestos y demás documentos del local, con buscador y letra más grande.
- Los documentos NO están en este repositorio (es público). Viven en Firestore, colección `documentos` (`_indice` y uno por documento), y los sube un administrador con el archivo que prepara Claude («Subir documentos»).
- Cada documento dice quién lo ve: todos los que tienen Más, cocina y administradores, o solo administradores.
- «Descargar en PDF» en cada documento, solo para administradores. El PDF se arma en el celular, sin internet ni librerías (`docPdf`, `docBaja`).
- Lecturas: 1 al abrir la lista y 1 por documento la primera vez o cuando cambia; después sale de lo guardado en el celular y abre sin internet.
- `t1.py` y `t2.py`: ahora Más tiene 5 secciones y 18 pantallas.

## v180 — 2026-12-29 (canal director-de-sistemas): lecturas a la medida, para no agotar la cuota de Firestore
- Motivo: el 20 dic se agotó la cuota gratis (50,000 lecturas). Medido en Firebase el 29 dic, la v173 casi no bajó las lecturas: cada celular seguía leyendo en vivo TODO el inventario (cada comanda se cobraba una vez por celular), leía dos veces cada platillo (`lineas` abiertas y `lineas` de hoy) y releía todo al volver después de 30 min.
- `insumos` y las ventas de hoy (`S.hoy`) se leen en vivo SOLO en las pantallas de Más que las usan (`LVS`): corte, cierre, inventario, existencias, conteo, compras, reportes, recetas… Se sueltan 5 min después de salir o al apagar la pantalla.
- Fuera de ahí, `insumos`, `recetas` y `productos` salen de lo guardado en el celular (`vLee`). Se bajan de la nube una vez al día (20 h) o cuando `config/cambios` avisa que otro celular guardó una receta, un producto, un insumo nuevo o una unidad (`vMarca`, desde `fsGuard`).
- `ci`: solo se leen las cuentas con `n>0` (las cobradas quedan en `n:0` para siempre).
- NO cambian: descuento de inventario, recetas, cobros, corte de caja, comandas a Cocina ni la forma de guardar los datos. `pagos` y `movs` siguen con su lectura de 7 días.
- Prueba nueva `t23.mjs` (Node, sin navegador) con `sim.mjs`, un simulador de varios celulares que cobra lecturas como Firestore. `t7.py` abre el corte antes de poner sus ventas de prueba.

## v179 (2026-12-29, chat de desarrollo)
- Agotados: jugos y limonadas (Jugo, Limonada, Naranjada, Piñada, Clamato), refrescos, cervezas y café se agotan uno por uno, o todos con «(todos)».
- El mesero puede agotar bebidas (solo bebidas) con «🚫 Bebidas agotadas», en Mesas y en la categoría Bebidas del pedido.

## v178 — 2026-12-29 (chat de desarrollo)
- Agotados: «Postres» se agota uno por uno (Duraznos en almíbar, Flan napolitano, Chongos zamoranos), más el botón «(todos)» (pedido de Jorge). La lista de platillos separados está en `AGSEP`.

## v177 — 2026-12-29 (chat de desarrollo)
- «↔ Mover mesa» ahora mueve SOLO la cuenta abierta (antes se llevaba todas las cuentas separadas de la mesa). Si la mesa tiene otras cuentas, hay una casilla «Mover todas las cuentas» (pedido de Jorge). Se puede sumar una cuenta a otra, también para volver a juntarlas.

## v176 — 2026-12-29 (chat de desarrollo)
- Agotados: «Especial de mariscos» ahora se agota platillo por platillo (Queso fundido, Encazuelada, Omelet, Ensalada, Espagueti), más el botón «(todo)» (pedido de Jorge).
- Corregido: un platillo agotado completo no se marcaba agotado en la página de pedidos por internet (`webMenu`, `webLn` ahora revisan también el nombre del platillo).

## v175 — 2026-12-21 (chat de desarrollo)
- Agotados de preparaciones: solo bloquean las opciones cuya receta usa la preparación DIRECTO. Una preparación dentro de otra ya no bloquea (Jorge: hay ajo dorado aparte para la salsa diabla). Ajo dorado agotado bloquea solo lo «al mojo» (Camarones, Pulpo, Filete, Mojarra, Jaibas al mojo de ajo), ya no la diabla.

## v174 — 2026-12-21 (chat de desarrollo)
- Agotados: nueva sección «🥣 Salsas y preparaciones» (pedido de Jorge). Si se acaba una salsa (Veracruz, diabla, ajillo…) o el ajo dorado, cocina la marca una vez y se bloquean solas todas las opciones cuya receta la usa: el tamaño («Filete · Veracruz», «Ostiones · A la diabla») o la opción («Camarones/Pulpo/Filete/Mojarra · Diabla», «Tostada · Diabla +15»). Pide confirmación con la lista de lo que se bloquea. Lo bloqueado sale «agotado» en Pedido y en la página de pedidos por internet; en Agotados aparece en naranja «Sin Salsa …». «Ya hay» la libera. A las 5:00 vuelve a estar disponible como todo.
- Se calcula con las recetas (también preparaciones dentro de otras: el ajo dorado va dentro de la salsa diabla y del mojo, así que bloquea ambos).
- Botón «🚫 Agotados» en la barra de Cocina (quien tenga permiso de agotados; el puesto cocina ya lo tiene).
- Datos: en `agot` la clave `n` puede ser el nombre de una preparación (empieza con «※», doc `p-<nombre>`). `S.agD` = lo marcado a mano; `S.ag` = marcado + bloqueado por preparaciones (`agSet`, `agPrepMap`, `agUsa`, `S.agP`, `agPor`, `tgp`, `AGPL`). Prueba nueva `t20.py`.

## v173 — 2026-12-21 (chat de desarrollo; propuesta del chat de reportes y compras)
- Inventario: el descuento se hace por COMANDA. Al enviar, se suma lo de todos los platillos y cada insumo se guarda UNA sola vez (antes, una escritura por insumo por platillo). Menos escrituras a Firestore y menos datos que bajan a los demás celulares.
- Las existencias se guardan como RESTA (`FieldValue.increment(-q)`), no como cantidad final: si dos celulares mandan comandas al mismo tiempo, Firebase suma las dos restas y ninguna se pierde. Igual en: anular con «regresar al inventario» (suma), costo de servicio por cobro (`svDesc`) y «Quitar» de mercancía recibida sin costo (`pcQuita`). Las compras y la mercancía recibida (`invAlta`) suman con `set({...,q:increment(+q)},{merge:true})`.
- Funciones: `invRes(o,sg)` (resta/suma un mapa {insumo: cantidad}; la resta lleva 6 decimales), `gastoAc(l,o)`, `gastoL(L)` (usa `enviar`), `gasto(l)` queda como envoltura. `incV(n)` marca el increment para que «Reintentar» lo guarde en el celular (`fsSer`) y lo repita igual (`fsHid`); nunca se reintenta con una cantidad fija.
- Lo que llega de la nube se redondea a 3 decimales (las sumas pueden dejar 9.472000000000001).
- Sin cambios en recetas, ajustes AJ/FIX, rendimiento ni en `calibra_recetas.py` (que usa `lineas` y `conteos`, no las escrituras de `insumos`). `svCal` sigue con su transacción.
- Prueba nueva `t19.py`.

## v172 — 2026-12-18 (chat de desarrollo)
- Raspa II: chile serrano 60 g (Jorge); el chile del paso 3 es el mismo serrano, no lleva cuaresmeño aparte (texto del procedimiento corregido). `raspa2()` corrige el serrano de 65 g de v170/v171 sin tocar lo demás (respeta rendimiento u otros cambios hechos a mano).
- Camarones: nueva opción «Con ensalada» +$12 (Preparación y extras). Usa la guarnición existente `GUARM["Con ensalada"]` → descuenta una porción de «※ Ensalada base». Sirve sobre todo en Aguachile y Plancha, que no traen ensalada; en los que ya la traen no descuenta una segunda porción. También sale en la página de pedidos por internet (menú público).

## v171 — 2026-12-18 (chat de desarrollo)
- Raspa II con datos de cocina: rinde ~3 kg por tanda (antes 3.5 estimado) y lleva 50-100 ml de aceite (se puso 75 ml). Costo ~110 pesos por kg preparado. `raspa2()` también reemplaza UNA vez la versión de v170 que no se haya cambiado a mano (r 3.5 y aceite 0.05); si alguien ya la editó, se respeta.

## v170 — 2026-12-18 (chat de desarrollo)
- Receta nueva de la raspa («Raspa II», foto del cuaderno de cocina que mandó Jorge) en la preparación «※ Raspa de pescado»: 2 kg raspa, 1 kg cebolla, 1.5 kg jitomate, 150 g ajo, 8 chiles serranos (~65 g), 2 cdas cilantro (~8 g), ½ flanera mini de agua bendita (~60 ml), 5 hojas de laurel, 3 dedos de orégano (~2 g), 1 cda sopera de Knorr Suiza (~10 g) y aceite (~50 ml, estimado). Ya no lleva guajillo, vino blanco, combinado ni sal. Rendimiento 3.5 kg ESTIMADO (antes 2.1): pesar una tanda y corregirlo en la preparación. Texto de ingredientes y procedimiento actualizado.
- `raspa2()`: reemplaza UNA vez la receta vieja guardada en `config/prepc` o en el celular (se reconoce porque trae «Vino blanco» o «Guajillo»); las demás preparaciones no se tocan.
- Pendiente de Jorge: el paso 3 dice «chile cuaresmeño» pero no viene en la lista de ingredientes; no se agregó hasta saber la cantidad.

## Ajuste en `config/ajrec.f` — 2026-12-18 (chat de reportes y compras)
- Plátano macho ×0.72: conteo 30 nov 2 kg + compras 14.4 kg − 3.5 kg contados el 18 dic = 12.9 kg usados; las recetas descontaron 18.1 kg (el POS marcaba −1.7 kg).

## Ajuste en `config/ajrec.f` — 2026-12-18 (chat de reportes y compras)
- Zanahoria ×0.55: conteo 4 dic 2 kg + compras 8 kg − 3.2 kg contados el 18 dic = 6.8 kg usados; las recetas descontaron 13 kg (el POS marcaba −3 kg).

## v169 — 2026-12-18 (chat de reportes y compras)
- Insumos repetidos: «Jugo valle guayaba» → «Valle guayaba» y «Jugo valle mango» → «Valle mango» (`INSFIX.une`; las ventas y compras usan los «Valle …»). Nuevo 3er dato `1` en `une`: la existencia que queda es la contada del repetido (conteo de Jorge 18 dic: 26 guayaba, 17 mango), no la suma. Se aplica sola al abrir el POS un admin.

## Ajuste en `config/ajrec.fix` — 2026-12-18 (chat de reportes y compras)
- Aguas (tandas en `config/prepc`, que Claude no puede escribir): San Pedro Tamarindo ×2.5 (½ → 1¼ pieza por tanda; compras 3.7 pz cada 2 semanas vs recetas 1.4) y Canelón ×0.6 (50 → 30 g por tanda de horchata). Jamaica, piña, arroz, leche evaporada y azúcar quedan igual hasta tener conteos (compras 15-27% arriba de recetas, dentro de lo que mueve el inventario).

## v168 — 2026-12-18 (chat de reportes y compras)
- Costo de servicio «Por día» (por calendario): además del aceite, jabón en polvo 0.65 kg, desodorante de baño 0.3 pz, papel higiénico 0.3 paquete y Sanitas 0.07 caja (estimado con las compras de nov-dic; afinar con conteos). `SERVV` 5 → 6.

## v167 — 2026-12-18 (chat de reportes y compras)
- Lo «Por día» del Costo de servicio (aceite, 4 L) se descuenta del inventario por CALENDARIO, no al hacer el corte (Jorge). `svCal()`: el primer equipo que abre el POS cada día descuenta los días que pasaron desde `config/servdia.d` (máx. 7), con transacción para no duplicar. Corre al cargar insumos y en el reloj. `svDia` en el corte ya no descuenta: solo guarda el costo del día (`res.svd`) para el reporte.

## v166 — 2026-12-18 (chat de reportes y compras)
- Costo de servicio: aceite «por día» de 3 a 4 L (`SERVV` 4 → 5). Conteos de Jorge: 4 dic 40 L, compras 60 L, 18 dic 40 L → se usaron 60 L en 14 días (4.3 L/día); el sistema descontó 43.5 L (3 L por corte + ~4.5 L de recetas) y marcaba 56.5 L. Solo se descuenta en los días con corte de caja.

## v165 — 2026-12-14 (chat de reportes y compras)
- Cóctel campechano: lo que toca de pulpo se reparte mitad pulpo y mitad calamar rojo (Jorge: el pulpo siempre va mezclado 1:1 con calamar rojo). `subM` envuelve a `subM0`. Antes la opción «Pulpo» descontaba solo pulpo: en 2 semanas 2.1 kg de pulpo de más y 0 de calamar; por eso el pulpo tenía factor ×0.73 y el calamar rojo salía con faltante.
- Con el cambio, recetas 30 nov–13 dic: pulpo 5.11 y calamar rojo 5.11 kg; real 5.52 y 5.54 (+8% los dos). Factor de pulpo → 1 (`config/ajrec.f` y `AJ0`).

## Herramienta de calibración — 2026-12-14 (chat de reportes y compras)
- `herramientas/calibra_recetas.py` ahora compara del PRIMER al ÚLTIMO conteo de Jorge dentro de `--dias` (21 por defecto, mínimo 5 días), no solo los dos últimos: usa 2-3 semanas juntas y deja de brincar (la raspa salió +45% y −49% en semanas seguidas y sumadas cuadraban; el lunes la había bajado a ×0.755 con una sola semana). Nueva opción `--revisar` (ignora la fecha de la última calibración, solo para revisar a mano).
- `MIN_F` 0.5 → 0.4 y `RANGO_OK` 0.35–2.5 (la pulpa de jaiba se usa ~39% de lo que piden las recetas dos semanas seguidas).
- A mano en `config/ajrec.f`: Raspa ×1 (2 semanas: 0.99) y Pulpa de jaiba ×0.45 (Jorge confirma que quesadilla, tostada, consomé de jaiba y caldo combinado solo llevan pulpa).

## v164 — 2026-12-13 (chat de desarrollo, urgente)
- Jorge mandó foto: «1 cambio no se guardó en la nube (movimiento de caja) · error FIRESTORE (10.12.2) INTERNAL ASSERTION FAILED» y el celular mostraba «Primer uso · Crea el administrador». Causa probable: v160 apagaba y prendía la conexión de Firebase (`disableNetwork`/`enableNetwork`) para «actualizar»; en Firestore 10.12 con persistencia eso puede dejar a Firebase trabado dentro del celular (error interno conocido). Trabado, el celular deja de leer y guardar, y la lista de usuarios quedó vacía.
- Ya no se usa `disableNetwork`/`enableNetwork` en ningún lado. «🔄 Actualizar» de Cocina ahora reinicia la app (recarga). Se quitaron las reconexiones automáticas de v160 (Firebase ya reconecta solo).
- Si Firebase se traba (`fsDead`: «INTERNAL ASSERTION», «AsyncQueue is already failed», errores de IndexedDB), la app avisa y se reinicia sola una vez; si se repite en menos de 3 min, la franja roja ofrece «🛠 Reparar este celular» (`fsRepara`: `terminate` + `clearPersistence` + recargar, con confirmación). Lo que no se guardó sigue en la lista de «Reintentar».
- Usuarios: una lista vacía que viene del caché ya no borra los usuarios conocidos. «Primer uso» ya no sale en un celular que ya tenía usuarios (`USK`); en su lugar «No se pudieron cargar los usuarios» con «Reiniciar la app» (y «Reparar» si Firebase se trabó).
- `t18.py` reescrita para esto.

## v163 — 2026-12-12 (chat de reportes y compras)
- La página oficial del restaurante es el repo **Pulpito-web** (https://pardaillan4-alt.github.io/Pulpito-web/), no `sitio/` de este repo. Se le pasaron ahí los botones para pedir (enlazan a `…/Pulpito-pos/pedir/`), y «Conoce el restaurante» de `pedir/` ahora apunta a Pulpito-web.

## v162 — 2026-12-12 (chat de desarrollo)
- Reportes: la lista de más vendidos ya no se corta en 20. Ahora es «Platillos vendidos · N (de más a menos $)» con todos los platillos vendidos en el periodo, numerados (pedido de Jorge). Aplica al reporte rápido de Mes/Año (`resV`) y a «📊 Ver detalle completo» (`rep`).

## v161 — 2026-12-12 (chat de reportes y compras)
- Página del restaurante (`sitio/`): más accesos a la página de pedidos. Barra de arriba: botón dorado «Pedir para recoger» (Llamar queda como enlace normal); al final del menú, recuadro «¿Se te antojó algo?» con botón; en Visítanos, «Pide y pasa a recoger»; en celular, botón flotante «Pedir» (coral) y uno redondo para llamar a la izquierda.

## v160 — 2026-12-11 (chat de desarrollo)
- Cocina al día. Jorge vio que a veces un pedido enviado no aparece de inmediato en Cocina. La pantalla se redibuja sola al llegar algo; el retraso viene de la conexión: la tablet puede quedarse con la conexión a Firebase «dormida» (después de apagar la pantalla o un corte de WiFi) o el celular del mesero todavía no sube la comanda.
- Botón «🔄 Actualizar» en Cocina: corta y vuelve a abrir la conexión con Firebase (reanuda desde donde iba, casi no gasta lecturas) y avisa «✓ Cocina al día» o, si en 11 s no responde la nube, que se revise el WiFi. Si el aparato está sin conexión, el botón dice «🔴 Sin conexión · Actualizar».
- Reconexión sola (`resinc`): al volver a la app después de 15 s, al regresar el internet y, en Cocina, si en 4 minutos no llegó nada del servidor (`KSRV`, `kVigila`).
- Mesero: si la comanda no sale de su celular en 10 s, aviso rojo «La comanda todavía no sale de este celular: cocina aún no la ve» (`envVigila`).
- Prueba nueva `t18.py`.

## v159 — 2026-12-11 (chat de reportes y compras)
- Empaque por charola también para empanadas y tostadas (2 por charola, Jorge). Solo quesadillas (4), pescaditos sueltos, empanadas y tostadas (2) se juntan; platillos y caldos siguen con un empaque por platillo.
- Costo de servicio: la tostada para llevar ahora descuenta su charola #066 (no tenía regla). `SERVV` 3 → 4 (no había `config/servicio` en la nube, así que nadie pierde cambios).

## v158 — 2026-12-11 (chat de reportes y compras)
- Empaque para llevar por CHAROLA, no por pieza (Jorge): hasta 4 quesadillas y 2 pescaditos sueltos van en un mismo desechable (`EMPCAP0`, se puede cambiar con `config/empaque.cap`). `empParts` separa lo que se agrupa; `empSum` cuenta charolas = ⌈piezas ÷ cupo⌉ y redondea cada grupo hacia arriba al peso.
- El cargo se calcula con TODO lo para llevar de la cuenta (lo enviado antes y lo de ahora) y solo se cobra la diferencia contra los renglones de empaque que ya tiene: si mandan 2 quesadillas y luego 2 más, no se cobra otra charola.
- Página `pedir/`: cada tamaño publica `g:[{k,c,u}]` y la página agrupa igual que el POS (mismo total).

## v157 — 2026-12-11 (chat de reportes y compras)
- Página de pedidos (`pedir/`): ya no parpadea al elegir tamaño, extras o cantidad. Con la hoja abierta solo se repinta la hoja (no el menú de fondo), la animación de entrada solo corre al abrirla (clase `an`) y se conserva dónde ibas en la lista de extras.

## v156 — 2026-12-11 (chat de reportes y compras)
- Empaque también en pedidos por internet: `publico/menu` publica `emp:{ped}` y cada tamaño trae `e` (empaque por pieza, sin modificadores: `empBase`). La página `pedir/` muestra el renglón «🥡 Empaque para llevar» y lo suma al total que manda. Al aceptar, el POS cobra exactamente eso (`empLin` en modo internet usa `empBase`) y la tarjeta del pedido muestra el empaque; `tp` ya lo incluye.

## v155 — 2026-12-11 (chat de reportes y compras)
- Cargo de empaque para llevar (Jorge): al enviar platillos para llevar se agrega a la cuenta un renglón «Empaque para llevar» (`lineas` con `emp:1`, `epl`, `eped`, `c:"Empaque"`, `bar`, no va a cocina). Por platillo = costo de los desechables de sus reglas «Por platillo para llevar» del Costo de servicio; más una vez por cuenta los de «Por pedido para llevar». Solo insumos de categoría Desechables (galletas, limón, salsitas no). Siempre redondeado hacia arriba al peso.
- Los costos se congelan en `config/empaque` {on, ped, cu, at} y se actualizan solos cada 30 días con el costo del inventario (o con «↻ Actualizar precios ahora»). Caja «🥡 Cargo de empaque para llevar» en Preparaciones (junto a Costo de servicio) con la tabla de cuánto se cobra y botones de admin para apagarlo o quitar el cargo por pedido.
- No se cobra en cortesías ni en pedidos por internet (el cliente ya vio su total). Si no se quiere cobrar en un pedido, se anula el renglón.

## v154 — 2026-12-09 (chat de desarrollo)
- Pedidos por internet para recoger (prueba para vender más por WhatsApp). Página nueva para clientes: `/pedir/` (https://pardaillan4-alt.github.io/Pulpito-pos/pedir/), con el menú del POS (mismos precios, opciones, extras y agotados; sin cerveza ni vino), nombre, WhatsApp de 10 dígitos, hora para recoger (o «lo antes posible») y nota. El cliente paga al recoger y ve en vivo si se aceptó o no. «Orden de» se muestra como «Complementos».
- El POS publica el menú en `publico/menu` (solo cuando cambia algo y solo después de encenderlo). Los pedidos llegan a `pedidosweb` (`est:"nuevo"`); quien hace caja (permiso de corte) los ve arriba en Mesas («📲 Pedidos por internet», con sonido) y los acepta (pide confirmación; van a cocina como pedido con nombre «📲 Nombre hora», todo PARA LLEVAR, con los precios que calcula el POS) o los rechaza. Botón «💬 WhatsApp» para escribirle al cliente.
- Más › Ajustes › «📲 Pedidos por internet» (solo administrador): encender o apagar, horario para pedir (de fábrica 10:00 a 18:30), WhatsApp del negocio (opcional) y link para compartir.
- La página del restaurante (`/sitio/`) tiene el botón «Pide para recoger».
- Todo lo que escribe el cliente se limpia antes de entrar al POS (el POS pinta los textos sin escapar).
- Requiere publicar las reglas nuevas de Firestore: `herramientas/reglas-pedidos-web.txt`.
- Prueba nueva `t17.py`; `t1.py` ahora cuenta 17 pantallas en Más.

## v153 — 2026-12-08 (chat de reportes y compras)
- Caldo combinado: descuenta 2 pescaditos el chico y 3 el grande (antes 1 y 2). Jorge lo confirmó; explicaba el faltante de pescadito (17 pz la semana 30 nov–6 dic, 2 pz el 8 dic). Caldo de pescado sigue 3/4.
- Pacotilla: factor del líquido de la bolsa ×1.176 → ×1.10 (`FIX0` y `config/ajrec.fix`). Desde la compra del 4 dic sobraba ~7-10%: las bolsas nuevas traen menos líquido. Revisar la próxima semana.

## v152 — 2026-12-08 (chat de desarrollo)
- Tickets: «💳 Cambiar forma de pago» en el menú «⋯» de cada cobro (mismo permiso que anular), para cuando se cobró como efectivo y fue tarjeta (o al revés, o mixto). Pide confirmación; solo cobros del corte abierto (si ya está en un corte cerrado, hay que reabrirlo). El corte de caja se ajusta solo. Se guarda el cambio en `pagos.mch` {de, a, u, at} y el ticket muestra «✎ antes …».

## v151 — 2026-12-07 (chat de desarrollo)
- Plano: el parpadeo de las mesas ocupadas brilla más (Jorge lo vio tenue): marco más grueso y de color más vivo, con resplandor, que crece y se encoge además de prender y apagar.

## v150 — 2026-12-07 (chat de desarrollo)
- Plano del local: las mesas ocupadas (luz ámbar o verde) parpadean suave para verlas aunque el plano se vea chico; las que tienen aviso de cobro siguen con su parpadeo rojo más rápido. Para llevar ocupado también parpadea.

## v149 — 2026-12-07 (chat de desarrollo)
- Tostada: extra «Diabla» a $15 en Preparación y extras (descuenta la salsa diabla como los demás platillos a la diabla).

## v148 — 2026-12-06 (chat de desarrollo)
- Corregir un «Listo» de cocina después del «Deshacer» (a cocina le pasó con «Todo listo» de 2 mesas): botón «↺ Corregir un listo» en Cocina (sale solo cuando hay algo que corregir). Muestra lo marcado listo en la última hora que no se ha entregado, por mesa y lo más reciente primero; «↺ Regresar» por platillo o «↺ Regresar toda la mesa». Pide confirmación con la mesa y los platillos.
- Al regresar: vuelve a pendiente en Cocina, se quita de «Por entregar» y el «Yo lo llevo», se guarda quién y a qué hora (`lineas.rvu`, `lineas.rva`) y, si ya se había avisado «Listo» por ntfy, avisa a los meseros «↺ No está listo».
- El «Deshacer» de Cocina dura 15 s (antes 8) y usa lo mismo.
- Prueba nueva `t15.py`.

## v147 — 2026-12-06 (chat de desarrollo)
- Sonido de Cocina más fuerte (Jorge lo oía bajo en su tablet Fire de 8" aun con todo el volumen). Tonos nuevos de onda cuadrada entre 2 y 3 kHz, donde las bocinas chicas y el oído rinden más, casi a todo volumen: «📟 Pitido fuerte» (nuevo de fábrica), «⏰ Despertador», «🚨 Sirena» y «🔔 Suave (el de antes)». Medido en la señal con ponderación A: unos 14 dB más que el de antes.
- Si nadie toca la pantalla, repite 2 veces más cada 15 s; un marco amarillo parpadea al llegar la comanda. Botón «🔊 Tono y volumen» en Cocina para elegir tono, repetir o no y marco o no (por aparato: `CFG.ksd`, `CFG.krep`, `CFG.kfl`), con la explicación de cómo subirle más.
- Tonos del aviso a meseros (`LSD`) más fuertes (5 a 8 dB): el compresor con valores de fábrica los bajaba; ahora es solo un limitador.
- Prueba nueva `t14.py`.

## v146 — 2026-12-05 (chat de desarrollo)
- Cocina en dos columnas en pantallas anchas (pedido de Jorge para la tablet de 8" de la cocina): con la tablet acostada (700 px o más) las comandas salen a la izquierda y a la derecha y la pantalla usa todo el ancho. Cada mesa se queda de su lado mientras tenga platillos; la nueva entra abajo del lado que tiene menos. Si un lado se queda vacío, pasan a él las comandas más nuevas del otro. En cada lado, la más vieja arriba.
- Botón «▥ 2 columnas / ▤ 1 columna» en Cocina (solo en pantallas anchas) para elegirlo en ese aparato (`CFG.kcols`). En celulares todo sigue igual.
- Prueba nueva `t13.py`.

## v145 — 2026-12-04 (chat de desarrollo)
- Arreglo del inventario por el error de v142 (solo administrador): aviso «🛠 Falta revisar el inventario…» arriba en Mesas y la lista en Más › Inventario. Calcula qué insumos se movieron desde las 8:39 (platillos enviados, cobros con costo de servicio, compras, mermas y conteos de ese rato) y su vecino que recibió el descuento, más los registros 58-87 que tengan el nombre de otro insumo (también los que pudieran quedar del mismo error en v98, 3 nov, cuando se metieron Valle guayaba, Fresca y Mundet rojo en la 58). Se cuentan, se guardan en su registro correcto, se rehacen los registros con otro nombre (costo promedio con `recosto`) y el sobrante 88 queda en cero como «(sobrante 88)». Guarda un conteo con `rep:144` y marca `config/ajustes.r144`.
- Las líneas y los cobros nuevos llevan `vr:145` (hechos con la lista corregida) para no pedir contar de más.
- Prueba nueva `t12.py`.

## v144 — 2026-12-04 (chat de desarrollo) — CORRECCIÓN URGENTE
- Error de v142: «Valle mango» se agregó a la mitad de la lista de insumos (`NEWI`). El documento de cada insumo en Firebase es su posición en esa lista (`dk`), así que los 29 insumos de abajo (Fresca, Mundet rojo, Squirt, Fanta, Sprite, Lechuga, Pepino, Morrón, Ajo, Cuaresmeño, Cilantro, Jícama, Epazote, Poro / apio, Zanahoria, Cebolla morada, Hierbas de olor, Tocino, Crema Lincoln, Chipotle lata, Aceite, Codillo, Cabeza de lomo, Muslo, Maíz pozolero, Salchicha, Alón, Tortillas de harina, Jamón) se guardaron en el documento del vecino desde las 8:39 a. m. del 4 dic. Aviso rojo «error not-found» cuando el vecino no existía.
- Arreglo: «Valle mango» va al final de `NEWI` con su propio documento (`vmango`); los 88 insumos fijos regresan a su lugar.
- Se quitan de «Reintentar» los cambios fallidos de esos insumos hechos desde las 8:39 (iban al insumo equivocado).
- Prueba nueva `t11.py`: fija el orden de los 88 insumos; falla si alguien inserta o quita uno a la mitad.

## v143 — 2026-12-04 (chat de desarrollo)
- Mesas: tarjeta «🍽 Por entregar» arriba, para meseros. Junta por mesa lo que ya salió de cocina y no se ha entregado (sin bebidas), con el número de mesa grande, los platillos y cuánto lleva esperando (en rojo desde 5 min). La que más espera sale primero.
- Botón «🙋 Yo lo llevo» por mesa: todos los celulares ven «Lo lleva <nombre>»; otro mesero puede tomarlo con «Lo llevo yo».
- Botón «✓ Entregado» por mesa (con «Deshacer»). Guarda quién y a qué hora entregó.
- Cocina: el número de mesa en el encabezado de cada pedido, más grande (24 px).
- Prueba nueva: herramientas/pruebas/t10.py.

## 2026-12-04 (v142) — Refresco «Valle mango» ($32) — chat de desarrollo
- Nueva opción en Refresco (después de Valle guayaba), insumo «Valle mango» (pz) y receta que descuenta 1 pieza. Falta capturar su costo y existencias en Inventario.

## 2026-12-02 (v141) — Pacotilla: las recetas descuentan en peso de bolsa (líquido 15%) — conversación de análisis y reportes
- Nuevo factor MEDIDO fijo por insumo (`FIX0`, `FIX`, `ajMix`; `config/ajrec.fix` lo reemplaza). Se multiplica con el ajuste de conteos en `AJ`, puede ser mayor que 1 y la calibración automática no lo toca (`calibra_recetas.py` reporta esos insumos aparte).
- **Pacotilla ×1.176**: Jorge pesó una bolsa de 1 kg y escurrida quedó en ~850 g. Se compra y se cuenta en peso de bolsa, y las recetas están en peso escurrido; con esto el inventario de pacotilla cuadra con los conteos (explica casi todo el +19% de noviembre). En Recetas se ve «Pacotilla ×1.18 (incluye líquido de la bolsa)».

## 2026-12-01 — v140: vaso de cóctel grande ahora es de 14 oz (conversación del curso)
- «Vaso plastico #12» se muestra como «Vaso plástico 14 oz» (es el mismo insumo; se cambió de 12 a 14 oz porque el de 12 quedaba chico). Las compras que lleguen como «Vaso plastico #14» o «14 oz» entran a ese mismo insumo (`INSFIX.dn`, `INSFIX.alias`, `config/mapc`).

## 2026-12-01 — v139: inventario de desechables ordenado y cubiertos de 25 (conversación del curso)
- Arreglo automático del inventario (`INSFIX`, `insFix`), lo corre una vez el administrador al abrir la app y no vuelve a escribir si ya está hecho:
  - Une duplicados: «Termi charola #835» → «Charola #835» y «Termi tapa 32 oz» → «Tapa 32 oz» (suma existencias e historial de costo; el duplicado queda quitado y se puede restaurar). En `config/mapc` las compras con el nombre viejo ahora entran al que se queda.
  - Unidades: charolas, tapas, charola 9x9 y vasos de plástico por «paquete»; vaso de 32 oz por «tira». Todos en la categoría Desechables.
  - Alta de «Vaso unicel 16 oz» (tira de 25) en Desechables, con existencia 0 hasta la próxima compra.
- Cucharas y tenedores: paquete de 25 (foto de Jorge) → 0.04 por pieza en el costo de servicio. Reglas de servicio versión 3 (`SERVV`).

## 2026-12-01 — v138: costo de servicio con las piezas reales de cada paquete (conversación del curso)
- Cantidades con los paquetes que confirmó Jorge (fotos): charolas #066, #835 y #855 de 50 pzas; charola 9x9 con división de 100; servilletas 500 por paquete; vasos de unicel de ½ lt tira de 25; tapas 32RL de 50 (sirven para ½ y 1 lt); vasos de plástico #8 y de 14 oz de 50.
- Para llevar: cócteles chicos → vaso #8, grandes y bola → vaso #12/14 oz; platillos → charola 9x9 con división (domo), salvo Arroz → charola #066; quesadillas → charola #066; pescadito/órdenes con «Con todo» → charola #855, sin «Con todo» → charola #835; caldos grandes → vaso 32 oz y los demás → «Vaso unicel 16 oz», todos con «Tapa 32 oz».
- El pan sale de las reglas: se compra a diario como gasto de caja ($2.50–3) y no está en inventario.
- Chicharrón de cortesía con «Pasta michel 1x3» (~12 kg en noviembre).
- Las reglas filtran por tamaño **y por opciones** del platillo (ej. «Con todo»), y pueden excluir platillos (`x`). Las reglas guardadas de v137 se reemplazan una vez por las nuevas (`SERVV`=2, campo `ver` en `config/servicio`).

## 2026-12-01 — v137: costo de servicio (mesa, para llevar y aceite del día) (conversación del curso)
- Nueva tarjeta **🍽 Costo de servicio** en Recetas y costos › Preparaciones (debajo de Salsas por estilo). Son cosas que se gastan aunque no sean ingrediente de un platillo, con cantidades editables:
  - **Por mesa en el local** (una vez por mesa, al cobrarla por completo): galletas, pan, limón, sal, mayonesa, capsu, Valentina, Yucateco verde y rojo, servilletas y chicharrón de cortesía.
  - **Por pedido para llevar** (una vez por cobro con algo para llevar): limón, servilletas, sobres de Valentina.
  - **Por platillo para llevar** (líneas marcadas 🥡 o de Para llevar 1-3), filtrando por categoría, platillos o tamaño: cuchara y galletas en cócteles; tenedor, pan y charola domo en platillos; pan, cuchara, vaso y tapa de ½ lt o de 1 lt en caldos; charola #066 en pescaditos y empanadas.
  - **Por día**: aceite de freír (3 lt), al cerrar el primer corte del día.
- Nueva preparación «※ Chicharrón de cortesía» (pasta de chicharrón + aceite).
- Al cobrar se descuenta del inventario y el costo queda en el cobro (`pagos.sv`); el del día queda en el corte (`cortes.res.svd`). `cortes.res.sv` suma el de los cobros. Reportes › Mes muestra «🍽 Costo de servicio» y cuánto es por cuenta.
- Reglas en `config/servicio` → `{l:[{w,n,q,c?,i?,v?}]}` (`w`: mesa/llevar/pl/dia; `v` «-Grande» = que no sea Grande). Funciones `SERV0`, `SERV`, `svList`, `svDesc`, `svDia`, `servBox`.
- Las cantidades por defecto salen del consumo de noviembre y son ESTIMADAS; los insumos que no existen (Pan, Pasta de chicharrón, Vaso 16 oz, Tapa 16 oz) salen en rojo hasta darlos de alta.

## 2026-12-01 (v136) — Pantalla encendida también en Mesas — chat de desarrollo
- Pedido de Jorge: Más › Configuración › «🔆 Pantalla encendida (este celular)»: «En Mesas, Pedido y Cobrar» (nuevo, `CFG.mwl`, por omisión no) y «En Cocina» (el mismo ajuste de siempre, `CFG.kwl`). Se guarda en cada celular (`wlWant`, `wlSet`).
- Pruebas: t8 revisa el ajuste.

## 2026-11-30 — v135: categorías de gasto «Camioneta y gasolina» y «Propinas y fletes de compras» (conversación del curso)
- Dos categorías nuevas de gasto de operación (`GCO`): **Camioneta y gasolina** (gasolina, balatas, servicio de la camioneta que trae la mercancía) y **Propinas y fletes de compras** (propinas a cargadores/diableros y fletes de la Central).
- Motivo: en el cierre de noviembre cada pago de Central fue $1,000–5,600 mayor que lo capturado en inventario (~$15,900 en el mes); Jorge explicó que la diferencia es gasolina, propinas y servicios. Hay que anotarlos aparte para que no se cuenten como costo de insumos.
- `gcat0` (clasificación de gastos viejos sin categoría) reconoce gasolina/balatas/camioneta y flete/cargador/diablero.

## 2026-11-30 (v134) — Conteo de insumos que se guardan preparados (marlin, raspa) — conversación de análisis y reportes
- En el conteo físico (general y «Mariscos semanal»), los insumos que tienen una preparación con su nombre (ej. «※ Marlin preparado», «※ Raspa de pescado») piden dos cantidades: **Crudo** y **Preparado**. Lo preparado se convierte a su equivalente crudo con la receta de la tanda (cantidad del insumo ÷ rendimiento; marlin ×0.58, raspa ×0.95) y se suma al crudo (`prepCnt`, `cntIn`, `cntSet2`). El conteo guardado lleva además `crudo` y `prep` en el renglón. Motivo: Jorge pesa la tanda ya preparada y no cuadraba con el insumo crudo.

## 2026-11-30 (v133) — Aviso «Listo» a todos los meseros y tonos más fuertes — chat de desarrollo
- Pedido de Jorge: todos llevan los platillos aunque no sea su mesa, así que el aviso va a todos. ntfy (pantalla apagada): cada «Listo» se manda a todos los usuarios con canal (`usuarios.nt`), un aviso por mesa, con «pidió <nombre>» y prioridad máxima (`ntQ`). Dentro de la app, por omisión avisa de todas las mesas (`CFG.lst` sin definir = todas; «Solo lo que yo pedí» sigue disponible en Impresora).
- Tonos a elegir en Más › Impresora (por celular, `CFG.lsd`): Campana, Timbre, Alarma, Silbato y Triple pitido; más fuertes (ondas cuadradas, compresor, se repiten) y vibración más larga (`LSD`, `lDing`).
- Pruebas: t7 y t9 actualizadas.

## 2026-11-30 (v132, PRUEBA) — Aviso «Listo» al mesero con la pantalla apagada (app gratuita ntfy) — chat de desarrollo
- Prueba pedida por Jorge (si no les gusta, se quita). Cuando cocina marca «Listo» (uno o «Todo listo»), 4 s después (por si usan «Deshacer») el celular de cocina manda un aviso por https://ntfy.sh al canal secreto del mesero que tomó la orden: título «Listo: Mesa 4», texto con los platillos, prioridad alta; al tocarlo abre el POS (`ntQ`, `ntMan`). Un aviso por mesero y mesa. No avisa bebidas ni lo ya entregado.
- Cada usuario puede tener un canal secreto `usuarios.nt` («pulpito-» + 14 letras al azar, no está en el código). Se configura desde la tarjeta en Mesas («📳 ¿Que tu celular suene aunque esté apagada la pantalla?», una vez; «Ahora no» guarda `CFG.ntq`), desde Más › Impresora o desde Más › Usuarios (botón 📳 por persona). Pantalla con 3 pasos: instalar ntfy (Play Store / App Store), suscribirse (enlace `ntfy://ntfy.sh/<canal>` o copiar el nombre) y «📳 Mandar prueba» (`ntS`, `ntOn`, `ntOff`, `ntPrueba`).
- Para quitar la prueba: borrar `ntQ(...)` en `lis` y `lisK`, y las funciones/tarjetas `nt*`.
- Pruebas: nueva `t9.py`; `t5.py` guarda el canal con el Firebase real.

## 2026-11-30 (v131) — Imprimir o no la comanda al enviar el pedido — chat de desarrollo
- Más › Impresora › «Comanda al enviar el pedido»: 🖨 Imprimir comanda (como siempre) / 🥤 Solo bebidas / 🚫 No imprimir. Pedido de Jorge: si la cocina usa la pantalla Cocina, no hace falta imprimir la comanda. Lo cambia el administrador y vale para todos los celulares (`config/ajustes.com`: sin definir o `todo`, `beb`, `no`; `comM()`).
- Aplica en todos los envíos (barra «📨 Enviar», lista «Por enviar» y aviso de «sin enviar»). El botón de la lista dice lo que va a pasar: «Enviar e imprimir comanda», «Enviar e imprimir bebidas» o «Enviar sin imprimir» (`comTx`). Con «Solo bebidas», si el pedido no trae bebidas no imprime una hoja vacía.
- «🖨 Reimprimir última comanda» y «Reimprimir todo» en la mesa siguen imprimiendo siempre.
- Detalle: los botones de «Ticket al cobrar» bajan de renglón en pantallas angostas (antes uno quedaba cortado).
- Pruebas: nueva `t8.py`; `t5.py` revisa el ajuste con el Firebase real.

## 2026-11-29 (v130) — Paquete 4 de mejoras: aviso al mesero, agotados que se borran solos, recibir mercancía, cierre del día, pantallas más ligeras y resumen diario — chat de desarrollo
- Aviso al mesero: cuando cocina marca «Listo», el celular de quien tomó la orden vibra, suena (tono distinto al de cocina) y muestra un aviso verde «🍽 Listo en cocina · Mesa 4: …» con «Ver mesa» (`kListo`, `lFlush`, `lAviso`, `lVer`, `lDing`). Junta lo que cocina marca en 1.4 s en un solo aviso; no avisa si cocina usa «Deshacer» enseguida, ni lo marcado en el mismo celular, ni lo ya entregado, ni lo marcado hace más de 30 min. Si el celular está bloqueado o en otra app, el aviso sale al volver o al entrar con el NIP (`LPEND`); con permiso del celular, también llega como notificación (`lNotif`, `notificationclick` en `sw.js`). Si en la mesa actual hay algo sin enviar, primero pregunta. Ajustes por celular en Más › Impresora: solo lo mío / todo / no avisar, sonido y «Probar» (`CFG.lst`, `CFG.lsn`). Tarjeta única en Mesas para activar el aviso en otra app (`notifBox`, `CFG.lnq`).
- Agotados: cada uno guarda la hora y quién lo marcó (`agot` → `{n, at, u}`) y se vuelven a poner disponibles solos cada mañana a las 5:00 (`DIA_H`, `dia0`, `agRevisa` cada minuto; borra de la base los de días anteriores). La pantalla muestra arriba «Agotado ahora (N)» con hora y nombre, «Ya hay» por platillo y «Todo disponible». Los que ya estaban marcados sin hora se toman como de hoy.
- Recibir mercancía (Más › Inventario › 📥): se anota lo que llegó (ya pesado) y entra al inventario en ese momento; el costo queda pendiente (`compras` con `pc:true`, `c:0`). «Por costear» (también en Inventario y en el aviso antes del corte) para escribir el total de la nota y cómo se pagó (genera el gasto «Pago de compra» igual que antes) o «Quitar» si se anotó por error. En Inventario, una compra con el costo vacío ahora también queda por costear (antes entraba sin registro de compra). Al importar el Excel, los renglones de algo ya recibido se marcan solos («📥 Ya se recibió sin costo», se pueden desmarcar): solo se les pone el costo, no se vuelve a sumar al inventario, y avisa si la nota y lo pesado no coinciden. Permiso nuevo «Recibir mercancía (cantidad, sin costo)» para quien no tiene inventario; ese usuario no ve costos.
- Cierre del día (Más › Caja › 🌙): pasos del Manual de operación. Lo del sistema se revisa solo (mesas abiertas, pedidos sin enviar en ese celular, compras sin costo o en negativo, corte hecho, motivo de la diferencia, conteo semanal los domingos, respaldo semanal del administrador); lo demás (gastos, guardar el efectivo, cocina y local) se palomea y queda quién y a qué hora, compartido entre celulares (`config/cierre`). «Terminar el cierre» dice qué falta. Al cerrar el corte sale «🌙 Seguir con el cierre». El corte ahora pide el motivo si hay diferencia (`cortes.mot`) y antes de cerrarlo avisa también las compras recibidas sin costo.
- Pantallas más ligeras: Cocina ya no se redibuja completa cada segundo; solo avanzan los relojes (`kTick`, `data-t0`) y se redibuja cada 15 s (Mesas cada 20 s) o cuando llega algo nuevo. Así no se pierden toques en «Listo» y el teléfono trabaja menos.
- Resumen del día en cada corte (`cortes.res`): ventas, cobrado, efectivo/tarjeta, propinas, descuentos, cuentas, cortesías, «se fue sin pagar», anuladas, gastos por categoría, nómina, ventas por platillo, por categoría, por hora y por quien tomó la orden (`resCalc`). Reportes de Mes y Año (y rangos de más de 45 días) salen de esos resúmenes: unas 30 lecturas al mes en vez de miles (`cargaRes`, `resV`). Incluye lo de hoy aún sin corte. El detalle de siempre (estado de resultados con reparto de compras, ingeniería de menú, cortesías, cobros) sigue con «📊 Ver detalle completo»; Hoy y Semana no cambian. Para cortes de antes de v130, el administrador puede «Completar resúmenes» una sola vez (lee unos 220 registros por día, máximo 31 días por vez).
- Correcciones: al importar compras después de las 6 p. m. la fecha salía del día siguiente (se usaba la hora de Londres); los nombres de los reportes descargados igual. Botones verdes con letra oscura en modo noche (se leían mal).
- Pruebas: nueva `t7.py` (las seis mejoras); `t1.py` y `t5.py` actualizadas.

## 2026-11-29 — Pruebas automáticas en `herramientas/pruebas` (sin cambio de versión) — chat de desarrollo
- Seis pruebas con Playwright (celular simulado) y un Firebase de mentira (`fakefb.js`) que cubren lo hecho en v127-v129: pedido, cocina, Más, avisos, cobro, aviso de «no se guardó», pantallas plegables, confirmaciones, botones de anular y respaldo en Excel. `t4.py` y `t5.py` usan el SDK real de Firebase sin red para revisar que las escrituras comunes no manden datos inválidos. Instrucciones en `herramientas/pruebas/README.md`.

## 2026-11-29 (v129) — Paquete 3 de mejoras: menú limpio, «Más pedidos», confirmaciones del POS, botones peligrosos aparte y respaldo semanal — chat de desarrollo
- Pedido: las tarjetas del menú ya no muestran minutos de preparación ni «desde $0» (`pzDe`: precio único, o «desde» el menor precio mayor a $0). Nueva categoría «⭐ Más pedidos» (`masPed`) con los 12 platillos más vendidos de los últimos 7 días, calculada con los cobros ya cargados (`S.pagC`, sin lecturas extra). No aparece si no hay ventas.
- Confirmaciones: ya no se usa `confirm()` del navegador. Ventana propia (`pide`, `okc`, `cfmR`, `S.cfm`) con un botón de acción claro («Sí, anular todo», «Sí, quitar»…) y «Cancelar». Patrón: `if(!okc(mensaje,"Sí, …",()=>miFuncion(args)))return;` vuelve a llamar la función ya confirmada. Borrar compra pregunta aparte si descuenta existencias. Quitar un gasto fijo ahora también pregunta.
- Botones peligrosos aparte: en el pedido, «Anular todo el pedido» va separado de «Reimprimir» (zona `.dz`) y pregunta antes. En Tickets, «Reabrir mesa» y «Anular venta» quedan detrás de «⋯» en cada cobro, con su mesa y hora, y preguntan antes.
- Respaldo semanal en Excel: `xlsxB` arma un .xlsx sin librerías y `respaldoH` lo llena con Resumen, Cobros, Platillos vendidos, Caja y Cortes (últimos 7 días, de lo ya cargado), Inventario, Costos del menú, Recetas y Gastos fijos. Botones «Compartir» (WhatsApp, Drive) y «Descargar» en Más › Configuración (administrador). Arriba de «Más» sale «Respaldo semanal pendiente» si este celular no ha respaldado en 7 días (`CFG.bk`).
- Detalles: «1 listo» en singular; montos negativos como «-$100» (`pr`, `p2`).

## 2026-11-29 (v128) — Paquete 2 de mejoras: cobro, avisos de guardado, encabezado y pantallas plegables — chat de desarrollo
- Cobrar: secciones en orden (Productos, Descuento y propina, Forma de pago y resumen) y barra fija abajo con el total grande, el estado (cambio, lo que falta o por qué no se puede cobrar) y el botón «✓ Cobrar». La lógica del cobro no cambió.
- Aviso cuando algo no se guarda en la nube: `fsGuard` envuelve `set`, `update`, `delete`, `add` y `onSnapshot` del SDK. Si una escritura se rechaza (permiso, cuota o dato no válido) sale un aviso rojo con «Reintentar» y una franja arriba (`#fsb`; la cola `FSQ` se guarda en localStorage `fsq`) hasta reintentar o quitarla. Si una lectura en vivo se corta (por ejemplo, cuota agotada), la franja lo explica. Lo capturado sin internet NO cuenta como falla: Firebase lo guarda y lo sube solo.
- Corrección: los gastos fijos mensuales nunca se guardaban en la nube (Firebase no acepta listas dentro de listas y tronaba en silencio). Ahora van como `{n, m}` en `config/fijos`, solo cuando el administrador los edita; mientras tanto cada celular conserva su lista.
- Encabezado en una línea: logo, nombre (se oculta en pantallas angostas), punto de conexión, hora, versión y «🔒 usuario» para salir.
- Pantallas plegables (`fold`, `S.op`): Existencias agrupa el reporte por clasificador con su valor y pliega «Costo por unidad y mínimo», «Agregar concepto», «Clasificadores» y «Conceptos quitados» (también en Inventario). Recetas y Preparaciones muestran tarjetas cerradas con precio, costo y margen (`S.rx`, `rxT`) que se abren al tocarlas o al editar; «Ver preparación» abre la suya. Reporte de costos por categoría plegable; en los otros órdenes muestra los primeros 30 con «Ver los N». Las descargas de Existencias siguen trayendo todo. Alturas medidas: Existencias 13.9k→4k px, Recetas 36k→4k, Preparaciones 47k→5k, Reporte de costos 11k→1.3k.
- Solo lectura de existencias: `exis()` corta en la marca `<!--ro-->`.

## 2026-11-29 (v127) — Paquete 1 de mejoras: pedido, cocina, Más y avisos — chat de desarrollo
- Pedido: buscador de platillos arriba del menú (`S.mq`, `menuH`, `mBusca`). Busca sin acentos por nombre, opción o sabor/extra («tostada pulpo», «victoria michelada», «jamaica») y abre la ventana con eso ya elegido (`abrir(i,j,k)`). Los extras comunes (sin cilantro, con arroz…) solo salen si no hay otro resultado.
- Pedido: barra fija abajo «N por enviar · $ · Enviar» (`pBar`); al tocarla abre la lista para cambiar o quitar (`tkS`, `S.tkv`). Reemplaza la barra roja de arriba y el cuadro «Por enviar» del final. Al enviar sale el aviso «📨 Enviado».
- Ventana de opciones: tamaños y extras en dos columnas; cantidad y «Agregar · $precio» fijos abajo (`.shx`, `.shb`, `.shf`). Editar desde la lista regresa a la lista al guardar.
- Cocina: una tarjeta por mesa con sus platillos, cada uno con «Listo», y «✓ Todo listo» (`lisK`); «Nuevo» en lo que llegó hace menos de 90 s. Después de «Listo» sale «Deshacer» 8 s (`desL`: regresa a pendiente y borra `dt`).
- Cocina: suena y vibra cuando llega un platillo nuevo, solo en el celular que está en la pantalla Cocina (`kNew`, `ding`; respeta el filtro de estación). El teléfono pide un toque para permitir sonido: botón «🔔 Activar sonido». La pantalla no se apaga mientras se ve Cocina (`wlSet`, Wake Lock); se puede quitar. Ajustes por celular (`CFG.ksnd`, `CFG.kwl`).
- Más: abre una pantalla con secciones (Caja, Inventario, Reportes y costos, Ajustes) y botones grandes (`masH`, `MAS`); cada pantalla tiene «← Más» y tocar «Más» regresa a las secciones. Se quitó el `mas()` viejo que ya no se usaba.
- Avisos: `S.msg` ahora es un aviso flotante abajo (`toast`, `#toast`) que se quita solo; los errores salen en rojo y duran más. Ya no hay avisos con «OK» dentro de las pantallas.
- Firebase: pagos y movimientos usan una sola lectura en vivo de 7 días (antes una de hoy y otra de 7 días); `S.pag` y `S.movs` salen filtrando por hoy. Sigue filtrado por fecha (regla de cuota).
- Corrección: el contador «Sincronizando N registros» usaba `S.pd`, que también usa el editor de procedimientos; ahora `S.npd`.

## 2026-11-29 (v126) — Permiso para ver existencias — chat de desarrollo
- Nuevo permiso extra «Ver existencias del inventario» (Más › Usuarios › Permisos). Abre Más › Existencias en solo lectura: reporte de existencias, aviso de compras por registrar y descargas; sin editar costos, mínimos ni insumos (eso sigue siendo del permiso de inventario).

## 2026-11-29 (v125) — Permisos extra por usuario — chat de desarrollo
- Más > Usuarios: botón «Permisos» en cada usuario que no es administrador. El administrador marca permisos extra además de los de su puesto: anotar gastos/nómina/ingresos, ver reportes, hacer el corte, inventario y compras, tickets, cobrar, agotados, cocina, descuentos. Se guarda en el usuario (campo `ex`, texto con las claves separadas por espacio).
- Nuevo permiso «gastos»: abre la pestaña «Gastos» en Más con solo el cuadro de gastos, nómina, ingresos y préstamos (sin el corte en efectivo). Quien tiene «corte» también tiene «gastos». El botón 💵 de Mesas aparece con «gastos».
- Si un usuario tiene permisos extra de Más, la pestaña «Más» se le muestra aunque su puesto no la tenga.

## 2026-11-29 — calibra_recetas.py solo usa conteos completos de Jorge (sin cambio de versión) — conversación de análisis y reportes
- Los conteos que hace Panzón para su lista de compras no incluyen lo que está en la vitrina ni en el área de producción, así que salen un poco cortos. La calibración de recetas ahora solo usa conteos hechos por Jorge (`CONTEO_POR`); Jorge hará el conteo completo de mariscos los domingos en la noche.

## 2026-11-24 (v124) — Rendimiento de compra (pulpa de jaiba) — conversación de análisis y reportes
- Nuevo rendimiento por insumo (`REND0`, `rendDe`; `config/ajrec.rend` lo reemplaza): al registrar una compra (`invAlta`) entra al inventario solo la parte aprovechable y el costo queda por unidad limpia. Inicial: **Pulpa de jaiba 0.85** (viene con hueso; Jorge calcula que de 1 kg quedan 800–900 g). La compra se guarda con el peso comprado y el campo `r`; `recosto` y `calibra_recetas.py` lo toman en cuenta.
- `calibra_recetas.py` ahora actualiza `config/ajrec` con `updateMask` para no borrar `rend`.

## 2026-11-24 (v123) — Cóctel campechano con opciones de un solo ingrediente — conversación de análisis y reportes
- Las opciones del Cóctel campechano ahora son de un solo ingrediente: **Camarón, Pulpo, Ostión, Ceviche, Jaiba, Caracol, Surimi** (se quitaron Cam/pul, Cam/ost, Pulpo/ost y Ceviche/ost). Los mariscos de la receta del tamaño se reparten en partes iguales entre las opciones elegidas (`CMPF`, `cmpFr` en `subM`); sin opción se usa la receta normal (camarón y ostión). Pedido de Jorge para saber qué se consume en cada campechano.
- El cargo de pulpo (`MODP`) pasa a la opción **Pulpo** (+$25 / +$50 / +$43), igual que antes con Cam/pul y Pulpo/ost.
- Las opciones viejas siguen funcionando para pedidos ya guardados. Ojo: en pedidos viejos «Jaiba», «Ceviche» o «Surimi» solos significaban mitad camarón; ahora significan todo de ese ingrediente.
- El campechano no lleva pulpa de jaiba salvo que se elija «Jaiba» (confirmado por Jorge).

## 2026-11-24 (v122) — El ajuste de recetas solo baja, nunca sube — conversación de análisis y reportes
- Para que el ajuste por conteos no oculte mermas, robos o porciones de más: el factor de un insumo solo puede ser ≤1. Si se usa más de lo que piden las recetas, no se ajusta: `calibra_recetas.py` lo reporta como **faltante** (cantidad y pesos). Se quitó Pulpa de jaiba ×1.37 de `AJ0`.

## 2026-11-24 (v121) — Camarones empanizados y ajuste de recetas por conteos físicos — conversación de análisis y reportes
- **Camarones · Empanizados** ahora descuentan **Cam Empanizar** en lugar de **Camarón para orden** (en `recDe`, solo si existe el insumo «Cam Empanizar»). Era la causa de que Camarón para orden saliera en −4 y Cam Empanizar en 51.5 contra 14 contados el 22 nov.
- **Ajuste de recetas por conteos físicos:** factor por insumo (`AJ0` en el código; `config/ajrec` con `{f:{insumo:factor}, nota, at}` lo reemplaza) que multiplica lo que descuentan todas las recetas de ese insumo (`ajR`, usado en `gasto` e `invAn`) y el costo de las recetas (`costR` en `cLin`, `rcRows`, Recetas e ingeniería de menú). En Recetas aparece «⚖ Ajustado por conteos físicos: …». Las recetas guardadas no se modifican.
- Valores iniciales `AJ0` del análisis de ventas contra conteos del 10 al 22 nov (a medio camino del dato real): Pulpo 0.86, Almeja 0.82, Jaiba entera 0.83, Caracol 0.73, Camarón para caldo 0.91, Retazo 0.89, Cabeza de Camaron 0.89, Pata de mula 0.93, Pulpa de jaiba 1.37.
- Nuevo `herramientas/calibra_recetas.py`: compara consumo real entre dos conteos contra lo que descuentan las recetas (ejecuta la lógica del POS en un navegador sin pantalla) y propone o aplica (`--aplicar`) nuevos factores. Solo ajusta insumos que se pesan (kg/l), con consumo suficiente y conteos posteriores a la última calibración; mueve el factor la mitad del camino cada vez (entre 0.5 y 1.6).

## 2026-11-24 (v120) — Conteo semanal de mariscos — chat de administración (curso)
- Más › Conteo físico tiene dos modos: «Todo el inventario» (igual que antes) y «🦐 Mariscos semanal».
- Mariscos semanal muestra solo los mariscos caros que se cuentan cada domingo (por defecto: Pacotilla, Pulpo, Pescadito, Mojarra, Filete, Camarón para orden, Camarón para empanizar, Empanada(s), Ostión; se buscan por nombre en el inventario). Cada renglón muestra la diferencia en cantidad, en % y en pesos; más de ±5% sale en rojo (`CSP`).
- «🖨 Hoja para contar»: abre una hoja imprimible con los productos, unidad, columna para lo contado, notas y firmas de quien contó y quien anotó (no muestra lo que dice el sistema, para que el conteo sea a ciegas) (`csHoja`).
- «📊 Historial»: lee solo los últimos 10 documentos de `conteos` (`orderBy("at","desc").limit(10)`) y muestra una tabla producto × fecha con el % de diferencia y el valor de la diferencia de cada conteo (`csHist`, `csHistV`).
- «✏️ Elegir productos» (solo administrador): cambia la lista; se guarda en `config/contsem` (`{l:[nombres]}`) y se comparte entre celulares.
- «Aplicar conteo» es el mismo de siempre (`cntAplica`); en modo semanal el documento de `conteos` lleva además `sem:true`. Los campos de cada renglón (`n,u,sis,fis,dif,cu`) no cambian, así que la lista de compras automática sigue leyendo igual.

## 2026-11-23 (v119) — Gastos que son compra, categorías de insumos y reportes que gastan menos cuota — conversación de análisis y reportes
- Caja › Gasto: si el gasto es de una categoría de insumos (Mariscos y pescado, Verdura y abarrotes, Bebidas, Reventa) y el concepto se parece a un insumo (ej. «Pollo 6 pechugas» → Pechuga, «Huevo»), al guardarlo aparece el cuadro «¿Este gasto fue compra de inventario?» para escribir la cantidad y sumarla a existencias. Al sumarlo, el gasto pasa a la categoría «Pago de compra registrada en inventario» (`GPC`) para que el estado de resultados lo reparta igual que una compra (`insSug`, `sugOk`, `sugBox`). La opción de capturar insumo y cantidad antes de guardar sigue igual.
- Categorías de insumos: `icat0` ahora reconoce desechables (si la categoría «Desechables» existe), más artículos de limpieza (desodorante, piedra pómez, sanitas), salsas/purés/latas/sazonadores como Abarrotes (antes «tomate» los mandaba a Frutas y verduras) y huevo como Lácteos. Una vez por sesión, al entrar un administrador, los insumos que no tienen categoría guardada la guardan en Firestore (`catFix`), para que reportes y listas externas la vean.
- Reportes: ya no vuelven a descargar lo que la app ya tiene en vivo (líneas de hoy; pagos, movimientos y cortes de los últimos 7 días) y guardan 15 minutos lo ya descargado de días anteriores (`rcGet`, `RPC`, `LV`). Botón «↻ Actualizar» para forzar datos frescos. Las compras se siguen leyendo siempre del servidor. Motivo: la cuota gratuita de Firestore (50,000 lecturas al día) se agotó el 23 nov.

## 2026-11-23 — conversación de análisis y reportes (sin cambio de versión, la app no cambió)
- Se agrega a `CLAUDE.md` la sección de la tercera conversación: usuario de solo lectura `guadalupepulpito@gmail.com` (función `lector()` en las reglas de Firestore, publicada por Jorge el 23 nov), tareas programadas de lista de compras y reporte semanal, y la regla de no leer colecciones completas para no agotar la cuota gratuita de Firestore (se agotó el 23 nov).

## 2026-11-21 (v118) — Compartir el Excel de compras desde WhatsApp directo al POS — chat de desarrollo
- `manifest.webmanifest` ahora declara `share_target`: el POS instalado aparece en el menú «Compartir» de Android para archivos .xlsx.
- `sw.js` recibe el archivo compartido (POST a `./compartir`), lo guarda en el caché `pulpito-compartido` y abre la app con `?compartido=1`.
- La app toma el archivo, va a Más > Inventario y corre la misma importación de compras que el botón «Subir archivo de compras» (pregunta cómo se pagó, etc.). Solo para usuarios con permiso de inventario y solo archivos .xlsx.
- Para que aparezca la opción puede hacer falta desinstalar y volver a instalar la app desde Chrome.

## 2026-11-20 (v117) — Inventario puede quedar en negativo y aviso de compras por registrar — chat de desarrollo
- Al vender, las existencias ya no se detienen en 0: pueden quedar en negativo (solo insumos que ya tienen registro en inventario). Así, si una compra se registra días después, al sumarla el inventario queda en lo real y no con piezas de más. Quitar una compra equivocada también puede dejar negativo.
- Nuevo cuadro rojo «⚠ Falta registrar compra» en Inventario (compras) y en Existencias con los insumos en negativo; en Existencias esos renglones salen en rojo. El valor total del inventario no resta los negativos.

## 2026-11-19 (v116) — Reabrir un corte cerrado — chat de desarrollo
- En Corte de caja > Cortes recientes, el último corte tiene el botón «↺ Reabrir este corte para corregir» (solo administrador). Pide confirmación; el corte queda marcado como reabierto (`reab` con fecha y usuario, no se borra) y sus ventas, gastos y movimientos vuelven al corte abierto para corregirlos. Luego se cierra otra vez normalmente.
- Los cortes reabiertos ya no se cuentan en la lista de cortes ni en Reportes (se usa el nuevo cierre). Los cortes ahora guardan su id de Firestore al leerse.

## 2026-11-18 (v115) — Plano: mesa 6 en su lugar — chat de desarrollo
- Mesa 6 (madera con sillas naranjas, individual) contra la pared del comedor que da al área de Santo Tomás, a la izquierda de la mesa 3, como en la foto del dueño; la 3 se recorrió un poco hacia la esquina.
- Mesa 2 con mantel azul y sillas naranjas (nuevo estilo «Mantel azul, sillas naranjas»), como se ve en la foto.
- El acomodo guardado con el plano de cuadros (v110-v113) ya no se convierte al plano nuevo: estaba estirado y ponía mesas dentro de la loza o fuera de su área. El plano nuevo arranca con la distribución real y se ajusta con «Acomodar».

## 2026-11-18 (v114) — Plano del local rediseñado como dibujo 2D realista — chat de desarrollo
- El plano de Mesas ahora es un dibujo del local visto desde arriba, hecho con el croquis, las fotos y el video del dueño: piso crema del comedor y terracota del área de Santo Tomás, paredes naranjas con pilastras, fachada de vidrio con puerta doble sobre Av. Santa Úrsula, entrada con puertas plegables a Calle Santo Tomás, banquetas, calles y letrero, cocina (estufa con ollas, plancha, campana, refri, tarja, mesa de trabajo, repisas y pase con vitrina), baños H/M, loza (barra con platos, tarja doble, escurridor, botes), caja, refri de refrescos, mesa de salsas, congelador, columna, campana del techo, sombrilla, árboles y bugambilia, cuadros en las paredes y ventanas altas.
- Cada mesa se dibuja con su forma (individual, doble o triple, derecha o girada) y su estilo (mantel azul, madera, tablones oscuros, amarilla, metálica azul o negra) con sus sillas; las sillas que chocarían con una pared no se dibujan.
- Estado: luz ámbar = ocupada, verde = platillos listos, roja parpadeante = aviso de cobro; número de mesa, monto (sin propina) y minutos; «!» si hay pedido sin enviar; palomita si se cobró hace poco; 🔕 si no lleva avisos. Se toca la mesa para abrirla.
- Para llevar 1-3 aparecen dentro del plano. Las mesas sin lugar en el plano salen como botones chicos si están libres y como tarjetas si están ocupadas (junto con los pedidos con nombre).
- Botones − / ＋ para acercar el plano (se recuerda por celular).
- Acomodar (administrador con NIP): arrastrar mesas y muebles (funciona con el dedo), girar, tamaño, estilo, quitar, agregar y restablecer. Se guarda en `config/plano` con formato nuevo (`ver:4`, `t` = mesas, `d` = muebles); un acomodo guardado con la versión anterior se convierte solo.
- Arreglo: el modo acomodar usaba la misma variable que la edición de recetas (`S.pe`); ahora usa `S.ple` y `S.pls`.

## 2026-11-16 (v113) — Confirmación al desmarcar productos en el cobro — chat de desarrollo
- En Cobrar, al quitar la palomita de un producto (o «Desmarcar todas») pregunta si está seguro; si dice que no, el producto sigue marcado. Marcar no pregunta nada.

## 2026-11-13 (v112) — Plano: línea de pared y más espacio abajo — chat de desarrollo
- Línea punteada amarilla horizontal entre la mesa 3 y las mesas 13/15, que empieza donde termina la cocina (movible/quitable en «Acomodar mesas»). Mesa 15 bajó un poco para quedar debajo de la línea.
- El plano es más largo hacia abajo (≈14 %) para poder mover mesas; los acomodos ya guardados se conservan.

## 2026-11-13 (v111) — Plano de mesas con la distribución real del local — chat de desarrollo
- El plano inicial ahora copia el dibujo del local: mesas 1-5, 7-9, 11-15 en su lugar (individuales y dobles), Av. Santa Úrsula, Calle Santo Tomás, baños, cocina y loza. Mesas 6, 10, 16-20 y Para llevar quedan fuera del plano (salen como tarjetas debajo) y se pueden agregar con «＋».
- Editable por el administrador: arrastrar mesas, cambiar tamaño, «🗑 Quitar del plano», «＋ Mesa» para agregar una fuera del plano y «Restablecer». Si una mesa cambia de número o de lugar, se mueve su cuadro. El acomodo guardado en v110 se descarta una vez (nueva versión de plano).

## 2026-11-13 (v110) — Plano 2D de mesas (opcional) — chat de desarrollo
- Pantalla Mesas: botón «🗺️ Ver plano» / «☰ Ver lista» (se recuerda por celular; por defecto sigue la lista). El plano muestra cada mesa en su lugar con su color de estado, monto, minutos y avisos; se toca para abrir el pedido.
- El administrador (con NIP) puede «✏️ Acomodar mesas»: arrastra cada mesa, cambia su tamaño y mueve las etiquetas Entrada / Cocina / Barra. El acomodo se guarda en `config/plano` y se comparte entre celulares. «Restablecer» regresa al acomodo inicial (cuadrícula).
- Pedidos con nombre y cuentas divididas salen debajo del plano como tarjetas.

## 2026-11-13 (v109) — Ostiones: A la diabla media ($75) y Rasurados media ($83) — chat de desarrollo
- Nuevas opciones en Ostiones, junto a su orden completa. Descuentan la mitad del ostión de su orden (0.09). A la diabla media usa la misma regla de salsa diabla (0.1 porción) que la orden completa.

## 2026-11-09 (v108) — Tostadas de surimi y caracol; Orden de ensalada normal — chat de desarrollo
- Tostada: nuevas opciones Surimi ($52, 0.08 kg de surimi) y Caracol ($65, 0.06 kg de caracol). Precios y cantidades estimados; ajustar en Recetas y costos.
- Orden de: nueva opción «Ensalada normal» $12 (lechuga 0.04 kg, jitomate 0.04 kg, pepino 0.03 kg; cantidades estimadas).

## 2026-11-08 (v107) — El depósito al banco resta del efectivo esperado — chat de desarrollo
- Los depósitos de efectivo al banco ahora SÍ restan del «Efectivo esperado» del corte (sale una línea «− Depósitos al banco»). Siguen sin ser gasto: no afectan el Estado de resultados.

## 2026-11-08 (v106) — Depósito de efectivo al banco — chat de desarrollo
- Nuevo tipo en Gastos/Nómina/Entradas: «Depósito de efectivo al banco (no es gasto)». No cuenta como gasto ni en el Estado de resultados ni en el corte de caja (no cambia el efectivo esperado). Aparece en la lista de movimientos, en el ticket del corte y como línea informativa en Reportes («Depósitos de efectivo al banco»).

## 2026-11-06 (v105) — Corte de caja reordenado y botón 💵 fijo en Mesas — chat de desarrollo
- Corte de caja: arriba va «Gastos, nómina e ingresos extra» (con préstamos); después «Corte de caja (solo efectivo)» y el conteo físico.
- El botón de acceso al corte ahora es solo 💵, chico y fijo abajo a la derecha en la pantalla de Mesas (siempre visible, como el de enviar). Lo ven quienes tienen permiso de corte.

## 2026-11-06 (v104) — Botón «Corte de caja y gastos» en la pantalla de Mesas — chat de desarrollo
- Arriba de las mesas, botón verde que abre directo el Corte de caja (para registrar gastos). Se muestra a quien tenga permiso de corte (administrador y cajero); el mesero no lo ve.

## 2026-11-06 (v103) — Compra de cerveza/refrescos: recuerda la compra anterior — chat de desarrollo
- Al registrar una compra de cervezas/refrescos por caja, cada bebida se registra con su última cantidad de cajas, precio por caja y piezas por caja (se guarda en `config/mapc`, campos `q`,`c`). La próxima vez aparecen ya escritos pero desmarcados (renglones tenues): se marca ✓ lo que se compró y se edita cantidad o precio si cambió. Nada se registra hasta marcar y pulsar «Registrar compras».

## 2026-11-04 (v102) — Abonar préstamos directo en la lista de «Préstamos al personal» — chat de desarrollo
- El botón «Abonar» de cada empleado ahora abre ahí mismo un cuadro con monto, «Pagar todo», casilla «Descontado de nómina» y botón «Registrar abono» (antes solo llenaba el formulario de arriba y no se veía que pasara algo). Los errores salen dentro del mismo cuadro.
- El formulario de arriba (tipo «Abono de préstamo») sigue funcionando igual.

## 2026-11-03 (v101) — Cóctel campechano: opciones Ostión, Pulpo/ost y Ceviche/ost — chat de desarrollo
- Nuevas opciones en «Preparación y extras» del Cóctel campechano: **Ostión** (puro ostión: la pacotilla se cambia por ostión), **Pulpo/ost** (pulpo + ostión; mismo cargo por tamaño que Cam/pul: +25/+50/+43) y **Ceviche/ost** (ceviche preparado + ostión, sin cargo). Descuentan inventario según la receta (se cambia solo la parte de pacotilla).
- Ostión puro y Ceviche/ost no suman cargo; si se quiere cobrar diferente se edita `MODP`.

## 2026-11-03 (v100) — Historial de cobros en Reportes y desglose de propina en Tickets — chat de desarrollo
- Reportes: nueva sección «Historial de cobros» (una línea por cobro: mesa, hora/fecha, método, quién cobró, monto sin propina, con propina y propina) con buscador por mesa y totales; respeta el rango de fechas elegido.
- Más > Tickets: cada ticket y el total muestran monto sin propina, con propina y propina.

## 2026-11-03 (v99) — Abono de préstamo y color de fondo de mesas con aviso — chat de desarrollo
- Abono/préstamo al personal: el nombre del empleado ya no distingue mayúsculas/minúsculas al abonar (se liga con el saldo existente); los mensajes de error (ej. «el abono es mayor que lo que debe») ahora se ven junto al botón Agregar, no solo arriba de la página.
- Mesas con aviso: el fondo de la tarjeta cambia de color (amarillo a los 5 min / rojo a los 12 min de cuenta, rojo en mesa sin cobrar), con colores que se ven bien en tema oscuro y claro (`--avA`, `--avR`).

## 2026-11-03 (v98) — Botón Cobrar siempre visible y 3 refrescos nuevos — chat de desarrollo
- Encabezado de la mesa: el nombre se ajusta (con «N en cocina» debajo) y «Cobrar» queda fijo a la derecha; ya no ensancha la pantalla en nombres largos.
- Refrescos nuevos: Valle guayaba, Fresca y Mundet rojo ($32 c/u, igual que los demás), con su insumo en inventario (pz) y descuento de 1 pieza por venta. Falta capturar su costo/compra en inventario.

## 2026-11-03 (v97) — Botón «Sin avisos» junto a «Mover mesa» — chat de desarrollo
- El botón 🔕 Sin avisos / 🔔 Activar avisos se movió del encabezado de la mesa (donde empujaba el botón Cobrar fuera de la pantalla) a la fila de «Mover mesa».

## 2026-11-03 (v96) — Avisos en todas las mesas; el administrador puede quitarlos por mesa — chat de desarrollo
- Los avisos de cobro (cuenta impresa, sin cobrar) vuelven a aplicar a TODAS las mesas, incluidos pedidos con nombre.
- Nuevo botón «🔕 Sin avisos» / «🔔 Activar avisos» dentro de la mesa (solo administrador, pide NIP). La mesa marcada muestra 🔕 en la lista y no genera avisos ni entra al aviso del corte. Se guarda en `config/sinav` (se sincroniza entre celulares).
- La exención vale solo para el pedido que ya estaba abierto al marcarla: cuando se cobra y llega otro cliente a esa mesa, vuelve a avisar.

## 2026-11-02 (v95) — Alertas de mesa: solo mesas preestablecidas (más robusto) — chat de desarrollo
- Las alertas ("Mesas por revisar", cuenta sin pagar, inactividad) ahora solo aplican a mesas 1-20 y Para llevar L1-L3 (y sus cuentas divididas). Cualquier otro pedido (con nombre, con cualquier formato de id) queda excluido, no solo los que empiezan con "X-".
- El reloj de la parte superior muestra el número de versión instalada (ej. "· v95") para saber si el celular ya actualizó.

## 2026-11-02 (v94) — Las alertas de mesa no aplican a pedidos con nombre
Desde: conversación de desarrollo de la app.
- Los pedidos personalizados (mesas «X-nombre», p. ej. conocidos que pagan después) ya no generan alertas de cuenta impresa / sin cobrar ni aparecen en el bloque de «cuentas esperando cierre».
- Tampoco bloquean el aviso del corte de caja (`openMesas` los omite). Mesas numeradas y Para llevar siguen igual.

## 2026-11-02 (v93) — Control de mesas: cuenta impresa, cierre rápido y «se fue sin pagar»
Desde: conversación de desarrollo de la app.
- Al imprimir la cuenta se guarda un registro (`S.cx[mesa]` = hora, total, propina, descuento; en Firestore dentro del doc `ci`). Se borra al cobrar.
- Mesas: bloque arriba «🧾 N cuentas esperando cierre · $» con **Efectivo / Tarjeta / Mixto** (cierre rápido: abre el cobro con método, propina y descuento de la cuenta impresa y sin reabrir la app del banco) y **Aún no pagó** (reinicia el reloj).
- Colores por mesa: cuenta impresa 5 min → amarillo, 12 min → rojo (`CTA_AM`, `CTA_RJ`); mesa con todo entregado y 40 min sin movimiento → rojo «sin cobrar» (`SIN_COBRO`).
- Mesa recién cobrada: «✅ Cobrada hh:mm · $ · método · quién» durante 15 min en la mesa libre (se puede tomar pedido normal).
- **Se fue sin pagar** (solo administrador, NIP, con motivo): las líneas quedan `np:true`, no cuentan como venta y aparecen en Reportes («Cuentas que se fueron sin pagar»). Inventario ya descontado se conserva.
- Cobro con tarjeta/mixto: campo opcional «Referencia / autorización» (`p.ref`), visible en Tickets.
- Corte de caja: si quedan mesas con consumo sin cobrar avisa y pide cobrar o marcar «se fue sin pagar» (o continuar de todos modos).

## 2026-11-02 (v92) — Recordatorio de pedido sin enviar
Desde: conversación de desarrollo de la app.
- Pedido: barra roja fija arriba «📨 Enviar N pendientes · $total» mientras haya algo por enviar (`#pendbar`).
- Al tocar «← Mesas», cambiar de pestaña o «Cobrar» con algo sin enviar sale un aviso (`pqS`): Enviar ahora / Salir sin enviar / Seguir en la mesa.
- Lista de mesas: «⚠ N sin enviar» en rojo en la mesa que tenga pendientes.
- Pendiente de decidir (no hecho): enviar solas las bebidas de barra al salir de la mesa.

## 2026-11-02 (v91) — Pago mixto (tarjeta + efectivo)
Desde: conversación de desarrollo de la app.
- Cobro: nueva opción **Mixto**. Se escribe el monto en tarjeta; el resto es efectivo (con «Recibe…» y cambio solo sobre la parte en efectivo). El pago se guarda como un solo cobro con `met:"Mixto"`, `tj` (tarjeta) y `ef` (efectivo).
- El cobro con tarjeta (copiar monto / abrir Inbursa) usa solo el monto en tarjeta (`cardAmt`).
- Corte de caja y Reportes: efectivo = parte `ef` (helpers `efP/tjP/tpP`); la propina de la parte en tarjeta se reparte proporcional para el descuento de propinas pagadas de caja.
- Ticket impreso e historial de tickets muestran Efectivo / Tarjeta del cobro mixto.

## 2026-11-02 — v93: empanada de camarón con 35 g de pacotilla (conversación del curso)
- Receta de Empanada Camarón: 35 g de pacotilla (antes 24 g), según lo que se pesa en barra. La empanada se compra a $13 ya hecha y solo se rellena.

## 2026-11-02 — v92: campechano con pulpo al precio del cóctel de pulpo (conversación del curso)
- La opción «Cam/pul» del Cóctel campechano ahora suma según el tamaño: chico +$25, grande +$50, bola +$43 (queda en $100 / $165 / $225, igual que el cóctel de pulpo). El botón muestra el cargo del tamaño elegido. Mapa `MODP` y función `mpx` (cargo de opción por tamaño).
- La mezcla con jaiba se queda al precio normal (decisión del dueño: casi no se pide).

## 2026-11-02 — v91: porciones pesadas del cóctel campechano (conversación del curso)
- Receta de Cóctel campechano con lo que se pesó en barra: chico 40 g camarón + 42 g ostión; grande 100 g + 86 g; bola 160 g + 150 g (antes 52/40, 100/70, 180/140). La salsa capsu no cambia.

## 2026-11-02 (v90) — Aguas frescas: desglose por sabor en Recetas y costos
Desde: conversación de desarrollo de la app.
- Recetas y costos > Agua fresca: en cada presentación (Vaso, Jarra 1 lt, Jarra 2 lt) aparece «Por sabor» con Jamaica, Horchata, Tamarindo y Piña, cada uno con su tanda, litros por presentación (editables con «Editar») y costo. Botella de agua indica que no usa tanda.
- Los litros se guardan en `AGUAQ` (localStorage y Firestore `config/aguaq`); `recDe` los usa al vender (descuenta la tanda del sabor elegido en lugar del «Jarabe de sabor»).

## 2026-11-01 (v89) — Modo sin conexión, fase 1
Desde: conversación de desarrollo de la app.
- Franja de estado bajo el encabezado (`#offb`): «SIN CONEXIÓN» (rojo, con contador de pendientes), «Sincronizando N registros…» (amarillo) y «Todo sincronizado» (verde, 5 s). Detecta tanto `navigator.onLine` como Firestore sirviendo solo de caché por más de 5 s (WiFi sin internet). El reloj también indica «sin conexión».
- Pendientes = documentos de lineas/pagos/movs con `hasPendingWrites` (listeners con `includeMetadataChanges`).
- Aviso rojo si el equipo no quedó ligado a Firebase (lo que capture no se sincronizaría).
- Usuarios: se guardan también en localStorage al llegar de la nube; sin conexión y sin usuarios guardados ya NO se ofrece «Primer uso / crear administrador», solo pide conectarse una vez. Pantalla «Cargando usuarios…» mientras llegan.

## 2026-10-31 (v88) — Concentrado de jamaica
Desde: conversación de desarrollo de la app.
- Nueva preparación **※ Concentrado de jamaica** (rinde ~2 lt; insumo: la jamaica del inventario, 0.25 kg estimado).

## 2026-10-30 (v87) — Historial de ventas en gráfica de barras (sin propinas)
Desde: conversación de desarrollo de la app.
- Reportes: nueva tarjeta «Resumen de ventas» con Recibos, Ventas netas y Venta promedio (con % contra el periodo anterior de igual duración) y gráfica de barras tocable (hoy por hora; semana/mes/personalizado por día; año por mes). Todo **sin propinas** (cobrado − propina).
- Botones ‹ Anterior / Siguiente › para recorrer días, semanas, meses o años (`S.rg.o`; `rango()` lo respeta). Personalizado sigue con sus fechas.
- Se reemplazó la lista de texto «Ventas por día». El resto del reporte (estado de resultados, etc.) no cambia.

## 2026-10-30 (v86) — Editar el pedido antes de enviarlo a cocina
Desde: conversación de desarrollo de la app.
- En Pedido > «Por enviar», al tocar un renglón se abre la misma hoja del platillo con lo elegido (variante, extras, para llevar, comentario, cantidad, cortesía) y el botón «Guardar cambios»; reemplaza ese renglón en lugar de agregar otro. Cortesía nueva sigue pidiendo NIP de administrador.
- Las líneas del pedido guardan ahora `ll` (para llevar) y `cm` (comentario) para poder reabrirlas.

## 2026-10-30 (v85) — Porción carne chile en nogada ligada a la tanda
Desde: conversación de desarrollo de la app.
- ※ Porción carne chile en nogada ahora = 1 bolsa (1/8 de la ※ Tanda para carne de chile en nogada) + nuez; el costo sale de la tanda. Los productos que ya usan la porción no cambian.

## 2026-10-30 (v84) — Tanda para carne de chile en nogada
Desde: conversación de desarrollo de la app (receta de la libreta de la dueña).
- Nueva preparación **※ Tanda para carne de chile en nogada**: 500 g carne molida (res+puerco), 200 g fruta, 3 soperas agua bendita y combinado, 70 g cebolla, 4 dientes de ajo, aceite; rinde ~8 bolsas de 80 g (estimado). Con ingredientes y procedimiento de la receta.
- No se modificó la «Porción carne chile en nogada» existente.

## 2026-10-30 (v83) — Porción plancha solo en Camarones
Desde: conversación de desarrollo de la app.
- ※ Porción plancha ahora se descuenta solo en Camarones con la opción Plancha (ya no en Filete). La regla guardada en los dispositivos se migra sola.
- Camarones con Plancha tampoco descuenta ※ Arroz (guarnición) ni ※ Ensalada base (igual que Aguachile).

## 2026-10-30 (v82) — Camarones: hawaiana/aguachile, salsas nuevas y ventas sin propina
Desde: conversación de desarrollo de la app.
- Camarones **Hawaiana** + «Camarón pelado»: ya no suma/descuenta Pacotilla extra (la receta ya la incluye). Las demás variantes siguen igual.
- Camarones con **Aguachile**: ya no descuenta ※ Arroz (guarnición) ni ※ Ensalada base.
- Preparaciones nuevas: **※ Salsa aguachile**, **※ Salsa tequila** (ligadas a Camarones con las opciones Aguachile y Tequila) y **※ Porción plancha** (opción Plancha en Camarones y Filete). Cantidades estimadas.
- Mesas: «Ventas del día» ahora muestra el monto sin propinas.

## 2026-10-30 (v81) — ARREGLO: registrar compras no hacía nada (Firestore)
Desde: conversación de desarrollo de la app.
- Causa: el historial de costos `h` (para el costo promedio, v~70) se guardaba como arreglo de arreglos `[[cant,costo],…]`, y Firestore no admite arreglos anidados; al guardar la compra con la nube conectada se lanzaba un error y el botón «Registrar compras» no hacía nada. Ahora `h` se guarda como `[{q,c}]` (`cuProm` sigue leyendo el formato viejo).
- `impReg` ahora atrapa cualquier error y lo muestra en rojo junto al botón; al terminar bien sube al inicio para ver el mensaje de éxito.

## 2026-10-30 (v80) — Compra de cerveza/refrescos por caja: errores visibles y bebidas nuevas
Desde: conversación de desarrollo de la app.
- Los avisos al registrar la compra (falta indicar cómo se pagó, falta cantidad o costo) ahora salen en rojo junto al botón «Registrar compras» y la pantalla baja hasta ellos; antes salían arriba y parecía que "no dejaba".
- Nuevo recuadro **➕ Agregar otra bebida / refresco** (nombre + piezas por caja): crea el concepto en Inventario (categoría Bebidas), y queda guardado en la lista (`BEBX`, Firestore `config/bebx`) para las siguientes compras.

## 2026-10-29 (v79) — Confirmar al quitar un gasto en el corte de caja
Desde: conversación de desarrollo de la app.
- Al quitar un gasto/ingreso del corte de caja (`delMov`) ahora se pregunta "¿Seguro que quieres quitar…?" mostrando concepto e importe; si se cancela no se borra nada. Después sigue la autorización normal.

## 2026-10-29 (v78) — Olla para café de olla (4 tazas)
Desde: conversación de desarrollo de la app.
- Nueva preparación **※ Olla café de olla** (rinde 4 tazas: café, piloncillo, canela; cantidades estimadas).
- Café > Café de olla ahora descuenta 1 taza de la olla en lugar del café suelto. "Agua para té" no cambia.

## 2026-10-29 (v77) — Aguas frescas ligadas a las tandas
Desde: conversación de desarrollo de la app.
- Agua fresca del menú: al elegir sabor (Jamaica, Horchata, Piña, Tamarindo) descuenta y costea la **tanda** correspondiente: Vaso 0.4 lt, Jarra 1 lt, Jarra 2 lt. Botella de agua no usa tanda.
- Sustituye al "Jarabe de sabor" genérico cuando hay sabor elegido (no se cuenta doble). Si no hay sabor, queda como antes.
- Constantes `AGUAT` / `AGUAT_L` en `recDe`.

## 2026-10-29 (v76) — Tandas de aguas frescas (4 litros)
Desde: conversación de desarrollo de la app.
- Nuevas preparaciones con costo: **※ Tanda agua de jamaica**, **de horchata**, **de piña** y **de tamarindo**; cada una rinde 4 litros (cantidades estimadas, ajustables).
- No se ligaron automáticamente a las aguas frescas del menú; solo son preparaciones con costo por litro.

## 2026-10-29 (v75) — Porción de camarones y Porción de ostión
Desde: conversación de desarrollo de la app.
- Renombrada **※ Porción camarones** → **※ Porción de camarones** (se migra solo en los dispositivos).
- Nueva **※ Porción de ostión** (0.1 kg estimado), ligada a la opción Ostiones de la Cerveza.

## 2026-10-29 (v74) — Preparaciones: Michelada, Porción camarones, Porción de clamato
Desde: conversación de desarrollo de la app.
- Nuevas preparaciones con costo: **※ Michelada**, **※ Porción camarones** y **※ Porción de clamato** (cantidades estimadas, ajustables en Recetas y costos).
- Ligadas solo al producto **Cerveza**: al elegir la opción Michelada, Camarón o Clamato se descuentan y se suman al costo. No afectan a otros productos con "Clamato" o "Camarón" (jugos, caldos, cócteles).
- `SALSA0` admite campo `n` (producto) y `salsaR` lo respeta; `migSalsas` agrega las nuevas reglas sin tocar las existentes.

## 2026-10-29 — conversación del desarrollo de la app (v73)
- Preparación nueva con costo: ※ Tanda de flan (rinde 6 pz de flan de postre), ligada a Postres → Flan napolitano (1 pz por venta). El huevo (0.04) que estaba directo en esa receta pasó a la tanda.

## 2026-10-29 — conversación del desarrollo de la app (v72)
- Preparaciones nuevas con costo: ※ Porción carne chile en nogada y ※ Salsa nogada, ligadas al estilo «En nogada» de Chiles (`SALSA0`). La carne molida (0.084) que estaba directo en la receta de Chiles pasó a la porción para no contarla doble.

## 2026-10-28 — conversación del desarrollo de la app (v71)
- Recetas y costos, agregar ingrediente: la lista de sugerencias vuelve a incluir las preparaciones/salsas base (※) y el buscador `insFind` las encuentra sin escribir el símbolo ※ (p. ej. «salsa vera» → ※ Salsa Veracruz).

## 2026-10-28 — conversación del desarrollo de la app (v70)
- Salsas por estilo (`salsaR`): no se agrega la salsa automática si la receta ya trae un ingrediente con el mismo nombre que la preparación (con o sin ※), para no contarla dos veces.

## 2026-10-28 — conversación del desarrollo de la app (v69)
- Preparaciones nuevas con costo: ※ Salsa enamorado y ※ Salsa en su tinta (esta envuelve a ※ Tinta de pulpo). Estilos «Enamorado» y «En su tinta» ligados en `SALSA0`; `migSalsas` actualiza «En su tinta» de ※ Tinta de pulpo a ※ Salsa en su tinta.

## 2026-10-28 — conversación del desarrollo de la app (v68)
- Preparaciones nuevas con costo: ※ Salsa crema chipotle, ※ Salsa cucaracha, ※ Porción coco y ※ Porción ranchero (las dos últimas son porciones, no salsas). Ligadas por estilo en `SALSA0` («Crema chipotle», «Cucaracha», «Coco», «Ranchero»); «Ranchero» pasa de ※ Salsa casera a ※ Porción ranchero (`migSalsas`).

## 2026-10-28 — conversación del desarrollo de la app (v67)
- Preparaciones nuevas con costo: ※ Salsa mantequilla, ※ Salsa ajillo y ※ Salsa enchilada (receta base editable). Se ligan por estilo en `SALSA0`: «Mantequilla», «Ajillo» y «Enchilad» (antes enchilada usaba la salsa guajillo; `migSalsas` lo actualiza sin tocar otros estilos).

## 2026-10-28 — conversación del desarrollo de la app (v66)
- Empanizado con papas: se limita a Filete y Camarones «a secas» (variante sin nombre); Filete Veracruz/Hawaiano/Relleno/Papillón y Camarones Brochetas/Combinado/Hawaiana/Reyna ya no incluyen papas ni muestran la versión empanizada.

## 2026-10-28 — conversación del desarrollo de la app (v65)
- Recetas y costos: en Camarones y Filete cada tarjeta muestra también «Versión empanizado(s)» con su costo y margen incluyendo las papas a la francesa.

## 2026-10-28 — conversación del desarrollo de la app (v64)
- Camarones y Filete: la opción «Empanizado(s)» incluye automáticamente la guarnición ※ Papas (porción de papas a la francesa) en la receta y en el descuento de inventario (`EMPAP` en `guar`). Nueva opción «Sin papas» para quitarla; «Con papas» no duplica la porción.

## 2026-10-28 — conversación del desarrollo de la app (v63)
- Las compras nuevas guardan quién las registró (campo `por`) y la pestaña Compras muestra el nombre.

## 2026-10-28 — conversación del desarrollo de la app (v62)
- Costo de insumos: ahora es el promedio ponderado de las últimas 5 compras (campo `h` en el insumo, función `cuProm`), no solo el de la última compra. La importación del Excel usa el mismo cálculo (`invAlta`).
- Al borrar una compra (pestaña Compras o control de compras en Reportes) el costo se recalcula con las compras que quedan (`recosto`); si no quedan, vuelve al costo base.

## 2026-10-28 — conversación del desarrollo de la app (v61)
- Compra manual en Inventario: ahora pregunta cómo se pagó (de la caja / aparte / ya registrada) y genera sola el gasto «Pago de compra» (mismo tratamiento que importar compras, así no se cuenta doble en el estado de resultados ni en el control de compras).
- Gasto en caja: campo opcional «¿Es compra de inventario?» (insumo + cantidad) que además suma a las existencias y registra la compra; ese gasto se guarda como «Pago de compra».
- Al registrar compras en inventario ya no se pierden el clasificador ni el nombre del concepto (se conserva el resto de sus datos).

## 2026-10-28 — Salsas por estilo, editables (conversación del curso)
- Nueva tarjeta **🌶️ Salsas por estilo** al inicio de Recetas y costos → Preparaciones: si la variante o una opción del platillo contiene la palabra, se descuenta la porción de la preparación. Se guarda en la nube (`config/salsas`) y se puede editar (palabra, preparación, cantidad, agregar/quitar).
- Valores iniciales: Diabla → salsa diabla 100 ml; Mojo → ajo dorado 30 g; Veracruz → salsa Veracruz 100 g; En su tinta → tinta de pulpo 100 ml; BBQ → salsa BBQ 100 ml; Enchilado/a → salsa guajillo 100 ml; Ranchero → salsa casera 100 g (`SALSA0`, `SALSAS`, `salsaR`).

## 2026-10-28 — Salsas y demás preparaciones con costo; platillos con arroz cocido (conversación del curso)
- Nuevas preparaciones con costo por tanda (cantidades estimadas a partir de los ingredientes del procedimiento, editables): pico de gallo, harina preparada (solo 10 kg de harina, no 20), ajo dorado, salsas diabla, Veracruz, mango, tamarindo, vino tinto, espinaca, BBQ, guajillo y casera, tinta de pulpo, huevo para empanizado y pozole.
- Platillo Arroz usa arroz cocido (solo 385 g, con plátano y a la tumbada 180 g, con mariscos/camarón/pulpo/almeja 280 g). Pollo y res toma la guarnición de arroz (se quita con «Sin arroz»).
- `prepRes`: un ingrediente ya no se puede ligar por parecido a una preparación (evitaba que «Capsu» o «Vino tinto» se ligaran a su propia salsa), y el parecido por 5 letras exige que el insumo empiece igual (evita «Harina de trigo» → «Tortillas de harina»).

## 2026-10-28 — Arroz por tanda, sazonador combinado y agua bendita con costo (conversación del curso)
- **※ Arroz cocido**: tanda de 2 kg de arroz crudo (aceite, ajo, cebolla, sal, Knorr Suiza, agua bendita); rinde ~5.5 kg cocido. La guarnición de arroz ahora es 180 g de arroz cocido (≈ los mismos 65 g crudos de antes).
- **※ Sazonador combinado** (1 lt Maggi + 1 lt salsa inglesa + 1 lt agua, rinde 3 lt) y **※ Agua bendita** (3 kg ajo, laurel, canela, clavo, pimienta, 6 lt agua; rinde ~8.5 lt).
- Raspa y ceviche usan estas preparaciones en lugar de los nombres sueltos «Combinado»/«Agua bendita».
- `prepRes`: el parecido por las primeras 5 letras ya no puede caer en una preparación (evita que «Salsa inglesa» se ligue a la salsa capsu).

## 2026-10-28 — Ceviche preparado con tilapia (conversación del curso)
- Nueva preparación **※ Ceviche preparado** según la receta de la casa (5 filetes de tilapia, cuaresmeño, cebolla morada, pepino, morrones, vinagre, combinado y agua bendita a flanera = 150 ml, sal, orégano, jugo de 20 limones, 10 aceitunas); rinde ~1.4 kg (estimado, editable).
- El ceviche ya no se descuenta como raspa: cóctel de ceviche, tostada de ceviche y campechano con ceviche usan el ceviche preparado (`SWAPP`, `SUBM`).
- Combinado y agua bendita se agregan también a la raspa; como son preparaciones de la casa, solo se ligan a un insumo con el nombre exacto (`PREXACT`) para no confundirse con otros (p. ej. «Aguacate»).

## 2026-10-28 — Marlin preparado y raspa de pescado con costo (conversación del curso)
- Nuevas preparaciones con costo: **※ Marlin preparado** (tanda de 750 g de marlin, rinde ~1.3 kg) y **※ Raspa de pescado** (tanda de 2 kg de raspa, rinde ~2.1 kg), con cantidades estimadas a partir del procedimiento.
- Las recetas que usaban «Marlin» crudo (quesadillas, tostada) ahora usan el marlin preparado; las quesadillas de pescado usan la raspa preparada (`SWAPP`). El cóctel de ceviche sigue con raspa cruda.
- Tostada de marlin: sus 80 g ahora se descuentan como marlin preparado.

## 2026-10-27 — Arreglo: los cambios a las preparaciones no se guardaban (conversación del curso)
- La nube (Firestore) no acepta listas dentro de listas, y las preparaciones se mandaban así; el error se tragaba en silencio y los cambios vivían solo en la memoria del celular hasta recargar o actualizar.
- Ahora se guardan como `{i,q}` (`prepOut`) y se leen de vuelta con `prepIn` (acepta también el formato viejo). Si la nube rechaza el guardado, la app muestra un aviso.

## 2026-10-27 — Base paella y arroz en el pulpo (conversación del curso)
- Nueva preparación **※ Base paella** (olla de 4.5 kg, receta del archivo de costos: aceite, cabeza de lomo, tocineta, muslo de pollo, salchicha, jaiba, arroz precocido, almejas, morrón y 5 tiras de pescado).
- Paella Chica lleva 0.45 kg de base y Paella Grande 0.65 kg (renglón «Arroz preparado» del archivo). Se quitaron arroz y almeja sueltos de la receta porque ya vienen dentro de la base; pacotilla chica 0.02 kg.
- La orden de Pulpo lleva guarnición de arroz automáticamente (se quita con «Sin arroz»). Mapas `PAELLA0` y `ARROZ0`.

## 2026-10-27 — conversación del curso de administración (v53)
- Preparaciones: al editar el costo, el campo para agregar insumo ya tiene el mismo buscador por letras que las recetas (lista de insumos y preparaciones).
- Nueva preparación «※ Ensalada base» (rinde 20 porciones: zanahoria 1 kg, pepino 0.6, jícama 0.6, jitomate 0.6, aguacate 0.4, naranja 0.7 kg; pesos estimados).
- Guarniciones como preparaciones editables: «※ Arroz (guarnición)» 67 g de arroz, «※ Papas (guarnición)» 150 g, «※ Plátano (guarnición)» 80 g.
- Pescaditos: las opciones Con arroz / Con ensalada / Con papas / Con todo / combinaciones / Con plátano descuentan su guarnición (`GUARM`, `guar`).
- Mojarra, camarones, filete y pollo y res incluyen arroz y ensalada base salvo «Sin arroz» / «Sin ensalada»; «Con papas» y «Con plátano» agregan la suya.
- Las recetas muestran una nota 🍽 con las guarniciones y botones para ir a cada preparación.
- Si se quita un ingrediente automático (caldo, capsu, guarnición, tortilla) de una receta, se respeta y ya no vuelve a agregarse.

## 2026-10-27 — conversación del curso de administración (v52)
- Nueva preparación con costo «※ Salsa capsu» (rinde 14 L): ½ bote de capsu, 1 L de Mirinda, piloncillo (~300 g) y canela (~30 g), según el procedimiento guardado.
- Los cócteles agregan solos la salsa capsu si su receta no la trae: chico 0.10 L, grande 0.20 L, bola 0.35 L (camarón, campechano, ceviche, jaiba, pulpo); vuelve a la vida 0.10/0.20 L (`CAPSU0`). Con la opción «Sin capsu» no se descuenta.
- Las preparaciones encuentran el insumo aunque el nombre del inventario sea distinto (p. ej. «Canelon de kilo» para canela).

## 2026-10-27 — conversación del curso de administración (v51)
- Recetas y costos: los ingredientes que son preparación (Caldo base, Sazón) muestran el botón «Ver preparación», que lleva a su ficha en Preparaciones.
- El buscador de recetas también encuentra las preparaciones con costo (por nombre o por ingrediente, p. ej. «jitomate»).

## 2026-10-27 — conversación del curso de administración (v50)
- Preparaciones con costo (sub-recetas): «※ Sazón» (rinde 14 L: jitomate, cebolla, ajo, guajillo, puré de tomate, poro, apio, aceite) y «※ Caldo base» (rinde 15 L: cabeza de camarón, epazote, retazo, sazonador, sal y 3.5 L de sazón), tomadas del Excel de costos. En Recetas y costos → Preparaciones se ve el costo por tanda y por litro, y se pueden editar cantidades, rendimiento e insumos (se guarda en config/prepc).
- Las preparaciones se pueden usar como ingrediente en cualquier receta; al vender, el inventario descuenta sus insumos crudos en proporción (`expP`).
- Caldos, consomés y sopas agregan solos el caldo base si su receta no lo trae: caldo de camarón y de pescado 0.45/0.75 L, combinado 0.4/0.7 L, consomé 0.5 (solo) y 0.45 L, sopas 0.65/0.75 L (`CALDO0`).

## 2026-10-27 — conversación del curso de administración (v49)
- Cóctel campechano: la opción elegida cambia el marisco que se descuenta. Sin opción o «Cam/ost» = camarón + ostión; «Cam/pul» = camarón + pulpo; «Jaiba», «Surimi» y «Ceviche» (raspa) reemplazan al ostión. Si se eligen varias, se reparte la porción entre ellas. Aplica a chico, grande y bola (`SUBM`, `subM`).
- El costo por línea de la ingeniería de menú toma en cuenta esas opciones.

## 2026-10-27 — conversación del desarrollo de la app (v48)
- Recetas y costos: al editar una receta, tocar un insumo carga su cantidad para modificarla directo; el buscador de insumo es un cuadro de texto (escribe una letra y encuentra el más cercano, sin acentos).

## 2026-10-27 — conversación del curso de administración (v47)
- Quesadilla: la variante «Esp/otro» se divide en «Esp/pescado», «Esp/marlin» y «Esp/jaiba» ($32 cada una) para que el inventario descuente el marisco correcto. Receta inicial: 28 g del marisco + 12 g de queso Oaxaca (pendiente de pesar en cocina).
- Toda quesadilla descuenta 1 tortilla de maíz (50 g si el insumo está en kg, 1 pieza si está en piezas), aunque su receta guardada no la tenga.
- Recetas por defecto de la quesadilla realineadas al nuevo orden de variantes.
- Ingeniería de menú: solo usa la variante guardada en la línea si coincide con el texto del ticket (las ventas viejas no se confunden al cambiar variantes).

## 2026-10-27 — conversación del curso de administración (v46)
- Cortesías y consumo interno: al agregar un platillo se puede marcar «🎁 Cortesía / consumo interno» (cortesía a cliente, consumo del personal, uso en cocina). Se cobra en $0, descuenta inventario, pide NIP de administrador y aparece en el reporte.
- Ingeniería de menú: reconoce la variante sin nombre (p. ej. «Camarones» cualquier preparación) y usa la variante guardada en la línea; antes contaba de menos.
- Se agregan `CLAUDE.md` (reglas para no perder cambios entre conversaciones) y este registro.

## 2026-10-25 a 2026-10-27 — conversación del desarrollo de la app (v39 a v45, registrado después)
- Recetas del Excel cargadas (ingredientes y procedimiento por platillo + pestaña «Preparaciones»); buscador en Recetas y en Reporte de costos.
- Préstamos al personal (préstamo / abono / descuento de nómina) con saldos por empleado; no cuentan como gasto.
- Aguacate relleno «Uno y uno»; agotados de agua fresca por sabor; mover mesa a una mesa abierta (suma la cuenta).
- Confirmación al dar de baja merma; pestaña Compras con opción de borrar una compra; gastos fijos con monto (+ Netflix, Internet, Predial).
- Teclado «Siguiente»: la pantalla ya no se redibuja al cambiar de campo (cambio en el manejador de `change` y `draw`).
- Corte de caja: el periodo va desde el último corte (no desde las 00:00) y el fondo inicial es el último conteo físico.

## Antes de esta fecha
Cambios subidos a mano sin registro (corte de caja, pestaña Compras, recetas y costos, gastos fijos, estado de resultados, etc.).
