"""One general agent answers every ticket and never hands off."""


def answer_everything(topic: str) -> dict:
    return {
        "topic": topic,
        "specialist": "general",
        "answer": f"general reply for {topic}",
        "handoff": None,
        "trace": ["general"],
    }
