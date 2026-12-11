#!/usr/bin/env python3
"""Baixa os winrates públicos da MidwayWiki (Steam Web API) e gera wr.json enxuto.

Uso: python3 tools/update_wr.py [pasta_com_jsons_locais]
Sem argumento, baixa direto de midway-of-madness-wiki.pages.dev.
Rodado automaticamente pelo GitHub Actions (.github/workflows/winrates.yml).
"""
import json, os, sys, urllib.request

SRC = "https://midway-of-madness-wiki.pages.dev/data/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get(name):
    if len(sys.argv) > 1:
        for cand in (name, "cdl_" + name):
            p = os.path.join(sys.argv[1], cand)
            if os.path.exists(p):
                return json.load(open(p, encoding="utf-8"))
    req = urllib.request.Request(SRC + name, headers={"User-Agent": "circodaloucura.github.io winrate sync"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def short(hid):
    return hid.replace("npc_dota_hero_", "")


MIN_HERO, MIN_PAIR = 300, 30


def merge_own(out):
    """Usa as contagens do coletor próprio (stats/steam.json) onde houver partidas suficientes."""
    path = os.path.join(ROOT, "stats", "steam.json")
    if not os.path.exists(path):
        return
    st = json.load(open(path, encoding="utf-8"))
    tot = {}
    for day in st.get("days", {}).values():
        for hero, h in day.items():
            t = tot.setdefault(hero, {"g": 0, "w": 0, "it": {}})
            t["g"] += h["g"]; t["w"] += h["w"]
            for iid, (g, w) in h["it"].items():
                x = t["it"].setdefault(iid, [0, 0]); x[0] += g; x[1] += w
    runs = sum(t["g"] for t in tot.values()) // 4
    if not runs:
        return
    allg = sum(t["g"] for t in tot.values())
    out["own"] = {"runs": runs, "at": st.get("updated")}
    gi = {}
    for hero, t in tot.items():
        e = out["h"].setdefault(hero, {})
        if t["g"] >= MIN_HERO:
            e.update(wr=round(100 * t["w"] / t["g"], 1), pr=round(100 * t["g"] / max(1, runs), 1), g=t["g"], own=1)
        it = e.setdefault("it", {})
        for iid, (g, w) in t["it"].items():
            x = gi.setdefault(iid, [0, 0]); x[0] += g; x[1] += w
            if g >= MIN_PAIR:
                it[iid] = [round(100 * w / g, 1), round(100 * g / t["g"], 1), g]
    for iid, (g, w) in gi.items():
        if g >= MIN_PAIR * 3:
            old = out["i"].get(iid)
            out["i"][iid] = [round(100 * w / g, 1), round(100 * g / max(1, allg), 1), g, old[3] if old else []]
    out["src"] = "Coletor próprio (Steam Web API) + MidwayWiki"
    out["runs"] = max(out.get("runs") or 0, runs)
    out["at"] = max(out.get("at") or "", st.get("updated") or "")


def main():
    w = get("winrates.json")
    iw = get("item_winrates.json")
    out = {
        "src": "MidwayWiki / Steam Web API",
        "at": w.get("fetched_at"),
        "runs": w.get("total_runs"),
        "base": w.get("baseline_winrate"),
        "h": {},
        "i": {},
    }
    for hid, h in w["heroes"].items():
        out["h"][short(hid)] = {"wr": round(h["winrate"], 1), "pr": round(h["pickrate"], 1), "g": h["games"]}
    for hid, h in iw.get("heroes", {}).items():
        e = out["h"].setdefault(short(hid), {})
        e["it"] = {
            x["item_id"]: [round(x["winrate"], 1), round(x["pickrate"], 1), x["games"]]
            for x in h.get("top_relics", []) + h.get("top_items", [])
            if x.get("games", 0) >= 100
        }
    # completa com a lista "heróis que mais usam" de cada item (pares fora do top do herói)
    for iid, it in iw.get("items", {}).items():
        for t in it.get("top_heroes", []):
            if t.get("games", 0) < 100:
                continue
            e = out["h"].setdefault(short(t["hero_id"]), {}).setdefault("it", {})
            e.setdefault(iid, [round(t["winrate"], 1), round(t["pickrate"], 1), t["games"]])
    for iid, it in iw.get("items", {}).items():
        out["i"][iid] = [round(it["winrate"], 1), round(it["pickrate"], 1), it["games"],
                         [[short(t["hero_id"]), round(t["winrate"], 1), t["games"]] for t in it.get("top_heroes", [])]]
    merge_own(out)
    if len(out["h"]) < 10:
        sys.exit("dados incompletos, wr.json não foi alterado")
    path = os.path.join(ROOT, "wr.json")
    new = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    if new != old:
        open(path, "w", encoding="utf-8").write(new)
        print("wr.json atualizado:", out["at"], out["runs"], "runs")
    else:
        print("sem mudanças")


if __name__ == "__main__":
    main()
