
import time
import psutil

from core.pii_detector import PIIDetector
from core.entity_refiner import EntityRefiner


def main():

    detector = PIIDetector(
        enable_indian=True,
        enable_custom=True
    )

    refiner = EntityRefiner()

    text = """
    STUDENT FINANCIAL VERIFICATION

    Name: Ananya Sharma
    Email: ananya@example.com
    Phone: +91 98765 43210
    PAN Number: ABCDE1234F
    Passport Number: A1234567
    Voter ID: ABC1234567
    Vehicle Registration: KA01AB1234
    GSTIN: 29ABCDE1234F1Z5
    UPI ID: demo.student@oksbi
    IFSC Code: TEST0123456
    Bank Account Number: 123456789012
    USN: 1ZZ23CS001
    Order Number: 123456789012
    Invoice Number: 123456789012
    Address: Bengaluru, Karnataka
    """

    expected = [
        ("PERSON", "Ananya Sharma"),
        ("EMAIL_ADDRESS", "ananya@example.com"),
        ("PHONE_NUMBER", "+91 98765 43210"),
        ("IN_PAN", "ABCDE1234F"),
        ("IN_PASSPORT", "A1234567"),
        ("IN_VOTER", "ABC1234567"),
        ("IN_VEHICLE_REGISTRATION", "KA01AB1234"),
        ("IN_GSTIN", "29ABCDE1234F1Z5"),
        ("IN_UPI_ID", "demo.student@oksbi"),
        ("IN_IFSC", "TEST0123456"),
        ("IN_BANK_ACCOUNT", "123456789012"),
        ("IN_USN", "1ZZ23CS001"),
        ("LOCATION", "Bengaluru"),
        ("LOCATION", "Karnataka")
    ]

    start = time.perf_counter()

    raw = detector.detect(
        text,
        threshold=0.4
    )

    refined = refiner.refine(
        text,
        raw["entities"]
    )

    elapsed = (
        time.perf_counter() - start
    ) * 1000

    print("=" * 60)
    print("DATAREDACT - FULL PIPELINE TEST")
    print("=" * 60)

    print("\nREFINED DETECTIONS:\n")

    for entity in refined:

        print(
            f"{entity['entity_type']:25} | "
            f"{repr(entity['value']):30} | "
            f"{entity['confidence']}"
        )

        assert (
            text[entity["start"]:entity["end"]]
            == entity["value"]
        ), "Invalid entity offsets"

    print("\nEXPECTED ENTITY COVERAGE:\n")

    actual = {
        (entity["entity_type"], entity["value"])
        for entity in refined
    }

    passed = 0

    for entity_type, value in expected:

        success = (
            entity_type, value
        ) in actual

        if success:
            passed += 1

        print(
            entity_type,
            "|",
            "PASS" if success else "FAIL"
        )

    print("\nBANK ACCOUNT CONTEXT CHECK:")

    bank_entities = [
        entity for entity in refined
        if entity["entity_type"]
        == "IN_BANK_ACCOUNT"
    ]

    bank_start = text.index(
        "123456789012",
        text.index("Bank Account Number:")
    )

    bank_context_passed = (
        len(bank_entities) == 1
        and bank_entities[0]["start"] == bank_start
    )

    print(
        "Bank account detected only at correct field:",
        "PASS" if bank_context_passed else "FAIL"
    )

    print("\nPERFORMANCE REPORT:")

    print(
        "Supported entity types:",
        len(detector.get_supported_entities())
    )

    print(
        "Raw spans:",
        raw["total_entities"]
    )

    print(
        "Refined spans:",
        len(refined)
    )

    print(
        f"Expected entities found: "
        f"{passed}/{len(expected)}"
    )

    print(
        f"Expected entity coverage: "
        f"{passed / len(expected) * 100:.2f}%"
    )

    print(
        f"Total processing time: "
        f"{elapsed:.3f} ms"
    )

    ram = (
        psutil.Process().memory_info().rss
        / (1024 ** 2)
    )

    print(f"Current process RAM: {ram:.2f} MB")

    print("\nFULL PIPELINE DIAGNOSTICS COMPLETED")


if __name__ == "__main__":
    main()
