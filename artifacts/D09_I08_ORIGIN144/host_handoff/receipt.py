"""Bind real host measurements and operator-declared availability for review only."""
import sys,json,hashlib,platform,math,datetime,subprocess,re,os
from pathlib import Path
if not __debug__ or 'D09_NATURAL_AUTHORIZATION' in os.environ:raise SystemExit('refuse')
out,ref,hours=Path(sys.argv[1]),sys.argv[2],float(sys.argv[3])
assert math.isfinite(hours) and hours>=0 and re.fullmatch('[0-9a-f]{40}',ref)
root=Path(__file__).resolve().parents[3]
assert root.stat().st_dev==out.stat().st_dev
def H(b):return hashlib.sha256(b).hexdigest()
def get(name):return json.loads((out/name).read_bytes())
host=get('host.json');freeze=get('freeze.json')
assert get('start.json')['all_cross_checks_pass'] and freeze['all_cross_checks_pass']
assert host['naturalUnits']==0 and host['token']['u']==host['token']['a']==0
assert host['fixtureHead']['u']==host['fixtureHead']['a']==4352
assert host['identity']==json.loads((root/'artifacts/D09_I08_ORIGIN144/long/origin.json').read_bytes())['identity']
assert H((out/'start.json').read_bytes())=='193d81cdb620124f4e44b5fab04a721baa32d34aecc505cb9c1add00b1297b34'
def git(*args):return subprocess.check_output(['git','-C',str(root),*args])
assert git('rev-parse','HEAD').decode().strip()==ref
paths=['artifacts/D09_I08_ORIGIN144/'+x for x in ['host_handoff','transfer','long','metered','resident_history','unified']]
paths+=['artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE','artifacts/D09_I08_ORIGIN144_NATURAL_PREREG','design','engineering/d09/authority.py']
assert not git('diff','--name-only',ref,'--',*paths),'tracked inputs changed'
total=(host['fixtureSeconds']+host['copyColdSeconds'])*1164297/4352/3600
doc=dict(schema='I08-host-measurement-1',checkout=ref,hostScriptBaseline=host['head'],
 measuredUTC=datetime.datetime.now(datetime.timezone.utc).isoformat(),system=platform.system(),
 machine=platform.machine(),volume='checkout',operatorWindowHoursFromStart=hours,
 windowSource='operator statement; not scheduler guarantee',linearHoursWithRebuild=round(total,4),
 windowExceedsEstimate=hours>total,diskExceedsEstimate=host['diskFree']>host['doublePlusRebuild'],
 memoryExceedsSample=host['availableMemory']>host['peakRSSproxy'],execution='NOT_AUTHORIZED',
 hashes={name:H((out/name).read_bytes()) for name in ('host.json','start.json','freeze.json')})
with (out/'receipt.json').open('x') as f:json.dump(doc,f,indent=2);f.write('\n')
print(json.dumps(doc,indent=2))
