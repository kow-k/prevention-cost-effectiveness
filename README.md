# curse-of-omission

**The curse of omission: quantifying the expected cost of *not considering* an uncertain factor, and the optimal timing of acting on it — whether to avert a loss or to seize a gain.**

科学的に不確実な要因を「確証がない」として無視することは、その発生確率をゼロと置く判断に等しい。このリポジトリは、その判断の期待損失（**Ω：省略による後悔**）を計算する静的モデルと、「今やるか、情報を待つか」を毎期選べる場合の最適な行動のタイミングを求める動的モデル（最適停止）を提供する。損失を防ぐ投資（予防）にも、利得を取りにいく投資（機会）にも同じ数式で使え、福島第一原発の津波対策（2008年時点の判断）と日亜化学の青色 LED 開発（1989年時点の判断）に適用している。

> Treating an uncertain factor as non-existent is itself a decision — the most optimistic one. This repository implements (1) a static decision-theoretic model (generalised Hand rule + value of information) that measures the expected regret of that omission, and (2) a dynamic optimal-stopping model with Bayesian learning that finds when to take each precaution, under memoryless (Poisson), quasi-periodic (BPT renewal) or uncertain hazard models. The same mathematics covers averting losses and seizing gains; the models are applied to tsunami protection at Fukushima Daiichi (decision point 2008) and to Nichia's blue-LED programme (decision point 1989).

## 名前について

「次元の呪い」や「勝者の呪い」と同じく、ここでの「呪い」は、個々人の注意だけでは避けにくい構造的な落とし穴を指す。不確実な要因を考慮しないことの損失は、事後には「想定外」として処理されやすく、同じ誤りが繰り返される。心理学でいう不作為バイアス（行為による害より不作為による害を軽く評価する傾向）とも重なる。このリポジトリは、その損失を数値にして見えるようにし、考慮しないことの側に説明責任を負わせるための道具を提供する。

> As with the curse of dimensionality or the winner's curse, the "curse" here is a structural pitfall that individual vigilance alone rarely avoids: losses from not considering an uncertain factor are filed afterwards as "unforeseeable", so the same error recurs. It also echoes omission bias in psychology. This repository makes those losses visible as numbers and puts the burden of justification on not considering.

## ドキュメント

| 文書 | 内容 |
|---|---|
| [docs/model.md](docs/model.md) | 静的モデルの考え方：三つの方針、Ω、数値例、頑健版、責任配分、バックプロパゲーションとの対応 |
| [docs/formulation.md](docs/formulation.md) | 静的モデルの数理的定式化：全計算の数式、命題と証明、コードとの対応 |
| [docs/dynamic.md](docs/dynamic.md) | 動的モデル：ベルマン方程式、ハザードモデル（ポアソン型・更新過程型・混合）、福島ケースの結果 |
| [docs/parameter-guide.md](docs/parameter-guide.md) | 新しい事例のパラメータの決め方：手順、目安、損益分岐点、動的モデルの設定、落とし穴 |
| [docs/fukushima-case.md](docs/fukushima-case.md) | 福島第一原発ケース：事実、パラメータ、静的・動的モデルの結果、解釈、出典 |
| [docs/nichia-case.md](docs/nichia-case.md) | 日亜化学の青色 LED ケース（1989年）：損失の回避ではなく利得の獲得として読み替えた「鏡像」の適用例 |

初めて読む場合は model.md → fukushima-case.md → dynamic.md の順を勧める。数式で検証したい場合は formulation.md と dynamic.md の §1〜3、新しい事例に使う場合は parameter-guide.md。

## ファイル構成

