"""Supplemental zero-step §133 audit; run from the extracted archive root."""
import sys,io,contextlib,json,collections,pathlib
p=pathlib.Path('artifacts/U1_FUTURE_STATE_CLOSURE/organization_opening').resolve();sys.path.insert(0,str(p));import verify133 as v
watched={'step','_step','_instr_loop','_fetch_code'};calls=collections.Counter()
def monitor(frame,event,arg):
    if event=='call' and frame.f_code.co_name in watched and ('/asm_core/' in frame.f_code.co_filename or '/engineering/candidates/' in frame.f_code.co_filename):
        calls[frame.f_code.co_name]+=1;raise AssertionError('Unexpected machine execution: '+frame.f_code.co_filename+' '+frame.f_code.co_name)
buf=io.StringIO();sys.setprofile(monitor)
try:
    with contextlib.redirect_stdout(buf):v.main()
finally:sys.setprofile(None)
assert buf.getvalue()==(p/'evidence133.json').read_text(); assert not calls
B,G=v.load(v.OUT); A,E=v.load(v.OLD); C,F=v.load(v.f.OUT)
assert set(C)==set(range(20556,26246));assert set(G)==set(F)==set(E)|{'organization_events'}
trace=G['trace'];assert len({(x['tick'],x['uid']) for x in trace})==len(trace)
assert list(B)==list(range(26246))
for e in json.loads(buf.getvalue())['births']:
    c=[x for x in G['copy_checks'] if x['writer']==e['parent'] and x['recipient']==e['child'] and x['tick']<=e['tick']]; assert c==sorted(c,key=lambda x:x['tick']);assert len({(x['tick'],x['writer'],x['recipient'],x['ptr']) for x in c})==len(c)
print(json.dumps({'execution_calls':dict(calls),'watched':sorted(watched),'evidence_byte_equal':True,'exact_tick_domain':True,'ledger_key_set_equal':True,'unique_trace_tick_uid':True,'trace_rows':len(trace),'birth_check_rows':sum(x['checks'] for x in json.loads(buf.getvalue())['births']),'true_birth_check_rows':sum(x['verified'] for x in json.loads(buf.getvalue())['births']),'final_source_rows':308},sort_keys=True))
