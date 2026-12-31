class InferenceScorer:

    def __init__(self):
        pass

    # --------------------------------
    # MULTI-HOP INFERENCE SCORING
    # --------------------------------

    def calculate_inference_score(
        self,
        inference,
        knowledge_base,
        contradictions=None
    ):

        facts = knowledge_base.get("facts", [])

        supporting_ids = inference.get(
            "supporting_fact_ids", []
        )

        supporting_facts = [
            fact for fact in facts
            if fact["fact_id"] in supporting_ids
        ]

        if not supporting_facts:
            return {
                "risk_score": 0,
                "risk_level": "LOW",
                "reason": "No supporting evidence found."
            }

        # 1. Evidence confidence
        evidence_confidence = sum(
            fact.get("confidence", 0.5)
            for fact in supporting_facts
        ) / len(supporting_facts)

        # 2. Disclosure diversity
        source_ids = {
            fact["source_id"]
            for fact in supporting_facts
        }

        disclosure_count = len(source_ids)

        disclosure_strength = min(
            disclosure_count / 3, 1
        )

        # 3. Inference chain strength
        chain_length = len(supporting_facts)

        chain_strength = min(
            chain_length / 3, 1
        )

        # 4. Base risk score
        risk_score = (
            evidence_confidence * 40
            + disclosure_strength * 30
            + chain_strength * 30
        )

        # 5. Contradiction penalty
        contradiction_penalty = 0

        if contradictions:

            supporting_id_set = set(supporting_ids)

            for contradiction in contradictions.get(
                "contradictions", []
            ):

                conflicting_ids = {
                    item["fact_id"]
                    for item in contradiction.get(
                        "conflicting_values", []
                    )
                }

                if supporting_id_set.intersection(
                    conflicting_ids
                ):
                    contradiction_penalty += 15

        contradiction_penalty = min(
            contradiction_penalty, 30
        )

        risk_score = max(
            0,
            min(100, risk_score - contradiction_penalty)
        )

        risk_score = round(risk_score, 2)

        # 6. Risk classification
        if risk_score >= 85:
            risk_level = "CRITICAL"

        elif risk_score >= 60:
            risk_level = "HIGH"

        elif risk_score >= 30:
            risk_level = "MEDIUM"

        else:
            risk_level = "LOW"

        return {
            "inference_id": inference.get("inference_id"),
            "inferred_information": inference.get(
                "inferred_information"
            ),
            "risk_score": risk_score,
            "risk_level": risk_level,
            "evidence_confidence": round(
                evidence_confidence, 2
            ),
            "supporting_disclosure_count": disclosure_count,
            "chain_length": chain_length,
            "supporting_fact_ids": supporting_ids,
            "contradiction_penalty": contradiction_penalty
        }

    # --------------------------------
    # SECRET RECONSTRUCTION SCORING
    # --------------------------------

    def calculate_score(
        self,
        reconstruction_result,
        knowledge_base
    ):

        matched_fact_ids = reconstruction_result.get(
            "matched_fact_ids", []
        )

        missing_facts = reconstruction_result.get(
            "missing_facts", []
        )

        facts = knowledge_base.get("facts", [])

        total_required = (
            len(matched_fact_ids) + len(missing_facts)
        )

        if total_required == 0:
            return {
                "risk_score": 0,
                "risk_level": "LOW",
                "reason": "No evidence available."
            }

        evidence_coverage = (
            len(matched_fact_ids) / total_required
        )

        matched_facts = [
            fact for fact in facts
            if fact["fact_id"] in matched_fact_ids
        ]

        evidence_confidence = (
            sum(
                fact.get("confidence", 0.5)
                for fact in matched_facts
            ) / len(matched_facts)
            if matched_facts else 0
        )

        source_ids = {
            fact["source_id"]
            for fact in matched_facts
        }

        disclosure_count = len(source_ids)

        disclosure_strength = min(
            disclosure_count / 3, 1
        )

        risk_score = (
            evidence_coverage * 50
            + evidence_confidence * 30
            + disclosure_strength * 20
        )

        risk_score = round(risk_score, 2)

        if risk_score >= 85:
            risk_level = "CRITICAL"

        elif risk_score >= 60:
            risk_level = "HIGH"

        elif risk_score >= 30:
            risk_level = "MEDIUM"

        else:
            risk_level = "LOW"

        return {
            "secret_id": reconstruction_result["secret_id"],
            "is_reconstructed": reconstruction_result[
                "is_reconstructed"
            ],
            "risk_score": risk_score,
            "risk_level": risk_level,
            "evidence_coverage": round(
                evidence_coverage, 2
            ),
            "evidence_confidence": round(
                evidence_confidence, 2
            ),
            "supporting_disclosure_count": disclosure_count,
            "supporting_fact_ids": matched_fact_ids,
            "missing_facts": missing_facts
        }