class ContradictionDetector:

    def __init__(self):
        pass

    # -----------------------------------
    # DETECT CONTRADICTIONS
    # -----------------------------------

    def detect(self, knowledge_base):

        entities = knowledge_base.get("entities", {})
        facts = knowledge_base.get("facts", [])

        contradictions = []

        checked_pairs = set()

        for i in range(len(facts)):

            fact_a = facts[i]

            for j in range(i + 1, len(facts)):

                fact_b = facts[j]

                subject_a = entities.get(
                    fact_a["subject"], fact_a["subject"]
                )

                subject_b = entities.get(
                    fact_b["subject"], fact_b["subject"]
                )

                object_a = entities.get(
                    fact_a["object"], fact_a["object"]
                )

                object_b = entities.get(
                    fact_b["object"], fact_b["object"]
                )

                predicate_a = fact_a["predicate"]
                predicate_b = fact_b["predicate"]

                # Same subject and predicate,
                # but different objects
                if (
                    subject_a.lower() == subject_b.lower()
                    and predicate_a == predicate_b
                    and object_a.lower() != object_b.lower()
                ):

                    pair = tuple(sorted([
                        fact_a["fact_id"],
                        fact_b["fact_id"]
                    ]))

                    if pair in checked_pairs:
                        continue

                    checked_pairs.add(pair)

                    contradictions.append({

                        "contradiction_id": (
                            f"C{len(contradictions) + 1}"
                        ),

                        "subject": subject_a,

                        "predicate": predicate_a,

                        "conflicting_values": [
                            {
                                "value": object_a,
                                "fact_id": fact_a["fact_id"],
                                "source_id": fact_a["source_id"]
                            },
                            {
                                "value": object_b,
                                "fact_id": fact_b["fact_id"],
                                "source_id": fact_b["source_id"]
                            }
                        ],

                        "severity": "HIGH"

                    })

        return {

            "schema_version": "1.0",

            "contradiction_count": len(contradictions),

            "contradictions": contradictions

        }
    