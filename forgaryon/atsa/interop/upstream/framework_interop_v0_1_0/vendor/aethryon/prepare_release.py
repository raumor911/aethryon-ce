"""Maintainer only: freeze sources and regenerate synthetic fixture manifest binding."""
import hashlib,json
from pathlib import Path
root=Path(__file__).parent
meta=json.loads((root/'source_metadata.json').read_text())
for row in meta: row['sha256']=hashlib.sha256((root/row['snapshot']).read_bytes()).hexdigest()
(root/'SOURCE_MANIFEST.json').write_text(json.dumps(meta,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
manifest_hash=hashlib.sha256((root/'SOURCE_MANIFEST.json').read_bytes()).hexdigest()
job={'schema_version':'1.0.0','core_version':'0.1.0','evidence_cutoff':'2026-10-28T23:59:59Z',
     'source_manifest_sha256':manifest_hash,
     'executor':{'provider':'synthetic_fixture','model':None,'configuration_status':'not_applicable'},
     'evidence':[{'id':'SYNTH-1','source_reference':'synthetic case from core v2 example',
                  'source_group':'SYNTHETIC','causal_group':'SYNTHETIC','status':'estimated',
                  'fact_date':'2026-10-01T00:00:00Z','publication_date':'2026-10-01T00:00:00Z',
                  'available_at':'2026-10-01T00:00:00Z','method':'Synthetic arithmetic control',
                  'assumptions':['Not real-world evidence; no predictive validation']}],
     'tasks':[{'id':'sas-critical-opacity','op':'sas','args':{'sqs':10,'oryon_level':3,'momentum_real':2,'nox':1,'transmission':2},'evidence_ids':['SYNTH-1']},
              {'id':'trade-k8-example','op':'trade','args':{'quantity':2,'entry':50,'stop_exit':48,'target_exit':55,'commission':'.0025','vat':'.16','fixed_buy':0,'fixed_sell':0},'synthetic':True,'assumptions':['K8 section 9 synthetic example']} ]}
(root/'examples/control.json').write_text(json.dumps(job,ensure_ascii=False,indent=2)+'\n')
