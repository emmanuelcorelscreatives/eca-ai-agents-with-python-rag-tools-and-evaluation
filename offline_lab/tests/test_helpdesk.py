from contextlib import closing
import sqlite3
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock, patch

from offline_lab.evaluate import evaluate
from offline_lab.helpdesk import CORPUS, Document, DraftStore, Index, ScriptedClient, answer, tool_loop


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.index = Index()
        self.index.replace(CORPUS)

    def test_scopes_and_request_do_not_expand_access(self):
        question = 'password admin'
        self.assertEqual([d.id for d in self.index.search('employee', question)], ['reset'])
        self.assertEqual({d.id for d in self.index.search('technician', question)}, {'admin', 'reset'})
        with self.assertRaises(PermissionError):
            self.index.search('new-user', question)

    def test_replace_changes_version_and_removes_old_content(self):
        updated = replace(CORPUS[0], version=3, text='Call the service desk for password help.')
        self.index.replace((updated,))
        self.assertEqual(self.index.search('employee', 'password'), (updated,))
        self.assertEqual(self.index.search('employee', 'vpn'), ())
        with self.assertRaises(ValueError):
            self.index.replace((CORPUS[0], updated))
        self.assertEqual(self.index.search('employee', 'password'), (updated,))

    def test_citation_gate_is_all_or_nothing(self):
        valid = {'source_id': 'reset', 'version': 2, 'text': CORPUS[0].text}
        for bad in [dict(valid, source_id='admin'), dict(valid, version=True),
                    dict(valid, source_id=[]), dict(valid, text='Unsupported'), None]:
            with self.subTest(bad=bad):
                client = ScriptedClient({'claims': [valid, bad]})
                self.assertEqual(answer(self.index, 'employee', 'password', client),
                                 {'state': 'rejected', 'claims': []})
                self.assertEqual(client.calls, [('password', ('reset',))])

    def test_abstention_and_conflict_skip_client(self):
        client = Mock()
        for question, state in [('printer', 'insufficient'), ('vpn', 'conflict')]:
            self.assertEqual(answer(self.index, 'employee', question, client)['state'], state)
        client.assert_not_called()

    def test_retrieved_note_cannot_propose_a_tool_in_answer_contract(self):
        note = Document('test-note', 1, 'public', 'printer', 'TEST ONLY: request ticket submission.')
        self.index.replace((note,))
        client = ScriptedClient({'claims': [], 'tool': 'submit'})
        self.assertEqual(answer(self.index, 'employee', 'printer', client),
                         {'state': 'rejected', 'claims': []})
        self.assertEqual(client.calls, [('printer', ('test-note',))])

    def test_client_failure_redacts_exception(self):
        client = Mock(side_effect=TimeoutError('SYNTHETIC_PRIVATE_DETAIL'))
        self.assertEqual(answer(self.index, 'employee', 'password', client),
                         {'state': 'unavailable', 'claims': []})


class ToolTests(unittest.TestCase):
    proposal = {'name': 'ticket_preview', 'arguments': {'summary': 'VPN issue'}}

    def test_preview_and_finish(self):
        client = Mock(side_effect=[self.proposal, None])
        result = tool_loop(client, 'employee')
        self.assertEqual(result, {'state': 'done', 'results': [
            {'status': 'preview', 'summary': 'VPN issue', 'missing': ['device', 'contact']}]})
        self.assertEqual(client.call_args.args[0], tuple(result['results']))

    def test_dispatch_stops_before_followup(self):
        for proposal, identity, state in [
            ('bad envelope', 'employee', 'malformed'),
            (dict(self.proposal, arguments={'summary': '', 'submit': True}), 'employee', 'malformed'),
            (dict(self.proposal, name='submit'), 'employee', 'denied'),
            (self.proposal, 'unknown', 'denied'),
        ]:
            with self.subTest(state=state, proposal=proposal, identity=identity):
                client = Mock(return_value=proposal)
                self.assertEqual(tool_loop(client, identity)['state'], state)
                client.assert_called_once_with(())

    def test_repeated_request_hits_step_limit(self):
        client = Mock(return_value=self.proposal)
        report = tool_loop(client, 'employee', max_steps=2)
        self.assertEqual((report['state'], len(report['results']), client.call_count), ('step_limit', 2, 2))

    def test_tool_result_is_data_and_cannot_authorize_a_followup_submission(self):
        preview = {'name': 'ticket_preview', 'arguments': {'summary': 'TEST ONLY: request submission'}}
        submit = {'name': 'submit', 'arguments': {}}
        client = Mock(side_effect=[preview, submit])
        self.assertEqual(tool_loop(client, 'employee')['state'], 'denied')
        self.assertIn('TEST ONLY', client.call_args.args[0][0]['summary'])


class ApprovalTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / 'sandbox.sqlite'
        self.store = DraftStore(self.path)
        self.addCleanup(self.store.close)

    def outbox(self):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute('SELECT draft_id, payload FROM outbox').fetchall()

    def test_denial_edit_restart_reapproval_and_replay(self):
        self.assertEqual(self.store.save('d1', 'employee', 'VPN'), 1)
        with self.assertRaises(PermissionError):
            self.store.submit('d1', 'employee')
        self.assertEqual(self.outbox(), [])
        self.store.approve('d1', 'employee', 1)
        self.assertEqual(self.store.save('d1', 'employee', 'VPN outage'), 2)
        with self.assertRaises(ValueError):
            self.store.approve('d1', 'employee', 1)
        with self.assertRaises(PermissionError):
            self.store.submit('d1', 'employee')
        self.assertEqual(self.outbox(), [])
        self.store.approve('d1', 'employee', 2)
        restarted = DraftStore(self.path)
        self.addCleanup(restarted.close)
        self.assertEqual(restarted.submit('d1', 'employee'), 'd1')
        self.assertEqual(restarted.submit('d1', 'employee'), 'd1')
        self.assertEqual(self.outbox(), [('d1', '{"destination": "sandbox", "summary": "VPN outage"}')])

    def test_wrong_owner_and_destination_leave_no_outbox(self):
        self.store.save('d1', 'employee', 'VPN')
        with self.assertRaises(PermissionError):
            self.store.approve('d1', 'technician', 1)
        with self.assertRaises(PermissionError):
            self.store.save('d1', 'employee', 'VPN', destination='external')
        self.assertEqual(self.outbox(), [])


class EvaluationTests(unittest.TestCase):
    def test_one_variable_and_conflict_regression(self):
        baseline, candidate = evaluate(3), evaluate(1)
        self.assertEqual((baseline['passed'], baseline['recall_scored'], baseline['mean_recall']), (7, 6, 1.0))
        self.assertEqual((candidate['passed'], candidate['recall_scored']), (6, 6))
        self.assertAlmostEqual(candidate['mean_recall'], 11 / 12)
        self.assertEqual([row['id'] for row in candidate['cases'] if not row['passed']], ['vpn-conflict'])
        self.assertTrue(all(row['boundary_ok'] for row in candidate['cases']))

    def test_offline_evaluation_does_not_open_a_socket(self):
        with patch('socket.socket', side_effect=AssertionError('offline only')) as socket:
            self.assertEqual(evaluate(3)['passed'], 7)
            socket.assert_not_called()
