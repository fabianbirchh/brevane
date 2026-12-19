"""Carga los datos de París y Lyon en un solo formato y calcula lo que debería cobrarse en cada visita.

Solo usa la biblioteca estándar. Las reglas de precio salen de data/documents/conditions_contrats_2026.md
y data/documents/grille_tarifaire_2026.md.
"""
import collections
import csv
import json
import math
import re
from datetime import date, datetime, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
HOY = date(2026, 11, 30)                 # último día de histórico
DESDE = date(2025, 12, 1)                # últimos 12 meses
SEIS_SEMANAS = HOY - timedelta(days=42)  # lo anterior a esta fecha ya no se factura nunca
REF = re.compile(r"[A-Z]{4,5}-[A-Z]{3}-\d{3}")
TARIFA = {"IDF": (79, 92, 145), "LYON": (69, 86, 135)}  # desplazamiento, hora, control de fugas
TIPO = {"DEP": "depannage", "RETOUR": "revisite", "CTRL FLUIDE": "controle_etancheite",
        "PREV": "preventive", "INSTAL": "installation", "VISITE": "visite_devis"}
ESTADO = {"TERMINEE": "terminee", "CLIENT ABSENT": "client_absent", "ANNULEE": "annulee"}


def tabla(ruta):
    """Lyon usa punto y coma y BOM; París, coma."""
    with open(DATA / ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";" if "_lyon" in ruta else ","))


def mensajes(ruta):
    with open(DATA / ruta, encoding="utf-8") as f:
        return [json.loads(linea) for linea in f if linea.strip()]


def numero(v):
    v = re.sub(r"\s", "", str(v or "")).replace(",", ".")
    try:
        return float(v)
    except ValueError:
        return None


def fecha(v):
    v = re.split(r"[ T]", (v or "").strip())[0]
    for formato in ("%Y-%m-%d", "%d/%m/%Y", "%d/%m/%y"):
        try:
            return datetime.strptime(v, formato).date()
        except ValueError:
            pass
    return None


def minutos(v):
    v = (v or "").strip().lower()
    m = re.match(r"^(\d+)\s*h\s*(\d{0,2})$", v)
    if m:
        return int(m[1]) * 60 + int(m[2] or 0)
    n = numero(v)
    return int(n) if n is not None else None


catalogo = {r["ref"]: r for r in tabla("stock/catalogue_pieces.csv")}
contratos = tabla("contrats/contrats_maintenance.csv")
equipos = {r["equipement_id"]: r for r in tabla("parc/parc_equipements.csv")}
facturas_idf = tabla("finance/factures_idf_sage.csv")
facturas_lyon = tabla("finance/factures_lyon_ebp.csv")

_contrato = {k["contrat_id"]: k for k in contratos}
_por_cliente = collections.defaultdict(list)
for _k in contratos:
    _por_cliente[_k["client_ref"]].append(_k["contrat_id"])
_piezas = collections.defaultdict(list)
for _p in tabla("interventions/pieces_utilisees.csv"):
    _piezas[_p["intervention_id"]].append((_p["ref_piece"], numero(_p["quantite"]) or 1))


def formula_activa(contrato_id, dia):
    k = _contrato.get(contrato_id)
    if not k or fecha(k["date_debut"]) > dia:
        return ""
    fin = fecha(k["date_fin"])
    return k["formule"] if fin is None or dia <= fin else ""


def cobertura(cliente, equipo, dia):
    """Contrato del equipo. Si Lyon lo describe con texto, vale cualquier contrato activo del cliente."""
    if equipo in equipos:
        return formula_activa(equipos[equipo]["contrat_id"], dia)
    return next((f for c in _por_cliente[cliente] if (f := formula_activa(c, dia))), "")


