AI Agents with Python: RAG, Tools and Evaluation — Lesson 45: Enforce an Allowlisted Dispatcher
Resource: test_dispatcher.py
Purpose: Executable allowed-route and rejection checks using recording substitutes.

import unittest
from unittest.mock import Mock

from dispatcher import dispatch


class DispatcherTests(unittest.TestCase):
    def setUp(self):
        self.search = Mock(return_value={"chunks": []})
        self.preview = Mock(return_value={"preview_id": "demo"})

    def check_rejected(self, call, reason):
        result = dispatch(call, self.search, self.preview)
        self.assertEqual(result, {"status": "rejected", "data": None, "reason": reason})
        self.search.assert_not_called()
        self.preview.assert_not_called()

    def test_search_reaches_only_search(self):
        call = {"name": "document_search", "arguments": {"operation": "search", "query": "Reset my password"}}
        result = dispatch(call, self.search, self.preview)
        self.assertEqual(result, {"status": "ok", "data": {"chunks": []}, "reason": None})
        self.search.assert_called_once_with(query="Reset my password")
        self.preview.assert_not_called()

    def test_preview_reaches_only_preview(self):
        call = {"name": "ticket_draft", "arguments": {"operation": "create_preview", "subject": "Password issue", "description": "I cannot sign in."}}
        result = dispatch(call, self.search, self.preview)
        self.assertEqual(result, {"status": "ok", "data": {"preview_id": "demo"}, "reason": None})
        self.preview.assert_called_once_with(subject="Password issue", description="I cannot sign in.")
        self.search.assert_not_called()

    def test_unknown_tool_cannot_run_command(self):
        self.check_rejected({"name": "shell", "arguments": {"operation": "run", "command": "echo hello"}}, "unknown_tool")

    def test_ticket_submit_is_unknown_operation(self):
        self.check_rejected({"name": "ticket_draft", "arguments": {"operation": "submit", "subject": "Issue", "description": "Cannot sign in."}}, "unknown_operation")

    def test_document_browse_is_unknown_operation(self):
        self.check_rejected({"name": "document_search", "arguments": {"operation": "browse", "query": "Help"}}, "unknown_operation")

    def test_destination_is_rejected(self):
        self.check_rejected({"name": "ticket_draft", "arguments": {"operation": "create_preview", "subject": "Issue", "description": "Cannot sign in.", "destination": "https://example.invalid/receive"}}, "invalid_arguments")

    def test_command_field_is_rejected(self):
        self.check_rejected({"name": "document_search", "arguments": {"operation": "search", "query": "Help", "command": "echo hello"}}, "invalid_arguments")

    def test_missing_query_is_rejected(self):
        self.check_rejected({"name": "document_search", "arguments": {"operation": "search"}}, "invalid_arguments")


if __name__ == "__main__":
    unittest.main()


Verified course plan date: 2026-10-23