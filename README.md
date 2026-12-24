# LLMくらべ

**https://yousan.github.io/llm-compare/**

オープンウェイトとクローズドの LLM を、1つの表で見比べるページ。絞り込み・列・並び順は URL に残るので、そのまま人に渡せる。日本語と英語を切り替えられる。

モデルを名指しで並べたいときは、「モデル」の小窓で名前をさがしてチェックする。URL を直に書くなら `?m=anthropic/claude-opus-5-6,alibaba/qwen4-35b-a3b` のように、`data.json` の `id` を `,` でつなぐ。最初の公開日の条件は2026年からなので、それより古いモデルを入れるときは `&since=` も付ける。

*A single table for comparing open-weight and closed LLMs. See [Sources](#出典--sources) for data credits.*

## 出典 / Sources

| 載せているもの | 出典 | 利用条件 |
|---|---|---|
| モデルの一覧、公開日、価格、コンテキスト、ライセンス名、ロゴ | [models.dev](https://models.dev/)（[GitHub](https://github.com/anomalyco/models.dev)） | [MIT](licenses/models.dev.txt) |
| スコア（総合） | Epoch AI, [Epoch Capabilities Index](https://epoch.ai/eci) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| GPQA、FrontierMath、SimpleQA、AIME | Epoch AI, [Capabilities & benchmarking](https://epoch.ai/benchmarks)。Epoch AI が自分で測ったものだけ | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| LMArena（全体・コーディング・日本語） | LMArena, [leaderboard-dataset](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| 1件の費用 | OpenRouter, [benchmark-leaderboard](https://openrouter.ai/benchmarks/tau2-bench-airline)（τ²-bench の航空会社編） | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| バグ直し（直した数、1回の費用） | Pawel Huryn, [Bug Hunt Bench](https://bughunt.productcompass.pm/)（[GitHub](https://github.com/phuryn/bug-hunt-bench)）。Claude Code と Codex CLI の分だけ | [MIT](https://github.com/phuryn/bug-hunt-bench#author-and-license)（"MIT. Use anything; a link back is appreciated."） |
| サイズ（パラメータ数）、容量（公式の重みのファイル）、一部のライセンス名 | [Hugging Face](https://huggingface.co/) の各モデルのページ | 各モデルのページに従う |

元のデータから変えた点:

- 出典ごとに違うモデル名を、models.dev の ID にそろえた
- 点を丸めた
- 1つのモデルに Max や High などの設定ごとの点があるときは、一番高いものをモデルの点にした（設定ごとの点も残している）
- 開発元の API の価格が無いモデルは、ほかの提供会社の価格の中央値を出した（表では `*` 付き）
- 1件の費用は、OpenRouter がふつうに振り分けたときの値（`auto-routing`）を使い、無ければ提供会社ごとの値の中央値にした。配られるのは直近90日に測った分だけなので、前に取れた値は測った日（`cday`）と一緒に残している
- バグ直しは、測り直す前の古い行を除いた。モデルの値には、一番多く直した設定の数と費用を組で使った

ロゴと製品名は、それぞれの会社の商標。このページは、どの会社や出典とも提携していない。

### 引用 / Citations

- Epoch AI, 'Epoch Capabilities Index'. Published online at epoch.ai. Retrieved from 'https://epoch.ai/eci' [online resource].
- Epoch AI, 'Capabilities & benchmarking'. Published online at epoch.ai. Retrieved from 'https://epoch.ai/benchmarks' [online resource].
- OpenRouter. "OpenRouter benchmark leaderboard". Retrieved from https://openrouter.ai/api/v1/datasets/exports/benchmark-leaderboard/latest.csv. CC BY 4.0.
- Huryn, P. *Bug Hunt Bench: 105 real bugs, two production repos, frontier coding models graded blind.* https://bughunt.productcompass.pm — data: https://github.com/phuryn/bug-hunt-bench

取得した日は `data.json` の `built` にある。

### 載せていないデータ

次のものは、転載してよいと書かれた条件を確かめられなかったので載せていない（2026-12-24 に確認）。

| データ | 理由 |
|---|---|
| Artificial Analysis、CritPt | 規約が転載と自動での取得を認めていない |
| ARC-AGI-2 | [規約](https://arcprize.org/terms)が、サイトの内容の利用を個人の非商用か社内に限っている |
| CursorBench | [規約](https://cursor.com/terms-of-service)が、サイトからのデータの抜き出しを禁じている |
| FrontierCode | [サイトの規約](https://cognition.com/legal/website-terms-of-use)が、内容の複製と公開を認めていない |
| APEX-Agents | 問題のデータは CC BY 4.0 だが、順位表の点の利用条件を確かめられなかった |
| BenchLM | 非商用なら使える（CC BY-NC 4.0）が、設定ごとの費用は ARC Prize や Cognition などの測定で、元の条件が別にある |
| ALE-Bench | 結果をまとめて取得できるようにしているが、利用条件が書かれていない |

Epoch AI が配っているデータのうち、ほかの測定元から集めたもの（`*_external.csv`）は CC BY ではなく元の条件に従う。そのため使っていない。

## ライセンス / License

コードと説明の文章は [MIT License](LICENSE)。`data.json` の中身とロゴには掛からない。それぞれ、上の「出典」の条件に従う。

*Code and explanatory text are under the [MIT License](LICENSE). It does not cover the contents of `data.json` or the logos, which remain under the terms listed in Sources.*

## ファイル

| ファイル | 中身 |
|---|---|
| `data.json` | 表のデータ。1モデル1行。自動で作るので手で直さない |
| `aliases.json` | モデル名の対応表。`{"出典での名前": "models.dev の ID"}`。自動で結び付かなかった名前を手で足す |
| `build.py` | データを集めて `data.json` を作り、ページを `dist/` に出す |
| `template.html` | 表のページ |
| `terms.py`、`guide.template.html` | 列の説明。表の「?」と説明ページの両方をここから作る |
| `licenses/` | 出典のライセンスの本文 |
| `shot3.cjs`、`shot5.cjs` | 画面の動作の確認（Playwright） |
| `.github/workflows/update.yml` | 毎日の更新と公開 |

## 作り方

Python 3.10 以上。データを集めるときは pyarrow が要る（`pip install -r requirements.txt`）。`--page` だけなら要らない。

```sh
python3 build.py            # データを集めて data.json とページを作る（取得済みの cache/ があれば使う）
python3 build.py --refresh  # データを取り直す
python3 build.py --page     # data.json には触らず、ページだけ作り直す
```

毎日11時半ごろ（日本時間）に GitHub Actions がデータを取り直し、変わっていれば `data.json` をコミットしてページを公開する。値のあるモデルが急に減ったときは、公開せずに止まる。

ページは `data.json` を読み込むので、`dist/` を Web サーバーで開く。

```sh
python3 -m http.server -d dist
```
