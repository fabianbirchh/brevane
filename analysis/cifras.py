"""Calcula las cifras de docs/entender-brevane.md y las guarda en docs/cifras.md.

    python3 analysis/cifras.py
"""
from collections import Counter, defaultdict
from statistics import mean, median

from brevane import *

V = cargar_visitas()
A = [v for v in V if v["dia"] >= DESDE]
SEDES = ("IDF", "LYON")
filas = []


def apunta(grupo, dato, valor, como):
    filas.append((grupo, dato, valor, como))


def n(x):
    return f"{x:,.0f}".replace(",", ".")


def pct(x):
    return f"{100 * x:.1f} %".replace(".", ",")


# --- Comprobación del cálculo de precios
for s in SEDES:
    x = [v for v in V if v["sede"] == s and v["facturado"] is not None and not v["factura_deducida"]]
    apunta("Fiabilidad", f"Facturas de visita que nuestro cálculo clava, {s}", f"{pct(mean(abs(v['facturado'] - v['tocaba']) <= 1 for v in x))} de {n(len(x))}", "diferencia de 1 € o menos, 24 meses")
apunta("Fiabilidad", "Facturas de Lyon sin número de parte", n(sum(v["factura_deducida"] for v in V)), "emparejadas por cliente, fecha e importe")
apunta("Fiabilidad", "Visitas de París con duración cero o negativa", n(sum(v["min"] is not None and v["min"] <= 0 for v in V)), "error de los datos")

# --- Ingresos
ingresos = Counter()
for r in facturas_idf:
    if fecha(r["date_facture"]) >= DESDE:
        ingresos[r["nature"]] += numero(r["montant_ht"])
for r in facturas_lyon:
    if fecha(r["Date"]) >= DESDE:
        ingresos[r["Nature"].lower()] += numero(r["Total HT"])
for naturaleza, total in ingresos.most_common():
    apunta("Ingresos", f"Facturas de tipo {naturaleza}", f"{n(total)} €", f"{pct(total / sum(ingresos.values()))} de {n(sum(ingresos.values()))} €")

# --- Reparaciones
for s in SEDES:
    d = [v for v in A if v["sede"] == s and v["tipo"] == "depannage" and v["estado"] == "terminee"]
    r = [v for v in A if v["sede"] == s and v["tipo"] == "revisite"]
    apunta("Reparaciones", f"Averías atendidas, {s}", n(len(d)), "visitas terminadas")
    apunta("Reparaciones", f"Resueltas a la primera, {s}", pct(mean(v["resultado"] == "resolu" for v in d)), "resultado resolu")
    apunta("Reparaciones", f"Segundas visitas por avería, {s}", pct(len(r) / len(d)), f"{n(len(r))} segundas visitas, anuladas incluidas")
    apunta("Reparaciones", f"Averías paradas por falta de pieza, {s}", n(sum(v["resultado"] == "piece_a_commander" for v in d)), "resultado piece_a_commander")
r = [v for v in A if v["tipo"] == "revisite" and v["estado"] != "annulee"]
horas = sum(max(0, v["min"] or 0) + (v["viaje"] or 0) for v in r) / 60
apunta("Reparaciones", "Horas en segundas visitas", n(horas), f"{n(len(r))} visitas no anuladas; Lyon no apunta el viaje, así que es un mínimo")
p1 = defaultdict(list)
for v in A:
    if v["sede"] == "IDF" and v["tipo"] == "depannage" and v["prioridad"] == "P1" and v["estado"] == "terminee":
        p1[v["formula"] or "sin contrato"].append((datetime.fromisoformat(v["inicio"]) - datetime.fromisoformat(v["pedida"])).total_seconds() / 3600)
for f in ("Premium", "sin contrato"):
    apunta("Reparaciones", f"Urgencias P1 atendidas en 4 h, {f}, IDF", pct(mean(h <= 4 for h in p1[f])), f"{n(len(p1[f]))} urgencias; Premium promete 4 h")