```
curse-of-omission/
├── README.md
├── LICENSE                     MIT
├── docs/                       上の表の6文書
├── src/curse_of_omission/
│   ├── model.py                静的モデル：Ω、無作為の後悔、閉じた式による分解、頑健版、責任度、シャープレイ値
│   ├── dynamic.py              動的モデル：最適停止（動的計画法、ベイズ更新、段階的導入、BPT 更新過程）
│   └── sampling.py             設定ファイルの分布指定（一様・対数一様・積）
├── cases/
│   ├── fukushima_2008.json     福島ケースの設定（静的モデルの範囲、中央値、動的モデルの設定）
│   ├── nichia_1989.json        日亜化学の青色 LED ケースの設定
│   └── template.json           新しいケース用の雛形
├── scripts/
│   ├── run_case.py             静的モデル：モンテカルロ → 表・CSV・図
│   ├── run_dynamic.py          動的モデル：閾値・方針・後悔・シミュレーション・モデル比較・感度分析
│   └── toy_example.py          docs/model.md の数値例
├── tests/
│   ├── test_model.py           静的モデル（閉じた式とコードの一致など）
│   └── test_dynamic.py         動的モデル（静的極限との一致、オプション価値の非負性など）
├── results/nichia_1989/        日亜ケースの結果（静的・動的）
└── results/fukushima_2008/
    ├── summary.md, summary.csv, robust_p_sweep.*, omega_hist.png      静的モデル
    ├── dynamic_summary.md, dynamic_policy.csv, dynamic_thresholds.*    動的モデル（ポアソン型）
    ├── dynamic_*_renewal.*, dynamic_*_mixture.*                        動的モデル（更新過程型・混合）
    └── dynamic_comparison.md                                           ハザードモデルの比較と感度分析
```

## 使い方

```bash
pip install -r requirements.txt

python scripts/toy_example.py                                            # 数値例（Ω = 4）
python scripts/run_case.py cases/fukushima_2008.json                     # 静的モデル
python scripts/run_case.py cases/fukushima_2008.json --n 1000000 --seed 1
python scripts/run_dynamic.py cases/fukushima_2008.json                  # 動的モデル：3つのハザードモデル＋比較＋感度
python scripts/run_dynamic.py cases/fukushima_2008.json --model poisson  # 記憶のないハザードのみ（元のモデル）
python scripts/run_dynamic.py cases/fukushima_2008.json --model renewal  # 準周期的ハザードのみ
pytest -q                                                                # テスト（27本）
```

結果は `results/<ケース名>/` に書き出される（`--out` で変更可）。

新しいケースは `cases/template.json` をコピーして値を埋める。パラメータの決め方は [docs/parameter-guide.md](docs/parameter-guide.md)。分布は次の形式で指定し、各指定に `"source"` キーで出典を書ける：

```json
{"const": 0.2}
{"dist": "uniform", "lo": 0.2, "hi": 0.8}
{"dist": "loguniform", "lo": 0.001, "hi": 0.01}
{"dist": "product", "factors": [{"const": 0.2}, {"dist": "uniform", "lo": 0.25, "hi": 0.5}]}
```

## モデルの要点

**静的モデル**（判断時点で一度だけ決める）

- 三つの方針を比較：**無視**（p = 0 として判断）、**事前確率で考慮**、**調査してから判断**
- `Ω = R_ignore − min(R_prior, R_info)`。**Ω > 0 なら考慮しなかったことは過失**（一般化したハンドの公式）
- 閉じた式：`Ω = Ω_prior + (EVPI − c)⁺`。省略の損失は「決定を誤った損失」と「調べなかった損失」に分解される
- `inaction_regret`：実際に何もしなかったことのコスト。選択肢そのものの省略を捉える
- p に点推定がなくても、範囲で最悪ケースを評価できる（頑健版）
- 責任配分：直列型の組織では各人 1/n、並列型では各人 1（Chockler–Halpern）

**動的モデル**（毎期「今やるか、待つか」を選ぶ）

- 状態：X への信念 p、ハザードモデルへの信念 w、導入済みの対策の集合
- 平穏な年は p を下げ（前提強化型）、更新過程型ではハザード自体が経過とともに変わる（前提弱化型）。両者は共存する
- 静的モデルは「情報が来ない（μ = 0）・割引なし・今か永遠にか」の特殊な場合として含まれる（テストで検証）

