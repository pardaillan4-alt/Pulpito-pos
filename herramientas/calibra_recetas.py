#!/usr/bin/env python3
"""Calibración de recetas con conteos físicos (Púlpito POS).

Compara, para cada insumo contado dos veces, el consumo real
(contado al inicio + compras - mermas - contado al final) contra lo que
descuentan las recetas por lo vendido en ese periodo (con la misma lógica
del POS, ejecutando index.html en un navegador sin pantalla).
Con eso propone el factor de ajuste por insumo (config/ajrec), moviéndolo
solo la mitad del camino hacia el dato real cada vez.

Uso:
  PULPITO_CORREO=... PULPITO_CLAVE=... python3 calibra_recetas.py [--aplicar] [--dias 21] [--revisar]

Sin --aplicar solo imprime el resultado en JSON (no escribe nada).
Con --aplicar escribe config/ajrec (requiere que la regla de Firestore
permita a ese usuario escribir ese documento).
Lecturas aproximadas: recetas, insumos y config completas (~300) + líneas,
compras y mermas solo del periodo entre conteos (~150 por día).
"""
import asyncio, json, os, sys, time, urllib.request, pathlib

KEY = "AIzaSyC4DpdS49DUpKBT2agRdLaS-na9vBh0DGY"
PROJ = "pulpito-pos"
BASE = f"https://firestore.googleapis.com/v1/projects/{PROJ}/databases/(default)/documents"
HTML = pathlib.Path(__file__).resolve().parent.parent / "index.html"
PASO = 0.5           # fracción del camino hacia el dato real que se mueve cada vez
MIN_F, MAX_F = 0.4, 1.0   # nunca se sube arriba de 1: usar más de lo que dice la receta se reporta como faltante, no se ajusta
TOL = 0.08           # diferencias menores a 8% no se ajustan
UNID = ("kg", "l", "lt", "litro", "litros")   # solo insumos que se pesan/miden: en piezas u órdenes la diferencia es merma o captura, no receta
MIN_TEO = 1.0        # consumo mínimo según recetas en el periodo para ajustar
RANGO_OK = (0.35, 2.5)  # fuera de esto se marca para revisar, no se ajusta
AJ0_AT = 1795543200000  # 24/11/2026 12:00 (CDMX): valores iniciales de AJ0 en index.html
CONTEO_POR = ("muvus6h50t48",)  # solo conteos completos de Jorge (los de Panzón para su lista no incluyen vitrina ni producción)


def post(url, data, tok=None):
    h = {"Content-Type": "application/json"}
    if tok: h["Authorization"] = "Bearer " + tok
    return json.load(urllib.request.urlopen(urllib.request.Request(url, json.dumps(data).encode(), h)))


def login():
    r = post(f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={KEY}",
             {"email": os.environ["PULPITO_CORREO"], "password": os.environ["PULPITO_CLAVE"], "returnSecureToken": True})
    return r["idToken"]


def val(v):
    k, x = next(iter(v.items()))
    if k == "mapValue": return {a: val(b) for a, b in x.get("fields", {}).items()}
    if k == "arrayValue": return [val(b) for b in x.get("values", [])]
    if k == "integerValue": return int(x)
    if k == "nullValue": return None
    return x


def enc(v):
    if isinstance(v, bool): return {"booleanValue": v}
    if isinstance(v, int): return {"integerValue": str(v)}
    if isinstance(v, float): return {"doubleValue": v}
    if isinstance(v, str): return {"stringValue": v}
    if isinstance(v, dict): return {"mapValue": {"fields": {a: enc(b) for a, b in v.items()}}}
    if isinstance(v, list): return {"arrayValue": {"values": [enc(b) for b in v]}}
    return {"nullValue": None}


def todo(tok, col):
    out, pt = [], ""
    while True:
        u = f"{BASE}/{col}?pageSize=300" + (f"&pageToken={pt}" if pt else "")
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"Authorization": "Bearer " + tok})))
        for doc in d.get("documents", []):
            out.append({"id": doc["name"].split("/")[-1], "d": {a: val(b) for a, b in doc.get("fields", {}).items()}})
        pt = d.get("nextPageToken")
        if not pt: return out


