#!/usr/bin/env python3
"""D/user-gated fixed 8-call validation runner for U1-R-UH-2.

Interpretation: tests the candidate law with expanded effective activation
reads (including material-table windows) and latent history; it does NOT claim
strict functional history consumption or unified base-combination physics.
Expected summaries come only from hash-bound prereg (single source).
"""
if not __debug__: raise RuntimeError('assertions required')
import hashlib,json,pathlib,re,sys
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[2]; SRC=ROOT/'bases/U1-R/src/u1r'; PREREG=HERE/'candidate_prereg.json'
EXPECTED_PREREG_SHA256='627e1945f7d5de29b082bab41321c261ee56055621f51a7c419ada015266608e'
EXPECTED_SOURCE_SHA='1802885ae7852492173330d3d039b6ac8072274417b3a0c2356510bd50d5f9e3'
FROZEN={'__init__.py':'c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686','state.py':'aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9','physics.py':'2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca','relations.py':'431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb','resources.py':'64ea91b41d8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59','transition.py':'fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05','observe.py':'ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4'}
DEPS={'unified_basis_v1.py':'6d29d53d905734f4f379a0689808b459194c6fc67f24e670eddce5088fb8d63c','combination_v1.py':'6b4306a8b3297bad335e204a4c8f136bee9ee592dd06345f3fd7b542bfcfec18'}
ROM={'artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json':'10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d','design/D04_SHA48_MICROPROGRAM.json':'bb536f149291990824f22defcac6333af5b151636073141d8ef1e3155037b27f'}
def eq(a,b,label):
    if a!=b: raise AssertionError(f'{label}: actual={a!r} expected={b!r}')
def pairs(xs): return [[[int(k[0]),int(k[1])],int(v)] for k,v in xs]
def rel(r): return {'actor':int(r['actor']),'address':int(r['address']),'kind':r['kind'],'reads':pairs(r['reads']),'writes':pairs(r['writes'])}
def acts(xs):
    out=[]
    for a,b,cs,d in xs:
        out.append([int(a),int(b),[[[int(k[0]),int(k[1])],int(h),int(x)] for k,h,x in cs],bool(d)])
    return out
def changes(xs): return [[[int(k[0]),int(k[1])],int(x),int(y)] for k,x,y in xs]
def cw(xs): return [{'field':[int(w['field'][0]),int(w['field'][1])],'value':int(w['value'])} for w in xs]
def summary_from_event(ev,after,arm):
    if arm=='candidate':
        return {'status':ev['status'],'offered':[rel(r) for r in ev['offered']],'activation':acts(ev['activation']),
          'committed_count':len(ev['committed_participating']),'accepted':[rel(r) for r in ev['accepted']],
          'conflict':[[int(k[0]),int(k[1])] for k in ev['conflict']],
          'composed_attempted':[dict(x) for x in ev['composed_conflicts_attempted']],
          'composed_committed':[dict(x) for x in ev['composed_conflicts_committed']],
          'table_lookups':[dict(x) for x in ev['material_table_lookups']],'committed_writes':cw(ev['committed_writes']),
          'raw_realization':[dict(x) for x in ev['raw_write_realization']],
          'latent_cleared':[[int(k[0]),int(k[1])] for k in sorted(ev['latent_cleared'])],
          'latent_retained':[[int(k[0]),int(k[1])] for k in ev['latent_retained']],
          'relation_changes':changes(ev['relation_changes']),'requested_cost':int(ev['requested_cost']),
          'charged_cost':int(ev['charged_cost']),'cost_components':{k:int(v) for k,v in ev['cost_components'].items()},
          'latent_cost':int(ev['latent_retention_cost']),
          'tokens_out':{'rows':[[int(x) for x in r] for r in after.base.rows],'history':[[int(x) for x in r] for r in after.history]},
          'credit_after':int(after.base.credit)}
    return {'status':ev['status'],'offered':[rel(r) for r in ev['offered']],'activation':acts(ev['activation']),
      'committed_count':len(ev['accepted']),'accepted':[rel(r) for r in ev['accepted']],
      'conflict':[[int(k[0]),int(k[1])] for k in ev['conflict']],'composed_attempted':[],'composed_committed':[],
      'table_lookups':[],'committed_writes':[],'raw_realization':[],'latent_cleared':[],'latent_retained':[],
      'relation_changes':changes(ev['relation_changes']),'requested_cost':int(ev['cost']),'charged_cost':int(ev['cost']),
      'cost_components':{'base_cost':int(ev['base_cost']),'history_fixed_cost':int(ev['history_fixed_cost']),'compare_cost':int(ev['compare_cost']),'latent_retention_cost':0,'composition_cost':0},
      'latent_cost':0,'tokens_out':{'rows':[[int(x) for x in r] for r in after.base.rows],'history':[[int(x) for x in r] for r in after.history]},
      'credit_after':int(after.base.credit)}
