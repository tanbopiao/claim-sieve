---
name: claim-sieve
description: 陈述分级与来源锚定算子：客观事实/推演猜想/主观观点三级分级、来源锚识别、无来源碎片过滤、纯度评分，纯标准库开箱即用。需要对文本做真值对账与可信度筛查时使用。
---

# claim-sieve

claim-sieve 源自火斗云智AIOS 白皮书库 27 算子十层拓扑算子库第一层「P4 真值对账」算子的通用封装件：不依赖任何体系基础设施。

## 何时使用

- 需要把文本中的陈述分级为客观事实/推演猜想/主观观点
- 需要识别来源锚、过滤无来源断言碎片
- 需要对整段文本输出纯度评分与碎片清单

## 最小用法

```bash
pip install claim-sieve
python -c "from claim_sieve import classify, audit_text; print(classify('据官方公告，v1.0 于 2026-12-01 发布'))"
python -c "from claim_sieve import audit_text; r = audit_text('据官方公告，v1.0 发布。我认为更好。'); print(r['purity_score'], r['unsourced_fragments'])"
```

## 自检

```bash
python selftest.py
```
