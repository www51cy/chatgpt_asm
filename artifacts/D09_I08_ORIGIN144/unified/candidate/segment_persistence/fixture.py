import json, hashlib
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,separators=(',',':')).encode()
identity={'format':'asm-d04-design-le-v1','engine':'268a448263b85f8d73541653824f50b371a14f4360fbbb8992aa24319a408cc0','profile':'D04-v04/word','C':3,'run':'delivery-211','tape21LE':'a5da5f125643f8e49a0608712440eff7f7dcf1e573b982829d973d66ae4efbce','words':'11','observerBytes':0,'observerSHA':'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855','journal':'6afba19e4a508d450eeea187ca006f517c39ee4e5dc753170b48d1a05bccdb00'}
suffix='AgAAAAQAAAAAAAAAAAAAAEDAICVALEgAAAAAAOLPAAAAAAAMCAAAAAAAAAAAAAAAEAAAABAAAAAAAAAAAAAAAIAiAEAwwAACAAAAAAAAESAAAAAAAAAAAAAAAAAAAAAAAAAAAAD+/////////////////////////////wEAAAAAAAAAAAAAAAAAAAAAAAAAAAA='
def state(prefix):return {'identity':identity,'state':prefix+'A'*(640-len(prefix)-len(suffix))+suffix}
root=state('');assert H(J(root))=='75ab8cc693881b2bc89540ec5ae693670ecb2aa80e690ecf5180c20e0f2a42cd'
rows=[];prev=before=H(J(root))
for i,(prefix,phase,slot,cost,actions,peak,after) in enumerate([
 ('AQAAAAAAAAAAAIgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAmH8G','ADMIT',0,13,252,30,'b29af27f629f7462a267933627945e7a25424f0b8a56db1e60fb093dd676891b'),
 ('AQAAAAAAAAAAAIgBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIOH8GAE','SNAPSHOT',0,12,264,31,'0494a0e9d20726dd20f68ced6a4f72ecf533d188e93446a70f9e4a1d51bfd283'),
 ('AQAAAAAAAAAAAIgBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQ2H4GAM','SNAPSHOT',1,12,264,31,'b1543e735d656c9eaa73d8af1df24fc8d26a52cfdf0bd51eb3d90fff76ff49b9'),
 ('AgAAAAAAAAAAAIgBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcH4GAM','SNAPSHOT',2,13,281,31,'0055509a873064bd4483627d0c5fd94765a7930d8d53adcb35a00a40fc9e3be5')],1):
 s=state(prefix);assert H(J(s))==after,(i,H(J(s)),after)
 row=dict(format=identity['journal'],index=i,prev=prev,engine=identity['engine'],run=identity['run'],tick='0',phase=phase,slot=slot,before=before,after=after,receipt=dict(cost=cost,actions=actions,peak=peak),events=[],state=s)
 line=J(row)+b'\n';rows.append(line);prev,before=H(line),after
assert prev=='2b9e9a9fafffd6f112404309cf3e877651a39e653e222cfd59bbe0efb842f755'
print('verified',len(rows),prev,before)
