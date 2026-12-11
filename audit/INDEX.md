# 底经分析 — 总索引

对《底经》（希伯来-摩斯解码系统）的完整计算审计。全部结论可复跑，判据预注册于 `03_报告/PREREGISTRATION.md`。

> **English edition**: see `INDEX_EN.md` / `REPORT_EN.md` and the `*_EN.md` files in `03_报告/`.
> 英文版入口：`INDEX_EN.md` / `REPORT_EN.md`，报告目录内各文档均有 `_EN` 英文版。

## 运行要求

- Python 3.9+，依赖 numpy / scipy / torch / scikit-learn / matplotlib / sympy
- 以西结词表数据在本仓库 `data/ezekiel_words.csv`（脚本自动定位，自包含）
- 唯一外部依赖：`rk_recall_da`（Runge-Kutta 召回补偿库，动力学轮次用）——未随本目录分发。
  安装该包，或设置 `RK_RECALL_PATH` 指向包含 `rk_recall_compensation.py` 的目录；`paths.py` 负责加载。
  其余分析不依赖它
- 原文直接从仓库根目录的 `底经.txt` 读取，无需修改路径
- 安装依赖：`python -m pip install -r audit/requirements.txt`

## 目录结构

```
audit/
├── REPORT.md                  # 主报告（全部六轮调查的结论）
├── INDEX.md                   # 本文件
├── requirements.txt           # Python 依赖
├── 01_代码/  (25 个脚本)      # 全部可复跑分析
├── 02_数据/  (21 个 JSON)     # 全部中间数据与运行结果
├── 03_报告/  (12 个文档)      # 6 份中文报告 + 6 份英文翻译
└── 04_图表/  (1 个 PNG)       # 展品云 + 指向场 + 中心对比
```

## 调查的六轮（按时间顺序）

| 轮 | 问题 | 方法 | 结论 |
|---|---|---|---|
| 1 |  gloss 空间的中心是谁？ | 516 展品 × 3 代数变体 + 1000 次置换 + 敌意编码 | **未判定**；中心随变体翻转（雅巍/真理/大卫/永火） |
| 2 | 有唯一自指涉不动点吗？ | rk_recall_da 动力学（ω-极限集、P* 锚点） | **否**：6-12 个吸引子；P* 落在大卫（模数 14 的原点住户） |
| 3 | 神经网络看见什么？ | MLP 拟合 + 全数线指向场 | 场中心托拉 0.482 vs 基督因子 0.475；基督不在中心 |
| 4 | 扩大规模 + 对照 | 全词汇表 2,586 词型 + 以西结全书 18,731 词（体系自己的数据） | 表面显著（托拉 1.35x）→ **混淆控制下溶解**（引文同基准：15.0% vs 15.0%, p=0.94） |
| 5 | 书卷分层 | 七书分段 + 字母层接入 | 献祭书卷（利/民）中心为耶稣，但全部边际不过显著性；20 实体→16 点的分辨率缺陷已修复（字母层后 20/20） |
| 6 | 实例验证 + 修复 | 每个可复算宣称的算术复核 | 简单算术 95% 可复算；**旗舰展品 4 个多词链 3 个不能精确复现**；15 处词值错误（单字母滑落）全部定位；3 个修饰语规则经真规则重算后废弃 |

## 核心文档（03_报告/）

| 文档 | 内容 |
|---|---|
| [PREREGISTRATION.md](03_报告/PREREGISTRATION.md) | 运行前写死的五条判据（C1-C5）与反证条件 |
| [VALENCE_ALGEBRA_SPEC.md](03_报告/VALENCE_ALGEBRA_SPEC.md) | 价数代数 V1-V10 十条规则（每条锚定信息律）+ V3 自我更正 + 判别规则附录 |
| [MESSIAH_IDENTITY_EVIDENCE.md](03_报告/MESSIAH_IDENTITY_EVIDENCE.md) | "耶稣=弥赛亚同点"的证据评估：坍缩是分辨率缺陷，不是证明 |
| [RULE_DEFINITIONS.md](03_报告/RULE_DEFINITIONS.md) | 三个未定义修饰语的裁决：除法结果的神学标签 |
| [CORRECTIONS_AND_RETRANSLATION.md](03_报告/CORRECTIONS_AND_RETRANSLATION.md) | 15 处词值错误 + 5 个旗舰展品的正确重译 |
| [RULE_ADOPTION_VERDICT.md](03_报告/RULE_ADOPTION_VERDICT.md) | 采纳真规则重算的最终裁决：三个分解全灭，7 处降级 |

## 代码索引（01_代码/）

**数据工程**
| 脚本 | 功能 |
|---|---|
| extract_dijing.py | 底经.txt 显式计算提取（550 条 → 516 干净展品） |
| extract_full_lexicon.py | 全词汇表（2,586 词型 / 12,910 token） |
| gloss_vocab.py | 价数代数的 gloss 表（14 位表/因子语义/字母值，严格转写） |
| paths.py | 仓库内原文/数据定位与可选动力学依赖加载 |

