# Pruebas automáticas del POS

Prueban el POS en un celular simulado (Chromium con Playwright), sin tocar la base de datos real.

- `fakefb.js`: Firebase de mentira. Registra cada lectura en vivo y cada escritura, y permite simular fallas (`window.__FAIL`).
- `t1.py`: pedido (buscador, barra «Por enviar», ventana de opciones), cocina, Más, avisos y lecturas de pagos y movimientos.
- `t2.py`: flujos completos: cobrar, pendientes sin enviar, cortesía, cocina con pantalla encendida y sonido, y todas las pantallas de Más.
- `t3.py`: cobro con barra fija, aviso de «no se guardó», encabezado y pantallas plegables.
- `t4.py` y `t5.py`: con el Firebase REAL (sin red). Revisan que el detector de fallas no rompa nada y que las acciones comunes no manden datos inválidos.
- `t6.py`: menú y «Más pedidos», confirmaciones del POS, botones de anular y respaldo en Excel.
- `t7.py`: paquete 4 (v130): aviso al mesero, agotados que se borran solos, recibir mercancía y «Por costear» (también al importar el Excel), cierre del día, pantallas más ligeras, resumen del día en el corte y reportes rápidos de mes y año.
- `t8.py`: v131: imprimir o no la comanda al enviar (imprimir todo, solo bebidas, no imprimir) y quién puede cambiarlo.
- `t9.py`: v132 (prueba): aviso «Listo» con la pantalla apagada por ntfy (configurar, mandar prueba, aviso al marcar listo, Deshacer, quitar).
- `t17.py`: v154: pedidos por internet (el POS publica el menú, la página `/pedir/` arma y manda el pedido, el POS lo acepta o rechaza; limpieza de lo que escribe el cliente).
- `t18.py`: v160/v164: «🔄 Actualizar» reinicia la app, nunca se usa disableNetwork/enableNetwork, recuperación cuando Firebase se traba (reinicio y «Reparar este celular»), «Primer uso» no sale en un celular con usuarios, aviso al mesero si su comanda no sale.
- `t19.py`: v173: descuento de inventario por comanda (una resta por insumo, mismo total que antes), anular/costo de servicio con increment, redondeo de lo que llega de la nube, «Reintentar» repite la misma resta. El Firebase de prueba devuelve `{__fv:"increment",n}`.

Cómo correrlas (Python 3 con Playwright y Chromium; `t6.py` usa openpyxl):

    python3 herramientas/pruebas/t1.py                      # prueba el index.html del repositorio
    python3 herramientas/pruebas/t1.py /ruta/a/index.html   # prueba otro archivo

Para `t4.py` y `t5.py` hace falta el SDK real de Firebase 10.12.2 en esta carpeta:

    cd herramientas/pruebas && npm install firebase@10.12.2

(o la variable `FIREBASE_NM` con la carpeta `node_modules/firebase`). Cada prueba termina con «FALLAS: 0» si todo está bien.
- `t23.mjs`: v180: lecturas a la medida (quién lee en vivo, inventario y recetas guardados, avisos entre celulares, sin internet, cuota agotada). Corre con `node herramientas/pruebas/t23.mjs`, sin navegador; usa `sim.mjs` (varios celulares y un Firestore de mentira que cuenta lecturas).
- `t20.py`: v174: salsas y preparaciones agotadas (bloquean las opciones que las usan, confirmación, página web, «Ya hay», se borran a las 5:00, botón en Cocina).
- `t24.mjs`: v182: contador de lecturas (cuenta contra lo cobrado en un domingo simulado, costo del contador, cambio de día, sin cuota y con la memoria llena). Corre con `node herramientas/pruebas/t24.mjs`.
