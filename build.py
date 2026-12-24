#!/usr/bin/env python3
"""公開データを集めて data.json にまとめ、ページを dist/ に作る。

  python3 build.py            集めて data.json を作り直し、ページも作る（cache/ があればそれを使う）
  python3 build.py --refresh  データを取り直す
  python3 build.py --page     data.json には触らず、ページだけ作り直す（見た目を直したとき）

  data.json      表のデータ。1モデル1行。自動で作るので手で直さない
  aliases.json   名前の対応表。{"出典での名前": "models.dev の ID"}。結び付かなかった名前を手で足す
  template.html  表のページ / guide.template.html  説明のページ / terms.py  ことばの説明

出典: models.dev (MIT) / Epoch AI (CC BY 4.0) / LMArena (CC BY 4.0) / OpenRouter (CC BY 4.0) / Bug Hunt Bench (MIT) / Hugging Face
"""
import collections
import concurrent.futures as cf
import csv
import datetime as dt
import hashlib
import io
import json
import pathlib
import re
import statistics
import sys
import time
import urllib.parse
import urllib.request
import zipfile

from terms import TERMS

ROOT = pathlib.Path(__file__).resolve().parent
CACHE = ROOT / "cache"
DIST = ROOT / "dist"
REFRESH = "--refresh" in sys.argv
UA = {"User-Agent": "llm-compare (static site generator)"}

# 列のキー -> (Epoch の zip の中のファイル, 点の列)。
# epoch_capabilities_index/processed_data_for_eci.csv の点は総合スコア計算用に補正されているので使わない
BENCH = {
    "gpqa": ("gpqa_diamond.csv", "mean_score"),
    "fmath": ("frontiermath_tiers_1_3_v2.csv", "mean_score"),
    "aime": ("otis_mock_aime_2024_2025.csv", "mean_score"),
    "simpleqa": ("simpleqa_verified.csv", "mean_score"),
}
# *_external.csv は使わない。Epoch AI の CC BY ではなく測定元の条件に従うもので、転載の許可を確かめられたものが無い（README の「載せていないデータ」）
assert not any("external" in f for f, _ in BENCH.values())

