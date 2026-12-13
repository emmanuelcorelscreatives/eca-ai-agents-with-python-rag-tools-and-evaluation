"""Regression checks for the existing lesson, not a copied implementation."""
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock

PATH = next((Path(__file__).resolve().parents[2] / 'modules/08/lessons').glob(
    '48-*/practice/controlled_loop.py'))
SPEC = importlib.util.spec_from_file_location('lesson48_controlled_loop', PATH)
LESSON = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = LESSON
SPEC.loader.exec_module(LESSON)


class Lesson48RegressionTests(unittest.TestCase):
    def test_direct_dispatch_malformed_arguments_do_not_raise(self):
        for value in [None, [], 42, 'not-an-object']:
            for name in ['document_search', 'ticket_draft']:
                with self.subTest(value=value, name=name):
                    self.assertEqual(LESSON.dispatch(LESSON.Call(name, value), 'employee'),
                                     LESSON.ToolResult('malformed'))
        self.assertEqual(LESSON.dispatch(None, 'employee'), LESSON.ToolResult('malformed'))

    def test_existing_lesson_valid_loop_and_denial(self):
        call = LESSON.Call('document_search', {'doc_id': 'policy-public'})
        model = Mock(side_effect=[call, None])
        self.assertEqual(LESSON.run(model, LESSON.dispatch, 'employee'),
                         LESSON.RunResult('completed', (LESSON.ToolResult(
                             'ok', 'Use published reset steps.'),), 'done'))
        self.assertEqual(LESSON.dispatch(call, 'unknown'), LESSON.ToolResult('denied'))
