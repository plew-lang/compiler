#!/usr/bin/env python3
"""Real-CLI membership controls over the committed source graphs; no fixture or canonical carrier mutation."""
from pathlib import Path
import argparse,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts/support'))
from compiler_failure_result import run_compiler
parser=argparse.ArgumentParser();parser.add_argument('--carrier',type=Path,required=True);parser.add_argument('--out',type=Path,required=True);args=parser.parse_args()
carrier=args.carrier.resolve();out=args.out.resolve();out.mkdir(exist_ok=False)
fixtures=Path(__file__).resolve().parent/'fixtures/DiscoveryMembership'
accepted={'ExplicitTwice':False,'ExplicitAndAuto':False,'OwnerFirst':False,'ConsumerFirst':False,'AutoTargetsRoot':False,'AutoTargetsOtherPart':False,'SameModuleDiamond':False,'DifferentModuleDiamond':False,'PartCycle':False,'RepeatedRootUse':True,'MultipleAnnotations':True,'NestedPart':True}
cases={p.name:(accepted[p.name],{f.name:f.read_text() for f in sorted(p.iterdir())}) for p in sorted(fixtures.iterdir())}
if set(cases)!=set(accepted):sys.exit('membership fixtures and expectations differ')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs={str(p):sha(p) for p in [carrier,Path(__file__),*fixtures.rglob('*.pw'),ROOT/'Plew.toml',ROOT/'Plew.lock',*carrier.with_name('std').rglob('*.pw')]};rows=[]
for name,(accepted,files) in cases.items():
 directory=out/name;directory.mkdir()
 for filename,text in files.items():
  p=directory/filename;p.write_text(text);inputs[str(p)]=sha(p)
 for mode,flags in [('check',['--check']),('aot',[]),('orc',['--run'])]:
  result=run_compiler([str(carrier),*flags,str(directory/'Main.pw')],capture_output=True,timeout=60,cwd=ROOT)
  (directory/(mode+'.stdout')).write_bytes(result.stdout);(directory/(mode+'.stderr')).write_bytes(result.stderr)
  passed=(result.returncode==0 and (mode!='orc' or result.stdout==b'')) if accepted else (result.returncode==1 and result.record()['failure_domain']=='source' and b'already in the module graph' in result.stderr)
  rows.append({'case':name,'mode':mode,'expected_accept':accepted,'pass':passed,**result.record(),'stderr':result.stderr.decode()})
unchanged=all(sha(Path(p))==v for p,v in inputs.items());record={'cases':rows,'inputs':inputs,'inputs_unchanged':unchanged};(out/'result.json').write_text(json.dumps(record,indent=2)+'\n')
print({'cases':len(rows),'pass':sum(x['pass'] for x in rows),'fail':sum(not x['pass'] for x in rows),'inputs_unchanged':unchanged,'failed_cases':sorted({x['case'] for x in rows if not x['pass']})})
if not unchanged or not all(x['pass'] for x in rows):sys.exit(1)
