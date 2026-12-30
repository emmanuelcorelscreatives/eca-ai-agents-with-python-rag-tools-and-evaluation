"""Deterministic local judge for DeepEval faithfulness and answer relevancy.

DeepEval asks a judge model to extract truths, claims, and statements, then
to verdict each claim or statement. This judge does that locally, so the
pytest suite stays offline and repeatable.
"""

from __future__ import annotations

import ast
import json
import re

from deepeval.models.base_model import DeepEvalBaseLLM

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "to", "of", "in",
    "on", "for", "and", "or", "at", "by", "with", "from", "what", "which",
    "who", "how", "does", "do", "did", "can", "within", "available",
}


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [part.strip() for part in parts if part.strip()]


def stem(word: str) -> str:
    if len(word) > 4 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def content_words(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {stem(word) for word in words if word not in STOPWORDS}


def numbers(text: str) -> set[str]:
    return set(re.findall(r"\d+", text))


def section_after(prompt: str, marker: str) -> str:
    if marker not in prompt:
        return ""
    tail = prompt.rsplit(marker, 1)[1]
    if "\nJSON:" in tail:
        tail = tail.split("\nJSON:", 1)[0]
    return tail.strip()


def parse_list(block: str) -> list[str]:
    block = block.strip()
    if block.startswith("["):
        try:
            value = ast.literal_eval(block)
        except (SyntaxError, ValueError):
            value = None
        if isinstance(value, list):
            return [str(item) for item in value]
    return split_sentences(block)


def faithfulness_verdict(claim: str, context: str) -> dict[str, str]:
    claim_numbers = numbers(claim)
    context_numbers = numbers(context)
    shared = content_words(claim) & content_words(context)
    if claim_numbers and context_numbers and claim_numbers.isdisjoint(context_numbers) and shared:
        return {
            "verdict": "no",
            "reason": f"The claim says {', '.join(sorted(claim_numbers))}, but the retrieval context says {', '.join(sorted(context_numbers))}.",
        }
    claim_words = content_words(claim)
    if claim_words and claim_words <= content_words(context):
        return {"verdict": "yes"}
    if shared:
        return {
            "verdict": "borderline",
            "reason": "The claim overlaps the retrieval context, but it is not fully supported.",
        }
    return {
        "verdict": "no",
        "reason": "The claim is not supported by the retrieval context.",
    }


def relevancy_verdict(statement: str, question: str) -> dict[str, str]:
    if content_words(statement) & content_words(question):
        return {"verdict": "yes"}
    return {
        "verdict": "no",
        "reason": "The statement does not address the question.",
    }


class LocalJudge(DeepEvalBaseLLM):
    """Offline judge. It reads the prompt DeepEval built and returns schema JSON."""

    def load_model(self):
        return self

    def get_model_name(self) -> str:
        return "local-deterministic-judge"

    def generate(self, prompt: str, schema=None, **kwargs) -> str:
        name = getattr(schema, "__name__", "")
        if name == "Truths":
            text = section_after(prompt, "Text:")
            return json.dumps({"truths": split_sentences(text)})
        if name == "Claims":
            text = section_after(prompt, "AI Output:")
            return json.dumps({"claims": split_sentences(text)})
        if name == "Statements":
            text = section_after(prompt, "Text:")
            return json.dumps({"statements": split_sentences(text)})
        if name == "Verdicts" and "Retrieval Contexts:" in prompt:
            context = section_after(prompt, "Retrieval Contexts:").split("Claims:", 1)[0].strip()
            claims = parse_list(section_after(prompt, "Claims:"))
            return json.dumps({"verdicts": [faithfulness_verdict(claim, context) for claim in claims]})
        if name == "Verdicts":
            question = section_after(prompt, "Input:").split("Statements:", 1)[0].strip()
            statements = parse_list(section_after(prompt, "Statements:"))
            return json.dumps({"verdicts": [relevancy_verdict(item, question) for item in statements]})
        if name == "FaithfulnessScoreReason":
            return json.dumps({"reason": "The faithfulness score follows the claim verdicts against the retrieval context."})
        if name == "AnswerRelevancyScoreReason":
            return json.dumps({"reason": "The answer relevancy score follows how many statements address the question."})
        return json.dumps({"reason": "local judge"})

    async def a_generate(self, prompt: str, schema=None, **kwargs) -> str:
        return self.generate(prompt, schema=schema, **kwargs)
