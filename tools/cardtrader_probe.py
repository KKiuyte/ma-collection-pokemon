#!/usr/bin/env python3
"""Sonde CardTrader (2026-12-23) — lancée à la main par le workflow « Sonde prix (manuel) ».

But : voir si les OFFRES CardTrader (place de marché européenne) permettent un prix par LANGUE de
carte et par PAYS du vendeur, et si nos cartes s'y retrouvent par l'identifiant Cardmarket ou
TCGplayer que TCGdex nous donne déjà.

La doc de l'API n'a pas pu être lue depuis l'environnement de développement (403) : ce script est
écrit de mémoire et reste DÉFENSIF — à chaque étape il affiche la structure réellement reçue.

⚠️ Dépôt public, journaux lisibles par tout compte GitHub : le jeton (secret CARDTRADER_TOKEN) est
un jeton de COMPTE, jamais affiché ; on n'imprime ni la réponse de /info (nom du compte), ni les
pseudos des vendeurs — seulement noms de champs, pays, langues et prix. Lecture seule (GET).
"""
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request

TCGDEX = "https://api.tcgdex.net/v2/en/cards/"
API = "https://api.cardtrader.com/api/v2"
CARDS = ["swsh10.5-011", "base1-4", "neo1-9", "sv08-001", "me04-013"]


def get(url, headers=None, timeout=60):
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


