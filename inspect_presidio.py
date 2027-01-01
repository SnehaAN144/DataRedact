
import spacy

from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider

spacy.require_cpu()

configuration = {
    "nlp_engine_name": "spacy",
    "models": [
        {
            "lang_code": "en",
            "model_name": "en_core_web_lg"
        }
    ]
}

provider = NlpEngineProvider(
    nlp_configuration=configuration
)

nlp_engine = provider.create_engine()

analyzer = AnalyzerEngine(
    nlp_engine=nlp_engine,
    supported_languages=["en"]
)

print("=" * 60)
print("DATAREDACT - PRESIDIO CAPABILITY ANALYSIS")
print("=" * 60)

entities = sorted(
    analyzer.get_supported_entities(language="en")
)

print("\nSUPPORTED ENTITY TYPES:\n")

for index, entity in enumerate(entities, start=1):
    print(f"{index}. {entity}")

print(f"\nTotal supported entities: {len(entities)}")

print("\nREGISTERED RECOGNIZERS:\n")

for recognizer in analyzer.registry.recognizers:
    print(
        f"{recognizer.name}: "
        f"{recognizer.supported_entities}"
    )

print("\nCapability analysis completed.")
