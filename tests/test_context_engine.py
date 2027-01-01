
from core.pii_detector import PIIDetector
from core.context_engine import ContextEngine

from tests.test_aadhaar_validation import (
    generate_check_digit
)


def main():

    detector = PIIDetector(
        enable_indian=True,
        enable_custom=True
    )

    context_engine = ContextEngine()

    prefix = "23456789012"

    synthetic_aadhaar = (
        prefix + generate_check_digit(prefix)
    )

    cases = [
        (
            f"Aadhaar Number: {synthetic_aadhaar}",
            "IN_AADHAAR",
            "CONTEXT_CONFIRMED"
        ),
        (
            f"Order Number: {synthetic_aadhaar}",
            "IN_AADHAAR",
            "CONTEXT_CONFLICT"
        ),
        (
            f"Invoice Number: {synthetic_aadhaar}",
            "IN_AADHAAR",
            "CONTEXT_CONFLICT"
        ),
        (
            synthetic_aadhaar,
            "IN_AADHAAR",
            "CONTEXT_UNCERTAIN"
        ),
        (
            "PAN Number: ABCDE1234F",
            "IN_PAN",
            "CONTEXT_CONFIRMED"
        ),
        (
            "Product Code: ABCDE1234F",
            "IN_PAN",
            "CONTEXT_CONFLICT"
        ),
        (
            "USN: 1ZZ23CS001",
            "IN_USN",
            "CONTEXT_CONFIRMED"
        ),
        (
            "Bank Account Number: 123456789012",
            "IN_BANK_ACCOUNT",
            "CONTEXT_CONFIRMED"
        )
    ]

    passed = 0

    print("=" * 60)
    print("DATAREDACT - CONTEXT INTELLIGENCE")
    print("=" * 60)

    for index, case in enumerate(cases, 1):

        text, entity_type, expected = case

        raw = detector.detect(
            text,
            threshold=0.4,
            entities=[entity_type]
        )

        assessed = context_engine.analyze(
            text,
            raw["entities"]
        )

        statuses = [
            entity["context"]["status"]
            for entity in assessed
        ]

        success = expected in statuses

        if success:
            passed += 1

        print(f"\nTest {index}")
        print("Target entity:", entity_type)
        print("Expected:", expected)
        print("Actual:", statuses)

        for entity in assessed:

            print(
                "Recognizer confidence:",
                entity["confidence"]
            )

            print(
                "Context score:",
                entity["context"]["context_score"]
            )

            print(
                "Field label:",
                entity["context"]["field_label"]
            )

        print(
            "Status:",
            "PASS" if success else "FAIL"
        )

    print("\n" + "=" * 60)

    print(
        f"Tests passed: {passed}/{len(cases)}"
    )

    print(
        f"Pass rate: "
        f"{passed / len(cases) * 100:.2f}%"
    )

    print("=" * 60)

    assert passed == len(cases), (
        "Context intelligence test failed"
    )


if __name__ == "__main__":
    main()
