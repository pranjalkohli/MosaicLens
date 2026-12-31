class Evaluator:

    # -----------------------------------
    # RECONSTRUCTION EVALUATION
    # -----------------------------------

    def evaluate_reconstruction(
        self,
        reconstruction_results,
        ground_truth
    ):

        tp = 0
        tn = 0
        fp = 0
        fn = 0

        for result in reconstruction_results:

            secret_id = result["secret_id"]

            if secret_id not in ground_truth:
                continue

            predicted = result["is_reconstructed"]
            actual = ground_truth[secret_id]

            if predicted and actual:
                tp += 1

            elif not predicted and not actual:
                tn += 1

            elif predicted and not actual:
                fp += 1

            elif not predicted and actual:
                fn += 1

        total = tp + tn + fp + fn

        accuracy = (
            (tp + tn) / total
            if total else 0
        )

        precision = (
            tp / (tp + fp)
            if (tp + fp) else 0
        )

        recall = (
            tp / (tp + fn)
            if (tp + fn) else 0
        )

        f1_score = (
            2 * precision * recall / (precision + recall)
            if (precision + recall) else 0
        )

        return {

            "true_positives": tp,
            "true_negatives": tn,
            "false_positives": fp,
            "false_negatives": fn,

            "accuracy": round(accuracy, 2),
            "precision": round(precision, 2),
            "recall": round(recall, 2),
            "f1_score": round(f1_score, 2)

        }

    # -----------------------------------
    # CRITICAL DISCLOSURE EVALUATION
    # -----------------------------------

    def evaluate_critical_disclosures(
        self,
        detected_disclosures,
        ground_truth
    ):

        detected_map = {
            item["secret_id"]: item["critical_disclosure_id"]
            for item in detected_disclosures
        }

        correct = 0
        incorrect = 0
        missed = 0

        for secret_id, expected_disclosure in ground_truth.items():

            detected = detected_map.get(secret_id)

            if detected is None:
                missed += 1

            elif detected == expected_disclosure:
                correct += 1

            else:
                incorrect += 1

        total = len(ground_truth)

        accuracy = (
            correct / total
            if total else 0
        )

        return {

            "correct_detections": correct,
            "incorrect_detections": incorrect,
            "missed_detections": missed,
            "accuracy": round(accuracy, 2)

        }