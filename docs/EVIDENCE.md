# EVIDENCE · 声称即对账

## 声称即对账表

| 产品声称 | 证据类型 | 如何复现 | 预期结果 |
| --- | --- | --- | --- |
| 三级分级：客观事实（fact）/推演猜想（inference）/主观观点（opinion） | 功能实测 | classify('据官方公告，v1.0 于 2026-12-01 发布') 等三条样例 | 分别返回 fact/inference/opinion |
| 来源锚识别与无来源碎片过滤 | 功能实测 | audit_text('据官方公告，v1.0 发布。我认为更好。吞吐量 12000 QPS。') | 无来源碎片进入 unsourced_fragments 清单 |
| 纯度评分 0-100 | 功能实测 | audit_text 后查看 purity_score | 数值在 0-100 区间，与文本构成一致 |
| 纯标准库，开箱即用 | 环境实测 | 干净环境 pip install claim-sieve 后导入 | 无额外依赖 |

> 性能与规模数字以本机重跑为准；本表不承诺跨机一致的具体数值。

## 一键复现

```bash
pip install claim-sieve
python selftest.py
```

## 回链

维护者站点与成果总册：[huodouai.com](https://huodouai.com)
白皮书出处：[https://www.huodouai.com/whitepaper/operator-27.html](https://www.huodouai.com/whitepaper/operator-27.html)
