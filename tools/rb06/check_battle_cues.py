"""Enumerate actual reachable A20 v002 combat histories and trace art needs."""
import argparse
from collections import Counter
import json
from pathlib import Path
import types

ROOT=Path(__file__).resolve().parents[2]

def enumerate_combat(engine):
    seed=engine.initial_a20_battle_snapshot('a20_battle')
    counts=Counter(); families=Counter(); witnesses={}; failures=[]
    def walk(before,path):
        offered=engine.project_a20_battle(before)['choices']
        expected=set() if before['finished'] else {'ATTACK','EVADE','DEFEND','OBSERVE','RETREAT'} | ({'G01'} if before['reserve']>=1 else set()) | ({'HEAL'} if before['reserve']>=2 and before['tovan_condition']<100 else set())
        if set(offered)!=expected:failures.append(('offer',path))
        if before['finished']:
            counts['terminal_histories']+=1;counts['outcome:'+before['outcome']]+=1
            return
        for action in offered:
            result,after=engine.resolve_a20_battle_action(before,action)
            seq=path+[action];counts['transitions']+=1
            if action in ('G01','HEAL'):counts['power:'+action]+=1
            cue=result['body_cues']; effect=result['effect_cues']; physical=result.get('raider_action')
            expected_cost={'G01':1,'HEAL':2}.get(action,0)
            invariants=(after['reserve']==before['reserve']-expected_cost==before['reserve']-result['cost_applied'],
                        after['tovan_condition']==before['tovan_condition']+result['healing_applied']-result['damage_to_tovan'],
                        after['hilandera_condition']==before['hilandera_condition']-result['damage_to_hilandera'],
                        all(0<=after[key]<=100 for key in ('tovan_condition','hilandera_condition')),
                        0<=after['reserve']<=3,after['revision']==before['revision']+1,
                        result['campaign_write'] is False and after['campaign_write'] is False,
                        ('VFX_G01' in effect)==(action=='G01'),('VFX_HEAL' in effect)==(action=='HEAL'),
                        ('HILANDERA_ATTACK' in cue)==bool(result['enemy_attack']),
                        ('VFX_ENEMY_STRIKE' in effect)==(result['damage_to_tovan']>0))
            if not all(invariants):failures.append(('invariant',seq,[i for i,ok in enumerate(invariants) if not ok]))
            if action=='OBSERVE':counts['observe:'+str(physical)]+=1
            if 'TOVAN_COUNTER' in cue:counts['counter']+=1
            if result['enemy_attack']:
                families[result['enemy_attack']]+=1
            for key in ([f'body:{c}' for c in cue]+[f'effect:{c}' for c in effect]+([f'enemy:{result["enemy_attack"]}'] if result['enemy_attack'] else [])+[f'action:{action}:{physical}']):
                if key not in witnesses:witnesses[key]={'actions':seq,'pulse':result['pulse'],'guide':action,'physical':physical,'body_cues':cue,'effect_cues':effect,'enemy_attack':result['enemy_attack'],'damage_to_tovan':result['damage_to_tovan'],'damage_to_hilandera':result['damage_to_hilandera'],'cost':result['cost_applied']}
            # The stored legacy narrative can say the enemy lost its turn despite a confirmed attack.
            if result['enemy_attack'] and result['damage_to_tovan']==0 and result['outcome']=='continue' and 'pierde su oportunidad' in result['narrative']:
                counts['zero_damage_narrative_conflict']+=1
                witnesses.setdefault('narrative_conflict',{'actions':seq,'pulse':result['pulse'],'enemy_attack':result['enemy_attack'],'damage_to_tovan':0,'narrative':result['narrative'],'body_cues':cue})
            walk(after,seq)
    walk(seed,[])
    return {'counts':dict(counts),'enemy_families':dict(families),'witnesses':witnesses,'invariant_failures':failures}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--engine',type=Path,default=ROOT/'prototype/runemotion-m01/engine.py');args=p.parse_args()
    m=types.ModuleType('engine_probe');m.__file__=str(args.engine.resolve());exec(compile(args.engine.read_text(encoding='utf-8'),m.__file__,'exec'),m.__dict__)
    report=enumerate_combat(m);print(json.dumps(report,ensure_ascii=False,indent=2));raise SystemExit(bool(report['invariant_failures']))
if __name__=='__main__':main()
