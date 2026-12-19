import unittest

from checker import check_answer
from examples import CASES, REFERENCE


class ClaimCheckerTests(unittest.TestCase):
    def test_three_example_verdicts(self):
        expected = {
            "supported": "supported",
            "unsupported": "unsupported",
            "uncertain": "uncertain",
        }
        for case_name, expected_verdict in expected.items():
            with self.subTest(case=case_name):
                result = check_answer(REFERENCE, CASES[case_name])
                self.assertEqual(len(result), 1)
                self.assertEqual(result[0].verdict, expected_verdict)

    def test_returns_one_verdict_per_sentence(self):
        answer = (
            "Customers may return an item within 30 days of delivery. "
            "The policy offers free overnight shipping."
        )
        result = check_answer(REFERENCE, answer)
        self.assertEqual([item.verdict for item in result], ["supported", "unsupported"])


if __name__ == "__main__":
    unittest.main()
