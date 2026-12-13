"""claim-sieve 单元测试。"""

from __future__ import annotations

import unittest

from claim_sieve import (
    KIND_FACT,
    KIND_INFERENCE,
    KIND_OPINION,
    KIND_UNKNOWN,
    audit,
    audit_text,
    classify,
    filter_fragments,
    find_sources,
    split_sentences,
)


class TestSplitSentences(unittest.TestCase):
    def test_chinese_split(self):
        sents = split_sentences("今天上线了。性能不错！还有问题吗？")
        self.assertEqual(len(sents), 3)

    def test_english_split(self):
        sents = split_sentences("It works. Great! Really?")
        self.assertEqual(len(sents), 3)

    def test_empty(self):
        self.assertEqual(split_sentences(""), [])


class TestFindSources(unittest.TestCase):
    def test_url(self):
        self.assertTrue(find_sources("详见 https://example.com/a"))

    def test_ju(self):
        self.assertTrue(find_sources("据新华社报道，事件已解决"))

    def test_no_source(self):
        self.assertEqual(find_sources("系统运行正常"), [])


class TestClassify(unittest.TestCase):
    def test_fact_with_source(self):
        r = classify("据官方公告，v1.0 于 2026-12-01 发布")
        self.assertEqual(r["kind"], KIND_FACT)
        self.assertTrue(r["sources"])
        self.assertFalse(r["unsourced"])

    def test_fact_unsourced(self):
        r = classify("系统吞吐量达到 12000 QPS")
        self.assertEqual(r["kind"], KIND_FACT)
        self.assertTrue(r["unsourced"])

    def test_inference(self):
        r = classify("这个方案可能会失败")
        self.assertEqual(r["kind"], KIND_INFERENCE)

    def test_inference_english(self):
        r = classify("The release might be delayed")
        self.assertEqual(r["kind"], KIND_INFERENCE)

    def test_opinion(self):
        r = classify("我认为这个设计更好")
        self.assertEqual(r["kind"], KIND_OPINION)

    def test_opinion_english(self):
        r = classify("I think this approach is better")
        self.assertEqual(r["kind"], KIND_OPINION)

    def test_unknown(self):
        r = classify("今天天气如何")
        self.assertEqual(r["kind"], KIND_UNKNOWN)
        self.assertEqual(r["confidence"], 0.0)

    def test_labels(self):
        r = classify("数据显示增长 10%")
        self.assertEqual(r["kind_label"], "客观事实")

    def test_confidence_range(self):
        r = classify("据报告，测试通过")
        self.assertGreaterEqual(r["confidence"], 0.0)
        self.assertLessEqual(r["confidence"], 0.95)


class TestAudit(unittest.TestCase):
    def test_mixed_batch(self):
        texts = [
            "据官方公告，v1.0 发布",
            "这个方案可能会失败",
            "我认为更好",
            "今天天气如何",
        ]
        rep = audit(texts)
        self.assertEqual(rep["total"], 4)
        self.assertEqual(rep["kind_counts"]["fact"], 1)
        self.assertEqual(rep["kind_counts"]["inference"], 1)
        self.assertEqual(rep["kind_counts"]["opinion"], 1)
        self.assertEqual(rep["kind_counts"]["unknown"], 1)

    def test_purity_bounds(self):
        rep = audit(["据公告，发布", "可能失败"])
        self.assertGreaterEqual(rep["purity_score"], 0.0)
        self.assertLessEqual(rep["purity_score"], 100.0)

    def test_unsourced_listed(self):
        rep = audit(["吞吐量 12000 QPS", "据公告，发布"])
        self.assertIn("吞吐量 12000 QPS", rep["unsourced_fragments"])

    def test_empty_batch(self):
        rep = audit([])
        self.assertEqual(rep["total"], 0)
        self.assertEqual(rep["purity_score"], 0.0)


class TestFilter(unittest.TestCase):
    def test_filter_drops_unsourced(self):
        texts = ["据公告，发布", "吞吐量 12000 QPS", "我认为更好"]
        kept, dropped, rep = filter_fragments(texts)
        self.assertEqual(len(kept), 2)
        self.assertEqual(dropped, ["吞吐量 12000 QPS"])
        self.assertEqual(rep["dropped"], 1)
        self.assertGreaterEqual(rep["purity_after"], rep["purity_before"])

    def test_filter_noop(self):
        texts = ["据公告，发布"]
        kept, dropped, rep = filter_fragments(texts)
        self.assertEqual(kept, texts)
        self.assertEqual(dropped, [])
        self.assertEqual(rep["dropped"], 0)


class TestAuditText(unittest.TestCase):
    def test_paragraph(self):
        rep = audit_text("据官方公告，v1.0 于 2026-12-01 发布。我认为这个设计更好。系统吞吐量达到 12000 QPS。")
        self.assertEqual(rep["total"], 3)
        self.assertTrue(any("12000" in f for f in rep["unsourced_fragments"]))


if __name__ == "__main__":
    unittest.main()
