# 数理的定式化

このドキュメントは、**静的モデル**（`src/curse_of_omission/model.py`、`sampling.py`、`scripts/run_case.py`）が行っている計算をすべて数式で記述する。動的モデル（`dynamic.py`、`run_dynamic.py`）の定式化は [dynamic.md](dynamic.md) の §1〜3 にある。各式には対応するコードを付記する。命題 2 の閉じた式がコードの計算と一致することは `tests/test_model.py::test_closed_form_matches_evaluate` で検証している。

記法：$`x^+ := \max(x, 0)`$、$`\mathbf{1}[\cdot]`$ は指示関数。

---

## 1. 設定と仮定

意思決定者は二値の行動 $`a \in \{0, 1\}`$（$`a=1`$：予防策を取る）を選ぶ。

| 記号 | 意味 | コード |
|---|---|---|
| $`B > 0`$ | 予防策のコスト | `B` |
| $`e \in [0,1]`$ | 有効性：$`P(\text{被害回避} \mid \text{ハザード発生}, a=1)`$ | `e` |
| $`L > 0`$ | 被害発生時の損失 | `L` |
| $`X`$ | 不確実な要因（二値の命題） | — |
| $`p \in [0,1]`$ | $`P(X)`$ | `p` |
| $`q_1, q_0 \in [0,1]`$ | $`P(\text{ハザード} \mid X)`$、$`P(\text{ハザード} \mid \neg X)`$ | `q1`, `q0` |
| $`c \ge 0`$ | $`X`$ の真偽を調べるコスト | `c` |

**仮定**

- (A1) リスク中立：期待コストを最小化する
- (A2) 期間内のハザードは「少なくとも 1 回起きるか否か」の二値。期間内の割引はしない
- (A3) 調査は $`X`$ の真偽を完全に明らかにする（完全情報）
- (A4) 予防策は $`X`$ の真偽によらず同じ $`B, e`$ を持つ

$`X`$ を周辺化したハザード確率を

```math
\bar q(p) := p\, q_1 + (1-p)\, q_0
```

とする（コード：`q = p * q1 + (1 - p) * q0`）。

## 2. 基本量

ハザード確率が $`q`$ のときの期待コスト（`_cost_act`, `_cost_none`）：

```math
C(1; q) = B + q(1-e)L, \qquad C(0; q) = qL.
```

両者の差は

```math
C(1; q) - C(0; q) = B - q\,e\,L.
```

したがって、ハザード確率を $`q`$ と信じる者の最適な決定（`_decide`）は

```math
d(q) := \mathbf{1}\!\left[\, q\,e\,L > B \,\right].
```

これは $`P = q`$、損失を $`eL`$（予防で回避できる分）としたハンドの公式そのものである。同値のときは「取らない」とする（コードの厳密不等号 `<` に対応）。

最適な期待コストは

```math
g(q) := \min_{a} C(a; q) = qL - (q\,e\,L - B)^+ .
```

$`g`$ は $`q`$ について凹（線形関数から凸関数を引いたもの）である。

## 3. 方針と期待コスト

すべての $`R`$ は、判断に使った仮定ではなく、**真の**確率 $`\bar q`$（または $`X`$ の条件付き確率）で評価する。

| 方針 | 定義 | コード |
|---|---|---|
| 何もしない | $`R_{\text{none}} = C(0; \bar q) = \bar q L`$ | `R_none` |
| 無視 | $`R_{\text{ign}} = C\big(d(q_0);\, \bar q\big)`$ | `R_ignore` |
| 事前確率で考慮 | $`R_{\text{prior}} = g(\bar q)`$ | `R_prior` |
| 調査 | $`R_{\text{info}} = p\, g(q_1) + (1-p)\, g(q_0) + c`$ | `R_info` |

「無視」は $`p = 0`$、すなわち $`q = q_0`$ と信じて決定し、その帰結を真の $`\bar q`$ で負う方針である。

利用可能な最良の方針の期待コストを

```math
R^* := \begin{cases} \min(R_{\text{prior}},\, R_{\text{info}}) & \text{調査を許す場合（既定）} \\ R_{\text{prior}} & \text{許さない場合} \end{cases}
```

