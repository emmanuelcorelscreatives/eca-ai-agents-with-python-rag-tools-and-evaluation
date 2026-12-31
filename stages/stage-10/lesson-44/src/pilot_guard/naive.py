"""Unprotected burst: every request reaches the agent, with no runtime limits."""

from pilot_guard.agent import answer

QUESTION = "Can I get a refund after 45 days?"

for index in range(1, 5):
    print(f"REQUEST {index}: STATUS 200 ANSWER {answer(QUESTION)}")
print("RATE LIMIT: none")
print("CIRCUIT BREAKER: none")
print("FALLBACK: none")
