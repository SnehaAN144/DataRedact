
"""
DataRedact - Custom Indian PII Recognizers

Lightweight CPU-based recognizers for:
- UPI identifiers
- IFSC codes
- Bank account numbers
- University registration numbers
"""

from presidio_analyzer import (
    Pattern,
    PatternRecognizer
)


def create_custom_recognizers():

    # UPI ID
    upi_recognizer = PatternRecognizer(
        supported_entity="IN_UPI_ID",
        name="DataRedactUPIRecognizer",
        supported_language="en",
        patterns=[
            Pattern(
                name="UPI identifier",
                regex=(
                    r"(?i)\b[a-z0-9][a-z0-9._-]{1,255}"
                    r"@(?:upi|ybl|ibl|axl|okaxis|"
                    r"oksbi|okhdfcbank|okicici|"
                    r"paytm|apl|airtel|sbi|"
                    r"icici|hdfcbank)\b"
                    r"(?![\w.-])"
                ),
                score=0.65
            )
        ],
        context=[
            "upi",
            "payment",
            "vpa",
            "transaction",
            "pay"
        ]
    )

    # Indian Financial System Code
    ifsc_recognizer = PatternRecognizer(
        supported_entity="IN_IFSC",
        name="DataRedactIFSCRecognizer",
        supported_language="en",
        patterns=[
            Pattern(
                name="IFSC format",
                regex=r"\b[A-Z]{4}0[A-Z0-9]{6}\b",
                score=0.45
            )
        ],
        context=[
            "ifsc",
            "bank",
            "branch",
            "transfer",
            "neft",
            "rtgs"
        ]
    )

    # Bank account number with explicit field label
    bank_recognizer = PatternRecognizer(
        supported_entity="IN_BANK_ACCOUNT",
        name="DataRedactBankAccountRecognizer",
        supported_language="en",
        patterns=[
            Pattern(
                name="Labeled bank account",
                regex=(
                    r"(?i)(?:\bbank\s+account"
                    r"(?:\s+(?:number|no\.?))?"
                    r"|\baccount\s+(?:number|no\.?)"
                    r"|\ba/c\s*(?:no\.?)?)"
                    r"[ \t]*[:=-]?[ \t]*"
                    r"\K\d{9,18}\b"
                ),
                score=0.75
            )
        ],
        context=[
            "bank",
            "account",
            "beneficiary",
            "salary"
        ]
    )

    # Example Karnataka university USN format
    usn_recognizer = PatternRecognizer(
        supported_entity="IN_USN",
        name="DataRedactUSNRecognizer",
        supported_language="en",
        patterns=[
            Pattern(
                name="University USN format",
                regex=r"\b[1-4][A-Z]{2}\d{2}[A-Z]{2}\d{3}\b",
                score=0.45
            )
        ],
        context=[
            "usn",
            "student",
            "university",
            "registration",
            "semester"
        ]
    )

    return [
        upi_recognizer,
        ifsc_recognizer,
        bank_recognizer,
        usn_recognizer
    ]


def register_custom_recognizers(analyzer):

    existing_names = {
        recognizer.name
        for recognizer in analyzer.registry.recognizers
    }

    added = []

    for recognizer in create_custom_recognizers():

        if recognizer.name not in existing_names:

            analyzer.registry.add_recognizer(
                recognizer
            )

            added.append(recognizer.name)

    return added
