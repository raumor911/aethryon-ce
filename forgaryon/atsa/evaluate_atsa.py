"""ATSA historical replay and real bridge regression; no live quotation release."""
import copy,csv,json,sys,hashlib
from pathlib import Path
from decimal import Decimal
from forgaryon.historical_adapter import replay
from forgaryon._quantification_v1.core_engine import digest,load_json
ROOT=Path(__file__).resolve().parent
BRIDGE=ROOT/'interop/upstream/framework_interop_v0_1_0'
sys.path.insert(0,str(BRIDGE))
from bridge.runtime import execute

def save(name,v):
 p=ROOT/'evidence'/name;p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def run():
 r=load_json((ROOT/'examples/atsa_replay_input.json').read_text());a=replay(r);assert a==replay(r)
 save('atsa_replay_result.json',a)
 old=copy.deepcopy(r);old['calibration_context']['profile']['parameters'][0].update(numerator='130.20',denominator='2641.47')
 for rule in old['calibration_context']['profile']['commercial_line_rules']:rule['profit_rate_parameter_id']='U'
 old['calibration_context']['profile']['parameters']=[x for x in old['calibration_context']['profile']['parameters'] if x['id']!='U8']
 old['calibration_context']['profile_sha256']=digest(old['calibration_context']['profile'])
 before=replay(old);save('atsa_transfer_before_result.json',before)
 request=load_json((BRIDGE/'examples/request.json').read_text());template=copy.deepcopy(request)
 scope=r['scope_id'];cutoff=r['evidence_cutoff'];source=r['calibration_context']['profile']['history'][0]['source_reference']
 request.update(run_id=scope+'-R1',project_id=scope,evidence_cutoff=cutoff)
 # Old bridge has live/synthetic only. Keep synthetic for a historical regression with assumed SAS inputs.
 request['executor'].update(provider='offline_historical_regression',interface='python',reasoning_mode='explicit_assumptions')
 job=request['aethryon_job'];job['evidence_cutoff']=cutoff
 job['executor']['provider']='offline_historical_regression'
 evidence=job['evidence'][0];evidence.update(id='ATSA-PDF',source_reference=source,source_group='ATSA-QUOTE',causal_group='ATSA-PROJECT',fact_date='2026-10-16T00:00:00Z',publication_date='2026-10-16T00:00:00Z',available_at='2026-10-26T19:26:04Z',method='Observed quote provenance; SAS scores remain unvalidated test assumptions',assumptions=['SAS arguments inherited as test control, not measured from PDF','No conversion from SAS to a money reserve'])
 job['tasks'][0]['evidence_ids']=['ATSA-PDF']
 p=request['forgaryon_project'];p.update(project_id=scope,date='2026-10-16',scope_version='ATSA-HISTORICAL-REGRESSION-1',budget='266986.11')
 p['design']['basis']='ATSA oficina y archivo 40 ft: historical direct totals, current policy scenario only; no current quote'
 issues=['No executed costs or current vendor validation','Door summary says 1x1 m; detail says 1/0.8 x 2.15 m','Summary title says without wall finishing while body includes finishes','Rounded unit quantities and detailed totals differ; detailed rows used','Summary and detail may contain different component totals; reconcile before issue']
 p['design']['issues']=[dict(id='ATSA-'+str(i),status='pending',detail=t) for i,t in enumerate(issues,1)]
 p['prices']=[];p['lines']=[]
 for row in r['direct_lines']:
  if Decimal(row['direct'])==0:continue
  i=row['id'];price=copy.deepcopy(template['forgaryon_project']['prices'][0]);price.update(id=i,amount=row['direct'],date='2026-10-16',source=source,spec_expected=i,spec_observed=i,evidence_id='PDF1',note='Printed historical aggregate direct total, not a production recipe')
  p['prices'].append(price)
  line=copy.deepcopy(template['forgaryon_project']['lines'][0]);line.update(id=i,description=i,coverage=[i],indirect_eligible=i not in ('CONT','LOAD','TRUCK'),finance_eligible=i not in ('CONT','LOAD','TRUCK'),profit_eligible=True)
  line['resources'][0].update(id='R-'+i,price_id=i);p['lines'].append(line)
 p['design']['required_coverage']=[x['id'] for x in p['lines']];p['essential_coverage']=p['design']['required_coverage'][:]
 p['evidence']=[dict(id='PDF1',source=source,locator='Pages 1-3 detailed costs; discrepancy with summary page 4',status='observed')]
 p['commercial'].update(indirect_rate=a['commercial_parameters']['indirect_rate'],finance_fixed=a['totals']['finance'])
 p['regulatory_scope']['use_cases']=['office'];p['regulatory_scope']['processes']=[]
 request['forgaryon_evidence_timeline']=[dict(id='PDF1',fact_date='2026-10-16T00:00:00Z',publication_date='2026-10-16T00:00:00Z',available_at='2026-10-26T19:26:04Z')]
 for review in request['reviews']:review.update(reason='Historical regression: no independent semantic validation',reviewer='pending independent reviewer')
 for gate in request['gates']:gate.update(reason='ATSA unresolved scope and current price evidence',required_resolution='Reconcile detail and summary, acquire current prices and technical review')
 save('atsa_interop_request.json',request);result=execute(request);assert result==execute(request)
 assert result['state']=='REVIEW' and result['forgaryon']['ok']
 assert not result['report_handoff']['release_eligible'] and not result['external_action_authorized']
 save('atsa_interop_result.json',result)
 checks={}
 bad=copy.deepcopy(request);bad['aethryon_job']['tasks'][0]['args']['nox']='0.90'
 changed=execute(bad)
 assert changed['forgaryon']['result']['totals']==result['forgaryon']['result']['totals'];checks['nox_does_not_change_price']='passed'
 bad=copy.deepcopy(request);bad['aethryon_job']['evidence_cutoff']='2026-10-30T00:00:00Z'
 try:execute(bad);raise AssertionError('cutoff accepted')
 except ValueError:checks['cutoff_mismatch']='rejected'
 bad=copy.deepcopy(request);bad['forgaryon_evidence_timeline'][0]['available_at']=None
 assert execute(bad)['state']=='WAITING_DATA';checks['unknown_chronology']='WAITING_DATA'
 bad=copy.deepcopy(request);bad['gates'][1]['status']='fail'
 assert execute(bad)['state']=='BLOCKED';checks['failed_scope_gate']='BLOCKED'
 bad=copy.deepcopy(request);bad['forgaryon_project']['commercial']['profit_rate']='0.20'
 try:execute(bad);raise AssertionError('historical profit accepted')
 except ValueError:checks['historical_profit_leak']='rejected'
 bad=copy.deepcopy(r);bad['domain']='it'
 try:replay(bad);raise AssertionError('wrong domain accepted')
 except ValueError:checks['wrong_calibration_domain']='rejected'
 bad=copy.deepcopy(r);bad['calibration_context']['profile']['parameters'][0]['numerator']='6'
 try:replay(bad);raise AssertionError('tampered profile accepted')
 except ValueError:checks['profile_tampering']='rejected'
 ref=Decimal('266986.11');actual=Decimal(a['totals']['sale_total'])
 report=dict(case=scope,reference_total=str(ref),replay_total=str(actual),difference_mxn=str(actual-ref),before_transfer_total=before['totals']['sale_total'],before_transfer_difference=str(Decimal(before['totals']['sale_total'])-ref),printed_detail_net_sum=str(sum(Decimal(x['reference_sale_net']) for x in r['direct_lines'])),printed_summary_net='230160.44',printed_summary_direct='202826.51',detail_direct=a['totals']['direct'],max_line_residual=str(max(abs(Decimal(x['difference'])) for x in a['line_comparison'])),interop_state=result['state'],company40_scenario_total=result['forgaryon']['result']['totals']['sale_total'],release_eligible=False,checks=checks,independent_projects_available=2,held_out_validation_projects=0,technical_productivity_validated=False,sas_scores='test assumptions, not empirically calibrated',risk_reserve='0; no evidence-based amount supplied',profile_sha256=r['calibration_context']['profile_sha256'])
 save('atsa_evaluation.json',report)
 with (ROOT/'evidence/atsa_line_comparison.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a['line_comparison'][0]));w.writeheader();w.writerows(a['line_comparison'])
 print(json.dumps(report,indent=2))
if __name__=='__main__':run()
