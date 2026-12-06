import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from check_format import main


ROOT = Path(__file__).resolve().parents[1]


class CheckFormatTests(unittest.TestCase):
    def run_checker(self, answers, claims):
        with tempfile.TemporaryDirectory() as directory:
            answers_path = Path(directory) / "answers.json"
            claims_path = Path(directory) / "claims.json"
            answers_path.write_text(answers, encoding="utf-8")
            claims_path.write_text(claims, encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                result = main(str(answers_path), str(claims_path))
        return result, output.getvalue()

    def test_repository_answers_pass(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = main(str(ROOT / "answers.json"), str(ROOT / "claims.json"))
        self.assertEqual(result, 0)
        self.assertIn("30 answers", output.getvalue())

    def test_invalid_claims_json_fails_cleanly(self):
        result, output = self.run_checker("[]", "{")
        self.assertEqual(result, 1)
        self.assertIn("claims.json is not valid JSON", output)

    def test_invalid_answer_fields_fail_cleanly(self):
        answers = json.dumps([
            {
                "claim_id": "c-1",
                "verdict": [],
                "confidence": float("nan"),
                "primary_source": None,
                "reasoning": "first line\nsecond line",
            }
        ])
        claims = json.dumps([{"claim_id": "c-1"}])
        result, output = self.run_checker(answers, claims)
        self.assertEqual(result, 1)
        self.assertIn("verdict", output)
        self.assertIn("confidence", output)
        self.assertIn("primary_source", output)
        self.assertIn("reasoning must be one line", output)


if __name__ == "__main__":
    unittest.main()
