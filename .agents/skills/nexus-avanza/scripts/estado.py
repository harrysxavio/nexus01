"""Cruza solicitudes e issues sin imprimir texto de usuario ni cambiar el estado."""
import json
import sys


def revisar(data):
    pedidos = {int(row['id']) for row in data['correction_requests']}
    enlaces = {}
    for issue in data['correction_issues']:
        for item in issue['correction_ids']:
            enlaces.setdefault(int(item), set()).add(int(issue['issue_number']))
    sync = data['sync']
    return {
        'fin_sync': sync.get('finished_at'),
        'en_curso_o_sin_fin': sync.get('state') == 'running' or not sync.get('finished_at'),
        'sin_issue': sorted(pedidos - enlaces.keys()),
        'sin_solicitud': sorted(enlaces.keys() - pedidos),
        'varios_issues': {k: sorted(v) for k, v in enlaces.items() if len(v) > 1},
    }


if __name__ == '__main__':
    print(json.dumps(revisar(json.load(sys.stdin)), sort_keys=True))
