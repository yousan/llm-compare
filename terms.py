"""ことばの説明。表の「?」の短い説明 (s) と、説明ページ guide.html の本文 (b) の両方をここから作る。

どの項目も [日本語, 英語]。more は元の説明へのリンク。
"""

TERMS = [
    {
        "id": "open-weight",
        "n": ["オープンとクローズド", "Open and closed"],
        "s": ["モデルの中身（重み）をダウンロードして、自分のマシンで動かせるのがオープン。クローズドは、API や提供元のサービスからだけ使える。",
              "Open models let you download the weights and run them on your own machine. Closed models are only available through an API or the provider’s service."],
        "b": ["""<p>重みは、LLM が学習で身につけた大量の数値のこと。これが公開されていれば、手元のマシンや自分で借りたサーバーで動かせる。データを外に出さずに使いたいとき、費用を自分で管理したいとき、モデルに手を加えたいときに向く。</p>
<p>クローズドのモデルは重みが公開されていない。提供元の API やアプリから使い、費用は使った量で決まる。</p>
<h3>気をつけること</h3>
<p>オープンウェイトは「重みが公開されている」という意味で、学習に使ったデータやコードまで公開されているとは限らない。商用利用などの条件もモデルごとに違うので、使う前に「ライセンス」の列を見る。</p>""",
              """<p>Weights are the large set of numbers a model learned in training. If they are published, you can run the model on your own machine or on a server you rent. That suits work where data must stay in house, where you want to control cost, or where you want to modify the model.</p>
<p>The weights of closed models are not published. You use them through the provider’s API or app and pay by usage.</p>
<h3>Keep in mind</h3>
<p>Open-weight means the weights are published. The training data and code often are not. Terms such as commercial use differ by model, so check the License column first.</p>"""],
        "more": [["models.dev", "https://models.dev/"]],
    },
    {
        "id": "size",
        "n": ["サイズ（パラメータ数と容量）", "Size (parameters and file size)"],
        "s": ["上の B は重みに入っている数値の個数で、10B は100億個。下の GB は、開発元が配っている重みのファイルの大きさ。4bit に縮めた版なら、もっと小さいことが多い。",
              "Top (B): how many numbers the weights contain; 10B is 10 billion. Bottom (GB): size of the weight files the developer publishes. 4-bit versions are often much smaller."],
        "b": ["""<p>B は10億、T は1兆。必要なメモリは「個数 × 1個を何ビットで持つか」でだいたい決まる。</p>
<ul><li>16bit なら、10B で約20GB</li><li>4bit に縮めた版なら、10B で約5GB</li></ul>
<p>実際に動かすときは、これに会話の長さに応じたメモリが加わる。</p>
<h3>容量（GB）</h3>
<p>開発元が Hugging Face で配っている重みのファイルの合計。1GB は10億バイト。どの形で配るかは開発元しだいなので、30B で約60GB のモデル（16bit）と、95B で約63GB のモデル（ほぼ4bit）が並ぶこともある。</p>
<p>16bit で配られているモデルは、4bit に縮めた版だと3分の1前後になる。手元で動かすときは、こちらを使うことが多い。この表には、ほかの人が縮めた版の大きさは載せていない。</p>
<h3>気をつけること</h3>
<ul><li>一度に一部だけを使う作り（MoE）のモデルも、全部の個数を載せている。メモリは全部の分が要るが、計算の量は一度に使う分で決まる</li>
<li>クローズドのモデルは個数を公開していないことが多く、「–」になる</li>
<li>大きいほど良い点とは限らない。新しい小さなモデルが、古い大きなモデルを上回ることもある</li></ul>
<h3>この表の数字</h3>
<p>個数も Hugging Face にある重みのファイルから数えた値。数えられないときは、モデル名に書かれた「27B」などを使っている。</p>""",
              """<p>B is a billion and T is a trillion. The memory you need is roughly the number of parameters times the bits used for each.</p>
<ul><li>At 16-bit, 10B is about 20 GB</li><li>Compressed to 4-bit, 10B is about 5 GB</li></ul>
<p>Running the model takes extra memory on top of this, depending on the length of the conversation.</p>
<h3>File size (GB)</h3>
<p>The total of the weight files the developer publishes on Hugging Face. 1 GB is a billion bytes. Developers choose the format, so a 30B model at about 60 GB (16-bit) can sit next to a 95B model at about 63 GB (close to 4-bit).</p>
<p>Models published at 16-bit shrink to around a third when compressed to 4-bit, which is what people often run on their own machines. The table does not include compressed versions made by others.</p>
<h3>Keep in mind</h3>
<ul><li>Some models use only part of their weights at a time (mixture of experts). The table shows the full count. Memory depends on the full count, while the amount of computation depends on the part in use</li>
<li>Closed models often do not disclose the number, so they show “–”</li>
<li>Bigger is not always better. A newer small model can beat an older large one</li></ul>
<h3>Numbers in this table</h3>
<p>Counted from the weight files on Hugging Face. When that is not possible, the size written in the model name, such as “27B”, is used.</p>"""],
        "more": [["Hugging Face", "https://huggingface.co/models"]],
    },
    {
        "id": "score",
        "n": ["スコア（総合スコア）", "Score (overall)"],
        "s": ["50を超えるベンチマークの結果を、1つの目盛りにまとめた点。高いほど、難しい問題まで解けている。GPT-5 が150。",
              "Results from over 50 benchmarks combined on one scale. A higher score means the model does better on harder benchmarks. GPT-5 is 150."],
        "b": ["""<p>研究機関の Epoch AI が出している Epoch Capabilities Index（ECI）の値。モデルごとに受けているベンチマークが違っても比べられるように、両方が受けたベンチマークを手がかりに難しさをそろえ、1つの目盛りに乗せている。</p>
<h3>数字の読み方</h3>
<p>点は推定値で、幅がある。2026年のモデルではだいたい上下2点、測った数の少ない最新のモデルでは5点ほどになる。1〜2点の差は、ほぼ同じと見てよい。</p>
<h3>気をつけること</h3>
<ul><li>得意と不得意はならされて見えなくなる。用途が決まっているなら、コーディングや日本語などの列も合わせて見る</li>
<li>測られていないモデルは「–」になる。点が低いという意味ではない</li></ul>""",
              """<p>This is the Epoch Capabilities Index (ECI), published by the research group Epoch AI. Models are not all tested on the same benchmarks, so ECI uses the benchmarks they share to work out how hard each one is, then places every model on one scale.</p>
<h3>Reading the number</h3>
<p>The score is an estimate with a margin. For 2026 models it is about 2 points either way, and around 5 for the newest models with few results. Treat a gap of 1 or 2 points as a tie.</p>
<h3>Keep in mind</h3>
<ul><li>Strengths and weaknesses are averaged out. If you have a specific use, also check columns such as coding or Japanese</li>
<li>Models that have not been measured show “–”. That does not mean a low score</li></ul>"""],
        "more": [["Epoch Capabilities Index", "https://epoch.ai/eci"]],
    },
    {
        "id": "lmarena",
        "n": ["LMArena（人の投票）", "LMArena (human votes)"],
        "s": ["同じ質問への2つの回答を、モデルの名前を伏せて人が見比べ、良いほうに投票した結果の点。",
              "People compare two answers to the same question without seeing the model names and vote for the better one. The rating comes from those votes."],
        "b": ["""<p>チェスの順位付けに似た方法で、勝ち負けの記録から点を出している。強い相手に勝つほど点が上がる。</p>
<h3>3つの列</h3>
<ul><li><b>全体</b>: すべての質問</li><li><b>コーディング</b>: コーディングの質問だけ</li><li><b>日本語</b>: 日本語の質問だけ</li></ul>
<h3>数字の読み方</h3>
<p>点そのものより差を見る。100点の差は、高いほうが約64%の割合で選ばれるくらいの違い。</p>
<h3>気をつけること</h3>
<p>測っているのは「人がどちらを好むか」で、答えの正しさを検査したものではない。読みやすさや文体の好みも入る。</p>""",
              """<p>The rating is worked out from wins and losses, much like chess ratings. Beating a strong opponent raises it more.</p>
<h3>The three columns</h3>
<ul><li><b>Overall</b>: all questions</li><li><b>Coding</b>: coding questions only</li><li><b>Japanese</b>: questions in Japanese only</li></ul>
<h3>Reading the number</h3>
<p>Look at the gap rather than the rating itself. A gap of 100 means the higher model is preferred about 64% of the time.</p>
<h3>Keep in mind</h3>
<p>This measures which answer people prefer. It does not check whether the answer is correct, and taste in style and readability plays a part.</p>"""],
        "more": [["LMArena leaderboard dataset", "https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset"]],
    },
    {
        "id": "price",
        "n": ["価格", "Price"],
        "s": ["API の料金。100万トークンあたりのドル。入力は送る文章、出力は返ってくる文章の分。",
              "API price in US dollars per million tokens. Input is the text you send and output is the text you get back."],
        "b": ["""<p>トークンは、文章を細かく区切った単位。入力より出力のほうが高いのがふつうで、考える過程の文章も出力として数えられることが多い。</p>
<h3>この表の数字</h3>
<ul><li>開発元が自分で API を売っているモデルは、その価格</li>
<li>* が付いているのは、開発元の API の価格が見つからず、ほかの提供会社の価格の中央値を出しているもの</li></ul>
<h3>気をつけること</h3>
<p>同じ作業でも、使うトークンの量はモデルや設定によって大きく違う。単価が安いモデルのほうが、作業全体では高くつくこともある。</p>""",
              """<p>A token is a small piece of text. Output usually costs more than input, and the text a model writes while thinking is often billed as output.</p>
<h3>Numbers in this table</h3>
<ul><li>If the developer sells its own API, that price is shown</li>
<li>* means no price from the developer was found, so the median price across other providers is shown</li></ul>
<h3>Keep in mind</h3>
<p>Models and effort settings use very different numbers of tokens for the same work. A model with a lower price can end up costing more for a whole task.</p>"""],
        "more": [["models.dev", "https://models.dev/"]],
    },
    {
        "id": "cost",
        "n": ["1件の費用", "Cost per task"],
        "s": ["航空会社の窓口役として客の依頼を1件こなすのに、かかった API 料金の平均。考える分も入った実際の費用なので、単価より比べやすい。",
              "Average API cost of handling one customer request as an airline support agent. It reflects everything the model used, thinking included, so it compares better than token prices."],
        "b": ["""<p>τ²-bench というテストの航空会社編を、OpenRouter が各モデルに解かせて測ったもの。客役の AI とやり取りしながら、決まりを確かめ、便を調べ、予約の変更や返金までを行う。</p>
<h3>数字の読み方</h3>
<p>金額そのものより、モデルどうしの比を見る。1件の重さは作業によって変わるので、プログラミングのような長い作業では何倍にもなる。</p>
<h3>この表の数字</h3>
<ul><li>OpenRouter をふつうに使ったときの値。それが無いモデルは、提供会社ごとの値の中央値</li>
<li>失敗した分の費用も入った平均。同じ所を回り続けるモデルは、単価が安くても高く出る</li>
<li>金額にマウスを重ねると、測った日が出る。その後に値下げがあっても、金額は変わらない</li></ul>
<h3>気をつけること</h3>
<ul><li>推論の強さ（High や Max など）は、元のデータに書かれていない。設定ごとの費用も出せない</li>
<li>測られるまでに時間がかかるので、出たばかりのモデルは「–」になりやすい</li></ul>""",
              """<p>OpenRouter runs each model through the airline part of a test called τ²-bench. The model talks with a customer played by another AI, checks the policy, looks up flights, and changes bookings or issues refunds.</p>
<h3>Reading the number</h3>
<p>Look at the ratio between models rather than the amount itself. Longer work such as programming can cost many times more.</p>
<h3>Numbers in this table</h3>
<ul><li>The value for normal use of OpenRouter. If there is none, the median across providers</li>
<li>Failed attempts are included in the average. A model that keeps going in circles can cost a lot even at a low token price</li>
<li>Hover over an amount to see when it was measured. Later price cuts are not reflected</li></ul>
<h3>Keep in mind</h3>
<ul><li>The source data does not say which effort setting, such as High or Max, was used, so there is no cost for each setting</li>
<li>Measuring takes time, so the newest models often show “–”</li></ul>"""],
        "more": [["τ²-Bench: Airline (OpenRouter)", "https://openrouter.ai/benchmarks/tau2-bench-airline"]],
    },
    {
        "id": "bughunt",
        "n": ["バグ直し（Claude Code・Codex）", "Bug fixing (Claude Code, Codex)"],
        "s": ["実際のコード2つに仕込んだ105個のバグを、Claude Code か Codex に探して直させた結果。推論の強さごとに、直した数と費用が分かる。",
              "Claude Code or Codex looks for 105 bugs hidden in two real codebases and fixes them. Shows bugs fixed and cost for each effort setting."],
        "b": ["""<p>Pawel Huryn さんが個人で測っている Bug Hunt Bench の結果。2つのコードを1回ずつ見せて、見つけたバグを直させる。何が仕込まれているかは教えない。</p>
<h3>2つの列</h3>
<ul><li><b>直した数</b>: 105個のうち、正しく直せた数</li><li><b>1回の費用</b>: 2つのコードを合わせた費用。API の定価で計算した額で、Claude や ChatGPT の月額プランで使うときに払う額とは違う</li></ul>
<h3>数字の読み方</h3>
<p>モデル名を押すと、Low から Max までの設定ごとの値が開く。閉じているときは、一番多く直した設定の数と費用が出る。</p>
<h3>気をつけること</h3>
<ul><li>同じ設定でも、測るたびに数個は変わる。1回しか測っていない設定もあるので、小さな差は同じと見る</li>
<li>載せているのは、Anthropic のモデルを Claude Code で、OpenAI のモデルを Codex で動かした分だけ</li></ul>""",
              """<p>Results from Bug Hunt Bench, run by Pawel Huryn. The model sees each of two codebases once and fixes the bugs it finds. It is not told what was planted.</p>
<h3>The two columns</h3>
<ul><li><b>Fixed</b>: bugs fixed correctly, out of 105</li><li><b>Cost per run</b>: the total for both codebases at API list prices. This is not what you pay on a monthly Claude or ChatGPT plan</li></ul>
<h3>Reading the number</h3>
<p>Click a model name to see each setting from Low to Max. While closed, the row shows the setting that fixed the most bugs, with its cost.</p>
<h3>Keep in mind</h3>
<ul><li>Results shift by a few bugs between runs, and some settings were run only once. Treat small gaps as a tie</li>
<li>Only Anthropic models in Claude Code and OpenAI models in Codex are included</li></ul>"""],
        "more": [["Bug Hunt Bench", "https://bughunt.productcompass.pm/"], ["GitHub", "https://github.com/phuryn/bug-hunt-bench"]],
    },
    {
        "id": "context",
        "n": ["コンテキスト", "Context"],
        "s": ["一度に扱える文章の長さ。質問、渡した資料、それまでの会話を合わせた上限。単位はトークン。",
              "How much text a model can handle at once, counting your question, any documents and the conversation so far. Measured in tokens."],
        "b": ["""<p>K は1,000、M は100万。上限を超えると、古い部分を削るか要約する必要がある。</p>
<h3>気をつけること</h3>
<p>上限まで入れられることと、全部を正確に使いこなせることは別。長い資料では、必要な所だけを渡したほうが良い答えになることも多い。</p>""",
              """<p>K is a thousand and M is a million. Beyond the limit, older text has to be dropped or summarized.</p>
<h3>Keep in mind</h3>
<p>Being able to accept that much text is not the same as using all of it accurately. With long documents, passing only the relevant parts often gives a better answer.</p>"""],
        "more": [["models.dev", "https://models.dev/"]],
    },
    {
        "id": "license",
        "n": ["ライセンス", "License"],
        "s": ["重みを使うときの条件。Apache-2.0 や MIT は商用でも使いやすい。独自の条件が付くモデルもある。",
              "The terms for using the weights. Apache-2.0 and MIT are easy to use commercially. Some models have their own terms."],
        "b": ["""<p>オープンのモデルでも、使い方に条件が付くことがある。</p>
<ul><li><b>Apache-2.0、MIT</b>: 著作権の表示などを守れば、商用でも使える</li>
<li><b>独自のライセンス</b>: 会社の規模、用途、作ったものの公開方法などに条件が付くことがある</li></ul>
<p>表の値は一覧データから自動で取ったもの。使うと決めたら、モデルのページで本文を確かめる。</p>""",
              """<p>Open models can still come with conditions.</p>
<ul><li><b>Apache-2.0, MIT</b>: commercial use is allowed as long as you keep the required notices</li>
<li><b>Custom licenses</b>: may set conditions on company size, purpose, or how you publish what you build</li></ul>
<p>The values here are collected automatically. Before you commit to a model, read the license on its own page.</p>"""],
        "more": [],
    },
    {
        "id": "gpqa",
        "n": ["GPQA（科学の難問）", "GPQA (hard science)"],
        "s": ["生物・物理・化学の大学院レベルの4択問題198問の正解率。当てずっぽうで25%。",
              "Accuracy on 198 graduate-level multiple-choice questions in biology, physics and chemistry. Guessing scores 25%."],
        "b": ["""<p>その分野の博士か博士課程の人が作った問題で、専門外の人はネットで調べても解きにくい。この表では、特に質の高い198問（Diamond）の結果を使っている。OpenAI が博士レベルの専門家に解いてもらったときの正解率は69.7%だった。</p>""",
              """<p>The questions were written by people with, or working toward, a PhD in the field, and are hard for others even with web access. This table uses the 198-question Diamond subset. When OpenAI had PhD-level experts answer it, they scored 69.7%.</p>"""],
        "more": [["GPQA Diamond (Epoch AI)", "https://epoch.ai/benchmarks/gpqa-diamond"]],
    },
    {
        "id": "frontiermath",
        "n": ["FrontierMath（高度な数学）", "FrontierMath (advanced math)"],
        "s": ["数学者が作った、研究者でも数時間かかる問題の正解率。",
              "Accuracy on original problems by mathematicians that take a researcher hours to solve."],
        "b": ["""<p>数論、解析、代数幾何など幅広い分野の問題でできている。この表は Tiers 1–3（295問、2026年6月に改訂された版）の結果。モデルは Python を動かしながら解ける。</p>
<h3>気をつけること</h3>
<p>作成の資金は OpenAI が出していて、問題の一部を OpenAI だけが見られる。</p>""",
              """<p>Problems cover number theory, analysis, algebraic geometry and more. This table uses Tiers 1–3: 295 problems, in the version revised in June 2026. Models may run Python while solving.</p>
<h3>Keep in mind</h3>
<p>OpenAI funded the benchmark and has exclusive access to part of the problems.</p>"""],
        "more": [["FrontierMath", "https://epoch.ai/frontiermath"]],
    },
    {
        "id": "simpleqa",
        "n": ["SimpleQA（事実の正確さ）", "SimpleQA (factual accuracy)"],
        "s": ["短い答えが1つに決まる事実の質問1,000問の正解率。検索なしで、どれだけ知っているかを見る。",
              "Accuracy on 1,000 factual questions with one short answer. It shows how much a model knows without searching."],
        "b": ["""<p>Google が問題を見直した SimpleQA Verified を、Epoch AI が測ったもの。</p>
<h3>気をつけること</h3>
<p>「分からなくても一番ありそうな答えを出して」と指示して測っている。知らないことを知らないと言えるかどうかは、この点では分からない。</p>""",
              """<p>Epoch AI’s own runs of SimpleQA Verified, a version of the question set revised by Google.</p>
<h3>Keep in mind</h3>
<p>Models are told to give their best guess even when unsure. The score does not show whether a model admits what it does not know.</p>"""],
        "more": [["SimpleQA Verified (Epoch AI)", "https://epoch.ai/benchmarks/simple-qa-verified"]],
    },
    {
        "id": "aime",
        "n": ["AIME（競技数学）", "AIME (contest math)"],
        "s": ["アメリカの高校生向け数学コンテスト AIME に似せた問題45問の正解率。",
              "Accuracy on 45 problems in the style of AIME, a US high-school math contest."],
        "b": ["""<p>模擬試験 OTIS Mock AIME の2024年と2025年の問題を使っている。答えは0から999の整数。</p>
<h3>気をつけること</h3>
<p>問題が45問と少ないので、1問で約2%動く。最近のモデルは満点に近く、上位どうしの差はつきにくい。</p>""",
              """<p>Uses the 2024 and 2025 OTIS Mock AIME practice exams. Every answer is a whole number from 0 to 999.</p>
<h3>Keep in mind</h3>
<p>With only 45 problems, one question moves the score by about 2%. Recent models score close to full marks, so it says little about the gap between top models.</p>"""],
        "more": [["OTIS Mock AIME (Epoch AI)", "https://epoch.ai/benchmarks/otis-mock-aime-2024-2025"]],
    },
]
