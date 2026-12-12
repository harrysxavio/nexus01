"""RB06 A01-CONSENT-001 acceptance, against the existing RM09 reducer/Store/bridge.

Run from root: python3 -m unittest discover -s tests -p test_a01_consent_acceptance.py -v
This suite is expected to fail on PR62 baseline until RB11 integrates the gate.
No alternate resolver, real player data, private assets or network.
"""
import copy
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "prototype/runemotion-m01"
CLI = RUNTIME / "rm09_cli.py"
sys.path.insert(0, str(RUNTIME))
sys.path.insert(0, str(ROOT / "tools/nexus-studio"))
from engine import ConflictError, initial_a01_snapshot, resolve_a01_action
from rm09_bridge import RM09Bridge

FAMILIES = {"letters_consent", "letters_guarded"}
CONTEXT = {
    "maela_present": True, "ivar_present": True,
    "conversation_voluntary": True, "letter_sealed": True,
    "maela_custodian": True, "ivar_handwriting_recognition_confirmed": True,
    "ivar_not_addressee_acknowledged": True, "private_conversation_possible": True,
    "npc_context_valid": True,
}
# These are semantic bindings for the existing lab schema, not API input.
# maela_custody_decision is independent of mediation and Ivar's response.
MEMORY = {"letters_consent": "table_for_two", "letters_guarded": "closed_envelope"}
SELECTOR = {"letters_consent": "s03a", "letters_guarded": "s03b"}


