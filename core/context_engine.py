
"""
DataRedact - Context-Aware Entity Intelligence

Initial lightweight contextual assessment prototype.

Separates recognizer confidence from contextual evidence.
Does not automatically discard sensitive identifiers.
"""

import re


class ContextEngine:

    POSITIVE_LABELS = {
        "IN_AADHAAR": {
            "aadhaar",
            "aadhaar number",
            "aadhar",
            "aadhar number",
            "uid",
            "uid number"
        },
        "IN_PAN": {
            "pan",
            "pan number",
            "pan card",
            "pan card number"
        },
        "IN_PASSPORT": {
            "passport",
            "passport number"
        },
        "IN_BANK_ACCOUNT": {
            "bank account",
            "bank account number",
            "account number",
            "account no"
        },
        "IN_UPI_ID": {
            "upi",
            "upi id",
            "vpa"
        },
        "IN_IFSC": {
            "ifsc",
            "ifsc code"
        },
        "IN_USN": {
            "usn",
            "university registration number",
            "student registration number"
        },
        "PERSON": {
            "name",
            "student name",
            "employee name",
            "customer name"
        },
        "EMAIL_ADDRESS": {
            "email",
            "email address"
        },
        "PHONE_NUMBER": {
            "phone",
            "phone number",
            "mobile",
            "mobile number"
        }
    }

    CONFLICTING_LABELS = {
        "order number",
        "order id",
        "invoice number",
        "invoice id",
        "product code",
        "tracking number",
        "shipment id",
        "reference number"
    }

    IDENTIFIER_ENTITIES = {
        "IN_AADHAAR",
        "IN_PAN",
        "IN_PASSPORT",
        "IN_BANK_ACCOUNT",
        "IN_USN",
        "IN_VOTER"
    }

    def extract_field_label(self, text, start):

        line_start = text.rfind(
            "\n", 0, start
        ) + 1

        prefix = text[line_start:start]

        match = re.match(
            r"^\s*([A-Za-z][A-Za-z0-9 _./-]{0,60})"
            r"\s*:",
            prefix
        )

        if not match:
            return None

        label = match.group(1)

        return " ".join(
            label.lower().split()
        ).rstrip(".")

    def assess_entity(self, text, entity):

        item = entity.copy()

        entity_type = item["entity_type"]

        label = self.extract_field_label(
            text,
            item["start"]
        )

        positive_labels = self.POSITIVE_LABELS.get(
            entity_type,
            set()
        )

        if label in positive_labels:

            status = "CONTEXT_CONFIRMED"
            context_score = 1.0

            reason = (
                "Field label supports the "
                "detected entity type."
            )

        elif (
            label in self.CONFLICTING_LABELS
            and entity_type
            in self.IDENTIFIER_ENTITIES
        ):

            status = "CONTEXT_CONFLICT"
            context_score = 0.0

            reason = (
                "Field label conflicts with "
                "the detected identifier type. "
                "Privacy review required."
            )

        else:

            status = "CONTEXT_UNCERTAIN"
            context_score = 0.5

            reason = (
                "Insufficient field-level "
                "contextual evidence."
            )

        item["context"] = {
            "field_label": label,
            "status": status,
            "context_score": context_score,
            "reason": reason
        }

        return item

    def analyze(self, text, entities):

        return [
            self.assess_entity(text, entity)
            for entity in entities
        ]
