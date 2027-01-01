
"""
DataRedact - Aadhaar Validation Tests

Uses locally generated synthetic test identifiers.
No actual personal records are required.
"""

from core.pii_detector import PIIDetector


D = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
    [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
    [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
    [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
    [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
    [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
    [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
    [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
    [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]
]

P = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
    [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
    [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
    [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
    [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
    [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
    [7, 0, 4, 6, 9, 1, 3, 2, 5, 8]
]

INV = [0, 4, 3, 2, 1, 5, 6, 7, 8, 9]


def generate_check_digit(number):

    checksum = 0

    for index, digit in enumerate(
        reversed(number)
    ):
        checksum = D[checksum][
            P[(index + 1) % 8][int(digit)]
        ]

    return str(INV[checksum])


def validate_checksum(number):

    checksum = 0

    for index, digit in enumerate(
        reversed(number)
    ):
        checksum = D[checksum][
            P[index % 8][int(digit)]
        ]

    return checksum == 0


def main():

    detector = PIIDetector(
        enable_indian=True,
        enable_custom=True
    )

    # Synthetic test prefix, not a personal record.
    prefix = "23456789012"

    valid = prefix + generate_check_digit(prefix)

    invalid = valid[:-1] + str(
        (int(valid[-1]) + 1) % 10
    )

    assert validate_checksum(valid)
    assert not validate_checksum(invalid)

    spaced = (
        valid[:4] + " "
        + valid[4:8] + " "
        + valid[8:]
    )

    cases = [
        ("Valid compact format",
         f"Aadhaar Number: {valid}"),

        ("Valid spaced format",
         f"Aadhaar Number: {spaced}"),

        ("Invalid checksum",
         f"Aadhaar Number: {invalid}"),

        ("Previous test sample",
         "Aadhaar Number: 1234 5678 9012"),

        ("Unrelated numeric context",
         f"Order Number: {valid}"),

        ("No contextual label",
         valid)
    ]

    print("=" * 60)
    print("DATAREDACT - AADHAAR VALIDATION")
    print("=" * 60)

    for name, text in cases:

        print(f"\nCase: {name}")

        for threshold in [0.0, 0.4]:

            result = detector.detect(
                text,
                threshold=threshold,
                entities=["IN_AADHAAR"]
            )

            print(
                f"Threshold: {threshold}"
            )

            if result["entities"]:

                for entity in result["entities"]:

                    print(
                        "Detected:",
                        entity["entity_type"],
                        "| Score:",
                        entity["confidence"]
                    )

            else:
                print("No Aadhaar detected")

    print("\nCHECKSUM SELF-TEST: PASSED")
    print("AADHAAR DIAGNOSTICS COMPLETED")


if __name__ == "__main__":
    main()
