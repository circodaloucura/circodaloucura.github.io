#!/usr/bin/env python3
"""Coletor próprio de partidas do Midway of Madness pela Steam Web API.

Para cada partida do modo (game_mode 19, lobby 12) guarda, por herói:
  partidas e vitórias, e para cada item/Lembrança com que ele TERMINOU a partida
  (inventário + mochila + neutro), partidas e vitórias.
Os totais ficam em stats/steam.json, separados por dia (UTC), e o coletor continua
de onde parou (match_seq_num) a cada execução.

Precisa da variável de ambiente STEAM_API_KEY (segredo do repositório no GitHub).
Uso: python3 tools/collect_steam.py [minutos_de_orçamento]
"""
import json, os, sys, time, urllib.request, urllib.parse, urllib.error, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "stats", "steam.json")
SAMPLE = os.path.join(ROOT, "stats", "amostra_partida.json")
IDS = json.load(open(os.path.join(ROOT, "tools", "ids.json"), encoding="utf-8"))
ITEMS, HEROES = IDS["items"], IDS["heroes"]
API = "https://api.steampowered.com/IDOTA2Match_570/"
MODE, LOBBY, MIN_DUR = 19, 12, 180
INTERVAL = 1.15          # segundos entre chamadas (~75 mil/dia, abaixo do limite de 100 mil)
KEEP_DAYS = 45


def call(method, key, **params):
    params["key"] = key
    url = API + method + "/v1/?" + urllib.parse.urlencode(params)
    for tent in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "circodaloucura.github.io"}), timeout=40) as r:
                return json.load(r)["result"]
        except urllib.error.HTTPError as e:
            if e.code == 403:
                sys.exit("chave da Steam recusada (403)")
            time.sleep(min(60, 5 * 2 ** tent))
        except Exception:
            time.sleep(min(60, 5 * 2 ** tent))
    raise RuntimeError("Steam API sem resposta")


def load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE, encoding="utf-8"))
    return {"seq": None, "days": {}, "scanned": 0, "found": 0}


def add(day, hero, win, items):
    h = day.setdefault(hero, {"g": 0, "w": 0, "it": {}})
    h["g"] += 1
    h["w"] += win
    for it in items:
        x = h["it"].setdefault(it, [0, 0])
        x[0] += 1
        x[1] += win


def process(st, m):
    if m.get("game_mode") != MODE or m.get("lobby_type") != LOBBY or m.get("duration", 0) < MIN_DUR:
        return False
    if not os.path.exists(SAMPLE):
        json.dump(m, open(SAMPLE, "w", encoding="utf-8"), indent=1)
    dkey = datetime.datetime.fromtimestamp(m.get("start_time", time.time()), datetime.timezone.utc).strftime("%Y-%m-%d")
    day = st["days"].setdefault(dkey, {})
    rw = bool(m.get("radiant_win"))
    for p in m.get("players", []):
        hero = HEROES.get(str(p.get("hero_id")))
        if not hero:
            continue
        cg = p.get("custom_game") or {}
        win = int(bool(cg["winner"])) if "winner" in cg else int((p.get("player_slot", 0) < 128) == rw)
        its = set()
        for k in ("item_0", "item_1", "item_2", "item_3", "item_4", "item_5", "backpack_0", "backpack_1", "backpack_2", "item_neutral", "item_neutral2"):
            name = ITEMS.get(str(p.get(k, 0)))
            if name:
                its.add(name)
        add(day, hero, win, its)
    return True


def main():
    key = os.environ.get("STEAM_API_KEY", "").strip()
    if not key:
        print("STEAM_API_KEY ausente: coletor não rodou.")
        return
    budget = float(sys.argv[1]) if len(sys.argv) > 1 else 45
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    end = time.time() + budget * 60
    st = load_state()
    if not st["seq"]:
        recent = call("GetMatchHistory", key, matches_requested=1)["matches"][0]
        st["seq"] = recent["match_seq_num"] - 400000   # começa algumas horas para trás
    calls = 0
    while time.time() < end:
        t0 = time.time()
        res = call("GetMatchHistoryBySequenceNum", key, start_at_match_seq_num=st["seq"], matches_requested=100)
        ms = res.get("matches", [])
        calls += 1
        if not ms:
            time.sleep(30)
            continue
        for m in ms:
            st["scanned"] += 1
            if process(st, m):
                st["found"] += 1
        st["seq"] = ms[-1]["match_seq_num"] + 1
        if len(ms) < 100 or time.time() - ms[-1].get("start_time", 0) < 600:
            time.sleep(20)       # alcançou o presente; espera chegarem partidas novas
        time.sleep(max(0, INTERVAL - (time.time() - t0)))
        if calls % 200 == 0:
            save(st)
            print(f"{calls} chamadas, {st['found']} partidas do Midway no total")
    save(st)
    print(f"fim: {calls} chamadas, seq {st['seq']}, {st['found']} partidas do Midway no total")


def save(st):
    cut = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=KEEP_DAYS)).strftime("%Y-%m-%d")
    st["days"] = {d: v for d, v in st["days"].items() if d >= cut}
    st["updated"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    tmp = STATE + ".tmp"
    json.dump(st, open(tmp, "w", encoding="utf-8"), separators=(",", ":"))
    os.replace(tmp, STATE)


if __name__ == "__main__":
    main()
