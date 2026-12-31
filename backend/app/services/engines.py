"""The only file that calls the AI engine and security engine."""
import logging
import os
import re
import sys
from pathlib import Path

from pydantic import ValidationError

from app.schemas import FactIn

# Their folder names contain hyphens, so add them to Python's import path
ROOT = Path(__file__).resolve().parents[3]
sys.path += [str(ROOT / "ai-engine"), str(ROOT / "security-engine")]

from fact_extraction import FactExtractor
from graph_manager import KnowledgeGraph
from inference_scoring import InferenceScorer
from outsider_simulation import OutsiderSimulator
from tavily_checker import assess_public_availability

logger = logging.getLogger(__name__)
extractor = FactExtractor()


def extract_facts(masked_prompt: str, source_id: str) -> list[FactIn]:
    result = extractor.extract_facts(masked_prompt, source_id)
    entities = {e.get("mention_id"): e for e in result.get("entities", [])}
    facts = []
    for item in result.get("facts", []):
        try:
            subject, target = entities[item["subject"]], entities[item["object"]]
            facts.append(FactIn(
                subject={"name": subject["label"], "entity_type": subject["type"]},
                predicate=item["predicate"],
                object_entity={"name": target["label"], "entity_type": target["type"]},
                confidence=item.get("confidence", 1.0),
                sensitivity=item.get("suggested_sensitivity", "internal"),
            ))
        except (KeyError, TypeError, ValidationError):
            logger.warning("Skipped a badly formed fact from the extractor")
    return facts


def _payload(fact, fact_id: str) -> dict:
    """Turn a database fact back into the format their code expects."""
    return {
        "schema_version": "1.0",
        "entities": [
            {"mention_id": "S", "type": fact.subject.entity_type, "label": fact.subject.name},
            {"mention_id": "O", "type": fact.object_entity.entity_type, "label": fact.object_entity.name},
        ],
        "facts": [{
            "fact_id": fact_id,
            "source_id": str(fact.submission_id),
            "subject": "S",
            "predicate": fact.predicate,
            "object": "O",
            "confidence": fact.confidence,
            "suggested_sensitivity": fact.sensitivity,
        }],
    }


def _is_public(inference: str) -> bool:
    # Skip when there is no key, or the text has aliases Tavily can't understand
    if not os.getenv("TAVILY_API_KEY") or re.search(r"\[[a-z]+_\d+\]", inference, re.I):
        return False
    try:
        return assess_public_availability(inference)["is_public"]
    except Exception:
        logger.warning("Public check failed; treating as not public")
        return False


def assess(facts: list) -> list[dict]:
    """Run their graph, simulator and scoring over stored facts."""
    graph, simulator = KnowledgeGraph(), OutsiderSimulator()
    for fact in facts:
        graph.ingest_extracted_data(
            _payload(fact, f"{fact.submission_id}:{fact.id}"),
            session_ref=fact.submission.session_id,
        )
        simulator.add_disclosure(_payload(fact, str(fact.id)))  # it adds the prefix itself

    inferences = InferenceScorer().score_inferences(
        simulator.simulate()["inferences"], simulator.knowledge_base
    )
    results = []
    for inference in inferences:
        public = _is_public(inference["inferred_information"])
        risk = graph.assess_inference_with_public_context(inference, {"is_public": public})
        results.append({
            "score": risk["risk_score"],
            "inference": inference["inferred_information"],
            "fact_ids": [int(i.split(":")[1]) for i in inference["supporting_fact_ids"]],
            "is_public": public,
        })
    return results
