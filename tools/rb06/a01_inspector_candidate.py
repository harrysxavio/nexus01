"""RB06 #102 executable candidate. No HTTP registration or runtime changes.

Use only a database path resolved by the authenticated existing RM09 bridge.
RB11 can move this projection inside EventStore; never accept a client path.
"""
from pathlib import Path
import sqlite3
from engine import EventStore, PersistenceError, ConflictError, initial_a01_snapshot

VOCAB = {
    'letters_maela_testimony': 'Cartas de otros inviernos',
    'letters_lintel_seen': 'Sello y dintel coinciden',
    'letters_consent': 'Mediación consentida',
    'letters_guarded': 'Custodia de la carta',
    'A01_seen': 'Aventura cerrada',
    'table_for_two': 'Una mesa para dos',
    'closed_envelope': 'El sobre cerrado',
}
KNOWLEDGE = {'letters_maela_testimony', 'letters_lintel_seen'}
UNEVALUATED = ('personality', 'gift_mastery', 'weapon_mastery', 'techniques', 'guide')


def _summary(state):
    # These are local qualitative observations, not a permanent character sheet.
    return {
        'knowledge': [VOCAB[f] for f in state['facts'] if f in KNOWLEDGE],
        'memory': VOCAB[state['memory']] if state['memory'] is not None else None,
        'chronicle': [VOCAB[f] for f in state['chronicle']],
    }


def _unconfirmed(reason):
    # Never publish partial gains from a corrupt or stale chain.
    return {'status': 'unconfirmed', 'reason': reason, 'summary': None,
            'events': [], 'dimensions': None, 'campaign_write': False}


def inspect_a01(database, *, expected_revision=None):
    """Read an already existing A01 session in one consistent SQLite snapshot."""
    if expected_revision is not None and (type(expected_revision) is not int or expected_revision < 0):
        return _unconfirmed('invalid_revision')
    try:
        # mode=ro prevents creation or writes; query_only is defense in depth.
        uri = Path(database).resolve().as_uri() + '?mode=ro'
        db = sqlite3.connect(uri, uri=True, isolation_level=None, timeout=3)
        try:
            db.row_factory = sqlite3.Row
            db.execute('PRAGMA query_only=ON')
            db.execute('BEGIN')
            row = db.execute('SELECT revision,snapshot_json FROM lab_states WHERE namespace=?', ('a01',)).fetchone()
            if row is None:
                return _unconfirmed('session_missing')
            # Do not instantiate EventStore (its constructor initializes tables).
            # Reuse the existing chain validator; no second resolver or ledger.
            validator = object.__new__(EventStore)
            state = validator._validate_lab_history(db, 'a01', row)
            initial = initial_a01_snapshot('a01')
            if (state.get('experience') != 'a01' or state.get('campaign_write') is not False
                    or type(state.get('revision')) is not int
                    or (state['revision'] == 0 and state != initial)):
                return _unconfirmed('invalid_state')
            if expected_revision is not None and expected_revision != state['revision']:
                return _unconfirmed('revision_changed')
            rows = db.execute('SELECT event_id,revision,request_json,result_json,snapshot_json FROM lab_events WHERE namespace=? ORDER BY revision', ('a01',)).fetchall()
            before, events = initial, []
            for item in rows:
                request = validator._json(item['request_json'], 'request')
                result = validator._json(item['result_json'], 'result')
                after = validator._json(item['snapshot_json'], 'snapshot')
                if result.get('campaign_write') is not False or after.get('campaign_write') is not False:
                    return _unconfirmed('campaign_boundary')
                added = [f for f in after['facts'] if f not in before['facts']]
                memory = after['memory'] if before['memory'] != after['memory'] else None
                chronicle = [f for f in after['chronicle'] if f not in before['chronicle']]
                evidence = result.get('consent_evidence') or {}
                # Do not turn a pending request or an observation into a real action.
                actual = None if result.get('pending') else evidence.get('actual_raider_action')
                events.append({'revision': item['revision'], 'event_id': item['event_id'],
                               'requested_action': request['action'], 'actual_raider_action': actual,
                               'pending': result.get('pending') is True,
                               'before': _summary(before), 'after': _summary(after),
                               'delta': {'facts': added, 'memory': memory, 'chronicle': chronicle},
                               'receipt_valid': True})
                before = after
            if before != state:
                return _unconfirmed('history_mismatch')
            summary = _summary(state)
            baseline = _summary(initial)
            dimensions = {k: {'evaluation': 'not_evaluated', 'before': None, 'after': None}
                          for k in UNEVALUATED}
            for dim, key in (('wisdom', 'knowledge'), ('bonds', 'memory'), ('legacy', 'chronicle')):
                dimensions[dim] = {'evaluation': 'qualitative_evidence_only',
                                   'before': baseline[key], 'after': summary[key]}
            db.execute('COMMIT')
            return {'status': 'verified', 'namespace': 'a01', 'revision': state['revision'],
                    'stage': state['stage'], 'campaign_write': False,
                    'summary': summary, 'events': events, 'dimensions': dimensions,
                    'scope': 'local_lab_only'}
        finally:
            db.close()
    except (sqlite3.Error, PersistenceError, ConflictError, ValueError, TypeError, KeyError, OSError):
        # No paths, raw database rows or private error messages in the response.
        return _unconfirmed('history_unverified')
