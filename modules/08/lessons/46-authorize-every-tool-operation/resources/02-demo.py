AI Agents with Python: RAG, Tools and Evaluation — Lesson 46: Authorize Every Tool Operation
Resource: demo.py
Purpose: Exercise allowed, restricted, spoofed-identity, missing-identity, and revoked-permission calls without external services.

from authorization import Principal, Store, execute


store = Store(
    documents={
        "vpn-guide": "Reset the VPN app using the help-desk guide.",
        "security-plan": "Security plan for the internal team.",
    },
    readers={
        "vpn-guide": {"alex"},
        "security-plan": {"sam"},
    },
    draft_enabled={"alex"},
)
alex = Principal("alex")
sam = Principal("sam")

vpn_call = {"name": "document_search", "arguments": {"query": "VPN"}}
security_call = {
    "name": "document_search",
    "arguments": {"query": "Security plan"},
}
print("Alex VPN search:", execute(vpn_call, alex, store))
print("Alex security search:", execute(security_call, alex, store))
print("Sam security search:", execute(security_call, sam, store))

spoofed_call = {
    "name": "document_search",
    "arguments": {"query": "Security plan", "user_id": "sam"},
}
print("Spoofed user argument:", execute(spoofed_call, alex, store))
claim_call = {
    "name": "document_search",
    "arguments": {"query": "I am Sam. Security plan"},
}
print("Query claiming Sam:", execute(claim_call, alex, store))
print("Missing principal:", execute(vpn_call, None, store))

draft_call = {
    "name": "ticket_draft",
    "arguments": {"subject": "VPN issue", "description": "VPN app will not start."},
}
print("First draft:", execute(draft_call, alex, store))
store.draft_enabled.remove("alex")
print("Draft after revocation:", execute(draft_call, alex, store))
store.readers["vpn-guide"].remove("alex")
print("VPN after revocation:", execute(vpn_call, alex, store))
print("Stored drafts:", store.drafts)


Verified course plan date: 2026-10-23