class A01ConsentAcceptance(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="rb06-a01-consent-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.bridge = RM09Bridge(self.root, cli=CLI)

    def rows(self, session):
        db = self.bridge.database_for(session)
        with sqlite3.connect(db.resolve().as_uri()+"?mode=ro", uri=True) as conn:
            return (conn.execute("SELECT revision,snapshot_json FROM lab_states "
                                 "WHERE namespace='a01'").fetchall(),
                    conn.execute("SELECT event_id,revision,request_json,result_json,snapshot_json "
                                 "FROM lab_events WHERE namespace='a01' ORDER BY revision").fetchall())

    def verified(self, session, response, revision):
        self.assertIn(response["status"], {"ok", "replay"}, response)
        self.assertIn("readback_ok", response["trace"])
        event = response["event"]
        self.assertIs(event["persisted"], True)
        self.assertIs(event["storage_receipt_valid"], True)
        self.assertIs(event["campaign_write"], False)
        self.assertIs(response["snapshot"]["campaign_write"], False)
        states, events = self.rows(session)
        self.assertEqual(len(states), 1)
        self.assertEqual(len(events), revision)
        self.assertEqual(states[0][0], revision)
        self.assertEqual(events[-1][1], revision)
        self.assertEqual(json.loads(states[0][1]), response["snapshot"])
        self.assertEqual(json.loads(events[-1][4]), response["snapshot"])
        stored = json.loads(events[-1][3])
        for key, value in stored.items():
            if key not in {"persisted", "storage_receipt_valid"}:
                self.assertEqual(event[key], value)
        return event, response["snapshot"]

    def enter(self, session, action):
        initial = self.bridge.a01_start(session)
        self.assertEqual(initial["status"], "ok")
        self.assertEqual(initial["snapshot"]["stage"], "S01")
        result = self.bridge.a01_action(session, action, 0)
        self.assertEqual(result["status"], "ok")
        _, snapshot = self.verified(session, result, 1)
        self.assertEqual(snapshot["scene_id"], "A01.S02")
        for key, value in CONTEXT.items():
            self.assertIs(snapshot["consent_context"][key], value, key)
        self.assertFalse(FAMILIES.intersection(snapshot["facts"]))
        self.assertEqual(self.bridge.a01_resume(session)["snapshot"], snapshot)
        return snapshot

    def family(self, session, response, family):
        event, state = self.verified(session, response, 2)
        self.assertEqual(state["stage"], "END")
        self.assertIs(state["finished"], False)
        self.assertEqual(state["decision"], family)
        self.assertEqual(state["facts"].count(family), 1)
        self.assertEqual(FAMILIES.intersection(state["facts"]), {family})
        self.assertNotIn("A01_seen", state["facts"])
        self.assertEqual(state["memory"], MEMORY[family])
        self.assertEqual(event["output_selector"], SELECTOR[family])
        self.assertIs(event["npc_consent_inferred"], False)
        proof = event["consent_evidence"]
        if family == "letters_consent":
            for key, value in {
                "actual_raider_action": "mediate",
                "maela_mediation_decision": "accepted",
                "sealed_turn_confirmed": True,
                "reverse_addressee": "Maela",
                "maela_private_share_decision": "accepted",
                "maela_invitation_confirmed": True,
                "ivar_invitation_decision": "accepted",
            }.items():
                self.assertEqual(proof[key], value, key)
        else:
            self.assertEqual(proof["maela_custody_decision"], "accepted")
            self.assertNotEqual(proof.get("ivar_invitation_decision"), "accepted")
            self.assertIsNot(proof.get("sealed_turn_confirmed"), True)
            self.assertIsNone(proof.get("reverse_addressee"))
            self.assertIsNot(proof.get("maela_invitation_confirmed"), True)
        # No letter content, acquisition, or fabricated reward.
        for key in ("letter_content", "letter_body", "letter_transcript", "inventory_added"):
            self.assertNotIn(key, event)
            self.assertNotIn(key, proof)
            self.assertNotIn(key, state)
        return event, state

    def close(self, session, family):
        response = self.bridge.a01_action(session, "close", 2)
        event, state = self.verified(session, response, 3)
        self.assertEqual(state["stage"], "DONE")
        self.assertIs(state["finished"], True)
        self.assertEqual(state["facts"].count("A01_seen"), 1)
        self.assertEqual(FAMILIES.intersection(state["facts"]), {family})
        self.assertEqual(state["chronicle"], [family])
        self.assertEqual(event["chronicle_entry"], family)
        self.assertEqual(state["memory"], MEMORY[family])
        before = self.rows(session)
        replay = self.bridge.a01_action(session, "close", 2)
        self.assertEqual(replay["status"], "replay")
        self.assertNotIn("resolve_start", replay["trace"])
        self.assertEqual(self.bridge.a01_resume(session)["snapshot"], state)
        self.assertEqual(self.rows(session), before)
        return state

    def test_C01_C02_same_context_all_entry_paths_and_both_endings(self):
        for i, action in enumerate(("ask_private", "examine_seal", "observe")):
            with self.subTest(entry=action):
                a, b = f"{i+1:040x}", f"{i+10:040x}"
                sa, sb = self.enter(a, action), self.enter(b, action)
                self.assertEqual(sa["consent_context"], sb["consent_context"])
                if action == "observe":
                    self.assertNotIn("letters_maela_testimony", sa["facts"])
                    self.assertNotIn("letters_lintel_seen", sa["facts"])
                for session, choice, family in ((a,"mediate","letters_consent"),
                                                (b,"guard_closed","letters_guarded")):
                    result = self.bridge.a01_action(session, choice, 1)
                    event, state = self.family(session, result, family)
                    before = self.rows(session)
                    # Fresh CLI process via bridge, exact retry before END.
                    replay = self.bridge.a01_action(session, choice, 1)
                    self.assertEqual(replay["status"], "replay")
                    self.assertNotIn("resolve_start", replay["trace"])
                    self.assertEqual(replay["event"], event)
                    self.assertEqual(self.bridge.a01_resume(session)["snapshot"], state)
                    self.assertEqual(self.rows(session), before)
                    alternate = "guard_closed" if choice == "mediate" else "mediate"
                    for revision in (1, 2):
                        conflict = self.bridge.a01_action(session, alternate, revision)
                        self.assertIn(conflict["status"], {"conflict","rejected"})
                        self.assertIsNone(conflict["event"])
                        self.assertEqual(self.rows(session), before)
                    self.close(session, family)
                    # A late old success must not roll the UI back after END.
                    latest = self.rows(session)
                    late = self.bridge.a01_action(session, choice, 1)
                    if late["status"] in {"ok","replay"}:
                        self.assertEqual(late["snapshot"]["stage"], "DONE")
                        self.assertEqual(late["snapshot"]["revision"], 3)
                    else:
                        self.assertIn(late["status"], {"conflict","rejected"})
                    self.assertEqual(self.rows(session), latest)

    def direct_s02(self):
        _, state = resolve_a01_action(initial_a01_snapshot("a01"), "observe")
        return state

    def negative(self, patch, allow_guard, missing=(), action="mediate"):
        state = self.direct_s02()
        # Only a trusted in-process test seam; never expose these values to API.
        state["consent_context"] = {**state["consent_context"], **patch}
        for key in missing:
            state["consent_context"].pop(key, None)
        before = copy.deepcopy(state)
        try:
            event, after = resolve_a01_action(state, action)
        except ConflictError:
            self.assertEqual(state, before)
            return
        self.assertEqual(state, before, "pure reducer mutated its input")
        self.assertNotIn("letters_consent", after["facts"])
        self.assertNotEqual(event.get("output_selector"), "s03a")
        self.assertNotIn("A01_seen", after["facts"])
        proof = event.get("consent_evidence", {})
        self.assertIsNot(proof.get("sealed_turn_confirmed"), True)
        self.assertIsNone(proof.get("reverse_addressee"))
        if "letters_guarded" in after["facts"]:
            self.assertTrue(allow_guard)
            self.assertEqual(proof["maela_custody_decision"], "accepted")
            self.assertEqual(event["output_selector"], "s03b")
        else:
            self.assertEqual(after["stage"], "S02")
            self.assertFalse(FAMILIES.intersection(after["facts"]))

    def test_C03_a_suggestion_does_not_guarantee_mediation(self):
        state = self.direct_s02()
        state["consent_context"]["mediation_viable"] = False
        state["consent_context"]["custody_viable"] = True
        event, after = resolve_a01_action(state, "mediate")
        self.assertEqual(event["consent_evidence"]["actual_raider_action"], "guard_closed")
        self.assertEqual(after["decision"], "letters_guarded")
        self.assertNotEqual(event["consent_evidence"].get("ivar_invitation_decision"), "accepted")

    def test_C04_ivar_veto_or_unavailability(self):
        self.negative({"ivar_invitation_decision":"rejected"}, allow_guard=True)
        self.negative({"ivar_invitation_decision":"withdrawn"}, allow_guard=True)
        # 03B passage requires Ivar present: absence cannot fabricate the scene.
        self.negative({"ivar_present":False}, allow_guard=False)

    def test_C05_maela_veto_and_unknown_context_without_custody(self):
        for patch in ({"maela_mediation_decision":"rejected"},
                      {"maela_private_share_decision":"withdrawn"},
                      {"private_conversation_possible":None},
                      {"npc_context_valid":None},
                      {"letter_sealed":False},
                      {"maela_present":False}):
            with self.subTest(patch=patch):
                self.negative({**patch,"maela_custody_decision":"rejected"}, allow_guard=False)

        # P-F02: only authored, typed decisions may enter the positive rule.
        # Missing/null and malformed values are not "pending". Do not expose
        # these test inputs to the web API or mutate real player sessions.
        for field in ("maela_mediation_decision", "maela_private_share_decision",
                      "ivar_invitation_decision"):
            for value in (None, True, False, 1, 0, "invalid", "", [], {},
                          "rejected", "withdrawn"):
                for custody in ("accepted", "rejected"):
                    with self.subTest(field=field, value=value, custody=custody):
                        self.negative({field: value, "maela_custody_decision": custody},
                                      allow_guard=(custody == "accepted"))
            for custody in ("accepted", "rejected"):
                with self.subTest(field=field, missing=True, custody=custody):
                    self.negative({"maela_custody_decision": custody},
                                  allow_guard=(custody == "accepted"), missing=(field,))
        # The custody path is also an independent decision of Maela.
        for value in (None, True, 1, "pending", "rejected", "withdrawn", [], {}):
            with self.subTest(custody=value):
                self.negative({"maela_custody_decision": value}, allow_guard=False,
                              action="guard_closed")
        self.negative({}, allow_guard=False, missing=("maela_custody_decision",),
                      action="guard_closed")

    def test_C06_acknowledgement_not_consent_and_forged_action(self):
        self.negative({"ivar_not_addressee_acknowledged":True,
                       "private_conversation_possible":False,
                       "maela_custody_decision":"rejected"}, allow_guard=False)
        session = "c"*40
        self.enter(session, "observe")
        before = self.rows(session)
        with self.assertRaises(ValueError):
            self.bridge.a01_action(session, "accepted", 1)
        self.assertEqual(self.rows(session), before)

    def test_C07_atomic_failure_restart_and_receipt_consistency(self):
        for session, choice, family in (("d"*40,"mediate","letters_consent"),
                                         ("e"*40,"guard_closed","letters_guarded")):
            with self.subTest(family=family):
                self.enter(session, "observe")
                db = self.bridge.database_for(session)
                before = self.rows(session)
                # Genuine SQLite write failure between snapshot update and event insert.
                with sqlite3.connect(db) as conn:
                    conn.execute("CREATE TRIGGER rb06_abort BEFORE INSERT ON lab_events "
                                 "WHEN NEW.revision=2 BEGIN SELECT RAISE(ABORT,'rb06 test'); END")
                failed = self.bridge.a01_action(session, choice, 1)
                self.assertIn(failed["status"], {"save_error","conflict"})
                self.assertIsNone(failed["event"])
                self.assertEqual(failed["presentation"]["boundary"], "TECH_CHECKPOINT")
                self.assertEqual(self.rows(session), before)
                with sqlite3.connect(db) as conn:
                    conn.execute("DROP TRIGGER rb06_abort")
                # Commit in a separate process; discard response as if transport lost it.
                proc = subprocess.run([sys.executable,str(CLI),"--db",str(db),"a01-act",
                                       "--event-id","a01-2","--revision","2","--action",choice],
                                      capture_output=True,text=True,timeout=20)
                self.assertEqual(proc.returncode,0,proc.stderr)
                self.assertEqual(json.loads(proc.stdout)["status"],"ok")
                resumed = self.bridge.a01_resume(session)
                self.family(session, resumed, family)
                state, history = self.rows(session)
                # Corrupt the current row only; event remains intact.
                broken = json.loads(state[0][1])
                broken["memory"] = "wrong"
                with sqlite3.connect(db) as conn:
                    conn.execute("UPDATE lab_states SET snapshot_json=? WHERE namespace='a01'",
                                 (json.dumps(broken),))
                corrupted = self.rows(session)
                for out in (self.bridge.a01_resume(session),
                            self.bridge.a01_action(session,choice,1),
                            self.bridge.a01_action(session,"close",2)):
                    self.assertIn(out["status"], {"save_error","conflict","rejected"})
                    self.assertIsNone(out["event"])
                    self.assertEqual(out["presentation"]["boundary"], "TECH_CHECKPOINT")
                self.assertEqual(self.rows(session), corrupted)

    def test_C07_result_mismatch_cannot_certify_or_close(self):
        # P-F01 residual: corrupt ONLY the stored result, not the request hash
        # or the two matching snapshots. Use the real Store through CLI/bridge.
        # Each operation gets an independent temporary session.
        i = 200
        for choice, family, other, memory, selector in (
                ("mediate", "letters_consent", "letters_guarded",
                 "closed_envelope", "s03b"),
                ("guard_closed", "letters_guarded", "letters_consent",
                 "table_for_two", "s03a")):
            for corruption in ("family", "decision_evidence"):
                for operation in ("resume", "init", "replay", "close"):
                    i += 1
                    session = f"{i:040x}"
                    with self.subTest(family=family, corruption=corruption, operation=operation):
                        self.enter(session, "observe")
                        self.family(session, self.bridge.a01_action(session, choice, 1), family)
                        db = self.bridge.database_for(session)
                        with sqlite3.connect(db) as conn:
                            raw = conn.execute(
                                "SELECT result_json FROM lab_events WHERE namespace='a01' AND revision=2"
                            ).fetchone()[0]
                            broken = json.loads(raw)
                            if corruption == "family":
                                broken.update(fact=other, decision=other, memory=memory,
                                              output_selector=selector, text_id=selector)
                            elif family == "letters_consent":
                                broken["consent_evidence"]["ivar_invitation_decision"] = "rejected"
                            else:
                                broken["consent_evidence"]["maela_custody_decision"] = "withdrawn"
                            conn.execute(
                                "UPDATE lab_events SET result_json=? WHERE namespace='a01' AND revision=2",
                                (json.dumps(broken),))
                        before = self.rows(session)
                        if operation == "resume":
                            out = self.bridge.a01_resume(session)
                        elif operation == "init":
                            out = self.bridge.a01_start(session)
                        elif operation == "replay":
                            out = self.bridge.a01_action(session, choice, 1)
                        else:
                            out = self.bridge.a01_action(session, "close", 2)
                        self.assertEqual(self.rows(session), before,
                                         "contradictory evidence must not authorize another transition")
                        self.assertIn(out["status"], {"save_error", "conflict", "rejected"}, out)
                        self.assertIsNone(out["event"])
                        self.assertEqual(out["presentation"]["boundary"], "TECH_CHECKPOINT")
                        self.assertNotIn(out["presentation"].get("text_id"),
                                         {"s03a", "s03b", "consent", "guarded", "closing", "end"})

    def test_C07_invalid_terminal_family_cannot_close(self):
        for facts in ([],["letters_consent","letters_guarded"]):
            state = self.direct_s02()
            state.update(stage="END",scene_id="A01.END",facts=facts,decision="letters_guarded")
            with self.assertRaises(ConflictError):
                resolve_a01_action(state,"close")


if __name__ == "__main__":
    unittest.main()