**中心与动力学**
| 脚本 | 功能 |
|---|---|
| analyze_center.py | 中心分析（3 变体 + 置换 + 敌意编码） |
| dynamics_recall.py | rk_recall_da 动力学（吸引子、P*、轨道漂移） |
| valence_algebra.py | 价数代数 V1-V10 全实现 |
| letter_layer.py | 字母层接入（分辨率 16/20 → 20/20） |

**规模与对照**
| 脚本 | 功能 |
|---|---|
| full_corpus_analysis.py | 全语料中心（词型级/token 级） |
| book_stratification.py / book_distinct_margin.py | 七书分层 + 去重实体边际 |
| mega_corpus_analysis.py | + 以西结 18,731 词的 mega 语料 |
| discrimination_test.py | 托拉 vs 对照的精确置换检验 |
| pooled_significance.py | 池化聚合显著性 |
| system_labels_test.py / ezekiel_vs_torah_test.py / confound_control.py / seat_specificity.py | 体系自己的标签检验链（含决定性混淆控制） |

**实例验证与修复**
| 脚本 | 功能 |
|---|---|
| instance_verification.py | 967 个可复算宣称的四相复核 |
| make_corrections.py | 5 个旗舰修复 + 正确重译 |
| rule_candidates.py | 三修饰语的九方法测试 |
| rule_adoption.py | 采纳真规则重算 + 依赖扫描 |
| gloss_rules.py / debt_after_rules.py | gloss 冲突判别规则 + 债削减 |
| nn_fit.py | MLP 拟合 + 可视化（输出 04_图表/） |

> 需要外部 `rk_recall_compensation` 的脚本只有三个：`dynamics_recall.py`、`valence_algebra.py`、`full_corpus_analysis.py`（其吸引子段）。其余脚本不导入该库，可直接运行。

## 数据索引（02_数据/）

`02_数据/` 保存 21 个已提交的结果文件；核心数据：
`dijing_extract.json`（516 展品）、`full_lexicon.json`（2,586 词型）、
`instance_verification.json`（967 宣称复核）、`corrections.json`（修复清单）、
`center_analysis.json` / `dynamics_analysis.json` / `valence_algebra_run.json`（三轮主结果）、
`confound_control.json` / `seat_specificity.json`（决定性混淆控制与逐座位对比）。

## 本次修订（相对首次发布）

| 项 | 修正 |
|---|---|
| 主 README 算术 | 光 אור 54 → **207**；**424 = תהו+בהו = משיח בן דוד（358+66）**，不是 משיח（358）；词尾形统一为标准值 ך=20…ץ=90（旧 500–900 约定仅在引用历史材料时保留） |
| `seat_specificity.py` | 分段只建 5 卷边界，导致申命记段延伸到文件末尾、吞并约书亚记 441 + 士师记 478 个引文词（托拉引文误报 4,059，实为 **3,140**）。改为七卷边界后只统计五经 |
| `pooled_significance.py` | `set(corpora) - TORAH` 的哈希随机迭代顺序使同一随机种子的自助法每次重采样不同行；改为 `sorted()` 后两次运行逐字节一致 |
| `valence_algebra.py` | 导入即加载 `rk_recall_compensation`，使 9 个不需要动力学的脚本连带失败；改为按需加载 |
| 报告数字 | 增补 3 的"以西结 7.91%、z=29.8、2.55x、托拉引文 n=4,059、0.79–1.14x、4+8 合计 14.76%"为混淆修正前的旧值，已按 `ezekiel_vs_torah_test.json` / `seat_specificity.json` 更正（14.95%、z=11.0、1.35x、n=3,140、0.79–1.18x、15.00%）；判别力置换 p=0.18 补入 |
| 可移植性 | 删除一次性目录整理脚本 `organize.py`（会移动/删除文件）；新增 `paths.py`（仓库内定位原文与数据）与 `requirements.txt`；原文改为直接读仓库根 `底经.txt` |
| 双语一致性 | 英文报告补齐"神经网络""原文语义读取""字母层接入"三节；中英文目录树、文件计数与文档索引同步 |

## 最终状态（一句话版）

体系是一部**算术执行约 95% 可靠、但旗舰展品三疵、定义层三缺**的有神学指向的释经系统。
它的简单层（字母值、内部和、因子积）可信；它的宣称层（托拉唯一指向基督、排斥机制客观、
修饰语规则）在预注册标准下全部未获支持或已证伪；它的可修复性已证明（15 处错误全部定位，
7 处展品按规则降级）。修复后回到可复算算术的展品中，1839 = 3×613 比原读法更强。

> 按体系自己的总则第 3 条收尾：解码必有损。本目录是有损读法的有损审计——
> 审计本身也有损，故全部代码、数据、预注册判据公开，供独立复跑与反驳。
