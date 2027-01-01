
from core.pii_detector import PIIDetector
from core.entity_refiner import EntityRefiner


def main():

    detector = PIIDetector(
        enable_indian=True,
        enable_custom=True
    )

    refiner = EntityRefiner()

    print("=" * 60)
    print("DATAREDACT - CUSTOM INDIAN RECOGNIZERS")
    print("=" * 60)

    print("\nRegistered custom recognizers:")

    for name in detector.custom_recognizers:
        print("-", name)

    print(
        "\nTotal supported entity types:",
        len(detector.get_supported_entities())
    )

    # Synthetic format-testing data only.
    cases = [
        (
            "UPI ID: demo.student@oksbi",
            "IN_UPI_ID",
            "demo.student@oksbi"
        ),
        (
            "IFSC Code: TEST0123456",
            "IN_IFSC",
            "TEST0123456"
        ),
        (
            "Bank Account Number: 123456789012",
            "IN_BANK_ACCOUNT",
            "123456789012"
        ),
        (
            "USN: 1ZZ23CS001",
            "IN_USN",
            "1ZZ23CS001"
        ),
        (
            "Order Number: 123456789012",
            "IN_BANK_ACCOUNT",
            None
        ),
        (
            "Invoice Number: 123456789012",
            "IN_BANK_ACCOUNT",
            None
        ),
        (
            "Email: student@example.com",
            "IN_UPI_ID",
            None
        )
    ]

    passed = 0

    for index, case in enumerate(cases, 1):

        text, expected_type, expected_value = case

        result = detector.detect(
            text,
            threshold=0.4,
            entities=[expected_type]
        )

        refined = refiner.refine(
            text,
            result["entities"]
        )

        detected_values = [
            entity["value"]
            for entity in refined
            if entity["entity_type"] == expected_type
        ]

        if expected_value is None:
            success = not detected_values
        else:
            success = expected_value in detected_values

        if success:
            passed += 1

        print(f"\nTest {index}: {text}")
        print("Target entity:", expected_type)
        print("Expected:", expected_value)
        print("Detected:", detected_values)
        print("Status:", "PASS" if success else "FAIL")

    print("\n" + "=" * 60)

    print(
        f"Tests passed: {passed}/{len(cases)}"
    )

    print(
        f"Test pass rate: "
        f"{passed / len(cases) * 100:.2f}%"
    )

    print("=" * 60)

    assert passed == len(cases), (
        "One or more recognizer tests failed"
    )


if __name__ == "__main__":
    main()