# 出典。data.json にも入れて、データだけを使う人にも分かるようにする
SOURCES = [
    {"name": "models.dev", "url": "https://models.dev/", "license": "MIT", "license_url": "https://github.com/anomalyco/models.dev/blob/dev/LICENSE",
     "credit": "Copyright (c) 2025 models.dev", "fields": ["id", "name", "lab", "open", "date", "ctx", "lic", "pin", "pout"]},
    {"name": "Epoch AI, Epoch Capabilities Index", "url": "https://epoch.ai/eci", "license": "CC BY 4.0", "license_url": "https://creativecommons.org/licenses/by/4.0/",
     "credit": "Epoch AI", "fields": ["eci"]},
    {"name": "Epoch AI, Capabilities & benchmarking", "url": "https://epoch.ai/benchmarks", "license": "CC BY 4.0", "license_url": "https://creativecommons.org/licenses/by/4.0/",
     "credit": "Epoch AI", "fields": list(BENCH)},
    {"name": "LMArena leaderboard dataset", "url": "https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset", "license": "CC BY 4.0", "license_url": "https://creativecommons.org/licenses/by/4.0/",
     "credit": "LMArena", "fields": ["ar_all", "ar_code", "ar_ja"]},
    {"name": "OpenRouter, benchmark-leaderboard (tau2-bench airline)", "url": "https://openrouter.ai/benchmarks/tau2-bench-airline", "license": "CC BY 4.0", "license_url": "https://creativecommons.org/licenses/by/4.0/",
     "credit": "OpenRouter (openrouter.ai)", "fields": ["cost", "cday"]},
    {"name": "Bug Hunt Bench", "url": "https://bughunt.productcompass.pm/", "license": "MIT", "license_url": "https://github.com/phuryn/bug-hunt-bench#author-and-license",
     "credit": "Pawel Huryn", "fields": ["bug", "bcost"]},
    {"name": "Hugging Face", "url": "https://huggingface.co/", "credit": "each model's page (hf)", "fields": ["size", "gb", "lic"]},
]
CHANGES = "Model names were matched across sources, scores were rounded, and the best score across effort settings is shown for each model."
# 作業1件の費用。日ごとの版が置いてあり、どれが最新かは manifest に書いてある
TASK_COST = "https://openrouter.ai/api/v1/datasets/exports/benchmark-leaderboard/latest.manifest.json"
# 推論の強さごとの点と費用。会社の純正の道具で動かした分だけを使う
BUGS = "https://raw.githubusercontent.com/phuryn/bug-hunt-bench/main/data/benchmark.json"
BUG_CLI = {"Claude Code": "Claude ", "Codex CLI": ""}  # 道具 -> モデル名の前に足すことば
ARENA = {"overall": "ar_all", "coding": "ar_code", "japanese": "ar_ja"}
# 開発元の ID と、その開発元が自分で売っている API の ID が違うもの
OWN_API = {"alibaba": ["alibaba"], "zhipuai": ["zai", "zhipuai"], "zai": ["zai"], "meta": ["meta", "llama"]}
LAB_NAME = {"alibaba": "Alibaba (Qwen)", "zhipuai": "Z.ai (GLM)", "moonshotai": "Moonshot (Kimi)", "bytedance-seed": "ByteDance",
            "meta": "Meta", "xai": "xAI", "ibm": "IBM", "baai": "BAAI", "inclusionai": "InclusionAI", "stepfun": "StepFun",
            "minimax": "MiniMax", "openbmb": "OpenBMB", "tencent": "Tencent", "deepseek": "DeepSeek", "nvidia": "NVIDIA",
            "allenai": "Ai2", "liquid": "Liquid AI", "unbiased": "Unbiased", "nousresearch": "Nous Research", "ai21": "AI21 Labs", "arcee-ai": "Arcee AI", "swiss-ai": "Swiss AI", "sensenova": "SenseNova", "prism-ml": "PrismML", "xiaomi": "Xiaomi", "google": "Google", "mistral": "Mistral", "amazon": "Amazon"}
EFFORT = r"max|x-?high|high|medium|low|minimal|none|thinking|reasoning|non-reasoning"


def fetch(url, name, binary=False):
    p = CACHE / name
    if REFRESH or not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        for i in range(5):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                    p.write_bytes(r.read())
                break
            except (TimeoutError, OSError) as e:
                # 404 などは待っても変わらない
                if getattr(e, "code", 500) < 429 or i == 4:
                    raise
                time.sleep(2 * (i + 1))
    return p.read_bytes() if binary else p.read_text(encoding="utf-8")


def exact(s):
    return re.sub(r"[^a-z0-9.]", "", re.sub(r"(?<=\d)-(?=\d{1,2}(?!\d))", ".", s.lower()))


def loose(s):
    """語順・区切り・設定名の違いを無視した形。違うモデルをつなげないよう、数字と版名は落とさない"""
    s = re.sub(r"\((?:%s)[^)]*\)" % EFFORT, " ", s.lower())
    s = re.sub(r"(?<=\d)[-_](?=\d{1,2}(?!\d))", ".", s)
    t = re.findall(r"[a-z]+\d*(?:\.\d+)*[a-z]*|\d+(?:\.\d+)*[a-z]*", re.sub(r"[-_()/]", " ", s))
    t = [re.sub(r"\.0$", "", x) for x in t if x not in ("preview", "instruct", "it", "latest")]
    return "|".join(sorted("".join(t[i]) for i in range(len(t))))