# --- Facturación
for s in SEDES:
    viejas = [v for v in V if v["sede"] == s and v["facturado"] is None and v["tocaba"] > 0 and SEIS_SEMANAS - timedelta(days=365) <= v["dia"] < SEIS_SEMANAS]
    nuevas = [v for v in V if v["sede"] == s and v["facturado"] is None and v["tocaba"] > 0 and v["dia"] >= SEIS_SEMANAS]
    apunta("Facturación", f"Perdido en 12 meses sin facturar, {s}", f"{n(sum(v['tocaba'] for v in viejas))} €", f"{len(viejas)} visitas de más de 6 semanas")
    apunta("Facturación", f"Sin facturar, pero aún a tiempo, {s}", f"{n(sum(v['tocaba'] for v in nuevas))} €", f"{len(nuevas)} visitas; parte es el retraso normal")
olvidadas = []
for v in A:
    if v["sede"] == "LYON" and v["estado"] == "terminee" and v["resultado"] == "resolu" and v["formula"] != "Premium" and re.search(r"rempla|chang", v["texto"], re.I):
        faltan = (set(REF.findall(v["texto"].upper())) & set(catalogo)) - {p for p, _ in v["piezas"]}
        if faltan and v["facturado"] is not None and abs(v["facturado"] - v["tocaba"]) <= 1.5:
            olvidadas.append(sum(numero(catalogo[p]["prix_vente_ht"]) for p in faltan))
apunta("Facturación", "Piezas cambiadas en Lyon y no cobradas", f"{n(sum(olvidadas))} €", f"{len(olvidadas)} partes: la pieza está en el texto, no en el registro ni en la factura")
demas = [v for v in A if v["sede"] == "LYON" and v["formula"] and v["facturado"] is not None and not v["factura_deducida"] and v["facturado"] - v["tocaba"] > 1]
apunta("Facturación", "Cobrado de más a clientes con contrato, LYON", f"{n(sum(v['facturado'] - v['tocaba'] for v in demas))} €", f"{len(demas)} facturas")
for nombre, x in (("IDF con papel", [v for v in V if v["sede"] == "IDF" and v["dia"] < date(2025, 6, 2)]), ("IDF con app", [v for v in V if v["sede"] == "IDF" and v["dia"] >= date(2025, 6, 2)]), ("LYON", [v for v in V if v["sede"] == "LYON" and not v["factura_deducida"]])):
    apunta("Facturación", f"Días de la visita a la factura, {nombre}", f"{mean((v['dia_factura'] - v['dia']).days for v in x if v['dia_factura']):.1f}".replace(".", ","), "media")
copia = [(v["copiado"] - v["dia"]).days for v in A if v["copiado"]]
apunta("Facturación", "Días hasta copiar un parte de Lyon a Excel", f"{mean(copia):.0f}", f"mediana {median(copia):.0f}, máximo {max(copia)}")

# --- Cobros
abiertas = [(numero(r["montant_ttc"]), fecha(r["date_echeance"])) for r in facturas_idf if not r["date_reglement"]] + [(numero(r["Total TTC"]), fecha(r["Echéance"])) for r in facturas_lyon if not r["Réglée le"]]
ventas = sum(numero(r["montant_ttc"]) for r in facturas_idf if fecha(r["date_facture"]) >= DESDE) + sum(numero(r["Total TTC"]) for r in facturas_lyon if fecha(r["Date"]) >= DESDE)
apunta("Cobros", "Pendiente de cobro", f"{n(sum(a for a, _ in abiertas))} €", "con IVA; las cuentas dicen 3.470 k€")
apunta("Cobros", "Ya vencido", f"{n(sum(a for a, d in abiertas if d < HOY))} €", f"{n(sum(d < HOY for _, d in abiertas))} facturas")
apunta("Cobros", "Vencido hace más de 90 días", f"{n(sum(a for a, d in abiertas if (HOY - d).days > 90))} €", "con IVA")
apunta("Cobros", "Días de cobro (DSO)", n(sum(a for a, _ in abiertas) / ventas * 365), "pendiente / ventas con IVA de 12 meses × 365")

