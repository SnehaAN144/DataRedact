
"""
DataRedact - Structure-Aware Entity Refinement

Proposed extension for:
1. Cross-field entity correction
2. Redundant overlap resolution
3. Preservation of specific identifiers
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

    FIELD_BOUNDARY = re.compile(
        r"\r?\n\s*[A-Za-z][A-Za-z0-9 _/-]{0,40}\s*:"
    )

    def refine(self, text, entities):

        corrected = []

        for entity in entities:

            item = entity.copy()

            # Correct generic NLP entities that
            # extend into the next form field.
            if item["entity_type"] in self.GENERIC_ENTITIES:

                start = item["start"]
                end = item["end"]

                segment = text[start:end]

                # Include following text so the field's
                # colon can be recognized.
                extended = text[start:min(len(text), end + 45)]

                boundary = self.FIELD_BOUNDARY.search(
                    extended
                )

                if boundary and boundary.start() < len(segment):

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

                # Suppress URL inside an email address.
                if (
                    entity["entity_type"] == "URL"
                    and other["entity_type"] == "EMAIL_ADDRESS"
                    and contained
                ):
                    suppress = True
                    break

                # Prefer a specific Indian identifier
                # over a generic NLP label at the same span.
                if (
                    entity["entity_type"]
                    in self.GENERIC_ENTITIES
                    and other["entity_type"].startswith("IN_")
                    and same_span
                ):
                    suppress = True
                    break

            if not suppress:
                resolved.append(entity)

        # Remove exact duplicates.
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

        return sorted(
            unique.values(),
            key=lambda item: item["start"]
        )
