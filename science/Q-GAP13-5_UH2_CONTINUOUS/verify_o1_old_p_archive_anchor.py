#!/usr/bin/env python3
"""D opening evidence supplement only. Read fixed archive and pure source formula."""
import ast, gzip, hashlib, json, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[2]
src=ROOT/'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION/m8_candidate.py'
archive=ROOT/'science/Q-GAP13-5_UH2_CONTINUOUS/d_m8_independent_result.json.gz'
def main():
 raw=archive.read_bytes()
 assert hashlib.sha256(raw).hexdigest()=='ad6584ac2938c1ffdaa2b53129476f5fdf2551649cb8b4267bf3983b98557258'
 source=src.read_bytes()
 assert hashlib.sha256(source).hexdigest()=='7fe42daf6385034915a2b37033641b5f487115edcd0f8c4078ace8e9e6445282'
 t=ast.parse(source);ns={};exec(compile(ast.Module(body=[z for z in t.body if isinstance(z,ast.FunctionDef) and z.name=='eval_rule'],type_ignores=[]),str(src),'exec'),ns);ev=ns['eval_rule']
 chain=json.loads(gzip.decompress(raw))['nine_step_chain']
 f=next(i for i in chain[2]['events'] if i['kind']=='M8_FORM')
 P=tuple(f['new_p']);a,b=[e for e in chain[2]['events'] if e['kind']=='M8_PRODUCE']
 R=tuple(a['runtime_operand']);assert R==tuple(b['runtime_operand'])==(2,2,0)
 q=tuple((a['output_map'][i]+2*b['output_map'][i])%3 for i in range(3))
 assert q==tuple(f['payload_ysum'])==(1,1,0) and P==(1,0,2,2)
 for e,ep in zip((a,b),f['reads_effective_products']):
  assert tuple(e['output_map'])==ev(e['identity'][1],R)==tuple(ep['actual_material'])
  assert ep['actual_production_occurrence'] and ep['base']==e['base']
 rows=[]
 for s in chain[3:]:
  e=next(v for v in s['events'] if v['kind']=='M8_PRODUCE' and v['base']==24)
  F=next(v for v in s['events'] if v['kind'] in ('M8_FORM','M8_FORM_REPLACE'))
  fb=next(v for v in s['events'] if v['kind']=='M8_FEEDBACK' and v['base']==24)
  r=e['runtime_operand'];assert e['identity'][1]==list(P)
  obs=tuple(e['output_map']);assert obs==ev(P,r)==tuple(fb['expected']) and fb['actual_production_occurrence']
  hypothetical=ev((1,)+q,r)
  idx=[x['base'] for x in F['reads_effective_products']].index(24)
  assert tuple(F['reads_effective_products'][idx]['actual_material'])==obs
  rows.append({'archived_step':s['step'],'R':r,'recorded_P_output':obs,'hypothetical_q_formula_output':hypothetical,'different':obs!=hypothetical,'subsequent_formation_source_order_1based':idx+1,'weighted_product_coefficient_mod3':(idx+1)%3,'feedback_actual_occurrence':True})
 assert len(rows)==6 and all(r['different'] and r['weighted_product_coefficient_mod3']==0 for r in rows)
 print(json.dumps({'opening_head':'6e677d1c2f4957d132373541460a62a9b7061e84','native_step_calls':0,'fixed_archive_replay_steps':0,'source_blob':'65b4558367ee412b437b9eff155e55bcaafaf2e1','archive_blob':'654812b1a7514d434c7f26cab0d3c93259b09b59','old_P':P[1:],'aggregate_q':q,'formation_R':R,'actual_archived_formed_step':chain[2]['step'],'actual_later_production_feedback_count':len(rows),'q_substitution_pure_formula_mismatch_count':sum(r['different'] for r in rows),'all_later_product_formation_weights_zero':True,'records':rows,'scope':'D M8 archived engineering chain, not natural history; only same fixed R pure formula counterfactual, no downstream trajectory or causal necessity proven; no O1 result or readiness'},indent=2,sort_keys=True))
if __name__=='__main__':main()
