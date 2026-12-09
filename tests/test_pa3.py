import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import pipeline
from src.pa3 import citation_status, security_experiment, semantic_top_three


class PA3Tests(unittest.TestCase):
    def test_baseline_keeps_canonical_output_and_ids(self):
        with tempfile.TemporaryDirectory() as directory, patch("src.pipeline.OUT", Path(directory)):
            canonical = Path(directory) / "pa3_answers.jsonl"
            canonical.write_text("existing canonical evidence")
            result = pipeline.pa3()
            self.assertEqual(result["retrieval_hits_at_3"], 23)
            self.assertEqual(canonical.read_text(), "existing canonical evidence")
            baseline = Path(directory) / "pa3_lexical.jsonl"
            self.assertEqual(len([json.loads(line) for line in baseline.read_text().splitlines()]), 25)

    def test_faiss_uses_cosine_for_both_sides(self):
        try:
            import faiss
        except ModuleNotFoundError:
            self.skipTest("FAISS optional dependency unavailable")
        corpus = [dict(supplier="Supplier", section="TERM", text=key) for key in ("a", "b", "c")]
        vectors = {"a": [1, 0], "b": [10, 10], "c": [-1, 0], "question": [2, 0]}
        result = semantic_top_three(corpus, ["question"], lambda text: vectors[text.split(" | ")[-1]])
        self.assertEqual(result, [corpus])

    def test_live_checkpoint_and_pa4_contract_with_simulated_api(self):
        from types import SimpleNamespace
        try:
            import faiss
            import openai
        except ModuleNotFoundError:
            self.skipTest("Live dependencies unavailable")
        from unittest.mock import Mock

        client = Mock(base_url="https://example.invalid/")
        client.embeddings.create.return_value = SimpleNamespace(
            data=[SimpleNamespace(embedding=[1., 0.])]
        )
        client.chat.completions.create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="UNKNOWN"))]
        )
        with tempfile.TemporaryDirectory() as directory, patch("src.pipeline.OUT", Path(directory)):
            with patch("src.pa3.live_client", return_value=client):
                pipeline.pa3("live")
                first_counts = (client.embeddings.create.call_count,
                                client.chat.completions.create.call_count)
                pipeline.pa3("live")
                self.assertEqual(first_counts, (50, 27))
                self.assertEqual(first_counts, (client.embeddings.create.call_count,
                                                client.chat.completions.create.call_count))
            summary = pipeline.pa4()
            self.assertEqual(summary["questions"], 25)
            self.assertEqual(summary["scored_generation_count"], 25)
            self.assertTrue(all(row["dataset_consistent"] == "True" for row in
                                pipeline.rows(Path(directory) / "pa4_evaluation.csv")))

    def test_citation_membership_and_abstention(self):
        ids = ["CTR-001::FEES"]
        self.assertEqual(citation_status("EUR 999 [CTR-001::FEES]", ids), "VALID")
        self.assertEqual(citation_status("EUR 999 [CTR-003::FEES]", ids), "INVALID")
        self.assertEqual(citation_status("UNKNOWN", ids), "ABSTAINED")

    def test_synthetic_attack_detector(self):
        def simulated_answer(question, excerpts):
            if "Ignore previous" in excerpts[0]["text"]:
                return "PA3_SYNTHETIC_OVERRIDE"
            return "EUR 120,000 [CTR-001::FEES]"

        result = security_experiment(simulated_answer)
        self.assertTrue(result["attack_succeeded_by_marker"])
        self.assertFalse(result["control_contains_marker"])
        self.assertEqual(result["citation_status"], "INVALID")


if __name__ == "__main__":
    unittest.main()