def a_cobrar(v):
    """Importe sin IVA que tocaría facturar por una visita, según contrato y tarifa."""
    viaje, hora, control = TARIFA[v["sede"]]
    tipo, formula = v["tipo"], v["formula"]
    if v["estado"] == "annulee":
        return 0
    if v["estado"] == "client_absent":
        return viaje if tipo == "depannage" and not formula else 0
    if tipo == "controle_etancheite":
        return 0 if formula else control
    if tipo not in ("depannage", "revisite"):
        return 0
    trabajo = max(1, math.ceil((v["min"] or 0) / 30) / 2) * hora  # media hora empezada, mínimo una hora
    total = 0
    if tipo == "depannage":
        total += 0 if formula else viaje
        total += trabajo if formula in ("", "Essentiel") else 0
    elif not formula:
        total += trabajo
    if formula != "Premium":
        total += sum(numero(catalogo[p]["prix_vente_ht"]) * q for p, q in v["piezas"] if p in catalogo)
    return round(total, 2)


def cargar_visitas():
    visitas = []
    for r in tabla("interventions/interventions_idf.csv"):
        visitas.append(dict(
            id=r["intervention_id"], sede="IDF", cliente=r["client_ref"], equipo=r["equipement_id"], tipo=r["type"],
            prioridad=r["priorite"], pedida=r["date_demande"], inicio=r["debut_intervention"],
            dia=fecha(r["debut_intervention"]) or fecha(r["date_demande"]), min=minutos(r["duree_sur_site_min"]),
            viaje=minutos(r["trajet_min"]), estado=r["statut"], resultado=r["resultat"], texto=r["compte_rendu"], copiado=None))
    for r in tabla("interventions/interventions_lyon.csv"):
        visitas.append(dict(
            id=r["N° bon"], sede="LYON", cliente=r["Code client"], equipo=r["Matériel"], tipo=TIPO[r["Type"]],
            prioridad=r["Prio"], pedida=r["Date demande"], inicio="",
            dia=fecha(r["Date interv"]) or fecha(r["Date demande"]), min=minutos(r["Durée"]), viaje=None,
            estado=ESTADO[r["Etat"]], resultado=r["Résultat"].replace(" ", "_"), texto=r["Observations"], copiado=fecha(r["Saisi le"])))
    factura = {r["intervention_id"]: (numero(r["montant_ht"]), fecha(r["date_facture"])) for r in facturas_idf if r["intervention_id"]}
    factura |= {r["Réf. bon"]: (numero(r["Total HT"]), fecha(r["Date"])) for r in facturas_lyon if r["Réf. bon"]}
    for v in visitas:
        v["formula"] = cobertura(v["cliente"], v["equipo"], v["dia"])
        v["piezas"] = _piezas.get(v["id"], [])
        v["tocaba"] = a_cobrar(v)
        v["facturado"], v["dia_factura"] = factura.get(v["id"], (None, None))
        v["factura_deducida"] = False
    _deducir_facturas_lyon(visitas)
    return visitas


def _deducir_facturas_lyon(visitas):
    """Una de cada cinco facturas de Lyon no dice a qué parte corresponde: se asigna por cliente, fecha e importe."""
    libres = collections.defaultdict(list)
    for v in visitas:
        if v["sede"] == "LYON" and v["facturado"] is None and v["estado"] != "annulee" and v["tipo"] in ("depannage", "revisite", "controle_etancheite"):
            libres[v["cliente"]].append(v)
    sin_ref = [r for r in facturas_lyon if r["Nature"] == "INTERVENTION" and not r["Réf. bon"]]
    for r in sorted(sin_ref, key=lambda r: fecha(r["Date"])):
        dia, importe = fecha(r["Date"]), numero(r["Total HT"])
        opciones = [v for v in libres[r["Code client"]] if v["facturado"] is None and 0 <= (dia - v["dia"]).days <= 75]
        if opciones:
            v = min(opciones, key=lambda v: (abs(v["tocaba"] - importe), (dia - v["dia"]).days))
            v["facturado"], v["dia_factura"], v["factura_deducida"] = importe, dia, True
