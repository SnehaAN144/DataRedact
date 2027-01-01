
"""
DataRedact - Adaptive Candidate Detection

Separates standard detection, candidate recovery,
entity refinement and contextual assessment.

Candidate thresholds are experimental and must
be calibrated using a development dataset.
"""

import time

from core.pii_detector import PIIDetector
from core.entity_refiner import EntityRefiner
from core.context_engine import ContextEngine


class AdaptiveDetector:

    DEFAULT_THRESHOLD = 0.4

    CANDIDATE_THRESHOLDS = {
        "IN_PAN": 0.1
    }

    def __init__(self, detector=None):

        self.detector = (
            detector
            if detector is not None
            else PIIDetector(
                enable_indian=True,
                enable_custom=True
            )
        )

        self.refiner = EntityRefiner()

        self.context_engine = ContextEngine()

    def detect(self, text, entities=None):

        start = time.perf_counter()

        # Stage 1: Standard detection
        standard = self.detector.detect(
            text,
            threshold=self.DEFAULT_THRESHOLD,
            entities=entities
        )

        merged = {}

        for entity in standard["entities"]:

            item = entity.copy()

            item["detection_source"] = "STANDARD"

            key = (
                item["entity_type"],
                item["start"],
                item["end"]
            )

            merged[key] = item

        recovered_count = 0

        # Stage 2: Recover selected candidates
        for entity_type, threshold in (
            self.CANDIDATE_THRESHOLDS.items()
        ):

            if (
                entities is not None
                and entity_type not in entities
            ):
                continue

            candidates = self.detector.detect(
                text,
                threshold=threshold,
                entities=[entity_type]
            )

            for entity in candidates["entities"]:

                key = (
                    entity["entity_type"],
                    entity["start"],
                    entity["end"]
                )

                if key not in merged:

                    item = entity.copy()

                    item["detection_source"] = (
                        "CANDIDATE_RECOVERY"
                    )

                    merged[key] = item

                    recovered_count += 1

        # Stage 3: Refine merged entities
        refined = self.refiner.refine(
            text,
            list(merged.values())
        )

        # Stage 4: Contextual assessment
        assessed = self.context_engine.analyze(
            text,
            refined
        )

        # Assign provisional review status
        for entity in assessed:

            context_status = (
                entity["context"]["status"]
            )

            if (
                entity["detection_source"]
                == "CANDIDATE_RECOVERY"
                or context_status
                == "CONTEXT_CONFLICT"
            ):

                entity["review_status"] = (
                    "REVIEW_REQUIRED"
                )

            else:

                entity["review_status"] = (
                    "POLICY_EVALUATION_REQUIRED"
                )

        elapsed = (
            time.perf_counter() - start
        ) * 1000

        return {
            "entities": assessed,
            "standard_count": (
                standard["total_entities"]
            ),
            "recovered_candidates": (
                recovered_count
            ),
            "merged_count": len(merged),
            "total_entities": len(assessed),
            "processing_time_ms": round(
                elapsed, 3
            )
        }
