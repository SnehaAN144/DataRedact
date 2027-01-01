
"""
DataRedact - Context Engine Unit Tests

Tests contextual assessment independently
of Presidio recognition thresholds.
"""

from core.context_engine import ContextEngine


def main():

    engine = ContextEngine()

    cases = [
        (
            "PAN Number: ABCDE1234F",
            "IN_PAN",
            "ABCDE1234F",
            "CONTEXT_CONFIRMED"
        ),
        (
            "Product Code: ABCDE1234F",
            "IN_PAN",
            "ABCDE1234F",
            "CONTEXT_CONFLICT"
        ),
        (
            "Invoice Number: ABCDE1234F",
            "IN_PAN",
            "ABCDE1234F",
            "CONTEXT_CONFLICT"
        ),
        (
            "ABCDE1234F",
            "IN_PAN",
            "ABCDE1234F",
            "CONTEXT_UNCERTAIN"
        ),
        (
            "Student Name: Ananya Sharma",
            "PERSON",
            "Ananya Sharma",
            "CONTEXT_CONFIRMED"
        ),
        (
            "USN: 1ZZ23CS001",
            "IN_USN",
            "1ZZ23CS001",
            "CONTEXT_CONFIRMED"
        ),
        (
            "Bank Account Number: 123456789012",
            "IN_BANK_ACCOUNT",
            "123456789012",
            "CONTEXT_CONFIRMED"
        ),
        (
            "Order Number: 123456789012",
            "IN_BANK_ACCOUNT",
            "123456789012",
            "CONTEXT_CONFLICT"
        )
    ]

    passed = 0

    print("=" * 60)
    print("DATAREDACT - CONTEXT UNIT TESTS")
    print("=" * 60)

    for index, case in enumerate(cases, 1):

        text, entity_type, value, expected = case

        start = text.index(value)

        # Simulated recognizer output for unit testing.
        entity = {
            "entity_type": entity_type,
            "value": value,
            "start": start,
            "end": start + len(value),
            "confidence": 0.45
        }

        result = engine.assess_entity(
            text,
            entity
        )

        actual = result["context"]["status"]

        success = (
            actual == expected
            and result["confidence"]
            == entity["confidence"]
            and result["start"] == entity["start"]
            and result["end"] == entity["end"]
        )

        if success:
            passed += 1

        print(f"\nTest {index}")
        print("Input:", text)
        print("Expected:", expected)
        print("Actual:", actual)
        print("Status:", "PASS" if success else "FAIL")

    print("\n" + "=" * 60)
    print(f"Tests passed: {passed}/{len(cases)}")
    print(
        f"Pass rate: "
        f"{passed / len(cases) * 100:.2f}%"
    )
    print("=" * 60)

    assert passed == len(cases), (
        "Context engine unit test failed"
    )


if __name__ == "__main__":
    main()