def rango(tok, col, a, b):
    f = [{"fieldFilter": {"field": {"fieldPath": "at"}, "op": op, "value": {"integerValue": str(int(t))}}}
         for op, t in (("GREATER_THAN_OR_EQUAL", a), ("LESS_THAN", b))]
    q = {"structuredQuery": {"from": [{"collectionId": col}], "where": {"compositeFilter": {"op": "AND", "filters": f}}}}
    res = post(f"{BASE}:runQuery", q, tok)
    return [{**{k: val(v) for k, v in r["document"].get("fields", {}).items()}} for r in res if r.get("document")]


def handler(src, col):
    tag = f'c.collection("{col}").onSnapshot('
    j = src.index(tag) + len(tag); d = 0; k = j
    while True:
        ch = src[k]
        if ch in "({[": d += 1
        elif ch in ")}]":
            if d == 0: break
            d -= 1
        k += 1
    return src[j:k]


JS = """(a)=>{const D=a.D,snap=x=>({docs:x.map(y=>({id:y.id,data:()=>JSON.parse(JSON.stringify(y.d))}))});window.catFix=()=>{};
(eval(a.cfg))(snap(D.cfg));(eval(a.ins))(snap(D.ins));(eval(a.rec))(snap(D.rec));
const out=[];D.L.forEach(l=>{if(l.anul)return;const r=lineRec(l);if(!r)return;let ex;try{ex=ajR(expP(recDe(r.it,r.vi,r.ms)))}catch(e){return}ex.forEach(([i,q])=>out.push([i,q*r.q,l.at]))});
const AJF={};Object.keys(AJ).forEach(k=>{AJF[k]=AJ[k]/((typeof FIX!="undefined"&&+FIX[k]>0)?+FIX[k]:1)});return {out,aj:AJF,fix:(typeof FIX!="undefined"?FIX:{})}}"""


async def teorico(D):
    from playwright.async_api import async_playwright
    src = HTML.read_text(encoding="utf-8")
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.route("**/*", lambda r: r.continue_() if r.request.url.startswith("file:") else r.abort())
        await pg.goto(HTML.as_uri()); await pg.wait_for_timeout(1200)
        r = await pg.evaluate(JS, {"D": D, "cfg": handler(src, "config"), "ins": handler(src, "insumos"), "rec": handler(src, "recetas")})
        await b.close(); return r