def collect():
    import pyarrow.parquet  # ここでだけ使う

    models = json.loads(fetch("https://models.dev/models.json", "models.json"))
    api = json.loads(fetch("https://models.dev/api.json", "api.json"))
    epoch = zipfile.ZipFile(io.BytesIO(fetch("https://epoch.ai/data/benchmark_data.zip", "epoch.zip", True)))

    offers = {}
    for pid, p in api.items():
        for m in p["models"].values():
            c = m.get("cost") or {}
            cid = m.get("canonical_model_id")
            if cid and c.get("output"):
                offers.setdefault(cid, []).append((pid, c.get("input"), c.get("output"), c.get("cache_read")))

    out = {}
    for mid, m in models.items():
        mod = m.get("modalities") or {}
        # 音声の書き起こし・画像だけのモデルや、検索用の部品（embed・rerank）は載せない
        if "text" not in mod.get("output", []) or "text" not in mod.get("input", []) or not (m.get("limit") or {}).get("context") \
                or re.search(r"embed|rerank", mid):
            continue
        lab = mid.split("/")[0]
        hf = next((re.sub(r"^https://huggingface\.co/", "", l["url"]).strip("/")
                   for l in (m.get("weights") or []) + (m.get("links") or [])
                   if isinstance(l, dict) and re.match(r"https://huggingface\.co/[^/]+/[^/]+/?$", l.get("url", ""))), None)
        price, src = None, None
        o = offers.get(mid, [])
        own = [x for x in o if x[0] in OWN_API.get(lab, [lab])]
        if own:
            price, src = own[0][1:3], "own"
        elif o:
            price, src = (statistics.median(x[1] or 0 for x in o), statistics.median(x[2] for x in o)), "median"
        out[mid] = {
            "id": mid, "name": m["name"], "lab": lab, "open": bool(m.get("open_weights")),
            "date": m.get("release_date"), "ctx": (m.get("limit") or {}).get("context"),
            "lic": m.get("license"), "hf": hf if m.get("open_weights") else None,
            "pin": price and round(price[0], 3), "pout": price and round(price[1], 3), "psrc": src,
        }

    old = ROOT / "data.json"
    old = {m["id"]: m for m in json.loads(old.read_text())["models"]} if old.exists() else {}

    # サイズは Hugging Face の safetensors から。一度取れたら変わらないので、前の値があればそれを使う
    def params(m):
        o = old.get(m["id"], {})
        if o.get("hf") == m["hf"] and o.get("size") and o.get("gb"):
            m["size"], m["gb"] = o["size"], o["gb"]
            m["lic"] = m["lic"] or o.get("lic")
            return
        try:
            d = json.loads(fetch("https://huggingface.co/api/models/" + urllib.parse.quote(m["hf"]) + "?blobs=true",
                                 "hf/" + m["hf"].replace("/", "__") + ".json"))
        except Exception:
            # 回数の制限などで取れなかったら、前の値を残す
            if o.get("hf") == m["hf"]:
                m.update({k: o[k] for k in ("size", "gb") if o.get(k)})
                m["lic"] = m["lic"] or o.get("lic")
            return
        st = d.get("safetensors") or {}
        t = st.get("total")
        # 公式の重みのファイルの合計。合計が書かれていないモデルは、一番上に置かれたファイルを足す
        gb = st.get("totalFileSize") or sum(f.get("size") or 0 for f in d.get("siblings", []) if re.fullmatch(r"[^/]+\.safetensors", f["rfilename"]))
        if gb > 1e8:
            m["gb"] = round(gb / 1e9, 1)
        n = re.search(r"(?<![A-Za-z0-9.])(\d+(?:\.\d+)?)B(?![A-Za-z0-9])", m["hf"])
        if t and t > 1e8:  # 桁が違う小さな値は、数え間違い
            m["size"] = round(t / 1e9, 1)
        elif n:  # 重みの形式が違って数えられないときは、名前の「422B」を使う
            m["size"] = float(n.group(1))
        if not m["lic"]:
            c = d.get("cardData") or {}
            m["lic"] = c.get("license_name") or c.get("license")
    with cf.ThreadPoolExecutor(8) as ex:
        list(ex.map(params, [m for m in out.values() if m["hf"] and (m["date"] or "") >= "2025-06"]))

    ex_ix, lo_ix = {}, {}
    for mid, m in out.items():
        for n in {mid.split("/")[1], m["name"]}:
            ex_ix.setdefault(exact(n), set()).add(mid)
            lo_ix.setdefault(loose(n), set()).add(mid)

    aliases = json.loads((ROOT / "aliases.json").read_text())
    if bad := {v for v in aliases.values() if v not in out}:
        sys.exit(f"aliases.json に、一覧に無い ID がある: {sorted(bad)}")
    unmatched = []

    def find(name, src, date=None):
        if name in aliases:
            return aliases[name]
        for hit in (ex_ix.get(exact(name)), lo_ix.get(loose(name))):
            # 「(latest)」は日付つきの同じモデルの別名なので、両方当たったら日付つきのほうを選ぶ
            hit = [i for i in hit or () if not out[i]["name"].endswith("(latest)")] or list(hit or ())
            if len(hit) == 1:
                return hit[0]
        unmatched.append({"src": src, "name": name, "date": date})

    eff = {}

    def setting(e):
        e = e.lower().replace("-", "")
        return {"unknown": "", "reasoning": "thinking", "nonreasoning": "none"}.get(e, e)

    def put(mid, key, v, e):
        """モデルの行には一番高い点、設定ごとの行にはその設定の点"""
        out[mid][key] = max(out[mid].get(key, 0), v)
        d = eff.setdefault(mid, {}).setdefault(setting(e), {})
        d[key] = max(d.get(key, 0), v)

    rows = lambda f: csv.DictReader(io.TextIOWrapper(epoch.open(f), "utf-8"))
    for r in rows("epoch_capabilities_index/eci_scores.csv"):
        mid = find(r["Display name"], "epoch", r["date"])
        if mid:
            out[mid]["eci"] = max(out[mid].get("eci", 0), round(float(r["eci"]), 1))
    def model_of(r, key):
        # claude-opus-5-5_max / gpt-5-2025-08-07_high -> 設定名と日付を外す
        v = re.sub(r"[-_@](20\d{6}|20\d\d-\d\d-\d\d)$", "", r["Model version"].split("/")[-1].split("_")[0])
        v = re.sub(r"-(together|fireworks|modal|fallback|oss)$", "", v)  # 測ったときの提供元など
        return find(v, "epoch:" + key, r["Release date"])

    for key, (f, col) in BENCH.items():
        for r in rows(f):
            if not r[col]:
                continue
            mid = model_of(r, key)
            if mid:
                put(mid, key, round(float(r[col]) * 100, 1), r["Model version"].partition("_")[2])
    # 検索用の API は、データの更新のたびにしばらく止まるので、元のファイルを読む
    arena = fetch("https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/resolve/main/text/latest-00000-of-00001.parquet", "arena.parquet", True)
    for r in pyarrow.parquet.read_table(io.BytesIO(arena), columns=["model_name", "rating", "category"]).to_pylist():
        key = ARENA.get(r["category"])
        mid = key and find(re.sub(r"\s*\((?:%s)\)$" % EFFORT, "", r["model_name"], flags=re.I), "lmarena:" + r["category"])
        if mid:
            e = re.search(r"\((%s)\)$" % EFFORT, r["model_name"], flags=re.I)
            put(mid, key, round(r["rating"]), e.group(1) if e else "")

    # 作業1件の費用。提供会社ごとの行があるので、ふつうに使ったときの行（auto-routing）を選び、無ければ真ん中の値にする
    csv_info = json.loads(fetch(TASK_COST, "openrouter.manifest.json"))["files"]["csv"]
    raw = fetch(csv_info["url"], "openrouter.csv", True)
    if hashlib.sha256(raw).hexdigest() != csv_info["sha256"]:
        sys.exit("OpenRouter のファイルが、一覧に書かれた中身と違う。--refresh で取り直す")
    task, bad_cost = {}, set()
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
        if r["benchmark"] == "tau_bench_verified_airline" and float(r["avg_cost_per_task_usd"] or 0) > 0:
            task.setdefault(r["model_slug"] or r["model_permaslug"], []).append(r)
    for slug, rs in task.items():
        mid = slug if slug in out else find(slug.split("/")[1], "openrouter")
        if mid:
            rs = [r for r in rs if r["provider_name"] == "auto-routing"] or rs
            v = float("%.3g" % statistics.median(float(r["avg_cost_per_task_usd"]) for r in rs))
            # ふつうは入力10万〜80万トークン分。200万を超えるのは、別のモデルの測定が混ざったもの（2026-12 の nova-micro）
            if v > 2 * (out[mid]["pin"] or 1e9):
                print("費用が単価に合わないので外す:", mid, v)
                bad_cost.add(mid)
                continue
            out[mid]["cost"] = v
            out[mid]["cday"] = max(r["last_run_timestamp"] for r in rs)[:10]
    # 配られるのは直近90日に測った分だけ。前に取れた値は、測った日と一緒に残す
    for mid, m in old.items():
        if "cost" in m and mid in out and "cost" not in out[mid] and mid not in bad_cost:
            out[mid].update(cost=m["cost"], cday=m["cday"])

    # バグ直し。測り直す前の行（superseded）は使わない。モデルの行には、一番多く直した設定の数と費用を組で出す
    seen = {}
    for r in json.loads(fetch(BUGS, "bughunt.json"))["runs"]:
        if r["harness"] not in BUG_CLI or r["superseded"] or r["effort_status"] != "first_party" or not r["cost_usd"]:
            continue
        mid = find(BUG_CLI[r["harness"]] + r["model"], "bughunt", r["date"])
        if not mid:
            continue
        if (mid, r["effort"]) in seen:
            sys.exit(f"Bug Hunt Bench に、同じモデルと設定の行が2つある: {mid} {r['effort']}")
        v = seen[mid, r["effort"]] = {"bug": r["fixed"], "bcost": r["cost_usd"]}
        eff.setdefault(mid, {}).setdefault(setting(r["effort"]), {}).update(v)
        if (v["bug"], -v["bcost"]) > (out[mid].get("bug", -1), -out[mid].get("bcost", 0)):
            out[mid].update(v)

    order = ["max", "xhigh", "high", "thinking", "medium", "low", "minimal"]
    rank = lambda e: (order.index(e) if e in order else 8 if e not in ("none", "") else 9 if e == "none" else 10, e)
    for mid, d in eff.items():
        if len(d) > 1:
            out[mid]["eff"] = [{"e": e, **d[e]} for e in sorted(d, key=rank)]

    # 同じモデルが2つの ID で載っていることがある。値の多いほうに寄せる
    same = {}
    for mid, m in out.items():
        same.setdefault((m["lab"], m["name"].removesuffix(" (latest)"), m["date"]), []).append(mid)
    for ids in same.values():
        ids.sort(key=lambda i: (out[i]["name"].endswith("(latest)"), -sum(v is not None for v in out[i].values()), i))
        for i in ids[1:]:
            for k, v in out.pop(i).items():
                if out[ids[0]].get(k) is None:
                    out[ids[0]][k] = v

    # 出典の形が変わって値がごっそり消えたときは、書き出さずに止める
    for k in ["eci", *ARENA.values(), *BENCH, "size", "gb", "pout", "cost", "bug"]:
        a, b = sum(m.get(k) is not None for m in old.values()), sum(m.get(k) is not None for m in out.values())
        if b < a * .8:
            sys.exit(f"{k} のあるモデルが {a} から {b} に減った。出典を確かめる")

    labs_meta = {}
    for lab in sorted({m["lab"] for m in out.values()}):
        labs_meta[lab] = LAB_NAME.get(lab) or (api.get(lab) or {}).get("name") or lab.replace("-", " ").title()
    data = {"built": dt.date.today().isoformat(), "labs": labs_meta,
            "models": [{k: v for k, v in m.items() if v is not None} for _, m in sorted(out.items())]}

    svgs = {}
    for lab in labs_meta:
        try:
            svgs[lab] = fetch(f"https://models.dev/logos/{lab}.svg", f"logos/{lab}.svg")
        except Exception:
            pass
    # ロゴの無い開発元には共通の絵が返るので、それは使わない
    same = collections.Counter(svgs.values())
    svgs = {k: v for k, v in svgs.items() if same[v] < 5}
    data["logos"] = sorted(svgs)
    dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    # 1モデル1行。どのモデルのどの数字が変わったかを、履歴で見られるようにする
    (ROOT / "data.json").write_text('{"built":%s,\n"sources":%s,\n"changes":%s,\n"labs":%s,\n"logos":%s,\n"models":[\n%s\n]}\n' % (
        dump(data["built"]), dump(SOURCES), dump(CHANGES), dump(labs_meta), dump(data["logos"]), ",\n".join(map(dump, data["models"]))))
    (CACHE / "unmatched.json").write_text(json.dumps(unmatched, ensure_ascii=False, indent=1))

    ms = data["models"]
    y = [m for m in ms if m.get("date", "") >= "2026"]
    print("models", len(ms), "2026:", len(y), "open", sum(m["open"] for m in y))
    for k in ["eci", *ARENA.values(), *BENCH, "size", "gb", "lic", "pout", "cost", "bug", "ctx"]:
        print(f"  {k:9} all {sum(k in m for m in ms):4}  2026 {sum(k in m for m in y):4}")
    print("with settings", sum("eff" in m for m in ms), "2026:", sum("eff" in m for m in y))
    print("unmatched", len({(u['src'].split(':')[0], u['name']) for u in unmatched}))