とする（`allow_info`）。

## 4. 定義：三つの後悔

```math
\Omega := R_{\text{ign}} - R^*, \qquad
\Omega_{\text{prior}} := R_{\text{ign}} - R_{\text{prior}}, \qquad
I := R_{\text{none}} - R^* .
```

| 量 | 名称 | コード |
|---|---|---|
| $`\Omega`$ | 省略による後悔 | `omega` |
| $`\Omega_{\text{prior}}`$ | 調査を除いた省略の後悔 | `omega_prior` |
| $`I`$ | 無作為の後悔 | `inaction_regret` |

**一般化したハンドの公式**：$`\Omega > 0`$ のとき、$`X`$ を考慮しなかったことは過失とみなす。

## 5. 命題と証明

### 補題（情報価値）

完全情報の期待価値を

```math
\mathrm{EVPI} := R_{\text{prior}} - (R_{\text{info}} - c) = g(\bar q) - \big[p\,g(q_1) + (1-p)\,g(q_0)\big]
```

と定義すると、

```math
\mathrm{EVPI} = p\,(q_1 e L - B)^+ + (1-p)\,(q_0 e L - B)^+ - (\bar q\, e L - B)^+ \;\ge\; 0 .
```

*証明*　$`g(q) = qL - (qeL - B)^+`$ を代入すると線形項 $`qL`$ は $`\bar q = pq_1 + (1-p)q_0`$ により相殺され、上式を得る。$`h(q) := (qeL - B)^+`$ は凸なので、Jensen の不等式より $`h(\bar q) \le p\,h(q_1) + (1-p)\,h(q_0)`$。∎

### 命題 1（非負性）

$`\Omega \ge \Omega_{\text{prior}} \ge 0`$、$`I \ge 0`$。

*証明*　$`R_{\text{ign}} = C(d(q_0); \bar q) \ge \min_a C(a; \bar q) = R_{\text{prior}}`$ より $`\Omega_{\text{prior}} \ge 0`$。$`R^* \le R_{\text{prior}}`$ より $`\Omega \ge \Omega_{\text{prior}}`$。同様に $`R_{\text{none}} = C(0;\bar q) \ge R_{\text{prior}} \ge R^*`$。∎

### 命題 2（分解）

$`G := \bar q\, e L - B`$ とおくと、

```math
\Omega_{\text{prior}} = \begin{cases} G^+ & \text{if } d(q_0) = 0 \\ (-G)^+ & \text{if } d(q_0) = 1 \end{cases}
```

```math
\Omega = \Omega_{\text{prior}} + (\mathrm{EVPI} - c)^+ ,
```

```math
I = G^+ + (\mathrm{EVPI} - c)^+ .
```

調査を許さない場合は $`(\mathrm{EVPI} - c)^+`$ の項を 0 とする。

*証明*　$`R_{\text{ign}} = \bar q L - d(q_0)\, G`$、$`R_{\text{prior}} = \bar q L - G^+`$ より、$`d(q_0) = 0`$ なら $`\Omega_{\text{prior}} = G^+`$、$`d(q_0) = 1`$ なら $`\Omega_{\text{prior}} = G^+ - G = (-G)^+`$。また $`R_{\text{info}} = R_{\text{prior}} - \mathrm{EVPI} + c`$ だから

```math
R^* = \min(R_{\text{prior}},\, R_{\text{prior}} - \mathrm{EVPI} + c) = R_{\text{prior}} - (\mathrm{EVPI} - c)^+ .
```

これを $`\Omega`$ と $`I`$ の定義に代入する。∎

**解釈**　$`\Omega`$ は二つの成分に分かれる。

- $`\Omega_{\text{prior}}`$：無視したために**決定を誤った**損失。$`d(q_0) \ne d(\bar q)`$ のときに限り正
- $`(\mathrm{EVPI} - c)^+`$：無視したために**調べなかった**損失

したがって

```math
\Omega > 0 \iff d(q_0) \ne d(\bar q) \;\;\text{または}\;\; \mathrm{EVPI} > c .
```