def norm(s):
    s = unicodedata.normalize("NFD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def keys_of(obj):
    """Noms de champs seulement (aucune valeur) : sûr à afficher."""
    if isinstance(obj, dict):
        return {k: keys_of(v) if isinstance(v, (dict, list)) else type(v).__name__ for k, v in list(obj.items())[:40]}
    if isinstance(obj, list):
        return [keys_of(obj[0]), "×%d" % len(obj)] if obj else []
    return type(obj).__name__


def as_list(d, *names):
    if isinstance(d, list):
        return d
    if isinstance(d, dict):
        for n in names:
            if isinstance(d.get(n), list):
                return d[n]
    return []


def main():
    token = os.environ.get("CARDTRADER_TOKEN", "").strip()
    wanted = []
    for cid in CARDS:
        st, d = get(TCGDEX + cid)
        d = d if st == 200 and isinstance(d, dict) else {}
        cm = {(d.get("pricing") or {}).get("cardmarket", {}).get("idProduct")}
        tp = set()
        for v in d.get("variants_detailed") or []:
            third = v.get("thirdParty") or {}
            cm.add(third.get("cardmarket"))
            tp.add(third.get("tcgplayer"))
        cm.discard(None)
        tp.discard(None)
        w = {"id": cid, "name": d.get("name"), "set": (d.get("set") or {}).get("name"), "num": d.get("localId"), "cm": cm, "tp": tp}
        wanted.append(w)
        print(f"TCGdex {cid:14s} {str(w['name']):20s} série « {w['set']} » n° {w['num']} | Cardmarket {sorted(cm)} | TCGplayer {sorted(tp)}")
    if not token:
        print("\nPas de secret CARDTRADER_TOKEN : rien d'autre à tester.")
        return 0
    hdr = {"Authorization": "Bearer " + token}

    st, d = get(API + "/info", hdr)
    print(f"\n/info → HTTP {st} (contenu non affiché : il nomme le compte)")
    if st != 200:
        print("  erreur :", (d or {}).get("error_code") if isinstance(d, dict) else None)
        return 1

    st, d = get(API + "/games", hdr)
    games = as_list(d, "array", "games", "data")
    print(f"/games → HTTP {st}, {len(games)} jeux ; champs :", json.dumps(keys_of(games[:1]), ensure_ascii=False))
    poke = [g for g in games if "pok" in norm(g.get("name")) or "pok" in norm(g.get("display_name"))]
    print("  jeux Pokémon :", [(g.get("id"), g.get("display_name") or g.get("name")) for g in poke])
    if not poke:
        return 1
    gids = {g.get("id") for g in poke}

    st, d = get(API + "/expansions", hdr)
    exps = [e for e in as_list(d, "array", "expansions", "data") if e.get("game_id") in gids]
    print(f"/expansions → HTTP {st}, {len(exps)} extensions Pokémon ; champs :", json.dumps(keys_of(exps[:1]), ensure_ascii=False))

    ok = 0
    for w in wanted:
        target = norm(w["set"])
        cands = [e for e in exps if norm(e.get("name")) == target] or [e for e in exps if target and target in norm(e.get("name"))]
        cands = sorted(cands, key=lambda e: len(str(e.get("name"))))[:4]
        print(f"\n=== {w['id']} {w['name']} — extensions candidates : {[(e.get('id'), e.get('code'), e.get('name')) for e in cands]}")
        found = []
        for e in cands:
            time.sleep(1.1)
            st, d = get(f"{API}/blueprints/export?expansion_id={e.get('id')}", hdr)
            bps = as_list(d, "array", "blueprints", "data")
            if not bps:
                print(f"  extension {e.get('id')} → HTTP {st}, aucun modèle")
                continue
            if not found:
                print(f"  extension {e.get('id')} → {len(bps)} modèles ; champs d'un modèle :", json.dumps(keys_of(bps[0]), ensure_ascii=False)[:900])
            for b in bps:
                ids_cm = set(b.get("card_market_ids") or []) | {b.get("card_market_id")}
                how = "Cardmarket" if ids_cm & w["cm"] else "TCGplayer" if b.get("tcg_player_id") in w["tp"] else None
                if not how and norm(b.get("name")) == norm(w["name"]):
                    num = str((b.get("fixed_properties") or {}).get("collector_number") or "")
                    if num.lstrip("0").split("/")[0] == str(w["num"]).lstrip("0"):
                        how = "nom + numéro"
                if how:
                    found.append((b, how))
            if found:
                break
        if not found:
            print("  ✗ carte non retrouvée")
            continue
        ok += 1
        for b, how in found[:3]:
            print(f"  ✓ modèle {b.get('id')} « {b.get('name')} » retrouvé par {how} | propriétés fixes : {json.dumps(b.get('fixed_properties'), ensure_ascii=False)[:200]}")
            time.sleep(1.1)
            st, d = get(f"{API}/marketplace/products?blueprint_id={b.get('id')}", hdr)
            prods = d.get(str(b.get("id"))) if isinstance(d, dict) else d
            if prods is None and isinstance(d, dict):
                prods = next((v for v in d.values() if isinstance(v, list)), [])
            prods = prods if isinstance(prods, list) else []
            print(f"    offres → HTTP {st}, {len(prods)} reçues")
            if not prods:
                continue
            p0 = dict(prods[0])
            print("    champs d'une offre :", json.dumps(keys_of(p0), ensure_ascii=False)[:1100])
            print("    propriétés de la 1re offre :", json.dumps(p0.get("properties_hash"), ensure_ascii=False)[:400])
            groups = {}
            for p in prods:
                ph = p.get("properties_hash") or {}
                price = p.get("price") or {}
                cents = price.get("cents") if isinstance(price, dict) else p.get("price_cents")
                cur = price.get("currency") if isinstance(price, dict) else p.get("price_currency")
                lang = next((v for k, v in ph.items() if k.endswith("language")), "?")
                extra = "+".join(k for k in ("first_edition", "pokemon_reverse", "signed", "altered") if ph.get(k)) or "-"
                key = (lang, (p.get("user") or {}).get("country_code", "?"), ph.get("condition", "?"), extra, "gradée" if p.get("graded") else "brute", cur)
                g = groups.setdefault(key, [0, None])
                g[0] += 1
                if cents is not None and (g[1] is None or cents < g[1]):
                    g[1] = cents
            print("    langue | pays vendeur | état | particularités | gradée | nb offres | prix mini")
            for key, (n, cents) in sorted(groups.items(), key=lambda kv: (str(kv[0][0]), kv[1][1] or 0))[:40]:
                print("     ", " | ".join(str(x) for x in key[:5]), "|", n, "|", None if cents is None else f"{cents / 100:.2f} {key[5]}")
    print(f"\n{ok} carte(s) retrouvée(s) sur {len(wanted)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
