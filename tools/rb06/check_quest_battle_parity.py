"""RB06: compare every reachable five-pulse combat history with the full quest."""
import argparse
from collections import Counter
import json
from pathlib import Path
import types

ROOT=Path(__file__).resolve().parents[2]

def check_parity(engine):
    counts=Counter();failures=[];witnesses={}
    def fail(name,path,detail):
        failures.append({'check':name,'actions':path,'detail':detail})
    for fen in (False,True):
        quest=engine.initial_a20_quest_snapshot('a20_quest')
        for action in ('inspect_thread','ask_edris','enter_gallery','examine_mark',*(['respond_fen'] if fen else []),'advance_camera','engage'):
            _,quest=engine.resolve_a20_quest_action(quest,action)
        lab=engine.initial_a20_battle_snapshot('a20_battle')
        def walk(q,b,path):
            if b['finished']:
                counts['combat_terminal_histories']+=1
                counts['ending:'+str(q['ending'])]+=1
                if q['stage']=='COMBAT':fail('quest_still_combat',path,q['stage'])
                # Every permitted terminal continuation must complete without a
                # new combat action, duplicated fact or false safe-Fen claim.
                def end(s,tail):
                    choices=engine.project_a20_quest(s)['choices']
                    if s['finished']:
                        counts['closed_quest_routes']+=1
                        if choices or s['facts'].count('a20_seen')!=1 or s['campaign_write'] is not False:
                            fail('closure',path+tail,s)
                        if ('a20_fen_safe' in s['facts'])!=(s['fen_status']=='safe') or (s['fen_status']=='safe' and (not fen or 'rescue_fen' not in tail)):
                            fail('fen_proof',path+tail,s['facts'])
                        witnesses.setdefault(f"{fen}:{s['ending']}:{s['fen_status']}",path+tail)
                        return
                    if not choices or len(tail)>4:fail('stuck_ending',path+tail,s['stage']);return
                    for a in choices:
                        r,after=engine.resolve_a20_quest_action(s,a)
                        if r.get('battle_event') is not None or r['facts_added']!=[f for f in after['facts'] if f not in s['facts']]:
                            fail('ending_delta',path+tail+[a],r)
                        if any(after[k]!=s[k] for k in ('reserve','tovan_condition','hilandera_condition')):
                            fail('ending_changes_condition',path+tail+[a],after)
                        counts['ending_transitions']+=1;end(after,tail+[a])
                end(q,[]);return
            qc=engine.project_a20_quest(q)['choices'];bc=engine.project_a20_battle(b)['choices']
            if qc!=bc:fail('choices',path,[qc,bc]);return
            for action in bc:
                br,ba=engine.resolve_a20_battle_action(b,action)
                qr,qa=engine.resolve_a20_quest_action(q,action)
                seq=path+[action];counts['combat_transitions']+=1
                if qr['battle_event']!=br:fail('receipt',seq,qr['battle_event'])
                if {k:v for k,v in qa['battle'].items() if k!='namespace'}!={k:v for k,v in ba.items() if k!='namespace'}:
                    fail('embedded_state',seq,qa['battle'])
                if any(qa[k]!=ba[k] for k in ('reserve','tovan_condition','hilandera_condition')):
                    fail('condition',seq,qa)
                if qr['cost_applied']!=br['cost_applied'] or qr['damage_to_tovan']!=br['damage_to_tovan'] or qr['damage_to_hilandera']!=br['damage_to_hilandera']:
                    fail('applied_values',seq,qr)
                if qa['facts']!=q['facts'] or qr['facts_added'] or qa['campaign_write'] is not False:
                    fail('invented_progression',seq,qa['facts'])
                walk(qa,ba,seq)
        walk(quest,lab,[])
    return {'counts':dict(counts),'failures':failures,'witnesses':witnesses}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--engine',type=Path,default=ROOT/'prototype/runemotion-m01/engine.py');args=p.parse_args()
    m=types.ModuleType('engine_probe');m.__file__=str(args.engine.resolve());exec(compile(args.engine.read_text(encoding='utf-8'),m.__file__,'exec'),m.__dict__)
    report=check_parity(m);print(json.dumps(report,ensure_ascii=False,indent=2));raise SystemExit(bool(report['failures']))
if __name__=='__main__':main()
