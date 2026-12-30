from fact_extraction import FactExtractor
from outsider_simulation import OutsiderSimulator

extractor = FactExtractor()
simulator = OutsiderSimulator()

messages = [
    ("Project Falcon works with Supplier X.", "DISCLOSURE_001"),
    ("Falcon Project will launch in March.", "DISCLOSURE_002")
]

for message, source_id in messages:

    result = extractor.create_mock_response(message, source_id)

    print("\nMessage:", message)
    print("Entities:", result["entities"])
    print("Facts:", result["facts"])

    simulator.add_disclosure(result)

print("\nFINAL OUTSIDER INFERENCE:")
print(simulator.simulate())