def main():
    aplicar = "--aplicar" in sys.argv
    dias = int(sys.argv[sys.argv.index("--dias") + 1]) if "--dias" in sys.argv else 21
    tok = login(); ahora = time.time() * 1000; a0 = ahora - dias * 864e5
    cn = sorted(rango(tok, "conteos", a0, ahora + 1), key=lambda c: c["at"])
    # para cada insumo, TODOS sus conteos dentro del periodo (por defecto 21 días): se compara del primero al último,
    # así el ajuste usa 2-3 semanas juntas y no brinca con una sola semana (14 dic: la raspa salió +45% y −49% en semanas seguidas
    # por cuándo se prepara la tanda, y sumadas cuadraban). Las recetas se calculan con los factores de HOY, así que
    # real ÷ recetas dice cuánto hay que mover el factor actual.
    pares = {}
    for c in cn:
        if c.get("por") not in CONTEO_POR:
            continue
        for r in c.get("rows", []):
            pares.setdefault(r["n"], []).append((c["at"], r))
    cfg = todo(tok, "config")
    ult = next((int(c["d"].get("at") or 0) for c in cfg if c["id"] == "ajrec"), 0) or AJ0_AT
    if "--revisar" in sys.argv: ult = 0  # solo para revisar a mano: ignora la fecha de la última calibración
    # solo insumos con un conteo posterior a la última calibración (hay información nueva); periodo = primer y último conteo
    pares = {n: [v[0], v[-1]] for n, v in pares.items() if len(v) >= 2 and v[-1][0] > ult and v[-1][0] - v[0][0] > 864e5 * 5}
    if not pares:
        print(json.dumps({"ok": True, "mensaje": "No hay insumos con dos conteos en el periodo", "ajustes": []}, ensure_ascii=False)); return
    ini = min(v[0][0] for v in pares.values()); fin = max(v[1][0] for v in pares.values())
    D = {"cfg": cfg, "ins": todo(tok, "insumos"), "rec": todo(tok, "recetas"),
         "L": rango(tok, "lineas", ini, fin + 1)}
    Cp = rango(tok, "compras", ini, fin + 1); Me = rango(tok, "mermas", ini, fin + 1)
    T = asyncio.run(teorico(D)); aj = T["aj"]
    res = []; nuevo = {k: v for k, v in aj.items()}
    for n, ((a, r0), (b, r1)) in pares.items():
        comp = sum(float(x["q"]) * (float(x.get("r") or 1)) for x in Cp if x["n"] == n and a <= x["at"] < b)  # r = rendimiento (parte aprovechable)
        mer = sum(float(x["q"]) for x in Me if x["n"] == n and a <= x["at"] < b)
        teo = sum(q for i, q, t in T["out"] if i == n and a <= t < b)
        real = float(r0["fis"]) + comp - mer - float(r1["fis"])
        f0 = float(aj.get(n, 1) or 1)
        fila = {"insumo": n, "u": r1.get("u", ""), "desde": a, "hasta": b, "compras": round(comp, 3), "mermas": round(mer, 3),
                "recetas": round(teo, 3), "real": round(real, 3), "factor_actual": f0}
        u = str(r1.get("u", "")).lower().strip()
        fx = float((T.get("fix") or {}).get(n) or 1)
        if fx != 1:
            teo_f = teo / fx  # lo que piden las recetas sin el factor medido
            fila["nota"] = f"factor medido fijo ×{fx:.3f} (no se calibra); con él, real ÷ recetas = {real/teo:.2f}" if teo > 0 else "factor medido fijo (no se calibra)"
            fila["real_entre_recetas"] = round(real / teo, 3) if teo > 0 else None
            if teo > 0 and real / teo > 1 + TOL:
                cu = float(r1.get("cu") or 0); fila["faltante"] = round(real - teo, 3); fila["faltante_pesos"] = round((real - teo) * cu, 2)
            res.append(fila); continue
        if teo <= 0 or real <= 0:
            fila["nota"] = "sin ventas con receta o consumo real no positivo; no se ajusta"
        else:
            ratio = real / teo; fila["real_entre_recetas"] = round(ratio, 3)
            if u not in UNID:
                fila["nota"] = "se cuenta por pieza/orden: la diferencia es merma, cortesía o compra sin capturar, no receta"
            elif teo < MIN_TEO:
                fila["nota"] = "poco consumo en el periodo; se espera más información"
            elif not (RANGO_OK[0] <= ratio <= RANGO_OK[1]):
                fila["nota"] = "diferencia demasiado grande para ser receta: revisar compras, unidad o conteo"
            elif ratio > 1 + TOL:
                cu = 0.0
                try: cu = float(r1.get("cu") or 0)
                except Exception: pass
                fila["faltante"] = round(real - teo, 3); fila["faltante_pesos"] = round((real - teo) * cu, 2)
                fila["nota"] = "FALTANTE: se usó más de lo que piden las recetas. No se ajusta: puede ser merma sin registrar, porción de más o robo"
                if f0 < 1: fila["factor_nuevo"] = round(min(1.0, f0 * (1 + PASO * (ratio - 1))), 3); nuevo[n] = fila["factor_nuevo"]
            elif abs(ratio - 1) >= TOL:
                f1 = min(MAX_F, max(MIN_F, f0 * (1 + PASO * (ratio - 1))))
                fila["factor_nuevo"] = round(f1, 3); nuevo[n] = round(f1, 3)
        res.append(fila)
    salida = {"ok": True, "periodo": [ini, fin], "ajustes": res, "factores": nuevo}
    if aplicar:
        nota = "calibrado " + time.strftime("%d/%m/%Y")
        body = {"fields": {"f": enc({k: float(v) for k, v in nuevo.items()}), "nota": enc(nota), "at": enc(int(ahora))}}
        req = urllib.request.Request(f"{BASE}/config/ajrec?updateMask.fieldPaths=f&updateMask.fieldPaths=nota&updateMask.fieldPaths=at", json.dumps(body).encode(),  # no borra rend
                                     {"Content-Type": "application/json", "Authorization": "Bearer " + tok}, method="PATCH")
        urllib.request.urlopen(req); salida["aplicado"] = nota
    print(json.dumps(salida, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