def page():
    """data.json とひな形から dist/ を作る"""
    data = json.loads((ROOT / "data.json").read_text())
    (DIST / "logos").mkdir(parents=True, exist_ok=True)
    for old in (DIST / "logos").glob("*.svg"):
        old.unlink()
    for lab in data["logos"]:
        (DIST / "logos" / f"{lab}.svg").write_text(fetch(f"https://models.dev/logos/{lab}.svg", f"logos/{lab}.svg"))
    (DIST / "data.json").write_text((ROOT / "data.json").read_text())
    (DIST / "licenses").mkdir(exist_ok=True)
    for f in (ROOT / "licenses").glob("*.txt"):
        (DIST / "licenses" / f.name).write_text(f.read_text())
    (DIST / "ogp.png").write_bytes((ROOT / "ogp.png").read_bytes())
    tips = json.dumps({t["id"]: [t["n"], t["s"]] for t in TERMS}, ensure_ascii=False, separators=(",", ":"))
    (DIST / "index.html").write_text((ROOT / "template.html").read_text().replace("/*TERMS*/null", tips))
    guide()


def guide():
    """ことばの説明のページ。日本語が guide.html、英語が guide-en.html"""
    ui = [
        {"lang": "ja", "site": "LLMくらべ", "title": "ことばの説明", "back": "表に戻る", "home": "./", "more": "元の説明",
         "other": "guide-en.html", "otherlang": "en", "othername": "English"},
        {"lang": "en", "site": "LLM Kurabe", "title": "What the columns mean", "back": "Back to the table", "home": "./?lang=en", "more": "Source",
         "other": "guide.html", "otherlang": "ja", "othername": "日本語"},
    ]
    page = (ROOT / "guide.template.html").read_text()
    for i, u in enumerate(ui):
        v = dict(u)
        v["toc"] = "\n".join(f'<li><a href="#{t["id"]}">{t["n"][i]}</a></li>' for t in TERMS)
        v["body"] = "\n".join(
            f'<section id="{t["id"]}"><h2>{t["n"][i]}</h2>\n<p class="lead">{t["s"][i]}</p>\n{t["b"][i]}'
            + (f'\n<p class="more">{u["more"]}: ' + ", ".join(f'<a href="{h}">{n}</a>' for n, h in t["more"]) + "</p>" if t["more"] else "")
            + "</section>" for t in TERMS)
        html = re.sub(r"\{\{(\w+)\}\}", lambda m: v[m[1]], page)
        (DIST / ("guide.html" if i == 0 else "guide-en.html")).write_text(html)


if __name__ == "__main__":
    if "--page" not in sys.argv:
        collect()
    page()
