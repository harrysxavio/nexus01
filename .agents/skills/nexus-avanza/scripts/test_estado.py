import unittest

from estado import revisar


class Estado(unittest.TestCase):
    def test_discrepancias(self):
        data = dict(sync={'state': 'running'}, correction_requests=[{'id': 1}, {'id': 2}],
                    correction_issues=[dict(issue_number=9, correction_ids=[1, 3]),
                                       dict(issue_number=8, correction_ids=[1])])
        result = revisar(data)
        self.assertEqual(result['sin_issue'], [2])
        self.assertEqual(result['sin_solicitud'], [3])
        self.assertEqual(result['varios_issues'], {1: [8, 9]})
        self.assertTrue(result['en_curso_o_sin_fin'])

    def test_agrupadas(self):
        data = dict(sync={'state': 'done', 'finished_at': '2026-12-12T00:00:00Z'},
                    correction_requests=[{'id': 1}, {'id': 2}],
                    correction_issues=[dict(issue_number=9, correction_ids=[1, 2])])
        self.assertFalse(any(v for k, v in revisar(data).items() if k != 'fin_sync'))