# --- Contratos
activos = [k for k in contratos if formula_activa(k["contrat_id"], HOY)]
apunta("Contratos", "Contratos activos", n(len(activos)), ", ".join(f"{f}: {c}" for f, c in Counter(k["formule"] for k in activos).most_common()))
apunta("Contratos", "Valor anual de los activos", f"{n(sum(numero(k['prix_annuel_ht']) for k in activos))} €", "precio anual sin IVA")
avisados = {c for m in mensajes("messagerie/courriels.jsonl") if m["boite"].startswith("contrats") for c in re.findall(r"CT-[A-Z]+-\d+", m["objet"] + " " + m["corps"])}
caducados = [k for k in contratos if k["statut"] == "échu non renouvelé"]
mudos = [k for k in caducados if k["contrat_id"] not in avisados]
apunta("Contratos", "Caducados sin renovar, 24 meses", n(len(caducados)), f"{n(sum(numero(k['prix_annuel_ht']) for k in caducados))} € al año")
apunta("Contratos", "De ellos, sin ningún correo de renovación", n(len(mudos)), f"{n(sum(numero(k['prix_annuel_ht']) for k in mudos))} € al año; pudo avisarse por otra vía: también falta el correo en contratos que sí se renovaron")
debidas = Counter()
for k in activos:
    if fecha(k["date_debut"]) <= DESDE:
        debidas[k["client_ref"]] += 1 if k["formule"] == "Essentiel" else 2
hechas = Counter(v["cliente"] for v in A if v["tipo"] == "preventive" and v["estado"] == "terminee")
apunta("Contratos", "Visitas preventivas prometidas y hechas", f"{n(sum(min(hechas[c], x) for c, x in debidas.items()))} de {n(sum(debidas.values()))}", f"{sum(hechas[c] == 0 for c in debidas)} clientes de {n(len(debidas))} no recibieron ninguna")
con_contrato = {k["client_ref"] for k in activos}
averias = Counter(v["cliente"] for v in A if v["tipo"] == "depannage" and v["estado"] == "terminee")
apunta("Contratos", "Clientes con 3 averías o más al año y sin contrato", n(sum(x >= 3 and c not in con_contrato for c, x in averias.items())), f"de {n(len(averias))} clientes con alguna avería")

# --- Garantías
MESES = {"Polarys": 24, "Glacéo": 24, "Vulcane": 24, "Frigonord": 12, "Thermaline": 12, "Inoxa": 12, "Kalda": 12}
CONSUMIBLES = {"FLUID", "FILTR", "JOINT", "SONDE", "THERM", "CONTA", "CONDO"}