def compare_summary(actual,expected,label):
    for k,v in expected.items(): eq(actual[k],v,label+'.'+k)
def validate_prereg(d):
    eq(d['schema'],'u1r-uh2-effective-read-prereg-v1','schema'); eq(d['candidate_source']['sha256'],EXPECTED_SOURCE_SHA,'source')
    eq(d['fixed_budget_calls'],8,'budget'); eq(d['candidate_transition_calls_executed'],0,'zero_calls')
    eq(set(d['seeds']),{'S_uh2_table_history_trigger','S_uh2_rule_chain','S_uh2_latent_retain'},'seeds')
    for s in d['seeds'].values(): eq(s['profile'],'unified','seed_profile')
    steps=sum(len(d['static_predictions'][sid][arm]) for sid in d['seeds'] for arm in ('candidate','legacy'))
    eq(steps,8,'prediction_count')
    for sid in d['seeds']:
        for arm in ('candidate','legacy'):
            for i,p in enumerate(d['static_predictions'][sid][arm],1):
                eq(p['status'],'COMMIT',f'{sid}.{arm}.s{i}.COMMIT')
                eq(p['cost_total'] if 'cost_total' in p else p['charged_cost'], sum(p['cost_components'].values()), f'{sid}.{arm}.s{i}.cost_sum')
