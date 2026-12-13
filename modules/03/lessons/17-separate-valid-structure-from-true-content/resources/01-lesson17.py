AI Agents with Python: RAG, Tools and Evaluation — Lesson 17: Separate Valid Structure from True Content
Resource: lesson17.py
Purpose: Runs a deterministic example in which a response passes Pydantic validation but contains a claim that is not supported by its cited passage.

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Claim(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1)
    source_ids: list[str] = Field(min_length=1)


class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    state: Literal["answered", "partial", "abstained"]
    claims: list[Claim] = Field(min_length=1)
    missing_information: list[str]


raw_response = r'''
{
  "state": "answered",
  "claims": [
    {
      "text": "Employees may request remote network access, and a manager must approve the request before access is granted.",
      "source_ids": ["policy-v3#remote-access"]
    },
    {
      "text": "Approved remote access is activated within two hours.",
      "source_ids": ["policy-v3#remote-access"]
    }
  ],
  "missing_information": []
}
'''


evidence = {
    "policy-v3#remote-access": (
        "Employees may request remote network access. "
        "A manager must approve the request before access is granted."
    )
}


answer = Answer.model_validate_json(raw_response)

print("SCHEMA: PASS")
print(f"STATE: {answer.state}\n")

for claim_number, claim in enumerate(answer.claims, start=1):
    print(f"CLAIM {claim_number}: {claim.text}")

    for source_id in claim.source_ids:
        passage = evidence.get(source_id, "SOURCE NOT FOUND")
        print(f"SOURCE {source_id}: {passage}")

    print()


Verified course plan date: 2026-10-23