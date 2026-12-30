class InferenceEvaluator:

    def evaluate(self, inferences, ground_truth):

        results = []

        for inference in inferences:

            inferred_text = (
                inference.get("inferred_information", "")
                .lower()
            )

            matched = all(
                keyword.lower() in inferred_text
                for keyword in ground_truth
            )

            results.append({
                "inference_id": inference.get("inference_id"),
                "matched": matched,
                "confidence": inference.get("confidence", 0.0)
            })

        total = len(results)

        correct = sum(
            1 for result in results
            if result["matched"]
        )

        accuracy = (
            round(correct / total, 2)
            if total else 0.0
        )

        return {
            "total_inferences": total,
            "correct_inferences": correct,
            "accuracy": accuracy,
            "results": results
        }