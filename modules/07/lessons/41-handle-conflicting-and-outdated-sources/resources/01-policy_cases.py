AI Agents with Python: RAG, Tools and Evaluation — Lesson 41: Handle Conflicting and Outdated Sources
Resource: policy_cases.py
Purpose: Runnable, standard-library synthetic example for comparing an explicitly superseded policy with two unresolved procedures.

from datetime import date

AS_OF = date.fromisoformat("2026-10-24")

# In this example, these records stand in for a trusted document manifest.
# The policy text itself is not allowed to assign its own authority.
SOURCES = [
    {
        "id": "EXP-1", "family": "expenses", "scope": "staff",
        "owner": "Finance Operations", "version": 1,
        "effective": "2026-01-01", "approved": True,
        "supersedes": None, "location": "docs/expense_v1.txt",
        "guidance": "Attach a receipt to every expense request."
    },
    {
        "id": "EXP-2", "family": "expenses", "scope": "staff",
        "owner": "Finance Operations", "version": 2,
        "effective": "2026-06-01", "approved": True,
        "supersedes": "EXP-1", "location": "docs/expense_v2.txt",
        "guidance": "Requests of $25 or less do not need a receipt."
    },
    {
        "id": "KEY-PORTAL", "family": "keyboard", "scope": "staff",
        "owner": "IT Operations", "version": 1,
        "effective": "2026-07-01", "approved": True,
        "supersedes": None, "location": "docs/keyboard_portal.txt",
        "guidance": "Request a replacement keyboard through the service portal."
    },
    {
        "id": "KEY-EMAIL", "family": "keyboard", "scope": "staff",
        "owner": "Workplace Support", "version": 1,
        "effective": "2026-07-01", "approved": True,
        "supersedes": None, "location": "docs/keyboard_email.txt",
        "guidance": "Request a replacement keyboard by emailing Workplace Support."
    },
]


def show_case(question, family):
    eligible = [
        source for source in SOURCES
        if source["family"] == family
        and source["scope"] == "staff"
        and source["approved"]
        and date.fromisoformat(source["effective"]) <= AS_OF
    ]

    replaced = set()
    for newer in eligible:
        for older in eligible:
            if (newer["supersedes"] == older["id"]
                    and newer["id"] != older["id"]
                    and newer["owner"] == older["owner"]
                    and newer["family"] == older["family"]
                    and newer["scope"] == older["scope"]
                    and date.fromisoformat(newer["effective"])
                    >= date.fromisoformat(older["effective"])):
                replaced.add(older["id"])

    controlling = [source for source in eligible
                   if source["id"] not in replaced]
    print(f"QUESTION: {question}")
    if len(controlling) == 1:
        chosen = controlling[0]
        print("STATE: resolved")
        print(f"ANSWER: {chosen['guidance']} [{chosen['id']}]")
        print(f"SOURCE: {chosen['location']}")
        for older in eligible:
            if older["id"] in replaced:
                print(f"SUPERSEDED: {older['id']} ({older['location']})")
        print("RULE: Explicit supersession for the same scope and owner.")
    elif len(controlling) > 1:
        print("STATE: conflicting")
        print("ANSWER: The available instructions disagree; I cannot select one route.")
        for source in controlling:
            print(f"  {source['guidance']} [{source['id']}] "
                  f"({source['owner']}; {source['location']})")
        print("RULE: No recorded precedence or supersession resolves these sources.")
        print("FOLLOW-UP: Ask the policy owners which instruction governs.")
    else:
        print("STATE: no eligible guidance")
    print()


if __name__ == "__main__":
    show_case("Does a $20 expense need a receipt?", "expenses")
    show_case("Where do I request a replacement keyboard?", "keyboard")


Verified course plan date: 2026-10-23