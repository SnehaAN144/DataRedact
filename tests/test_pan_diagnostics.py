
"""
DataRedact - PAN Recognition Diagnostics

Investigates the relationship between
field context and detection thresholds.
"""

from core.pii_detector import PIIDetector
from core.context_engine import ContextEngine


def main():

    detector = PIIDetector(
        enable_indian=True,
        enable_custom=True
    )

    context_engine = ContextEngine()

    cases = [
        "PAN Number: ABCDE1234F",
        "Product Code: ABCDE1234F",
        "Invoice Number: ABCDE1234F",
        "Reference Number: ABCDE1234F",
        "ABCDE1234F"
    ]

    thresholds = [
        0.0,
        0.1,
        0.2,
        0.3,
        0.4,
        0.5
    ]

    print("=" * 60)
    print("DATAREDACT - PAN DIAGNOSTICS")
    print("=" * 60)

    for text in cases:

        print("\nInput:", text)
        print("-" * 60)

        for threshold in thresholds:

            raw = detector.detect(
                text,
                threshold=threshold,
                entities=["IN_PAN"]
            )

            assessed = context_engine.analyze(
                text,
                raw["entities"]
            )

            if not assessed:

                print(
                    f"Threshold {threshold:.1f}"
                    " | No detection"
                )

                continue

            for entity in assessed:

                print(
                    f"Threshold {threshold:.1f}"
                    f" | Confidence: "
                    f"{entity['confidence']}"
                    f" | Context: "
                    f"{entity['context']['status']}"
                )

    print("\nPAN DIAGNOSTICS COMPLETED")


if __name__ == "__main__":
    main()
