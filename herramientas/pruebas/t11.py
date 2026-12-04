# v144: el documento de cada insumo en Firebase es su POSICIÓN en la lista INS (función dk).
# Si alguien inserta o quita un insumo a la mitad, todos los de abajo se guardan en el lugar del vecino
# (pasó en v142 con «Valle mango»). Esta prueba fija el orden: los nuevos van SIEMPRE al final de NEWI.
from playwright.sync_api import sync_playwright
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(D, '..', '..', 'index.html'))
FAKE = open(D + '/fakefb.js').read()
# Orden de los 88 insumos fijos hasta v141 (posición = documento en Firebase). NO CAMBIAR.
FIJOS = ["Pescadito", "Filete", "Mojarra", "Pacotilla", "Camarón para caldo", "Pulpo", "Jaiba entera", "Almeja", "Ostión", "Calamar", "Caracol", "Aguacate", "Limón", "Jitomate", "Cebolla", "Queso Oaxaca", "Surimi", "Pulpa de jaiba", "Raspa", "Arroz", "Papa", "Plátano macho", "Huevo", "Pechuga", "Bistec", "Milanesa", "Pata de mula", "Corona", "Modelo", "Refresco", "Marlin", "Atún", "Carne molida", "Durazno lata", "Chongos", "Jarabe de sabor", "Naranja", "Jugo de piña", "Clamato", "Café", "Vino", "Mojarra grande", "Calamar rojo", "Camarón para orden", "Empanada", "Ostión en concha", "Ceviche", "Victoria", "Negra Modelo", "Pacífico", "Modelo Especial", "Coca", "Coca sin azúcar", "Sidral", "Tehuacán", "Sangría", "Boing mango", "Boing guayaba", "Valle guayaba", "Fresca", "Mundet rojo", "Squirt", "Fanta", "Sprite", "Lechuga", "Pepino", "Morrón", "Ajo", "Cuaresmeño", "Cilantro", "Jícama", "Epazote", "Poro / apio", "Zanahoria", "Cebolla morada", "Hierbas de olor", "Tocino", "Crema Lincoln", "Chipotle lata", "Aceite", "Codillo", "Cabeza de lomo", "Muslo", "Maíz pozolero", "Salchicha", "Alón", "Tortillas de harina", "Jamón"]
T0 = 1796395140000  # 4 dic 2026 8:39 a. m. (salió v142)
Q = [{'p': 'insumos/71', 'o': 'update', 'a': [{'q': 1}], 'w': 'error not-found', 't': 1796395740000}, {'p': 'insumos/88', 'o': 'update', 'a': [{'q': 2}], 'w': 'error not-found', 't': 1796395840000}, {'p': 'insumos/12', 'o': 'update', 'a': [{'q': 3}], 'w': 'error not-found', 't': 1796395840000}, {'p': 'insumos/71', 'o': 'update', 'a': [{'q': 4}], 'w': 'error x', 't': 1796308740000}, {'p': 'lineas/abc', 'o': 'update', 'a': [{'ent': True}], 'w': 'error x', 't': 1796395840000}]
fails = []
def ck(c, m):
    print(('OK   ' if c else 'FALLA') + ' ' + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 390, 'height': 844}); pg.add_init_script(FAKE)
    pg.add_init_script("try{if(!sessionStorage.getItem('q1')){localStorage.setItem('fsq',JSON.stringify(%s));sessionStorage.setItem('q1','1')}}catch(e){}" % json.dumps(Q))
    pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file://" + SRC); pg.wait_for_timeout(1300)
    nom = pg.evaluate("INS.slice(0,88).map(i=>i[0])")
    mal = [f"{k}: {FIJOS[k]} != {nom[k] if k < len(nom) else '-'}" for k in range(88) if k >= len(nom) or nom[k] != FIJOS[k]]
    ck(not mal, 'los 88 insumos fijos siguen en su lugar ' + str(mal[:3]))
    ids = pg.evaluate("INS.slice(0,88).map((i,k)=>dk(k))")
    ck(ids == [str(k) for k in range(88)], 'cada uno se guarda en su mismo documento de siempre (0 a 87)')
    vm = pg.evaluate("(()=>{const k=INS.findIndex(i=>i[0]=='Valle mango');return [k,k>=0?dk(k):null]})()")
    ck(vm[0] >= 88 and vm[1] == 'vmango', f'«Valle mango» va al final y con su propio documento ({vm})')
    todos = pg.evaluate("INS.map((i,k)=>dk(k))")
    ck(len(set(todos)) == len(todos), 'ningún documento lo comparten dos insumos')
    q = pg.evaluate("FSQ.map(f=>f.p+'@'+(f.t>=%d?'hoy':'antes'))" % T0)
    ck('insumos/71@hoy' not in q and 'insumos/88@hoy' not in q, 'se quitan de «Reintentar» los cambios que iban al insumo equivocado')
    ck('insumos/12@hoy' in q and 'insumos/71@antes' in q and 'lineas/abc@hoy' in q, 'lo demás se queda para reintentar ' + str(q))
    ck(not errs, 'sin errores de JavaScript ' + str(errs[:2]))
    b.close()
print('FALLAS:', len(fails))
