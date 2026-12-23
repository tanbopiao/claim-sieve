# claim-sieve

陈述分级与来源锚定算子：把输入文本中的陈述分级为**客观事实 / 推演猜想 / 主观观点**，识别来源锚，过滤无来源断言碎片，输出纯度评分。

源自 [火斗云智AIOS 白皮书库 · 27 算子十层拓扑算子库](https://www.huodouai.com/whitepaper/operator-27.html) 第一层「P4 真值对账」算子的通用封装件：不依赖任何体系基础设施，纯 Python 标准库，开箱即用。

## 安装

```bash
pip install claim-sieve
```

## Agent 一键接入

```bash
pip install claim-sieve
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)

## 快速上手

```python
from claim_sieve import classify, audit_text, filter_fragments

# 单条分级
classify("据官方公告，v1.0 于 2026-12-01 发布")
# -> {"kind": "fact", "kind_label": "客观事实", "sources": [...], "unsourced": False, ...}

classify("这个方案可能会失败")   # -> kind: "inference"（推演猜想）
classify("我认为这个设计更好")   # -> kind: "opinion"（主观观点）

# 整段审计：切句 -> 逐条分级 -> 纯度评分 + 无来源碎片清单
rep = audit_text("据官方公告，v1.0 发布。我认为更好。吞吐量 12000 QPS。")
print(rep["purity_score"])          # 0-100
print(rep["unsourced_fragments"])   # ["吞吐量 12000 QPS。"]

# 过滤无来源断言碎片
kept, dropped, report = filter_fragments(["据公告，发布", "吞吐量 12000 QPS"])
```

命令行：

```bash
python -m claim_sieve 文本文件.txt   # 输出 JSON 审计报告
```

## 分级口径

| kind | 标签 | 判定信号 |
| --- | --- | --- |
| `fact` | 客观事实 | 陈述性语气、数据/实测/官方/发布等词、数字+单位 |
| `inference` | 推演猜想 | 可能/或许/预计/推测、may/might/likely 等 |
| `opinion` | 主观观点 | 我认为/建议/更好、I think/recommend 等 |
| `unknown` | 未判定 | 无信号命中 |

来源锚识别：URL、「据/根据/来源/引自/报道/数据显示」等引用语、`[n]` 引用标记、`YYYY-MM-DD` 日期。事实类陈述无任何来源锚时标记 `unsourced`（无来源断言碎片）。

纯度评分：逐条加权（有来源事实 1.0、推演 0.4–0.6、观点 0.2–0.3、无来源事实 0.3），归一化到 0–100。

## 边界声明（随版）

- 启发式规则分级，**非语义理解**：信号词命中决定分级，反讽、否定、复杂从句可能误判；高 stakes 场景建议人工复核。
- 中英双语信号词表覆盖常见表达，不承诺全覆盖；`unknown` 表示无信号命中，不代表内容无意义。
- 只分级、标注、过滤，**不自动改写文本**。
- 纯度评分是相对参考值，用于同一管线内的纵向对比，不建议跨语料横向比较。

## 许可

Apache-2.0