$`I`$ と $`\Omega`$ の違いは第 1 項だけである。$`d(q_0) = 1`$（無視しても実施すべき）なら $`\Omega_{\text{prior}} = 0`$ でも $`I \ge G^+`$ が残る。これが「選択肢そのものの省略」である。

### 数値例（`scripts/toy_example.py`）

$`L=100,\ B=20,\ e=1,\ q_0=0.1,\ q_1=0.4,\ p=0.3,\ c=2`$ のとき $`\bar q = 0.19`$、$`G = -1`$、$`d(q_0) = 0`$。

```math
\Omega_{\text{prior}} = 0, \quad \mathrm{EVPI} = 0.3 \cdot 20 + 0.7 \cdot 0 - 0 = 6, \quad \Omega = 0 + (6 - 2)^+ = 4 .
```

## 6. 頑健版（$`p`$ に点推定がない場合）

$`p \in [p_\ell, p_h]`$ のとき、最悪ケースの後悔

```math
\Omega^{\max} := \max_{p \in [p_\ell,\, p_h]} \Omega(p)
```

で判定する（maxmin 型の基準）。$`\Omega^{\max} > 0`$ なら過失。

$`\bar q(p)`$ は $`p`$ について線形なので、$`\Omega(p)`$ は区分線形で連続である。折れ点は

- $`\bar q(p)\, eL = B`$、すなわち $`p_B = \dfrac{B/(eL) - q_0}{q_1 - q_0}`$（$`q_1 \ne q_0`$ のとき）
- $`\mathrm{EVPI}(p) = c`$ となる点

に限られる。よって $`\Omega^{\max}`$ は端点 $`p_\ell, p_h`$ と区間内の折れ点の中で達成される。コード（`robust_omega`）は $`[p_\ell, p_h]`$ を 101 点の等間隔格子で評価しており、折れ点が格子点の間にある場合は近似になる（`tests/test_model.py::test_robust_max_at_candidates`）。

## 7. 責任とインセンティブ

**事後の責任額**（`liability_per_event`）：期待責任を $`\Omega`$ に一致させる 1 件あたりの責任額は、無視の方針の下での被害確率 $`P_{\text{ign}}(\text{被害}) = \bar q\,\big(1 - e\, d(q_0)\big)`$ を用いて

```math
F = \frac{\Omega}{\bar q\,\big(1 - e\, d(q_0)\big)} .
```

数値例では $`d(q_0) = 0`$ より $`F = 4 / 0.19 \approx 21.1`$。

**個人のインセンティブ**（`private_incentive`）：損失の割合 $`s`$ を負い、被害が $`T`$ 年後、任期が $`H`$ 年、考慮のコストが $`K`$ の主体が $`X`$ を考慮する条件は

```math
s \cdot \Omega \cdot \mathbf{1}[T \le H] > K .
```

**責任度**（`responsibility_degree`）：Chockler–Halpern に従い、ある主体の行動を結果に対して決定的にするのに他の $`k`$ 個の変更が最低限必要なとき、責任度を $`\mathrm{dr} = 1/(k+1)`$ とする。

$`n`$ 主体の全員が $`X`$ を考慮しなかった場合（`omission_responsibility`）：

- 直列型（全員が通さないと決定に届かない）：$`X`$ が考慮される $`\iff`$ 全員が考慮する。ある主体が考慮しても他の $`n-1`$ 人が考慮しなければ結果は変わらないので $`k = n-1`$、$`\mathrm{dr} = 1/n`$
- 並列型（誰か一人で届く）：$`X`$ が考慮される $`\iff`$ 少なくとも一人が考慮する。各主体の単独の変更で結果が変わるので $`k = 0`$、$`\mathrm{dr} = 1`$

**シャープレイ値**（`shapley`）：特性関数 $`v: 2^N \to \mathbb{R}`$ に対し

```math
\phi_i(v) = \sum_{S \subseteq N \setminus \{i\}} \frac{|S|!\,(n - |S| - 1)!}{n!}\,\big[v(S \cup \{i\}) - v(S)\big].
```

