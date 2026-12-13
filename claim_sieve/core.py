"""claim-sieve: 陈述分级与来源锚定算子（P4 真值对账的通用封装件）。

把输入文本中的陈述分级为客观事实 / 推演猜想 / 主观观点，打元标签，
识别来源锚，过滤无来源断言碎片，输出纯度评分。
纯标准库实现；启发式规则分级，非语义理解，复杂文本建议人工复核。
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Tuple

KIND_FACT = "fact"
KIND_INFERENCE = "inference"
KIND_OPINION = "opinion"
KIND_UNKNOWN = "unknown"

KINDS = (KIND_FACT, KIND_INFERENCE, KIND_OPINION, KIND_UNKNOWN)

KIND_LABELS = {
    KIND_FACT: "客观事实",
    KIND_INFERENCE: "推演猜想",
    KIND_OPINION: "主观观点",
    KIND_UNKNOWN: "未判定",
}

# 来源锚：URL、「据X/根据/来源/引自/报道/数据显示」、引用标记、数字+日期
SOURCE_ANCHOR_PATTERNS = [
    re.compile(r"https?://[^\s，。；、\)）]+", re.IGNORECASE),
    re.compile(r"(?:据|根据|来源[:：]?|引自|转载自|报道|数据显示|统计|研究表明|调查显示|论文|文献|公告|文件|标准)"),
    re.compile(r"[\[（(]\s*(?:\d{1,3}|注|ref)[\]）)]", re.IGNORECASE),
    re.compile(r"\d{4}[-/年]\d{1,2}[-/月]?\d{0,2}日?"),
]

# 事实信号：陈述性、可核验语气
FACT_SIGNALS = [
    re.compile(r"(?:数据|实验|测量|实测|官方|发布|上线|部署|通过|完成|达到|总计|平均|占比|增长|下降|为|共)", ),
    re.compile(r"\b(?:according to|study|survey|data shows|reported|published|official|documented|measured|released)\b", re.IGNORECASE),
    re.compile(r"\d+(?:\.\d+)?\s*(?:%|％|个|条|次|人|元|万|亿|ms|秒|分|小时|天|GB|MB|KB|qps|tps)", re.IGNORECASE),
    re.compile(r"(?:吞吐量|延迟|耗时|并发|内存|带宽|准确率|成功率|失败率)"),
]

# 推演信号：可能性、预测语气
INFERENCE_SIGNALS = [
    re.compile(r"(?:可能|或许|大概|大约|预计|预测|推测|推断|恐怕|似乎|大概率|不排除|或将|估计|看来|应该会|有望)"),
    re.compile(r"\b(?:may|might|could|likely|possibly|perhaps|probably|speculate|estimate|forecast|expect)\b", re.IGNORECASE),
]

# 观点信号：主观评价、建议语气
OPINION_SIGNALS = [
    re.compile(r"(?:我认为|我觉得|我们认为|建议|最好|值得|喜欢|讨厌|不错|太差|更好|希望|感觉| preference)"),
    re.compile(r"\b(?:i think|i believe|in my opinion|we should|recommend|prefer|arguably|frankly)\b", re.IGNORECASE),
]

# 句子切分：中英混排；英文句点仅在「字母后+空白前」切分，避免误切小数
_SENT_SPLIT = re.compile(r"(?<=[。！？；!?;\n])|(?<=[a-zA-Z])\.(?=\s|$)")

# 权重：纯度评分用
_KIND_WEIGHTS = {
    (KIND_FACT, True): 1.0,   # 有来源事实
    (KIND_FACT, False): 0.3,  # 无来源事实（断言碎片）
    (KIND_INFERENCE, True): 0.6,
    (KIND_INFERENCE, False): 0.4,
    (KIND_OPINION, True): 0.3,
    (KIND_OPINION, False): 0.2,
    (KIND_UNKNOWN, True): 0.2,
    (KIND_UNKNOWN, False): 0.2,
}


def split_sentences(text: str) -> List[str]:
    """把文本切成候选陈述（句子级）。"""
    parts = [p.strip() for p in _SENT_SPLIT.split(text)]
    return [p for p in parts if p]


def find_sources(text: str) -> List[str]:
    """识别来源锚，返回命中的锚文本列表。"""
    hits: List[str] = []
    for pat in SOURCE_ANCHOR_PATTERNS:
        for m in pat.finditer(text):
            hits.append(m.group(0))
    return hits


def _count_signals(text: str, patterns: List[re.Pattern]) -> int:
    return sum(len(p.findall(text)) for p in patterns)


def classify(text: str) -> Dict[str, Any]:
    """对单条陈述分级。

    返回 dict：kind / kind_label / confidence / signals / sources / unsourced。
    """
    scores = {
        KIND_FACT: _count_signals(text, FACT_SIGNALS),
        KIND_INFERENCE: _count_signals(text, INFERENCE_SIGNALS),
        KIND_OPINION: _count_signals(text, OPINION_SIGNALS),
    }
    total = sum(scores.values())
    if total == 0:
        kind = KIND_UNKNOWN
        confidence = 0.0
    else:
        ranked = sorted(scores.items(), key=lambda kv: (-kv[1], KINDS.index(kv[0])))
        kind = ranked[0][0]
        # 置信度 = 领先幅度占比，封顶 0.95
        margin = ranked[0][1] - (ranked[1][1] if len(ranked) > 1 else 0)
        confidence = round(min(0.95, (margin + 1) / (total + 1)), 2) if total else 0.0

    sources = find_sources(text)
    has_source = bool(sources)
    unsourced = kind == KIND_FACT and not has_source
    matched_signals: List[str] = []
    for name, pats in (
        ("fact", FACT_SIGNALS), ("inference", INFERENCE_SIGNALS), ("opinion", OPINION_SIGNALS),
    ):
        for p in pats:
            for m in p.finditer(text):
                matched_signals.append(f"{name}:{m.group(0)}")

    return {
        "text": text,
        "kind": kind,
        "kind_label": KIND_LABELS[kind],
        "confidence": confidence,
        "signals": matched_signals,
        "sources": sources,
        "unsourced": unsourced,
    }


def audit(texts: List[str]) -> Dict[str, Any]:
    """批量审计：逐条分级 + 纯度评分 + 无来源碎片清单。"""
    results = [classify(t) for t in texts]
    n = len(results)
    kind_counts = {k: 0 for k in KINDS}
    weight_sum = 0.0
    for r in results:
        kind_counts[r["kind"]] += 1
        weight_sum += _KIND_WEIGHTS[(r["kind"], r["sources"] != [])]
    purity = round(100 * weight_sum / n, 1) if n else 0.0
    unsourced = [r["text"] for r in results if r["unsourced"]]
    return {
        "total": n,
        "kind_counts": kind_counts,
        "purity_score": purity,
        "unsourced_fragments": unsourced,
        "claims": results,
    }


def filter_fragments(texts: List[str]) -> Tuple[List[str], List[str], Dict[str, Any]]:
    """过滤无来源断言碎片。

    返回 (kept, dropped, report)；report 含双方计数与纯度变化。
    """
    before = audit(texts)
    kept = [t for t in texts if not (classify(t)["unsourced"])]
    dropped = [t for t in texts if classify(t)["unsourced"]]
    after = audit(kept)
    report = {
        "kept": len(kept),
        "dropped": len(dropped),
        "purity_before": before["purity_score"],
        "purity_after": after["purity_score"],
    }
    return kept, dropped, report


def audit_text(text: str) -> Dict[str, Any]:
    """整段文本审计：先切句再 audit。"""
    return audit(split_sentences(text))


def report_json(text: str, indent: int = 2) -> str:
    """整段文本审计的 JSON 报告。"""
    return json.dumps(audit_text(text), ensure_ascii=False, indent=indent)
