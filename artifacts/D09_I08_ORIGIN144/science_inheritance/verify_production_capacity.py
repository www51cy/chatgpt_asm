"""Finite observable production availability on a sealed natural prefix.
Uses verified D06 complete allocation/release lineage and each descendant FETCH.
Checks actual frozen ALLOC scan rule; no machine step or alteration.
"""
import argparse,collections,csv,gzip,hashlib,io,json
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--science',type=Path,required=True);p.add_argument('--acceptance',type=Path,required=True);p.add_argument('--unified',type=Path,required=True);p.add_argument('--machine',type=Path,required=True);p.add_argument('--rom',type=Path,required=True);p.add_argument('--composition',type=Path,required=True);p.add_argument('--out',type=Path,required=True);args=p.parse_args()
 a=json.loads(gzip.decompress(args.science.read_bytes()));v=json.loads(args.acceptance.read_bytes());m=json.loads(args.unified.read_bytes())
 assert a['manifest']==v['manifest'] and a['units']==v['units'] and a['rawSHA']==v['rawSHA']
 assert H(args.machine.read_bytes())=='c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7'
 for f in (args.rom,args.composition):assert H(f.read_bytes())==m['candidate_files_sha256'][f.name]
 rom=args.rom.read_text();comp=args.composition.read_text();assert "label('scan')" in rom and "G.occupied_at_start_mask" in rom and "ld('v','b','status');br('v','next')" in rom and "go('repeated')" in rom
 assert "if(R(G.occupied_at_start_mask[0]+l,1)||get(l,'status')!==0n)continue" in comp
 assert "return 'refuse_advance'" in comp and "if(s===1)return name==='ALLOC'?advance():'refuse'" in comp
 history=a['lineage'];births={tuple(x['handle']):x for x in a['births']};assert len(history)==len({tuple(x['handle']) for x in history})
 # Occupancy at the beginning of unit u, not after same-unit transition.
 def live(h,u):return (h['alloc']=='ROOT' or h['alloc']<u) and (h['release'] is None or h['release']>=u)
 def active(u):return [x for x in history if live(x,u)]
 allocs=[x for x in history if x['alloc']!='ROOT']
 assert len(allocs)==a['counts']['ALLOC_empty']
 assert sum(x['release'] is not None for x in history)==a['counts'].get('released',0)
 positive=[dict(unit=x['alloc'],handle=x['handle'],owner=x['owner'],vacancies=3-len(active(x['alloc']))) for x in allocs]
 assert all(x['vacancies']>0 for x in positive)
 rows=[];groups=collections.defaultdict(collections.Counter);before_first=[]
 for f in a['postbirthFetches']:
  h=tuple(f['handle']);assert h in births
  u=f['unit'];ls=active(u);avail=3-len(ls);assert avail>=0
  assert any(tuple(x['handle'])==h for x in ls)
  if avail:before_first.append(dict(unit=u,tick=f['tick'],handle=h,opcode=3*f['word'][0]+f['word'][1],vacancies=avail))
  if f['word'][:2]!=[0,0]:continue
  pending=[x for x in ls if x['owner']==list(h) and (x['seal'] is None or x['seal']>=u)]
  row=dict(unit=u,tick=f['tick'],handle=h,pc=f['pc'],word=''.join(map(str,f['word'])),result=f['result'],vacancies=avail,occupied=len(ls),pending_owned=len(pending),birth_version_unchanged=f['version_unchanged'])
  if avail==0 and not pending:assert f['result']=='refuse_advance'
  key='W%02d'%((u-1)//69632+1);groups[key]['attempts']+=1;groups[key]['no_vacancy']+=avail==0;groups[key]['no_vacancy_no_pending']+=(avail==0 and not pending);groups[key]['refused']+=f['result']=='refuse_advance'
  rows.append(row)
 assert len(rows)==len({(r['unit'],tuple(r['handle'])) for r in rows})
 args.out.mkdir(exist_ok=True,parents=True)
 buf=io.StringIO();w=csv.DictWriter(buf,fieldnames=list(rows[0]) if rows else ['unit']);w.writeheader();w.writerows(rows)
 raw=buf.getvalue().encode();gz=gzip.compress(raw,mtime=0);(args.out/'ALLOC_FRONTIER.csv.gz').write_bytes(gz)
 s=dict(manifest=a['manifest'],units=a['units'],rawSHA=a['rawSHA'],sourceScienceSHA=H(args.science.read_bytes()),sourceMachineSHA=H(args.machine.read_bytes()),sourceROMSHA=H(args.rom.read_bytes()),sourceCompositionSHA=H(args.composition.read_bytes()),allocAttempts=len(rows),noVacancy=sum(r['vacancies']==0 for r in rows),noVacancyNoPending=sum(r['vacancies']==0 and r['pending_owned']==0 for r in rows),refused=sum(r['result']=='refuse_advance' for r in rows),birthVersionUnchanged=sum(r['birth_version_unchanged'] for r in rows),successfulAllocationPositiveControl=positive,descendantFetchesWithVacancy=before_first,groups={k:dict(v) for k,v in groups.items()},first=rows[0] if rows else None,last=rows[-1] if rows else None,csvSHA256=H(raw),csvGzipSHA256=H(gz),boundary='Derived from complete verified D06 lineage and observed FETCH records. C=3 and no current vacancy is a sufficient blocker under the frozen scan guard; no-vacancy is not a counterfactual claim that increasing capacity would cause production. Other gate conditions also apply; no new physical step.')
 (args.out/'ALLOC_FRONTIER_VERIFIED.json').write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n');print(json.dumps(s,ensure_ascii=False))
if __name__=='__main__':main()
