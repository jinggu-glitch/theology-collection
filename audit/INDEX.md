# 底经分析 — 总索引

对《底经》（希伯来-摩斯解码系统）的完整计算审计。全部结论可复跑，判据预注册于 `03_报告/PREREGISTRATION.md`。

> **English edition**: see `INDEX_EN.md` / `REPORT_EN.md` and the `*_EN.md` files in `03_报告/`.
> 英文版入口：`INDEX_EN.md` / `REPORT_EN.md`，报告目录内各文档均有 `_EN` 英文版。

## 运行要求

- Python 3.9+，依赖 numpy / scipy / torch / scikit-learn / matplotlib
- 以西结词表数据在本仓库 `data/ezekiel_words.csv`（脚本自动定位，自包含）
- 唯一外部依赖：`rk_recall_da`（Runge-Kutta 召回补偿库，动力学轮次用）——未随本目录分发，
  需将其置于系统路径或将 `dynamics_recall.py` / `full_corpus_analysis.py` 中的
  `sys.path.insert` 指向本地副本；其余 23 个脚本无外部依赖
- 输入原文（底经.txt 等）的绝对路径为作者机器路径，已在各脚本顶部标注，复跑时需改为本地路径

## 目录结构

```
04_底经分析/
├── REPORT.md                  # 主报告（全部六轮调查的结论）
├── INDEX.md                   # 本文件
├── 01_代码/  (25 个脚本)      # 全部可复跑分析
├── 02_数据/  (20 个 JSON)     # 全部中间数据与运行结果
├── 03_报告/  (6 个文档)       # 预注册、代数规范、证据评估、勘误、规则裁决
└── 04_图表/  (1 个 PNG)       # 展品云 + 指向场 + 中心对比
```

## 调查的六轮（按时间顺序）

| 轮 | 问题 | 方法 | 结论 |
|---|---|---|---|
| 1 |  gloss 空间的中心是谁？ | 516 展品 × 3 代数变体 + 1000 次置换 + 敌意编码 | **未判定**；中心随变体翻转（雅巍/真理/大卫/永火） |
| 2 | 有唯一自指涉不动点吗？ | rk_recall_da 动力学（ω-极限集、P* 锚点） | **否**：6-12 个吸引子；P* 落在大卫（模数 14 的原点住户） |
| 3 | 神经网络看见什么？ | MLP 拟合 + 全数线指向场 | 场中心托拉 0.482 vs 基督因子 0.475；基督不在中心 |
| 4 | 扩大规模 + 对照 | 全词汇表 2,586 词型 + 以西结全书 18,731 词（体系自己的数据） | 表面显著（托拉 2.55x）→ **混淆控制下溶解**（引文同基准：15.0% vs 15.0%, p=0.94） |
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

**工具**
organize.py / fix_paths.py / fix_paths2.py — 本次目录整理与路径修正（保留备查）

## 数据索引（02_数据/）

每个 01_代码/ 脚本都有对应的 `*_run.json` / `*_analysis.json` 结果文件；核心数据：
`dijing_extract.json`（516 展品）、`full_lexicon.json`（2,586 词型）、
`instance_verification.json`（967 宣称复核）、`corrections.json`（修复清单）、
`center_analysis.json` / `dynamics_analysis.json` / `valence_algebra_run.json`（三轮主结果）。

## 最终状态（一句话版）

体系是一部**算术执行约 95% 可靠、但旗舰展品三疵、定义层三缺**的有神学指向的释经系统。
它的简单层（字母值、内部和、因子积）可信；它的宣称层（托拉唯一指向基督、排斥机制客观、
修饰语规则）在预注册标准下全部未获支持或已证伪；它的可修复性已证明（15 处错误全部定位，
7 处展品按规则降级）。修复后回到可复算算术的展品中，1839 = 3×613 比原读法更强。

> 按体系自己的总则第 3 条收尾：解码必有损。本目录是有损读法的有损审计——
> 审计本身也有损，故全部代码、数据、预注册判据公开，供独立复跑与反驳。