def fin_garantia(alta, meses):
    return date(alta.year + (alta.month - 1 + meses) // 12, (alta.month - 1 + meses) % 12 + 1, min(alta.day, 28))


pedidas = {g["intervention_id"] for g in tabla("stock/garanties_constructeur.csv")}
cubiertas = []
for v in A:
    e = equipos.get(v["equipo"])
    alta = fecha(e["date_mise_en_service"]) if e else None
    if alta and v["estado"] == "terminee" and alta <= v["dia"] <= fin_garantia(alta, MESES[e["marque"]]):
        cubiertas += [(v["id"] in pedidas, numero(catalogo[p]["prix_achat_ht"]) * q + 65) for p, q in v["piezas"] if p in catalogo and p.split("-")[0] not in CONSUMIBLES]
perdidas = [x for pedida, x in cubiertas if not pedida]
apunta("Garantías", "Piezas en garantía sin reclamar", f"{len(perdidas)} de {len(cubiertas)}", f"{n(sum(perdidas))} €: precio de compra más 65 € de mano de obra")

# --- Presupuestos
presupuestos = [d for d in tabla("commerce/devis.csv") if fecha(d["date_envoi"])]
dias = [(fecha(d["date_envoi"]) - fecha(d["date_demande"])).days for d in presupuestos if fecha(d["date_demande"]) >= DESDE]
apunta("Presupuestos", "Días hasta enviar un presupuesto", f"{mean(dias):.1f}".replace(".", ","), f"mediana {median(dias):.0f}; en 2 días o menos, {pct(mean(x <= 2 for x in dias))}")
for nombre, lo, hi in (("en 2 días o menos", 0, 2), ("en 11 días o más", 11, 9999)):
    x = [d["statut"] == "accepte" for d in presupuestos if d["statut"] != "en_attente" and lo <= (fecha(d["date_envoi"]) - fecha(d["date_demande"])).days <= hi]
    apunta("Presupuestos", f"Aceptados si se envían {nombre}", pct(mean(x)), f"{n(len(x))} presupuestos en 24 meses; es una relación, no prueba la causa")

# --- Teléfono
llamadas = [a for a in tabla("telephonie/appels_aircall.csv") if a["date_heure"] >= "2025-12-01"]
lunes = [a for a in llamadas if datetime.fromisoformat(a["date_heure"]).weekday() == 0 and a["date_heure"][11:13] in ("08", "09")]
con_motivo = [a for a in llamadas if a["motif"]]
apunta("Teléfono", "Llamadas perdidas", pct(mean(a["decroche"] == "non" for a in llamadas)), f"de {n(len(llamadas))}")
apunta("Teléfono", "Perdidas los lunes de 8 a 10", pct(mean(a["decroche"] == "non" for a in lunes)), f"de {n(len(lunes))}")
apunta("Teléfono", "Llamadas de seguimiento de una visita", pct(mean(a["motif"] == "suivi_intervention" for a in con_motivo)), f"de las {n(len(con_motivo))} con motivo; otro 28 % está como 'autre'")

# --- Control de fugas
PCA = {"R404A": 3922, "R134a": 1430, "R452A": 2140, "R449A": 1397}
sujetos = defaultdict(list)
for e in equipos.values():
    toneladas = (numero(e["charge_kg"]) or 0) * PCA.get(e["fluide"], 0) / 1000
    if toneladas >= 5 and not formula_activa(e["contrat_id"], HOY):
        sujetos[e["client_ref"]].append((e, 183 if toneladas >= 50 else 365))
vistos = {}
for v in sorted(A, key=lambda v: v["dia"]):
    if v["tipo"] in ("depannage", "revisite") and v["estado"] == "terminee":
        for e, limite in sujetos.get(v["cliente"], []):
            ultimo = fecha(e["dernier_controle_etancheite"])
            if not formula_activa(e["contrat_id"], v["dia"]) and (ultimo is None or (v["dia"] - ultimo).days > limite):
                vistos[e["equipement_id"]] = (TARIFA[v["sede"]][2], ultimo is None)
apunta("Control de fugas", "Equipos sin contrato obligados a control", n(sum(map(len, sujetos.values()))), "5 t de CO2 equivalente o más")
apunta("Control de fugas", "Sin control al día en locales que ya visitamos", n(len(vistos)), f"{n(sum(t for t, _ in vistos.values()))} € si todos aceptaran; en {n(sum(x for _, x in vistos.values()))} no consta ningún control")
apunta("Control de fugas", "Equipos con gas y sin carga anotada, LYON", n(sum(e["agence"] == "Vénissieux" and bool(e["fluide"]) and numero(e["charge_kg"]) is None for e in equipos.values())), "no se puede saber si están obligados")

# --- Clientes y agenda
fichas = defaultdict(set)
for r in tabla("crm/clients_idf_sellsy.csv"):
    fichas[r["siret"].replace(" ", "")].add(r["id_client"])
for r in tabla("crm/clients_lyon_ebp.csv"):
    fichas[r["Siret"].replace(" ", "")].add(r["Code"])
fichas.pop("", None)
dobles = [f for f in fichas.values() if len(f) > 1]
apunta("Clientes", "Empresas con más de una ficha (mismo SIRET)", n(len(dobles)), f"{sum(len({x[:3] for x in f}) > 1 for f in dobles)} están en París y en Lyon; con nombre parecido habrá más")
agenda = tabla("interventions/interventions_planifiees.csv")
apunta("Agenda 1-5 dic", "Visitas previstas", n(len(agenda)), ", ".join(f"{k}: {c}" for k, c in Counter(r["type"] for r in agenda).most_common()))
apunta("Agenda 1-5 dic", "Esperando una pieza", n(sum(r["statut"] == "en_attente_piece" for r in agenda)), "statut en_attente_piece")

texto = ["# Cifras calculadas", "", "Generado con `python3 analysis/cifras.py`. No lo edites a mano.", "", "Periodo: del 1/12/2025 al 30/11/2026, salvo que se indique otra cosa. Importes sin IVA, salvo en cobros. Lo no facturado se mide en los 12 meses anteriores al plazo de 6 semanas.", ""]
for grupo in dict.fromkeys(f[0] for f in filas):
    texto += [f"## {grupo}", "", "| Dato | Valor | Cómo se calcula |", "|---|---|---|"]
    texto += [f"| {d} | {x} | {c} |" for g, d, x, c in filas if g == grupo] + [""]
(DATA.parent / "docs" / "cifras.md").write_text("\n".join(texto), encoding="utf-8")
print("\n".join(texto))
