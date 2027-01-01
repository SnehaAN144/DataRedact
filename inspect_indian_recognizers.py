


#Step 3: Discover available Indian recognizers

import inspect
import pkgutil
import importlib

from presidio_analyzer import EntityRecognizer
import presidio_analyzer.predefined_recognizers as recognizers

keywords = [
    "india", "indian", "aadhaar", "aadhar",
    "pan", "voter", "gstin", "ifsc",
    "in_pan", "in_passport", "in_vehicle"
]

print("=" * 60)
print("DATAREDACT - INDIAN RECOGNIZER DISCOVERY")
print("=" * 60)

found = set()

for module_info in pkgutil.walk_packages(
    recognizers.__path__,
    recognizers.__name__ + "."
):
    try:
        module = importlib.import_module(
            module_info.name
        )

        for name, cls in inspect.getmembers(
            module, inspect.isclass
        ):
            if not issubclass(cls, EntityRecognizer):
                continue

            if cls.__module__ != module.__name__:
                continue

            search_text = (
                name + " " + cls.__module__
            ).lower()

            if any(k in search_text for k in keywords):
                if name in found:
                    continue

                found.add(name)

                print(f"\nRecognizer: {name}")
                print(f"Module: {cls.__module__}")

                try:
                    instance = cls()
                    print(
                        "Supported entities:",
                        instance.supported_entities
                    )
                except Exception as error:
                    print("Initialization:", error)

    except Exception as error:
        print(
            f"Skipped {module_info.name}: {error}"
        )

print("\n" + "=" * 60)
print(f"Indian recognizer candidates: {len(found)}")
print("=" * 60)
