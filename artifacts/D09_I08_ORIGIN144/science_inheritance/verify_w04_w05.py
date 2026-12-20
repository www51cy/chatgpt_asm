"""Zero new physics: verify hosted W04 science and W05 published manifest chain."""
import gzip, hashlib, json, collections, pathlib
P=pathlib.Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads((P/p).read_bytes())
unzip=lambda p:json.loads(gzip.decompress((P/p).read_bytes()))
r3=read('W03_VERIFIED.json'); a=read('w04/science-w04.json'); r=read('w04/role-w04.json')
prev=unzip('W03_SCIENCE.json.gz'); pr=unzip('W03_ROLE_PERSISTENCE.json.gz')
assert H((P/'W03_SCIENCE.json.gz').read_bytes())==r3['scienceDerivedGzipSHA']
assert H((P/'W03_ROLE_PERSISTENCE.json.gz').read_bytes())==r3['roleDerivedGzipSHA']
for k in ['births','firstfills','postbirthFetches','bornVersionFirstfillCandidates']:
 assert a[k][:len(prev[k])]==prev[k]
for k in ['fetches','wordChanges']:assert r[k][:len(pr[k])]==pr[k]
m4=read('W04_manifest.json');m5=read('W05_manifest.json');receipt=read('w05/cloud-execution-receipt.json')
h4=H((P/'W04_manifest.json').read_bytes());h5=H((P/'W05_manifest.json').read_bytes())
assert h4==m5['previous']==a['manifest']==r['manifest']
assert h5==receipt['manifestSHA']
assert a['rawSHA']==r['rawSHA']==m4['proof']['rawSHA']
assert receipt['rawSHA']==m5['proof']['rawSHA']
s4=m4['proof']['seal'];s5=m5['proof']['seal']
assert s5['first']==s4['state']['token']['u']+1==receipt['first']==278529
assert s5['prev']==m4['anchor'] and m5['anchor']==receipt['anchor']
assert s5['state']['identity']==s4['state']['identity'] and s5['state']['root']==s4['state']['root']==a['root']
assert s4['auth']==s5['auth'] and s4['code']==s5['code']
assert s5['state']['token']['u']==s5['state']['token']['a']==m5['units']==receipt['last']==348160
assert s5['state']['globals']['tick_cursor']==20480
x={f['path']:f for f in m4['files']};y={f['path']:f for f in m5['files']}
assert len(x)==len(m4['files']) and len(y)==len(m5['files']);assert x.keys()<=y.keys()
changed=[k for k,v in x.items() if y[k]!=v];assert changed==['store/authority/ledger.db']
new=[f for f in a['postbirthFetches'] if f['unit']>prev['units']]
ops=collections.Counter((f['word'][0]*3+f['word'][1],f['result']) for f in new)
pc2reads=[f for f in r['fetches'] if f['unit']>76447 and f['op']==1 and f['result']=='advance']
assert len(pc2reads)==419 and pc2reads[-1]['unit']==144855
assert any(c['unit']==144886 and c['before']==[0,1,0,2] and c['after']==[1,1,0,2] for c in r['wordChanges'])
assert sum(f['pc']==2 and f['word'][:2]==[0,1] and f['result']=='advance' for f in new)==0
assert len(a['births'])==1 and len(a['firstfills'])==93 and a['lineage'][1]['offspring']==0
assert a['lineage'][1]['writes']-prev['lineage'][1]['writes']==ops[2,'advance']==238
objects=lambda m:{c for f in m['files'] for c in f['chunks']}
w04=dict(sourceData='10103b2b946d5096e57fb34a658737a4e26ba977',observerCommit='7afb5d26b0c5e9201e9d0d8b606b0af267125ddb',run=50597293374,artifactId=17354053832,artifactSHA256=H((P/'W04-science.zip').read_bytes()),manifest=h4,rawSHA=a['rawSHA'],units=a['units'],segments=a['segments'],materialCellsCompared=a['materialCellsCompared'],materialChanges=a['materialChanges'],priorSciencePrefixesExact=True,priorRolePrefixesExact=True,completeBirths=len(a['births']),firstfills=len(a['firstfills']),postbirthFetches=len(a['postbirthFetches']),newPostbirthFetches=len(new),postbirthWrites=a['lineage'][1]['writes'],newPostbirthWrites=ops[2,'advance'],newOtherPCReads=ops[1,'advance'],pc2ReadTotal=len(pc2reads),pc2LastRead=pc2reads[-1]['tick'],pc2NoNewReadThrough=16384,newBirths=0,newFirstfills=0,newOffspring=0,boundary='Hosted raw chain observation; locally verified artifact, exact W03 prefixes and derived lists. WRITE targets/changed values not independently checked here; no matched counterfactual, no functional equivalence or recursive accumulation conclusion.')
w05=dict(receipt=receipt,artifactId=17354608398,artifactSHA256=H((P/'W05-transaction.zip').read_bytes()),manifestSHA256=h5,previousManifest=h4,previousAnchor=m4['anchor'],unchangedPriorFiles=len(x)-len(changed),changedPriorFiles=changed,manifestFiles=len(y),uniqueObjects=len(objects(m5)),newObjects=len(objects(m5)-objects(m4)),rawBytes=sum(f['size'] for f in y.values()),token=s5['state']['token'],globals=s5['state']['globals'],boundary='Hosted cold restore by frozen driver; local ZIP/receipt/manifest SHA, prior entry identity and root/code/tape/anchor check; no local full object cold restore or W05 full science yet.')
for name,v in [('W04_VERIFIED.json',w04),('W05_ACCEPTANCE.json',w05)]:
 (P/name).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
 print(name,json.dumps(v,ensure_ascii=False))
