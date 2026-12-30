class InferenceScorer:

    def calculate_confidence(self, supporting_facts):

        if not supporting_facts:
            return 0.0

        confidence = 1.0

        for fact in supporting_facts:

            score = fact.get("confidence", 0.0)

            score = max(0.0, min(1.0, score))

            confidence *= score

        return round(confidence, 4)

    def score_inferences(self, inferences, knowledge_base):

        fact_lookup = {
            fact["fact_id"]: fact
            for fact in knowledge_base
            if "fact_id" in fact
        }

        for inference in inferences:

            supporting_facts = [
                fact_lookup[fact_id]
                for fact_id in inference.get(
                    "supporting_fact_ids", []
                )
                if fact_id in fact_lookup
            ]

            inference["confidence"] = (
                self.calculate_confidence(supporting_facts)
            )

        return inferences