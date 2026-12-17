"""claim-sieve 命令行入口：python -m claim_sieve <file>"""

from __future__ import annotations

import json
import sys

from .core import audit_text


def main(argv: list | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) != 1:
        print("用法: python -m claim_sieve <文本文件>", file=sys.stderr)
        return 2
    path = argv[0]
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    print(json.dumps(audit_text(text), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
