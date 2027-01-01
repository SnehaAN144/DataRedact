
from core.pii_detector import PIIDetector
from core.adaptive_detector import AdaptiveDetector

from tests.test_aadhaar_validation import (
    generate_check_digit
)


def main():

    detector = PIIDetector(
        enable_indian=True,
        enable_custom=True
    )

    adaptive = AdaptiveDetector(
        detector=detector
    )

    prefix = "23456789012"

    aadhaar = (
        prefix + generate_check_digit(prefix)
    )

    cases = [
        (
            "PAN Number: ABCDE1234F",
            "IN_PAN",
            "CONTEXT_CONFIRMED",
            "STANDARD"
        ),
        (
            "Product Code: ABCDE1234F",
            "IN_PAN",
            "CONTEXT_CONFLICT",
            "CANDIDATE_RECOVERY"
        ),
        (
            "Invoice Number: ABCDE1234F",
            "IN_PAN",
            "CONTEXT_CONFLICT",
            "CANDIDATE_RECOVERY"
        ),
        (
            "ABCDE1234F",
            "IN_PAN",
            "CONTEXT_UNCERTAIN",
            "CANDIDATE_RECOVERY"
        ),
        (
            f"Aadhaar Number: {aadhaar}",
            "IN_AADHAAR",
            "CONTEXT_CONFIRMED",
            "STANDARD"
        ),
        (
            f"Order Number: {aadhaar}",
            "IN_AADHAAR",
            "CONTEXT_CONFLICT",
            "STANDARD"
        ),
        (
            "USN: 1ZZ23CS001",
            "IN_USN",
            "CONTEXT_CONFIRMED",
            "STANDARD"
        ),
        (
            "Bank Account Number: 123456789012",
            "IN_BANK_ACCOUNT",
            "CONTEXT_CONFIRMED",
            "STANDARD"
        )
    ]

    passed = 0

    print("=" * 60)
    print("DATAREDACT - ADAPTIVE DETECTION")
    print("=" * 60)

    for index, case in enumerate(cases, 1):

        text, target, expected_context, source = case

        result = adaptive.detect(
            text,
            entities=[target]
        )

        matches = [
            entity
            for entity in result["entities"]
            if entity["entity_type"] == target
        ]

        success = any(
            entity["context"]["status"]
            == expected_context
            and entity["detection_source"] == source
            and (
                entity["review_status"]
                == "REVIEW_REQUIRED"
                if (
                    source == "CANDIDATE_RECOVERY"
                    or expected_context == "CONTEXT_CONFLICT"
                )
                else entity["review_status"]
                == "POLICY_EVALUATION_REQUIRED"
            )
            for entity in matches
        )

        if success:
            passed += 1

        print(f"\nTest {index}")
        print("Target:", target)
        print("Expected context:", expected_context)
        print("Expected source:", source)

        for entity in matches:

            print(
                "Confidence:",
                entity["confidence"]
            )

            print(
                "Actual context:",
                entity["context"]["status"]
            )

            print(
                "Detection source:",
                entity["detection_source"]
            )

            print(
                "Review status:",
                entity["review_status"]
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
        "Adaptive detection test failed"
    )


if __name__ == "__main__":
    main()
