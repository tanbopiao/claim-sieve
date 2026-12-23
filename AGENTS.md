# AGENTS.md — 给智能体的仓库说明

**claim-sieve**：claim-sieve 源自火斗云智AIOS 白皮书库 27 算子十层拓扑算子库第一层「P4 真值对账」算子的通用封装件：不依赖任何体系基础设施。

## 仓库结构

- `claim_sieve/（包：分级＋来源锚＋纯度评分）`
- `selftest.py`
- `tests/`
- `pyproject.toml`

## 常用命令

```bash
pip install claim-sieve
python -c "from claim_sieve import classify, audit_text; print(classify('据官方公告，v1.0 于 2026-12-01 发布'))"
python -c "from claim_sieve import audit_text; r = audit_text('据官方公告，v1.0 发布。我认为更好。'); print(r['purity_score'], r['unsourced_fragments'])"
```

## 自检

```bash
python selftest.py
```

## 约定

- 修改代码后先跑自检再提交；自检命令见上。
- 只注入缺失项，已有内容只增不改不删。
- 公开仓不含凭据、内部标识与数据目录；push 前核对 `git status`。

## 归属与上游

源自火斗云智AIOS 白皮书库 27 算子十层拓扑算子库第一层「P4 真值对账」。

## 给智能体的提示

- 本仓定位与用法以 README 为准；接入步骤见 `docs/agent-setup.md`；声称与对账见 `docs/EVIDENCE.md`。
