
import json

from core.pii_detector import PIIDetector


def main():

    detector = PIIDetector(
        enable_indian=True
    )

    print("=" * 60)
    print("DATAREDACT - INDIAN PII DETECTION")
    print("=" * 60)

    print("\nExecution device: CPU")

    print(
        "Model loading time:",
        round(detector.loading_time, 3),
        "seconds"
    )

    print("\nRegistered Indian recognizers:")

    for recognizer in detector.indian_recognizers:
        print("-", recognizer)

    entities = detector.get_supported_entities()

    print(
        "\nTotal supported entity types:",
        len(entities)
    )

    print("\nSupported Indian entities:")

    for entity in entities:
        if entity.startswith("IN_"):
            print("-", entity)

    # Synthetic format-testing examples.
    # Some identifiers may fail checksum validation.
    text = """
    STUDENT VERIFICATION DOCUMENT

    Name: Ananya Sharma
    Email: ananya@example.com
    Phone: +91 98765 43210
    Aadhaar Number: 1234 5678 9012
    PAN Number: ABCDE1234F
    Passport Number: A1234567
    Voter ID: ABC1234567
    Vehicle Registration: KA01AB1234
    GSTIN: 29ABCDE1234F1Z5
    Address: Bengaluru, Karnataka
    """

    result = detector.detect(
        text,
        threshold=0.4
    )

    print("\nDETECTION RESULTS:\n")

    for entity in result["entities"]:
        print(
            f"{entity['entity_type']:25} | "
            f"{entity['value']:25} | "
            f"Score: {entity['confidence']}"
        )

    print(
        "\nTotal detected spans:",
        result["total_entities"]
    )

    print(
        "Processing time:",
        result["processing_time_ms"],
        "ms"
    )

    print("\nJSON OUTPUT:\n")
    print(json.dumps(result, indent=4))

    print("\nTEST COMPLETED")


if __name__ == "__main__":
    main()
