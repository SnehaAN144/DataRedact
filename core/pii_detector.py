"""Why are we creating this module?
Instead of loading the AI model every time a document is uploaded, we can initialize PIIDetector once and reuse it for multiple documents.

This will help reduce repeated model-loading overhead.

It also provides a structured output containing entity type, 
detected value, character positions, confidence score and processing time.
 Our future risk engine and anonymization module can consume this output."""
"""
DataRedact - Unified PII Detection Engine
CPU-only implementation.
"""

import time
import spacy

from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider

from recognizers.indian_recognizers import (
    register_indian_recognizers
)


class PIIDetector:

    def __init__(
        self,
        model_name="en_core_web_lg",
        enable_indian=True
    ):
        spacy.require_cpu()

        self.model_name = model_name

        configuration = {
            "nlp_engine_name": "spacy",
            "models": [
                {
                    "lang_code": "en",
                    "model_name": model_name
                }
            ]
        }

        start = time.perf_counter()

        provider = NlpEngineProvider(
            nlp_configuration=configuration
        )

        nlp_engine = provider.create_engine()

        self.analyzer = AnalyzerEngine(
            nlp_engine=nlp_engine,
            supported_languages=["en"]
        )

        self.indian_recognizers = []

        if enable_indian:
            self.indian_recognizers = (
                register_indian_recognizers(
                    self.analyzer
                )
            )

        self.loading_time = (
            time.perf_counter() - start
        )

    def detect(
        self,
        text,
        threshold=0.4,
        entities=None
    ):
        if not isinstance(text, str):
            raise TypeError("Input must be a string")

        if not text.strip():
            return {
                "entities": [],
                "total_entities": 0,
                "processing_time_ms": 0
            }

        if not 0 <= threshold <= 1:
            raise ValueError(
                "Threshold must be between 0 and 1"
            )

        start = time.perf_counter()

        results = self.analyzer.analyze(
            text=text,
            language="en",
            score_threshold=threshold,
            entities=entities
        )

        elapsed = (
            time.perf_counter() - start
        ) * 1000

        detected_entities = []

        for result in sorted(
            results,
            key=lambda item: item.start
        ):
            detected_entities.append({
                "entity_type": result.entity_type,
                "value": text[result.start:result.end],
                "start": result.start,
                "end": result.end,
                "confidence": round(result.score, 4)
            })

        return {
            "entities": detected_entities,
            "total_entities": len(detected_entities),
            "processing_time_ms": round(elapsed, 2)
        }

    def get_supported_entities(self):
        return sorted(
            self.analyzer.get_supported_entities(
                language="en"
            )
        )
