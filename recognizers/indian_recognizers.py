"""What this code does
It imports the six existing Indian recognizers and registers them with the Presidio Analyzer.

We also prevent duplicate registration if a future configuration already enables them."""
"""
DataRedact - Indian Recognizer Integration

Reuses existing MIT-licensed Presidio recognizers.
This module is framework integration, not research novelty.
"""

from presidio_analyzer.predefined_recognizers.country_specific.india.in_aadhaar_recognizer import InAadhaarRecognizer

from presidio_analyzer.predefined_recognizers.country_specific.india.in_gstin_recognizer import InGstinRecognizer

from presidio_analyzer.predefined_recognizers.country_specific.india.in_pan_recognizer import InPanRecognizer

from presidio_analyzer.predefined_recognizers.country_specific.india.in_passport_recognizer import InPassportRecognizer

from presidio_analyzer.predefined_recognizers.country_specific.india.in_vehicle_registration_recognizer import InVehicleRegistrationRecognizer

from presidio_analyzer.predefined_recognizers.country_specific.india.in_voter_recognizer import InVoterRecognizer


def register_indian_recognizers(analyzer):
    """Register existing Indian recognizers."""

    recognizers = [
        InAadhaarRecognizer(),
        InGstinRecognizer(),
        InPanRecognizer(),
        InPassportRecognizer(),
        InVehicleRegistrationRecognizer(),
        InVoterRecognizer()
    ]

    existing_names = {
        recognizer.name
        for recognizer in analyzer.registry.recognizers
    }

    added = []

    for recognizer in recognizers:
        if recognizer.name not in existing_names:
            analyzer.registry.add_recognizer(recognizer)
            added.append(recognizer.name)

    return added