直列型 $`v(S) = \mathbf{1}[S = N]`$ と並列型 $`v(S) = \mathbf{1}[S \ne \emptyset]`$ はどちらも対称なので $`\phi_i = 1/n`$ となり、責任度とは一致しない。シャープレイ値は事前の貢献の配分、責任度は事後の帰責であり、別の量である。

## 8. 確率モデルとモンテカルロ推定

ケース設定ファイルは、パラメータ $`\theta = (p, q_1, q_0, L, B, e)`$ の各成分に**互いに独立な**分布を与える（`sampling.py`）：

| 指定 | 分布 |
|---|---|
| `const` | 定数 |
| `uniform` | $`\mathcal{U}(a, b)`$ |
| `loguniform` | $`\log X \sim \mathcal{U}(\log a, \log b)`$ |
| `product` | 独立な因子の積 $`X = \prod_j X_j`$ |

福島ケースでは $`q_1 = 0.20 \times U`$、$`U \sim \mathcal{U}(0.25, 0.5)`$。

$`N`$ 個の独立標本 $`\theta^{(1)}, \dots, \theta^{(N)}`$ から、`run_case.py` は次を推定する（$`\tau = 10^{-9}`$ は浮動小数点誤差を 0 とみなす閾値）。

| 出力列 | 推定対象 |
|---|---|
| `act_if_ignore` | $`P\big(q_0 e L > B\big)`$ |
| `act_if_prior` | $`P\big(\bar q e L > B\big)`$ |
| `benefit_cost_median` | $`\operatorname{median}\big(\bar q\, e L / B\big)`$ |
| `omega_median`, `omega_mean`, `omega_p10`, `omega_p90` | $`\Omega`$ の中央値・平均・10/90 パーセンタイル |
| `share_omega_positive` | $`P(\Omega > \tau)`$ |
| `omega_prior_mean` | $`E[\Omega_{\text{prior}}]`$ |
| `inaction_regret_median` | $`\operatorname{median}(I)`$ |
| `share_inaction_regret_positive` | $`P(I > \tau)`$ |
| `realized_saving_median` | $`\operatorname{median}(eL - B)`$：ハザードが実際に起きた場合の事後の節約額 |

推定精度：割合の標準誤差は $`\sqrt{\hat\pi(1-\hat\pi)/N} \le 0.5/\sqrt{N}`$ で、$`N = 2 \times 10^5`$ なら約 0.0011 以下。

**共通乱数**：各対策の評価では同じシードで乱数生成器を初期化し、共有パラメータ $`(p, q_1, q_0, L)`$ を先に同じ順序で引く。このため対策間の比較は同じ $`(p, q_1, q_0, L)`$ の標本の上で行われ、比較の分散が小さくなる。

頑健版の表（`robust_p_sweep`）は、$`q_1, q_0, L, B, e`$ を設定ファイルの `central` の値に固定し、$`p`$ を `params.p` の範囲で動かして $`\Omega(p)`$ と $`I(p)`$ を計算する。

## 9. コードとの対応

| 数式 | コード |
|---|---|
| $`C(1;q),\ C(0;q)`$ | `model._cost_act`, `model._cost_none` |
| $`d(q)`$ | `model._decide` |
| $`R_{\text{ign}}, R_{\text{prior}}, R_{\text{info}}, R_{\text{none}}`$ | `model.evaluate` の返り値 |
| $`\Omega, \Omega_{\text{prior}}, I`$ | `PolicyResult.omega`, `.omega_prior`, `.inaction_regret` |
| 命題 2 の閉じた式、EVPI | `model.decompose` |
| $`\Omega^{\max}`$（格子近似） | `model.robust_omega` |
| $`F`$ | `model.liability_per_event` |
| インセンティブ条件 | `model.private_incentive` |
| $`\mathrm{dr}`$、直列・並列 | `model.responsibility_degree`, `model.omission_responsibility` |
| $`\phi_i`$ | `model.shapley` |
| 分布 | `sampling.sample`, `sampling.bounds` |
