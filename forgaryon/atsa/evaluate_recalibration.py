"""Re-run legacy baselines, exact-ratio profile and cent-level identifiability checks."""
from decimal import Decimal, localcontext
from fractions import Fraction
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from forgaryon.historical_adapter import replay
from forgaryon._quantification_v1.core_engine import load_json, digest
from forgaryon.calibration_engine import context

ROOT=Path(__file__).resolve().parent
def write(name,value):(ROOT/'evidence'/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
def exact(x):return {'numerator':str(x.numerator),'denominator':str(x.denominator)}
def run_legacy(name):
    source=ROOT/'upstream/forgaryon_os_v2_3_1'
    code="import engine,json,pathlib;print(json.dumps(engine.run(json.loads(pathlib.Path('calibration/"+name+"_project.json').read_text()))))"
    p=subprocess.run([sys.executable,'-c',code],cwd=source,check=True,text=True,capture_output=True)
    result=json.loads(p.stdout)
    if result['state']=='BLOCKED':raise ValueError(result['issues'])
    write('legacy_'+name+'_rerun.json',result)
    return result

def run():
    request=load_json((ROOT/'examples/omar_replay_input.json').read_text())
    result=replay(request);write('omar_recalibrated_result.json',result)
    previous=load_json((ROOT/'upstream/forgaryon_os_v2_3_1/calibration/calibration_report.json').read_text())
    old={name:run_legacy(name) for name in ('before','historical','company40')}
    # A rounded net row provides an interval of possible indirect rates, not an exact rate.
    intervals=[]
    eligible={r['line_id'] for r in request['calibration_context']['profile']['commercial_line_rules'] if r['indirect_eligible']}
    for row in request['direct_lines']:
        if row['id'] not in eligible:continue
        direct=Fraction(row['direct']); net=Fraction(row['reference_sale_net']);half_cent=Fraction('0.005')
        low=(net-half_cent)/direct-Fraction(1)-Fraction('0.015')-Fraction('0.20')
        high=(net+half_cent)/direct-Fraction(1)-Fraction('0.015')-Fraction('0.20')
        intervals.append({'id':row['id'],'lower_inclusive':low,'upper_exclusive':high})
    lower=max(intervals,key=lambda x:x['lower_inclusive']);upper=min(intervals,key=lambda x:x['upper_exclusive'])
    with localcontext(context()):
        ref=Decimal(previous['reference_total']);total=Decimal(result['totals']['sale_total'])
        report={'evaluation_version':'1.0.0','case':'OMAR-COFFEE-B-20260716',
            'scope':'10 ft cut from 20 ft, two awning windows and walkable rooftop; not the later 20 ft project',
            'source_pdf_sha256':hashlib.sha256((ROOT/'evidence/omar_original.pdf').read_bytes()).hexdigest(),
            'previous_rate_decimal':previous['indirect_rate_fit'],
            'current_rate_exact':exact(Fraction('130.20')/Fraction('2641.47')),
            'current_rate_decimal_80':result['commercial_parameters']['indirect_rate'],
            'adjustment':'Replace truncated inferred indirect decimal with source numerator/denominator; inject rates and historical eligibility from a versioned profile. No total correction multiplier.',
            'reference_total':str(ref),'recalibrated_total':str(total),'difference_mxn':str(total-ref),
            'error_pct':str((total-ref)/ref*100),
            'baseline_rerun_total':old['before']['totals']['sale_total'],
            'previous_calibration_rerun_total':old['historical']['totals']['sale_total'],
            'current_company40_scenario_total':old['company40']['totals']['sale_total'],
            'company40_note':'Separate policy scenario using historical costs; not a current quote or calibration error.',
            'max_abs_line_difference_mxn':str(max(abs(Decimal(x['difference'])) for x in result['line_comparison'])),
            'independent_projects':1,'independent_validation_projects':0,
            'technical_productivity_or_consumption_calibrated':False,
            'single_rate_cent_reconciliation':{
                'method':'Exact interval intersection assuming HALF_UP on each net line, unrounded additive charges and printed direct totals.',
                'feasible':lower['lower_inclusive']<upper['upper_exclusive'],
                'strongest_lower_line':lower['id'],'strongest_upper_line':upper['id'],
                'lower_bound':exact(lower['lower_inclusive']),'upper_bound':exact(upper['upper_exclusive']),
                'interpretation':'Printed cent-level rows cannot all be explained by one indirect rate under this model if the intersection is empty. Preserve residuals; do not fit per-line correction factors.'},
            'line_comparison':result['line_comparison'],
            'predictive_status':'NOT_VALIDATED','emit_allowed':False}
    write('recalibration_evaluation.json',report)
    with (ROOT/'evidence/line_comparison.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(result['line_comparison'][0]));writer.writeheader();writer.writerows(result['line_comparison'])
    print(json.dumps({k:report[k] for k in ('recalibrated_total','difference_mxn','max_abs_line_difference_mxn','single_rate_cent_reconciliation')},indent=2))
if __name__=='__main__':run()
