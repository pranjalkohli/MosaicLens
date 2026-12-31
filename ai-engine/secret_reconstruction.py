from outsider_simulation import OutsiderSimulator


class SecretReconstructor:

    def __init__(self):

        self.secrets = [

            {
                "secret_id": "SECRET_001",

                "description": (
                    "Project Orion is associated with Supplier Y, "
                    "Supplier Y handles hardware, and Project Orion "
                    "is scheduled to launch in September."
                ),

                "required_facts": [
                    {
                        "subject": "Project Orion",
                        "predicate": "associated_with",
                        "object": "Supplier Y"
                    },
                    {
                        "subject": "Supplier Y",
                        "predicate": "handles",
                        "object": "hardware"
                    },
                    {
                        "subject": "Project Orion",
                        "predicate": "launches_in",
                        "object": "September"
                    }
                ]
            },

            {
                "secret_id": "SECRET_002",

                "description": (
                    "Project Atlas is associated with Supplier Z, "
                    "Supplier Z handles hardware, and Project Atlas "
                    "is scheduled to launch in October."
                ),

                "required_facts": [
                    {
                        "subject": "Project Atlas",
                        "predicate": "associated_with",
                        "object": "Supplier Z"
                    },
                    {
                        "subject": "Supplier Z",
                        "predicate": "handles",
                        "object": "hardware"
                    },
                    {
                        "subject": "Project Atlas",
                        "predicate": "launches_in",
                        "object": "October"
                    }
                ]
            }
        ]

    # -----------------------------------
    # RECONSTRUCT SECRETS
    # -----------------------------------

    def reconstruct(self, knowledge_base):

        entities = knowledge_base.get("entities", {})
        facts = knowledge_base.get("facts", [])

        results = []

        for secret in self.secrets:

            matched_facts = []
            missing_facts = []

            for required in secret["required_facts"]:

                matched = False

                for fact in facts:

                    subject = entities.get(
                        fact["subject"],
                        fact["subject"]
                    )

                    obj = entities.get(
                        fact["object"],
                        fact["object"]
                    )

                    if (
                        subject.lower() == required["subject"].lower()
                        and fact["predicate"] == required["predicate"]
                        and obj.lower() == required["object"].lower()
                    ):

                        matched_facts.append(fact)
                        matched = True
                        break

                if not matched:
                    missing_facts.append(required)

            reconstructed = len(missing_facts) == 0

            confidence = (
                round(
                    sum(f["confidence"] for f in matched_facts)
                    / len(matched_facts),
                    2
                )
                if matched_facts else 0.0
            )

            results.append({

                "secret_id": secret["secret_id"],

                "secret_description": secret["description"],

                "is_reconstructed": reconstructed,

                "matched_fact_ids": [
                    f["fact_id"] for f in matched_facts
                ],

                "missing_facts": missing_facts,

                "confidence": confidence

            })

        return {
            "schema_version": "1.0",
            "reconstruction_results": results
        }

    # -----------------------------------
    # CRITICAL DISCLOSURE DETECTION
    # -----------------------------------

    def detect_critical_disclosure(self, disclosures):

        simulator = OutsiderSimulator()

        critical_disclosures = []
        disclosure_history = []

        previous_status = {
            secret["secret_id"]: False
            for secret in self.secrets
        }

        for extraction_result in disclosures:

            facts = extraction_result.get("facts", [])

            source_id = (
                facts[0].get("source_id", "UNKNOWN")
                if facts else "UNKNOWN"
            )

            simulator.add_disclosure(extraction_result)

            current_result = self.reconstruct(
                simulator.get_knowledge_base()
            )

            for result in current_result["reconstruction_results"]:

                secret_id = result["secret_id"]

                current_status = result["is_reconstructed"]

                if (
                    current_status
                    and not previous_status[secret_id]
                ):

                    critical_disclosures.append({

                        "secret_id": secret_id,

                        "critical_disclosure_id": source_id,

                        "secret_description": (
                            result["secret_description"]
                        ),

                        "supporting_fact_ids": (
                            result["matched_fact_ids"]
                        ),

                        "confidence": result["confidence"]

                    })

                previous_status[secret_id] = current_status

            disclosure_history.append({

                "disclosure_id": source_id,

                "reconstruction_results": (
                    current_result["reconstruction_results"]
                )

            })

        return {

            "schema_version": "1.0",

            "critical_disclosures": critical_disclosures,

            "disclosure_history": disclosure_history

        }