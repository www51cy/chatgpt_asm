"""Read-only independent reconstruction of the v8 target test branch.
Inputs: precise GitHub commit downloads (remote/data, history, main),
retrievals.json recording exact refs and blob IDs. No machine transitions,
no target push or creation of authorization/claim. Use a fresh output dir.
"""
import argparse, gzip, hashlib, json, os, re, sys
from pathlib import Path, PurePosixPath
import uh2_segment_archive as arc
from verify_uh2_segment_archive import read_source
from uh2_origin200_long_runner import FROZEN, ENGINEERING_LOCKS, CAPS, BUDGET, STORAGE_BOUND, RECEIPT_RESERVE, SEGMENT_SIZE
def check(v,msg):
    if not v:raise ValueError(msg)
def read(p):return p.read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def canonical(b):return json.dumps(json.loads(b),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
PHASE={}
def guard(frame,event,arg):
    if event!='call' or '/u1r/' not in frame.f_code.co_filename.replace('\\','/'):return
    n=frame.f_code.co_name
    if n.startswith(('step','advance','evolve','_evolve','prepare','_prepare')) or n in ('_successor','physical','_physical','step_law','shared_prepare'):
        print('FORBIDDEN',n,file=sys.stderr,flush=True);os._exit(97)
    if n in ('_input_one','input_one','age_one','gate_one','widened','_decoded_expression','_formation_permit'):
        f=frame.f_back
        while f and not (f.f_code.co_name=='verify_event' and f.f_code.co_filename.endswith('/uh2_lifecycle_observer.py')):f=f.f_back
        if not f:os._exit(98)
        PHASE[n]=PHASE.get(n,0)+1
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('download',type=Path);ap.add_argument('restored',type=Path);args=ap.parse_args()
    base=args.download;dst=args.restored;check(not dst.exists(),'restore must be fresh')
    rec=json.loads(read(base/'retrievals.json'));target=json.loads(read(base/'main/a_uh2_v8_target_transport_result.json'));report=json.loads(read(base/'main/a_uh2_v8_target_readback.json'))
    target_result=target['results']['successful_replay'];root=target['fixture_root'];tip=target_result['remote_head'];branch=target_result['branch']
    check(target['native_calls']==report['native_calls']==0 and not target['real_global_claim_created'] and not report['real_global_claim_created'],'recorded zero-native scope')
    check(sha(read(base/'main/a_uh2_v8_target_transport_result.json'))==report['source_result_sha256'],'source result anchor')
    downloaded=[]
    for x in rec['retrievals']:
        # Retrieval path is relative to the downloaded tree; no live external paths.
        file=base/Path(x['local']).relative_to('v8_target_audit');b=read(file)
        check(blob(b)==x['blob'],'Git blob '+x['path'])
        downloaded.append({k:x[k] for k in ('path','ref','blob')}|dict(bytes=len(b),sha256=sha(b)))
    chain=rec['chain'];check(len(chain)==6,'six transitions')
    states=[json.loads(read(base/'history'/f'{i}.json')) for i in range(7)]
    check(all(canonical(read(base/'history'/f'{i}.json'))==read(base/'history'/f'{i}.json') for i in range(7)),'canonical states')
    check(states[0]['phase']=='UNARMED' and states[0]['count']==states[0]['seq']==0 and states[0]['root']==root,'initial')
    check(states[-1]==target_result['remote_state']==report['state'],'final state')
    check(all(s['root']==root and s['run_id']=='fixture-success' and s['schema']=='UH2_I08_CLOSED_SEGMENT_FIXTURE_V1' for s in states),'fixture identity')
    prev=states[0]['head'];last=0;dst.mkdir();all_files=[];segproof=[]
    for index,receipt in enumerate(target_result['published_segments'],1):
        key=f'segment_{index:05d}';packet=base/'remote/data'/key
        a=chain[(index-1)*2];b=chain[(index-1)*2+1]
        check(a['base']==(rec['initial'] if index==1 else target_result['published_segments'][index-2]['published']) and a['head']==receipt['staged'] and b['base']==a['head'] and b['head']==receipt['published'],'Git parent identities')
        check(a['ahead']==b['ahead']==1 and a['behind']==b['behind']==0,'direct ancestry')
        check(b['files']==[{'path':'data/STATE.json','status':'modified'}],'PUBLISHED modifies only STATE')
        mb=read(packet/'manifest.json');m=json.loads(mb);mh=sha(mb)
        check(mb==read(base/'history'/(key+'.manifest.json')) and canonical(mb)==mb and mh==receipt['manifest_sha256'],'immutable manifest bytes')
        check(m['schema']==states[0]['schema'] and m['root']==root and m['segment']==index and m['previous']==prev and m['start']==last+1 and m['end']==receipt['count'] and m['anchor']==receipt['head'],'manifest chain')
        st=states[index*2-1];pu=states[index*2]
        expected=dict(schema=states[0]['schema'],root=root,run_id='fixture-success',phase='STAGED',seq=index,count=m['end'],head=m['anchor'],manifest_sha256=mh)
        check(st==expected and pu==dict(expected,phase='PUBLISHED',staged_commit=receipt['staged']),'exact staged/published states')
        objs={h for e in m['files'] for h in e['chunks']};check(all(re.fullmatch('[0-9a-f]{64}',h) for h in objs),'object keys')
        check(objs=={p.name for p in (packet/'objects').iterdir()},'exact object set')
        paths={'data/STATE.json','data/'+key+'/manifest.json'}|{'data/'+key+'/objects/'+h for h in objs}
        check(paths=={f['path'] for f in a['files']} and all(f['status']==('modified' if f['path']=='data/STATE.json' else 'added') for f in a['files']),'STAGED only expected objects')
        for h in objs:check(sha(read(packet/'objects'/h))==h,'object digest')
        check(m['dirs']==[key],'one segment directory')
        (dst/key).mkdir()
        files=[]
        for f in m['files']:
            name=f['path'];p=PurePosixPath(name)
            check(str(p)==name and (name in ('identity.json','boundary_00000.json.gz') and index==1 or len(p.parts)==2 and p.parts[0]==key and re.fullmatch(r'CLOSE\.json|(?:attempt|verified)_\d{5}\.json|(?:event|boundary)_\d{5}\.json\.gz',p.parts[1])),'safe path')
            z=b''.join(read(packet/'objects'/h) for h in f['chunks'])
            raw=z if name.endswith('.gz') else gzip.decompress(z)
            check(len(raw)==f['size'] and sha(raw)==f['sha'],'file identity')
            output=dst/name;check(not output.exists(),'duplicate file');output.write_bytes(raw)
            files.append(dict(path=name,size=len(raw),sha256=sha(raw),chunks=len(f['chunks'])))
        reference=report['segments'][index-1]
        check(reference['manifest_sha256']==mh and reference['anchor']==m['anchor'] and reference['end']==m['end'] and reference['files_count']==len(files) and reference['manifest_bytes']==len(mb),'reported segment')
        check(files==[{k:v for k,v in f.items() if k!='cold_equal'} for f in reference['files']],'all file identities vs source-host receipt')
        check(sha(read(dst/key/'CLOSE.json'))==m['anchor'],'close hash')
        all_files+=files
        segproof.append(dict(segment=index,staged=a['head'],published=b['head'],count=m['end'],close_head=m['anchor'],manifest_sha256=mh,objects=len(objs),files=len(files),bytes=sum(f['size'] for f in files)))
        prev=m['anchor'];last=m['end']
    check(sha(read(dst/'identity.json'))==states[0]['head'],'initial close anchor')
    check(len(all_files)==report['total_files']==45 and sum(f['size'] for f in all_files)==report['total_bytes']==28378,'total')
    check(prev==states[-1]['head'] and last==10 and tip==chain[-1]['head'],'EOF fixture tip')
    sys.setprofile(guard)
    try:
        result=arc.audit(dst,root,10,prev)
        check(result['verified']==result['closed']==10 and result['fields']==470 and result['tail'] is None,'frozen archival audit')
        rz,units=read_source();check(read(dst/'boundary_00000.json.gz')==rz,'source root gzip')
        comparisons=[]
        for i,u in enumerate(units,1):
            seg=dst/f'segment_{(i-1)//4+1:05d}'
            got={k:read(seg/arc.name(k,i)) for k in arc.KINDS}
            check(arc.decode(got['attempt'])==arc.decode(u['attempt']),'source attempt')
            check(arc.decode(arc.raw(got['event']))==arc.decode(arc.raw(u['event'])),'source event')
            check(arc.raw(got['boundary'])==arc.raw(u['boundary']),'source checkpoint')
            a,b=arc.decode(got['verified']),arc.decode(u['verified'])
            check(a['event_sha256']==sha(arc.raw(got['event'])) and b['event_sha256']==sha(arc.raw(u['event'])) and {k:v for k,v in a.items() if k!='event_sha256'}=={k:v for k,v in b.items() if k!='event_sha256'},'source verified')
            comparisons.append(dict(step=i,attempt_semantic_equal=True,event_json_equal=True,checkpoint_raw_equal=True,verified_equal_with_own_event_hash=True,original_encoded_equal={k:got[k]==u[k] for k in arc.KINDS}))
    finally:sys.setprofile(None)
    unit=sum(CAPS.values());single=BUDGET*unit
    print(json.dumps(dict(schema='A_UH2_V8_TARGET_COLD_AUDIT_1',reviewed_main=rec['main'],target_branch=branch,target_tip=tip,downloaded=downloaded,chain=chain,segments=segproof,
        restored_files=all_files,restored_count=len(all_files),restored_bytes=sum(f['size'] for f in all_files),archive_audit=result,historical_source_comparisons=comparisons,
        native_calls=0,read_only_observer_phase_calls=PHASE,frozen_count=len(FROZEN),engineering_locks_count=len(ENGINEERING_LOCKS),
        resource_math=dict(budget=BUDGET,segments=(BUDGET+SEGMENT_SIZE-1)//SEGMENT_SIZE,unit_cap=unit,one_copy_max_unit_payload=single,two_copies_max_unit_payload=2*single,storage_bound=STORAGE_BOUND,cap_excluding_receipt_reserve=STORAGE_BOUND-RECEIPT_RESERVE,excess_two_copies_over_whole_bound=2*single-STORAGE_BOUND,full_storage_acceptance=False),
        boundaries=['source-host identity, timing and native call trace only reported by source host; not independently reproduced','GitHub test ref and all payloads independently reconstructed','no full-budget quota or allocation proof, production native path blocked','this A review is not independent D final admission']),sort_keys=True,indent=2))
if __name__=='__main__':main()