## 福島第一原発ケースの主な結果

**静的モデル**

| 対策 | 無視でも実施 | 考慮で実施 | Ω中央値（兆円） | 無作為の後悔（兆円） |
|---|---|---|---|---|
| 防潮堤（2008年試算） | 13% | 93% | 0.35 | 0.47 |
| 電源・水密化 | 78% | 100% | 0.00 | 1.20 |
| 両方 | 27% | 100% | 0.76 | 1.17 |

防潮堤は「長期評価を考慮すれば実施すべき」に逆転する。電源・水密化は古い想定でも実施すべきと出るため、失敗の本質は「選択肢そのものを検討しなかったこと」にある。

**動的モデル**

- 電源・水密化は、どのハザードモデルでも、情報の届く速さによらず**即時に実行**するのが最適
- 防潮堤の導入閾値は、情報が速く届くほど上がる（ポアソン型で p* = 0.61 → 0.95）。待つのが合理的になりうるのは、安価な対策が先に入っている場合に限られる。最適方針は**段階的な予防**
- 静的判断と最適な動的判断の差は小さく（0.07兆円以下）、**何もしないことの後悔（0.3〜2.0兆円）が圧倒的に大きい**
- ハザードモデルの比較（貞観津波から1139年、平均再来間隔800年）：

| | ポアソン型 | 更新過程型 | 混合 |
|---|---|---|---|
| 30年間に敷地を越える確率（X が正しい場合） | 0.075 | 0.109 | 0.092 |
| 防潮堤の閾値 p*（μ = 0） | 0.61 | 0.41 | 0.49 |
| 何もしないことの後悔（p = 0.5、μ = 0.33、兆円） | 0.82 | 1.23 | 1.02 |

  更新過程型の方がリスクは高いが、再来間隔のばらつきが大きい（α = 0.5）と逆転する。ポアソン型だけで評価すると、この事例では何もしないことの後悔を約3割過小評価する。

詳細は [docs/fukushima-case.md](docs/fukushima-case.md) と [docs/dynamic.md](docs/dynamic.md)。

## 鏡像の適用例：日亜化学の青色 LED（1989年）

モデルは「損失を防ぐ投資」だけでなく、「利得を取りにいく投資」にもそのまま使える（L を逃す利得、e を利得を取れる確率と読み替える）。窒化ガリウムがほぼ見放されていた1989年の日亜化学の判断を評価すると：

- 主流の見方（GaN は見込みがない）に従うと、投資は決してされない。考慮すれば8〜9割の試行で「投資すべき」に逆転する
- 損益分岐点は p* ≈ 0.07〜0.10。10人に1人の専門家しか可能性を認めなくても、賭けは合理的だった
- 動的モデルで「待つ」が合理的になるのは情報が外から無償で届く場合だけ。実際には知識は自らの研究で得られ、競争もあったので、即時の投資が最適

詳細は [docs/nichia-case.md](docs/nichia-case.md)。

**注意**：対策の費用・効果、敷地に届く割合などは作者の仮定であり、結果は仮定の範囲に依存する。本分析は法的責任の判断を目的としない。

## 必要環境

Python 3.9+、numpy。図の出力に matplotlib、テストに pytest。scipy があれば BPT 分布の検証テストも実行される（なければスキップ）。

## 開発の経緯

このプロジェクトは、2026年12月12日に始まった。黒田航が案を出し、それを Claude Opus 5.5 が実装し、黒田がさらに改良案を提案し、それが追加実装される循環を何度か繰り返し、対話形式で実現された。

> This project began on 12 December 2026. Kow Kuroda proposed the ideas, Claude Opus 5.5 implemented them, Kuroda proposed further improvements, and these were implemented in turn; the work was carried out as a dialogue through several such cycles.

## ライセンス

MIT（[LICENSE](LICENSE)）
