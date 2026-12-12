# prevention-cost-effectiveness

**Cost-effectiveness of prevention under uncertainty: quantifying the expected loss of *not considering* an uncertain factor.**

科学的に不確実な要因を「確証がない」として無視することは、その発生確率をゼロと置く判断に等しい。このリポジトリは、その判断の期待損失（**Ω：省略による後悔**）を計算するモデルと、福島第一原発（2008年時点の判断）への適用例を提供する。

> Treating an uncertain factor as non-existent is itself a decision — the most optimistic one. This repository implements a small decision-theoretic model (generalised Hand rule + value of information) that measures the expected regret of that omission, with a worked case study on Fukushima Daiichi (decision point 2008).

## 内容

```
prevention-cost-effectiveness/
├── README.md
├── docs/
│   ├── model.md              モデルの定義・数値例・頑健版・責任配分・バックプロパゲーションとの対応
│   ├── formulation.md        数理的定式化：全計算の数式、命題と証明、コードとの対応
│   ├── parameter-guide.md    新しい事例のパラメータ設定ガイド（手順、目安、損益分岐点、落とし穴）
│   ├── dynamic.md            動的モデル：最適停止としての予防（ベルマン方程式、段階的予防、福島ケース）
│   └── fukushima-case.md     福島第一原発ケース：事実、パラメータ、結果、解釈、出典
├── src/prevention_ce/
│   ├── model.py              Ω, 無作為の後悔, 閉じた式による分解, 頑健版, 責任度, シャープレイ値
│   ├── dynamic.py            最適停止（動的計画法、ベイズ更新、複数対策の段階導入）
│   └── sampling.py           設定ファイルの分布指定（一様・対数一様・積）
├── cases/
│   ├── fukushima_2008.json   ケース設定（全パラメータを範囲で指定）
│   └── template.json         新しいケース用の雛形
├── scripts/
│   ├── run_case.py           静的モデル：モンテカルロ実行 → 表・CSV・図
│   ├── run_dynamic.py        動的モデル：閾値・方針・後悔・シミュレーション
│   └── toy_example.py        docs/model.md の数値例
├── tests/                  test_model.py, test_dynamic.py
└── results/fukushima_2008/   実行結果（summary.md, CSV, PNG）
```

## 使い方

```bash
pip install -r requirements.txt

python scripts/toy_example.py                          # 数値例（Ω = 4）
python scripts/run_case.py cases/fukushima_2008.json   # ケース実行（静的モデル）
python scripts/run_dynamic.py cases/fukushima_2008.json  # 動的モデル（3つのハザードモデルと比較）
python scripts/run_dynamic.py cases/fukushima_2008.json --model poisson  # 記憶のないハザードのみ（元のモデル）
python scripts/run_case.py cases/fukushima_2008.json --n 1000000 --seed 1 --out results
pytest -q                                              # テスト
```

新しいケースは `cases/template.json` をコピーして値を埋める。パラメータの決め方は [docs/parameter-guide.md](docs/parameter-guide.md) を参照。分布は次の形式で指定する（各指定に `"source"` キーで出典を書ける）：

```json
{"const": 0.2}
{"dist": "uniform", "lo": 0.2, "hi": 0.8}
{"dist": "loguniform", "lo": 0.001, "hi": 0.01}
{"dist": "product", "factors": [{"const": 0.2}, {"dist": "uniform", "lo": 0.25, "hi": 0.5}]}
```

## モデルの要点

- 三つの方針を比較：**無視**（p = 0 として判断）、**事前確率で考慮**、**調査してから判断**
- `Ω = R_ignore − min(R_prior, R_info)`。**Ω > 0 なら考慮しなかったことは過失**（一般化したハンドの公式）
- `inaction_regret = R_none − min(R_prior, R_info)`：実際に何もしなかったことのコスト（選択肢そのものの省略を捉える）
- p に点推定がなくても、範囲 [p_lo, p_hi] で最悪ケースを評価できる（頑健版）
- 責任配分：直列型の組織では各人 1/n、並列型では各人 1（Chockler–Halpern）

- 閉じた式：`Ω = Ω_prior + (EVPI − c)⁺`。省略の損失は「決定を誤った損失」と「調べなかった損失」に分解される

詳細は [docs/model.md](docs/model.md)、数式と証明は [docs/formulation.md](docs/formulation.md)。

## 福島第一原発ケースの主な結果

| 対策 | 無視でも実施 | 考慮で実施 | Ω中央値（兆円） | 無作為の後悔（兆円） |
|---|---|---|---|---|
| 防潮堤（2008年試算） | 13% | 93% | 0.35 | 0.47 |
| 電源・水密化 | 78% | 100% | 0.00 | 1.20 |
| 両方 | 27% | 100% | 0.76 | 1.17 |

防潮堤は「長期評価を考慮すれば実施すべき」に逆転する。電源・水密化は古い想定でも実施すべきと出るため、失敗の本質は「選択肢そのものを検討しなかったこと」にある。詳細と限界は [docs/fukushima-case.md](docs/fukushima-case.md)。

### 動的モデル（最適停止）

「今やるか、情報を待つか」を毎期選べる場合の最適方針を動的計画法で解いた（[docs/dynamic.md](docs/dynamic.md)）。

- 電源・水密化は、情報の届く速さによらず**即時に実行**するのが最適
- 防潮堤の導入閾値は、情報が速く届くほど上がる（p* = 0.61 → 0.95）。待つのが合理的になりうるのは、安価な対策が先に入っている場合に限られる
- 最適方針は**段階的な予防**。静的判断との差は小さく（0.07兆円以下）、**何もしないことの後悔（0.3〜1.3兆円）が圧倒的に大きい**
- ハザードの時間構造を3通りで比較：**ポアソン型**（記憶なし。平穏な年は「起きない」方向に信念を更新）、**更新過程型**（準周期的。経過とともに「そろそろ来る」）、**混合**（どちらが正しいかも学習）。貞観津波からの経過1139年・平均再来間隔800年では、更新過程型の方がリスクは高く（30年確率 0.109 対 0.075）、防潮堤の閾値は下がり、何もしないことの後悔は約1.5倍になる。ただし再来間隔のばらつきが大きい（α = 0.5）と逆転する

**注意**：対策の費用・効果などは作者の仮定であり、結果は仮定の範囲に依存する。本分析は法的責任の判断を目的としない。

## 必要環境

Python 3.9+、numpy、matplotlib（図の出力）、pytest（テスト）
