
import time

from core.pii_detector import PIIDetector
from core.entity_refiner import EntityRefiner


def main():

    detector = PIIDetector(
        enable_indian=True
    )

    refiner = EntityRefiner()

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

    baseline = detector.detect(
        text,
        threshold=0.4
    )

    start = time.perf_counter()

    refined = refiner.refine(
        text,
        baseline["entities"]
    )

    refinement_time = (
        time.perf_counter() - start
    ) * 1000

    print("=" * 60)
    print("DATAREDACT - ENTITY REFINEMENT")
    print("=" * 60)

    print("\nBEFORE REFINEMENT:\n")

    for entity in baseline["entities"]:
        print(
            entity["entity_type"],
            "|",
            repr(entity["value"]),
            "|",
            entity["confidence"]
        )

    print("\nAFTER REFINEMENT:\n")

    for entity in refined:
        print(
            entity["entity_type"],
            "|",
            repr(entity["value"]),
            "|",
            entity["confidence"]
        )

    print("\nCOMPARATIVE RESULTS:")

    print(
        "Original spans:",
        baseline["total_entities"]
    )

    print(
        "Refined spans:",
        len(refined)
    )

    print(
        "Spans removed:",
        baseline["total_entities"] - len(refined)
    )

    print(
        "Detection latency:",
        baseline["processing_time_ms"],
        "ms"
    )

    print(
        f"Refinement latency: "
        f"{refinement_time:.3f} ms"
    )

    print(
        "Total processing latency:",
        round(
            baseline["processing_time_ms"]
            + refinement_time,
            3
        ),
        "ms"
    )

    # Check that refined offsets remain valid.
    for entity in refined:
        assert (
            text[entity["start"]:entity["end"]]
            == entity["value"]
        ), "Invalid entity offsets"

    print("\nEntity offset validation: PASSED")


if __name__ == "__main__":
    main()
