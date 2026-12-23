#!/usr/bin/env python3
"""Sonde de sources de prix (2026-12-23) — lancée à la main par le workflow « Sonde prix ».

But : vérifier, avec la clé GRATUITE de PokeTrace, (1) que nos cartes se retrouvent chez eux par
l'identifiant produit Cardmarket que TCGdex nous donne déjà, (2) ce que la formule gratuite renvoie
vraiment (pays, langue, 1re édition, gradées) avant d'envisager un abonnement.

⚠️ Dépôt et journaux PUBLICS : la clé vient du secret POKETRACE_API_KEY et n'est JAMAIS affichée ;
on n'imprime que des noms de champs et des prix. Bibliothèque standard seulement.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

TCGDEX = "https://api.tcgdex.net/v2/fr/cards/"
POKETRACE = "https://api.poketrace.com/v2"
# quelques cartes variées : moderne commune, holo recherchée, 1re édition ancienne, carte récente
CARDS = ["swsh10.5-011", "base1-4", "neo1-9", "sv08-001", "me04-013"]


def get(url, headers=None, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "price-probe/1.0", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            body = json.loads(e.read().decode("utf-8"))
        except Exception:
            body = None
        return e.code, body
    except Exception as e:  # réseau
        return 0, {"erreur": type(e).__name__}


def shape(obj, depth=0, max_depth=5):
    """Résumé de structure : noms de champs imbriqués, valeurs numériques gardées, textes raccourcis."""
    if isinstance(obj, dict):
        if depth >= max_depth:
            return "{…%d champs}" % len(obj)
        return {k: shape(v, depth + 1, max_depth) for k, v in list(obj.items())[:40]}
    if isinstance(obj, list):
        return [shape(obj[0], depth + 1, max_depth), "… ×%d" % len(obj)] if obj else []
    if isinstance(obj, str):
        return obj[:40]
    return obj


def show_cards(d, hdr, wanted):
    """La liste contient déjà les prix par état ; la fiche détaillée n'est lue que pour 3 cartes
    (limite de rafale : une requête toutes les 2,5 s), pour voir gradées, population et marchés."""
    cards = d.get("data") if isinstance(d, dict) else d
    cards = cards if isinstance(cards, list) else []
    print(f"  {len(cards)} fiche(s) retrouvée(s) pour {wanted} identifiant(s) demandé(s)")
    for c in cards:
        pr = c.get("prices") or {}
        nm = ((pr.get("NEAR_MINT") or {}).get("US") or {})
        res = {src: (v.get("avg"), v.get("saleCount")) for src, v in nm.items()}
        print(f"— {c.get('name')} | {c.get('variant')} | TCGplayer {(c.get('refs') or {}).get('tcgplayerId')}"
              f" | états : {sorted(pr)} | NEAR_MINT (prix, ventes) : {res}")
    for c in cards[:3]:
        time.sleep(2.5)
        st2, one = get(f"{POKETRACE}/cards/{urllib.parse.quote(str(c.get('id')))}", hdr)
        body = (one or {}).get("data", one) if isinstance(one, dict) else one
        print(f"\nFiche détaillée {c.get('name')} / {c.get('variant')} → HTTP {st2}")
        if st2 == 200 and isinstance(body, dict):
            for k in ("market", "currency", "markets", "hasGraded", "gradedOptions", "conditionOptions",
                      "population", "topPrice", "totalSaleCount", "refs"):
                print(f"  {k} :", json.dumps(shape(body.get(k), max_depth=6), ensure_ascii=False)[:700])
            print("  clés de prix :", sorted((body.get("prices") or {}).keys()))
        else:
            print("  réponse :", json.dumps(shape(one), ensure_ascii=False)[:400])


def main():
    key = os.environ.get("POKETRACE_API_KEY", "").strip()
    cm, tp = {}, {}
    for cid in CARDS:
        st, d = get(TCGDEX + cid)
        d = d if st == 200 and isinstance(d, dict) else {}
        pid = (d.get("pricing") or {}).get("cardmarket", {}).get("idProduct")
        # identifiants TCGplayer : un par version détaillée (illimitée, 1re édition…)
        tids = []
        for v in d.get("variants_detailed") or []:
            t = (v.get("thirdParty") or {}).get("tcgplayer")
            if t and str(t) not in tids:
                tids.append(str(t))
        print(f"TCGdex {cid:14s} {d.get('name', '?'):22s} Cardmarket = {pid} | TCGplayer = {tids}")
        if pid:
            cm[str(pid)] = cid
        for t in tids:
            tp[t] = cid
    if not key:
        print("\nPas de secret POKETRACE_API_KEY : rien d'autre à tester.")
        return 0
    hdr = {"X-API-Key": key}
    ok = False
    # 1) par identifiant TCGplayer (marché US, censé être ouvert à la formule gratuite)
    ids = list(tp)[:20]
    st, d = get(POKETRACE + "/cards?" + urllib.parse.urlencode({"tcgplayer_ids": ",".join(ids)}), hdr)
    print(f"\nPokeTrace /cards?tcgplayer_ids=… ({len(ids)} ids) → HTTP {st}")
    if st == 200:
        ok = True
        show_cards(d, hdr, len(ids))
    else:
        print("  réponse :", json.dumps(shape(d), ensure_ascii=False)[:600])
    time.sleep(2.5)
    # 2) par identifiant Cardmarket (refusé en gratuit le 2026-12-23 : « EU market data requires a Pro plan »)
    st, d = get(POKETRACE + "/cards?" + urllib.parse.urlencode({"cardmarket_ids": ",".join(cm)}), hdr)
    print(f"\nPokeTrace /cards?cardmarket_ids=… → HTTP {st}")
    if st == 200:
        ok = True
        show_cards(d, hdr, len(cm))
    else:
        print("  réponse :", json.dumps(shape(d), ensure_ascii=False)[:600])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
