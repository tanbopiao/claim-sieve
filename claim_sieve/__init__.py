"""claim-sieve：陈述分级与来源锚定算子。"""

from .core import (
    KINDS,
    KIND_FACT,
    KIND_INFERENCE,
    KIND_OPINION,
    KIND_UNKNOWN,
    KIND_LABELS,
    audit,
    audit_text,
    classify,
    filter_fragments,
    find_sources,
    report_json,
    split_sentences,
)

__version__ = "0.1.0"

__all__ = [
    "KINDS",
    "KIND_FACT",
    "KIND_INFERENCE",
    "KIND_OPINION",
    "KIND_UNKNOWN",
    "KIND_LABELS",
    "audit",
    "audit_text",
    "classify",
    "filter_fragments",
    "find_sources",
    "report_json",
    "split_sentences",
    "__version__",
]
