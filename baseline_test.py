
import os
import time
import platform
import psutil
import spacy

from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider

# Force CPU execution
os.environ["PRESIDIO_DEVICE"] = "cpu"
spacy.require_cpu()

process = psutil.Process(os.getpid())

print("=" * 60)
print("DATAREDACT AI - BASELINE SYSTEM")
print("=" * 60)

print("Execution device: CPU")
print("Operating system:", platform.system())
print("Logical CPU cores:", psutil.cpu_count())
print(
    "Total system RAM:",
    round(psutil.virtual_memory().total / 1024**3, 2),
    "GB"
)

# Configure lightweight CPU-compatible NLP engine
configuration = {
    "nlp_engine_name": "spacy",
    "models": [
        {
            "lang_code": "en",
            "model_name": "en_core_web_lg"
        }
    ]
}

start_loading = time.perf_counter()

provider = NlpEngineProvider(
    nlp_configuration=configuration
)

nlp_engine = provider.create_engine()

analyzer = AnalyzerEngine(
    nlp_engine=nlp_engine,
    supported_languages=["en"]
)

anonymizer = AnonymizerEngine()

loading_time = time.perf_counter() - start_loading

# Fictional test data
text = """
My name is John Smith.
My email address is john@example.com.
My phone number is +1 202-555-0142.
I live in Bengaluru, India.
My IP address is 192.0.2.10.
"""

print("\nORIGINAL DOCUMENT:")
print(text)

# Detect sensitive information
start = time.perf_counter()

results = analyzer.analyze(
    text=text,
    language="en",
    score_threshold=0.4
)

detection_time = time.perf_counter() - start

print("\nDETECTED SENSITIVE INFORMATION:")

for result in results:
    print(
        f"Entity: {result.entity_type} | "
        f"Value: {text[result.start:result.end]} | "
        f"Confidence: {result.score:.2f}"
    )

# Anonymize detected entities
start = time.perf_counter()

protected = anonymizer.anonymize(
    text=text,
    analyzer_results=results
)

anonymization_time = time.perf_counter() - start

print("\nPROTECTED DOCUMENT:")
print(protected.text)

# Performance measurements
memory_mb = process.memory_info().rss / 1024**2

print("\nPERFORMANCE REPORT:")
print("Execution device: CPU")
print(f"Model loading: {loading_time:.3f} seconds")
print(f"Detection time: {detection_time * 1000:.2f} ms")
print(f"Anonymization time: {anonymization_time * 1000:.2f} ms")
print(f"Current process RAM: {memory_mb:.2f} MB")
print(f"Total entities detected: {len(results)}")

print("\nBASELINE TEST COMPLETED")
print("=" * 60)
