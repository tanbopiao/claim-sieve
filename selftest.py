"""claim-sieve 自检脚本：python selftest.py，全过退出 0。"""

from __future__ import annotations

import json
import sys

from claim_sieve import audit_text, classify, filter_fragments

CHECKS = []


def check(name, cond):
    CHECKS.append((name, bool(cond)))


# 1. 版本与导入
import claim_sieve

check("version", claim_sieve.__version__ and claim_sieve.__version__ != "unknown")

# 2. 事实分级（有来源）
r = classify("据官方公告，v1.0 于 2026-12-01 发布")
check("fact-with-source", r["kind"] == "fact" and r["sources"] and not r["unsourced"])

# 3. 无来源断言碎片
r = classify("系统吞吐量达到 12000 QPS")
check("fact-unsourced", r["kind"] == "fact" and r["unsourced"])

# 4. 推演
check("inference", classify("这个方案可能会失败")["kind"] == "inference")

# 5. 观点
check("opinion", classify("我认为这个设计更好")["kind"] == "opinion")

# 6. 未判定
check("unknown", classify("今天天气如何")["kind"] == "unknown")

# 7. 整段审计
rep = audit_text("据官方公告，v1.0 发布。我认为更好。吞吐量 12000 QPS。")
check("audit-total", rep["total"] == 3)
check("audit-unsourced", any("12000" in f for f in rep["unsourced_fragments"]))
check("purity-range", 0.0 <= rep["purity_score"] <= 100.0)

# 8. 过滤
kept, dropped, frep = filter_fragments(["据公告，发布", "吞吐量 12000 QPS"])
check("filter", len(kept) == 1 and len(dropped) == 1 and frep["purity_after"] >= frep["purity_before"])

# 9. JSON 可序列化
check("json", isinstance(json.dumps(rep, ensure_ascii=False), str))

# 10. 空输入
check("empty", audit_text("")["total"] == 0)

failed = [n for n, ok in CHECKS if not ok]
print(f"selftest: {len(CHECKS) - len(failed)}/{len(CHECKS)} passed")
if failed:
    print("FAILED:", ", ".join(failed))
    sys.exit(1)
print("ALL GREEN")
