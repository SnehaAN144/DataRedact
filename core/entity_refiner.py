
"""
DataRedact - Structure-Aware Entity Refinement

Features:
1. Cross-field entity correction
2. Redundant overlap resolution
3. Preservation of specific identifiers
4. UPI and URL overlap correction
5. Indian and US bank account disambiguation
6. Field label false-positive suppression
7. Exact duplicate removal
"""

import re


class EntityRefiner:

    GENERIC_ENTITIES = {
        "PERSON",
        "ORGANIZATION",
        "LOCATION",
        "ID",
        "NRP"
    }

    KNOWN_FIELD_LABELS = {
        "usn",
        "upi",
        "upi id",
        "ifsc",
        "ifsc code",
        "pan",
        "pan number",
        "aadhaar",
        "aadhaar number",
        "passport number",
        "bank account number",
        "voter id",
        "gstin"
    }

    FIELD_BOUNDARY = re.compile(
        r"\r?\n\s*[A-Za-z][A-Za-z0-9 _/-]{0,40}\s*:"
    )

    def refine(self, text, entities):

        corrected = []

        # ==========================================
        # STAGE 1: Cross-field boundary correction
        # ==========================================

        for entity in entities:

            item = entity.copy()

            if item["entity_type"] in self.GENERIC_ENTITIES:

                start = item["start"]
                end = item["end"]

                segment = text[start:end]

                extended = text[
                    start:min(len(text), end + 45)
                ]

                boundary = self.FIELD_BOUNDARY.search(
                    extended
                )

                if (
                    boundary
                    and boundary.start() < len(segment)
                ):

                    new_value = segment[
                        :boundary.start()
                    ].rstrip()

                    if not new_value:
                        continue

                    item["end"] = start + len(new_value)
                    item["value"] = new_value

                    item["refinement"] = (
                        "cross_field_boundary_corrected"
                    )

            corrected.append(item)

        # ==========================================
        # STAGE 2: Overlap resolution
        # ==========================================

        resolved = []

        for entity in corrected:

            suppress = False

            for other in corrected:

                if entity is other:
                    continue

                contained = (
                    other["start"] <= entity["start"]
                    and other["end"] >= entity["end"]
                )

                same_span = (
                    other["start"] == entity["start"]
                    and other["end"] == entity["end"]
                )

                # Rule 1:
                # Suppress URL fragments inside UPI IDs.

                if (
                    entity["entity_type"] == "URL"
                    and other["entity_type"] == "IN_UPI_ID"
                    and contained
                ):
                    suppress = True
                    break

                # Rule 2:
                # Prefer explicitly labeled Indian bank
                # accounts over competing US bank types.

                if (
                    entity["entity_type"] == "US_BANK_NUMBER"
                    and other["entity_type"] == "IN_BANK_ACCOUNT"
                    and same_span
                ):
                    suppress = True
                    break

                # Rule 3:
                # Suppress URL fragments inside emails.

                if (
                    entity["entity_type"] == "URL"
                    and other["entity_type"] == "EMAIL_ADDRESS"
                    and contained
                ):
                    suppress = True
                    break

                # Rule 4:
                # Prefer specific Indian identifiers
                # over generic NLP entities at the same span.

                if (
                    entity["entity_type"]
                    in self.GENERIC_ENTITIES
                    and other["entity_type"].startswith("IN_")
                    and same_span
                ):
                    suppress = True
                    break

            # ======================================
            # STAGE 3: Field label suppression
            # ======================================

            if (
                not suppress
                and entity["entity_type"]
                in self.GENERIC_ENTITIES
                and entity["value"].strip().lower()
                in self.KNOWN_FIELD_LABELS
            ):

                line_start = text.rfind(
                    "\n", 0, entity["start"]
                ) + 1

                prefix = text[
                    line_start:entity["start"]
                ]

                suffix = text[entity["end"]:]

                # Suppress only when the detected text
                # appears as an explicit form field label.

                if (
                    not prefix.strip()
                    and suffix.lstrip(" \t").startswith(":")
                ):
                    suppress = True

            if not suppress:
                resolved.append(entity)

        # ==========================================
        # STAGE 4: Exact duplicate removal
        # ==========================================

        unique = {}

        for entity in resolved:

            key = (
                entity["entity_type"],
                entity["start"],
                entity["end"]
            )

            if (
                key not in unique
                or entity["confidence"]
                > unique[key]["confidence"]
            ):
                unique[key] = entity

        # ==========================================
        # STAGE 5: Return ordered entities
        # ==========================================

        return sorted(
            unique.values(),
            key=lambda item: item["start"]
        )
