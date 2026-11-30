"""Deterministic operational planning. Emits descriptors; never executes actions."""
from dataclasses import dataclass
from fractions import Fraction
import heapq
import copy
from types import MappingProxyType
from .contracts import validate_calibrated_projection as validate_plan, financial_projection
from .deployment_profiles import PHASE_ROLES, REQUIRED_ROLES, ACTIONS
from ._quantification_v1.core_engine import PlanError, digest, money, SCENARIOS

MAX_EFFECTIVE_DEPENDENCIES=200000


def unique(rows,label):
    result={}
    for row in rows:
        if row['id'] in result:raise PlanError('Duplicate '+label+': '+row['id'])
        result[row['id']]=row
    return result


def topological(dependencies,priority=None):
    children={key:[] for key in dependencies};counts={key:len(value) for key,value in dependencies.items()}
    for key,refs in dependencies.items():
        for ref in refs:
            if ref not in dependencies:raise PlanError('Unresolved dependency: '+ref)
            children[ref].append(key)
    def rank(key):return (priority[key] if priority else 0,key)
    ready=[rank(key) for key,count in counts.items() if count==0];heapq.heapify(ready);order=[]
    while ready:
        _,key=heapq.heappop(ready);order.append(key)
        for child in sorted(children[key]):
            counts[child]-=1
            if counts[child]==0:heapq.heappush(ready,rank(child))
    if len(order)!=len(dependencies):raise PlanError('Operational dependency cycle')
    return tuple(order)


def hours(value):
    fixed=value*10**12
    if fixed.denominator!=1:raise PlanError('Duration precision cannot be represented')
    return money(fixed.numerator,12).rstrip('0').rstrip('.') or '0'


@dataclass(frozen=True)
class Action:
    kind:str
    parameters:MappingProxyType


@dataclass(frozen=True)
class Task:
    id:str
    phase_id:str
    duration:Fraction
    dependencies:tuple
    cost_nodes:tuple
    action:Action