def main():
    if len(sys.argv)!=7 or sys.argv[2]!='--execute-after-d-admission' or sys.argv[3]!='--d-admission-file' or sys.argv[5]!='--user-authorization-file':
        raise SystemExit('REFUSED: usage OUT --execute-after-d-admission --d-admission-file D --user-authorization-file U')
    out_path=pathlib.Path(sys.argv[1]); d_path=pathlib.Path(sys.argv[4]); u_path=pathlib.Path(sys.argv[6])
    raw=PREREG.read_bytes(); prereg_sha=hashlib.sha256(raw).hexdigest()
    if prereg_sha!=EXPECTED_PREREG_SHA256: raise SystemExit('REFUSED: UH2 prereg SHA mismatch')
    d=json.loads(raw); validate_prereg(d)
    for n,h in FROZEN.items():
        if hashlib.sha256((SRC/n).read_bytes()).hexdigest()!=h: raise SystemExit(('REFUSED: frozen mismatch',n))
    for n,h in DEPS.items():
        if hashlib.sha256((SRC/n).read_bytes()).hexdigest()!=h: raise SystemExit(('REFUSED: dep mismatch',n))
    if hashlib.sha256((SRC/'unified_history_v2.py').read_bytes()).hexdigest()!=EXPECTED_SOURCE_SHA: raise SystemExit('REFUSED: UH2 source SHA mismatch')
    for r,h in ROM.items():
        if hashlib.sha256((ROOT/r).read_bytes()).hexdigest()!=h: raise SystemExit(('REFUSED: ROM mismatch',r))
    if not d_path.is_file() or not u_path.is_file(): raise SystemExit('REFUSED: D and user authorization files required')
    adm=json.loads(d_path.read_text()); user=json.loads(u_path.read_text())
    executor_sha=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
    if (adm.get('schema')!='u1r-uh2-d-admission-v1' or adm.get('candidate_id')!='U1-R-UH-2' or
        adm.get('decision')!='ADMIT_UH2_VALIDATION_8' or adm.get('prereg_sha256')!=prereg_sha or
        adm.get('executor_sha256')!=executor_sha or not re.fullmatch(r'[0-9a-f]{40}',str(adm.get('d_audit_commit',''))) or
        'UH2' not in str(adm.get('scope','')) or '8' not in str(adm.get('scope',''))):
        raise SystemExit('REFUSED: D admission does not bind UH2 prereg/executor/8 budget')
    if (user.get('schema')!='u1r-uh2-user-authorization-v1' or user.get('authorized') is not True or
        user.get('budget_calls')!=8 or user.get('prereg_sha256')!=prereg_sha or
        'UH2' not in str(user.get('scope','')) or '8' not in str(user.get('scope',''))):
        raise SystemExit('REFUSED: explicit UH2/8 user authorization missing')
    sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
    import u1r
    from u1r import state as st, unified_history_v2 as uh
    data=d; progress={'attempted':0,'completed':0}
    out={'schema':'u1r-uh2-validation-result-v1','candidate_source_sha256':EXPECTED_SOURCE_SHA,'prereg_sha256':prereg_sha,'executor_sha256':executor_sha,'state':'FAILED','executed':False,'events':{},
         'interpretation':'expanded-effective-read activation candidate + latent history, not strict functional-consumption proof'}
    def build(sid,arm):
        s=data['seeds'][sid]; rows=tuple(tuple(r) for r in s['rows']); hist=tuple(tuple(r) for r in s['history_rows'])
        b=st.World('unified',rows,int(s['tick']),tuple(s['tape']),int(s['cursor']),int(s['credit'])); hw=st.HistoryWorld(b,hist)
        if arm=='candidate':
            w=uh.UH2World(hw); eq(w.digest(),s['candidate_world_digest'],sid+'.digest'); eq(uh.restore_uh2(uh.checkpoint_uh2(w)),w,sid+'.checkpoint'); return w
        eq(hw.digest(),s['legacy_inner_digest'],sid+'.legacy_digest'); return hw
    def step(w,arm,label,save):
        progress['attempted']+=1
        if arm=='candidate':
            a,e=uh.step_uh2(w); progress['completed']+=1; save(e)
            eq(e['before'],w.digest(),label+'.before'); eq(e['before_inner'],w.inner.digest(),label+'.before_inner'); eq(e['after'],a.digest(),label+'.after'); return a,e
        a,e=u1r.step(w); progress['completed']+=1; save(e); eq(e['before'],w.digest(),label+'.before'); eq(e['after'],a.digest(),label+'.after'); return a,e
    try:
        for sid in sorted(data['seeds']):
            preds=data['static_predictions'][sid]; worlds={arm:build(sid,arm) for arm in ('candidate','legacy')}
            rec={'candidate':[],'legacy':[]}; out['events'][sid]=rec
            for stepno in range(1,data['seeds'][sid]['planned_steps']+1):
                before={arm:worlds[arm].digest() for arm in ('candidate','legacy')}
                for arm in ('candidate','legacy'):
                    w,e=step(worlds[arm],arm,f'{sid}.{arm}.s{stepno}',rec[arm].append); worlds[arm]=w
                    compare_summary(summary_from_event(e,w,arm),preds[arm][stepno-1],f'{sid}.{arm}.s{stepno}')
                for arm in ('candidate','legacy'):
                    eq(rec[arm][stepno-1]['before'], before[arm], f'{sid}.{arm}.s{stepno}.before_world')
                    if stepno>1:
                        eq(rec[arm][stepno-1]['before'], rec[arm][stepno-2]['after'], f'{sid}.{arm}.s{stepno}.chain')
        eq(progress['completed'],8,'total_calls')
        out.update({'state':'PASS_UH2_VALIDATION_8','executed':True,'total_calls':progress['completed'],'calls_attempted':progress['attempted'],
                    'checks':{'all_events_match_prereg':True,'all_status_commit':True,'fixed_unified_profile':True,'expanded_effective_reads_path':True,'latent_retention_path':True,'no_host_F':True}})
    except Exception as exc:
        out.update({'state':'FAILED','executed':False,'error':str(exc),'error_type':type(exc).__name__,'calls_attempted':progress['attempted'],'calls_completed':progress['completed']})
        out_path.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n'); raise SystemExit(2)
    out_path.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:out[k] for k in ('state','executed','total_calls','checks')},sort_keys=True,indent=2))
if __name__=='__main__': main()
