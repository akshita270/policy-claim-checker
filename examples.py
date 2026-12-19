"""Three small examples: supported, unsupported, and uncertain."""
from checker import check_answer

REFERENCE = """
Customers may return an item within 30 days of delivery.
Returned items must be unused and in their original packaging.
Refunds are sent to the original payment method within 5 business days after approval.
""".strip()

CASES = {
    "supported": "Customers may return an item within 30 days of delivery.",
    "unsupported": "Customers can keep the item and receive a full refund after 90 days.",
    "uncertain": "Customers may return an item within 30 days and receive an instant refund.",
}

if __name__ == "__main__":
    for name, answer in CASES.items():
        print(f"\n{name.upper()}")
        for result in check_answer(REFERENCE, answer):
            print(f"{result.verdict:11} ({result.score:.3f}) - {result.claim}")