class DeploymentEngine:
    def __init__(self,plan,quantification):
        validate_plan(plan)
        self.plan=copy.deepcopy(plan);self.financial=copy.deepcopy(quantification)
        p=self.plan;d=p['deployment_plan'];self.domain=d['domain']
        expected=digest(financial_projection(p))
        if quantification.get('input_sha256')!=expected:raise PlanError('Financial result belongs to a different plan')
        check={k:v for k,v in quantification.items() if k!='result_sha256'}
        if quantification.get('result_sha256')!=digest(check):raise PlanError('Financial result hash mismatch')
        if quantification.get('project_id')!=p['project_id'] or quantification.get('revision')!=p['revision']:
            raise PlanError('Financial identity mismatch')
        phases=unique(d['phases'],'phase');self.raw_tasks=unique(d['tasks'],'task')
        self.phases=phases
        role_to_id={phase['role']:phase['id'] for phase in phases.values()}
        if len(role_to_id)!=len(phases):raise PlanError('A domain phase role may appear only once')
        if not REQUIRED_ROLES[self.domain]<=set(role_to_id):raise PlanError('Required domain phase missing')
        ordered_roles=[role for role in PHASE_ROLES[self.domain] if role in role_to_id]
        phase_deps={pid:set(phase['depends_on']) for pid,phase in phases.items()}
        for prev,role in zip(ordered_roles,ordered_roles[1:]):phase_deps[role_to_id[role]].add(role_to_id[prev])
        self.phase_order=topological(phase_deps)
        self.phase_deps=phase_deps
        grouped={pid:[] for pid in phases}
        for t in self.raw_tasks.values():
            if t['phase_id'] not in phases:raise PlanError('Task refers to an unknown phase')
            grouped[t['phase_id']].append(t['id'])
        if any(not ids for ids in grouped.values()):raise PlanError('Every declared phase needs a task')
        artifacts={};evidence=unique(p['evidence'],'evidence')
        cutoff=p['evidence_cutoff']
        from ._quantification_v1.core_engine import instant
        for artifact in d['external_artifacts']:
            if artifact['id'] in artifacts:raise PlanError('Duplicate external artifact')
            for eid in artifact['evidence_ids']:
                if eid not in evidence:raise PlanError('Unknown artifact evidence')
                e=evidence[eid]
                if e['status'] not in ('observed','estimated'):raise PlanError('Artifact evidence unresolved')
                if e['status']=='estimated' and not (e['method'] and e['assumptions']):raise PlanError('Artifact estimate needs method')
                if any(instant(e[k])>instant(cutoff) for k in ('fact_date','publication_date','available_at')):
                    raise PlanError('Artifact evidence after cutoff')
            artifacts[artifact['id']]={'kind':artifact['kind'],'producer_task_id':None,'reference':artifact['reference']}
        vars=unique(p['variables'],'variable');resources=unique(p['resources'],'resource')
        leaves={n['id'] for n in p['nodes'] if n['kind']=='resource_use'}
        owner={};tasks={};deps={};edge_count=0
        for t in self.raw_tasks.values():
            action=t['action'];kind=action['kind'];params=action['parameters'];spec=ACTIONS[kind]
            role=phases[t['phase_id']]['role']
            if role not in spec['roles'].get(self.domain,()):raise PlanError('Action incompatible with domain/phase: '+kind)
            if kind=='engineering.design' and params['discipline']!={'construction':'civil','modular':'modular'}[self.domain]:
                raise PlanError('Engineering discipline incompatible with primary domain')
            duration=Fraction(t['duration_hours'])
            if t['execution_kind']=='work' and duration<=0:raise PlanError('Work task requires positive duration')
            if t['execution_kind']!='work' and duration!=0:raise PlanError('Milestones/recurring markers use zero duration')
            if bool(t['quantified_node_ids'])!=(t['cost_treatment']=='quantified'):
                raise PlanError('Explicit cost treatment must agree with quantified node links')
            for nid in t['quantified_node_ids']:
                if nid not in leaves:raise PlanError('Task budgets link resource-use leaves only')
                if nid in owner:raise PlanError('Financial leaf assigned to two tasks: '+nid)
                owner[nid]=t['id']
            if kind.startswith('modular.') and 'module_resource_id' in params:
                rid=params['module_resource_id']
                if rid not in resources or resources[rid]['modality']!='physical' or resources[rid]['subtype']!='prefabricated_module':
                    raise PlanError('Modular action requires a physical prefabricated module')
            rid=params.get('resource_id',params.get('module_resource_id'))
            if rid is not None:
                if rid not in resources:raise PlanError('Action resource not found')
                qid=params['quantity_variable_id']
                if qid not in vars or vars[qid]['unit']!=resources[rid]['unit']:
                    raise PlanError('Action quantity unit does not match resource')
            output=params['output_artifact_id']
            if output in artifacts:raise PlanError('Artifact has multiple producers or collides with external input')
            artifacts[output]={'kind':spec['output_kind'],'producer_task_id':t['id'],'reference':None}
            effective=set(t['depends_on'])
            for predecessor in phase_deps[t['phase_id']]:effective.update(grouped[predecessor])
            edge_count+=len(effective)
            if edge_count>MAX_EFFECTIVE_DEPENDENCIES:raise PlanError('Operational dependency count exceeds 200000')
            deps[t['id']]=effective
            tasks[t['id']]=Task(t['id'],t['phase_id'],duration,tuple(sorted(effective)),
                tuple(sorted(t['quantified_node_ids'])),Action(kind,MappingProxyType(params)))
        if set(owner)!=leaves:raise PlanError('Every quantified leaf must have exactly one task owner')
        priority={tid:self.phase_order.index(t.phase_id) for tid,t in tasks.items()}
        self.order=topological(deps,priority);self.tasks=tasks;self.artifacts=artifacts;self.owner=owner
        index={tid:i for i,tid in enumerate(sorted(tasks))};ancestors={}
        for tid in self.order:
            mask=0
            for dep in deps[tid]:mask|=ancestors[dep]|(1<<index[dep])
            ancestors[tid]=mask
            t=tasks[tid];artifact_id=t.action.parameters['input_artifact_id']
            if artifact_id not in artifacts:raise PlanError('Missing input artifact: '+artifact_id)
            artifact=artifacts[artifact_id]
            if artifact['kind'] not in ACTIONS[t.action.kind]['input_kinds']:
                raise PlanError('Artifact type does not satisfy action contract')
            producer=artifact['producer_task_id']
            if producer is not None and not (mask&(1<<index[producer])):
                raise PlanError('Artifact producer must be a task ancestor')

    def _budgets(self):
        if set(self.financial['scenarios'])!=set(SCENARIOS):raise PlanError('Three financial scenarios required')
        digits=self.plan['minor_unit_digits'];all_budgets={tid:{} for tid in self.tasks}
        def export(v):
            def section(i):return {'base_cost':money(v[i],digits),'contingency':money(v[i+1],digits),'total_cost':money(v[i]+v[i+1],digits)}
            return {'capex':section(0),'opex':section(2),'total_cost':money(sum(v),digits)}
        for scenario,financial in self.financial['scenarios'].items():
            sums={tid:[0,0,0,0] for tid in self.tasks}
            for row in financial['ledger']:
                tid=self.owner[row['node_id']];offset=0 if row['cost_class']=='capex' else 2
                for i,key in enumerate(('base_cost','contingency')):
                    minor=Fraction(row[key])*10**digits
                    if minor.denominator!=1:raise PlanError('Financial ledger has fractional minor units')
                    sums[tid][offset+i]+=minor.numerator
            aggregate=export([sum(v[i] for v in sums.values()) for i in range(4)])
            if aggregate!=financial['totals']:raise PlanError('Task budgets do not reconcile with financial result')
            for tid,values in sums.items():all_budgets[tid][scenario]=export(values)
        return all_budgets

    def generate(self):
        starts={};finishes={};levels={};budgets=self._budgets();steps=[]
        for sequence,tid in enumerate(self.order,1):
            t=self.tasks[tid];start=max((finishes[x] for x in t.dependencies),default=Fraction(0))
            finish=start+t.duration;starts[tid]=start;finishes[tid]=finish
            levels[tid]=1+max((levels[x] for x in t.dependencies),default=0)
            raw=self.raw_tasks[tid]
            steps.append({'sequence':sequence,'id':tid,'name':raw['name'],'phase_id':t.phase_id,
                'execution_kind':raw['execution_kind'],'depends_on':list(t.dependencies),
                'duration_hours':hours(t.duration),'earliest_start_hour':hours(start),'earliest_finish_hour':hours(finish),
                'action':{'kind':t.action.kind,'parameters':dict(t.action.parameters)},
                'required_host_capability':ACTIONS[t.action.kind]['capability'],
                'execution_status':'NOT_EXECUTED','authorization_status':'HOST_AUTHORIZATION_REQUIRED',
                'quantified_node_ids':list(t.cost_nodes),'cost_treatment':raw['cost_treatment'],
                'cost_rationale':raw['cost_rationale'],'financial_impact':budgets[tid]})
        phases=[]
        for pid in self.phase_order:
            tids=[tid for tid in self.order if self.tasks[tid].phase_id==pid]
            phases.append({'id':pid,'role':self.phases[pid]['role'],'depends_on':sorted(self.phase_deps[pid]),
                'task_ids':tids,'earliest_start_hour':hours(min(starts[t] for t in tids)),
                'earliest_finish_hour':hours(max(finishes[t] for t in tids))})
        batches={}
        for tid in self.order:batches.setdefault(levels[tid],[]).append(tid)
        payload={'schema_version':'1.0.0','domain':self.domain,'template_version':'1.0.0',
            'input_sha256':digest(self.plan['deployment_plan']),'financial_result_sha256':self.financial['result_sha256'],
            'phases':phases,'execution_order':list(self.order),'tasks':steps,
            'ready_batches':[batches[level] for level in sorted(batches)],
            'artifacts':[{'id':aid,**data} for aid,data in sorted(self.artifacts.items())],
            'earliest_completion_hours':hours(max(finishes.values())),
            'scheduling_basis':'Precedence-only relative hours; no resource leveling or working calendar. Recurring operations are activation markers.',
            'budget_reconciliation':'PASS: each financial leaf owned once; task totals equal all scenario totals',
            'limits':{'max_tasks':10000,'max_effective_dependencies':MAX_EFFECTIVE_DEPENDENCIES},
            'external_actions_enabled':False,'actions_executed':False}
        return {**payload,'result_sha256':digest(payload)}


def generate_deployment(plan,quantification):return DeploymentEngine(plan,quantification).generate()
