"""SPEKTR 0.2.0: deterministic, provider-independent solution validator.

All monetary arithmetic remains in FORGARYON. Python here validates requirements,
traceability, dimensions, dependencies, gate status and handoff eligibility.
No external modules, model SDKs, or network access are required.
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation, localcontext
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_VERSION = "SPEKTR-SOLUTION-0.2.0"
STATUSES = {"known", "unknown", "estimated", "not_applicable"}
GATES = {"pass", "fail", "pending", "not_applicable"}

class ContractError(ValueError):
    """The record is invalid or missing critical facts."""


def canonical_bytes(obj: Any) -> bytes:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha256(obj: Any) -> str:
    return hashlib.sha256(canonical_bytes(obj)).hexdigest()


def read_json(filename: str | Path) -> Dict[str, Any]:
    def no_constant(value: str) -> None:
        raise ContractError(f"invalid numeric literal: {value}")
    return json.loads(Path(filename).read_text(encoding="utf-8-sig"), parse_float=str, parse_constant=no_constant)


def d(value: Any, name: str, allow_negative: bool = False) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, str):
        raise ContractError(f"{name} must be a decimal string (never float/number)")
    try:
        parsed = Decimal(value)
    except (InvalidOperation, ValueError) as exc:
        raise ContractError(f"invalid decimal in {name}") from exc
    if not parsed.is_finite() or (parsed < 0 and not allow_negative):
        raise ContractError(f"nonfinite/negative decimal in {name}")
    return parsed


def reject_unknown_keys(obj: Dict[str, Any], keys: set[str], where: str) -> None:
    if not isinstance(obj, dict):
        raise ContractError(f"{where} must be an object")
    extra = set(obj) - keys
    if extra:
        raise ContractError(f"unknown keys at {where}: {sorted(extra)}")


def required(obj: dict, key: str, typ: type, where: str):
    value = obj.get(key)
    if not isinstance(value, typ) or (typ is str and not value.strip()):
        raise ContractError(f"{where}.{key} missing or invalid")
    return value


def unique_records(records: list, where: str) -> dict:
    if not isinstance(records, list):
        raise ContractError(f"{where} must be array")
    ret = {}
    for r in records:
        if not isinstance(r, dict):
            raise ContractError(f"{where} item must be object")
        i = required(r, "id", str, where)
        if i in ret:
            raise ContractError(f"duplicate {where} id {i}")
        ret[i] = r
    return ret


def compute_area(component: dict) -> str | None:
    dims = component.get("dimensions")
    if dims is None:
        return None
    reject_unknown_keys(dims, {"length", "width", "unit"}, "dimensions")
    if dims.get("unit") != "m":
        raise ContractError("dimensions unit must be 'm'")
    length = d(dims.get("length"), "dimensions.length")
    width = d(dims.get("width"), "dimensions.width")
    if not length or not width:
        raise ContractError("positive dimensions required")
    with localcontext() as ctx:
        ctx.prec = 50
        return format(length * width, "f")


def validate_solution(solution: dict, policy: dict) -> dict:
    if not isinstance(solution, dict) or not isinstance(policy, dict):
        raise ContractError("solution and policy must be JSON objects")
    reject_unknown_keys(solution, {"schema_version", "case_id", "revision", "domain", "model_provenance", "evidence", "needs", "requirements", "components", "relations", "alternatives", "selected_alternative_id", "gates", "source_hash", "notes"}, "solution")
    if solution.get("schema_version") != SCHEMA_VERSION:
        raise ContractError("unsupported schema_version")
    if solution.get("domain") not in policy.get("supported_domains", []):
        raise ContractError("domain unsupported by policy")
    required(solution, "case_id", str, "solution")
    if type(solution.get("revision")) is not int or solution["revision"] < 1:
        raise ContractError("revision must be positive integer")
    provenance = required(solution, "model_provenance", dict, "solution")
    reject_unknown_keys(provenance, {"provider", "model", "generated_at", "prompt_version"}, "model_provenance")
    if provenance.get("provider") not in ["openai", "anthropic", "human", "other"]:
        raise ContractError("invalid provider")
    for k in ("model", "generated_at", "prompt_version"):
        required(provenance, k, str, "model_provenance")
    evidence = unique_records(solution.get("evidence"), "evidence")
    for x in evidence.values():
        reject_unknown_keys(x, {"id", "source", "status", "observed_at", "available_at", "description"}, "evidence")
        required(x, "source", str, "evidence")
        if x.get("status") not in STATUSES:
            raise ContractError("invalid evidence status")
    needs = unique_records(solution.get("needs"), "needs")
    for x in needs.values():
        reject_unknown_keys(x, {"id", "description", "evidence_ids", "status"}, "need")
        required(x, "description", str, "need")
        if x.get("status") not in STATUSES:
            raise ContractError("invalid need status")
        for eid in x.get("evidence_ids", []):
            if eid not in evidence: raise ContractError(f"unknown need evidence {eid}")
    reqs = unique_records(solution.get("requirements"), "requirements")
    for x in reqs.values():
        reject_unknown_keys(x, {"id", "need_ids", "description", "verification", "status", "critical", "evidence_ids"}, "requirement")
        required(x, "description", str, "requirement")
        required(x, "verification", str, "requirement")
        if x.get("status") not in STATUSES or type(x.get("critical")) is not bool:
            raise ContractError("invalid requirement status/critical")
        if not x.get("need_ids"):
            raise ContractError(f"requirement {x['id']} has no need origin")
        for nid in x["need_ids"]:
            if nid not in needs: raise ContractError(f"unknown requirement need {nid}")
        for eid in x.get("evidence_ids", []):
            if eid not in evidence: raise ContractError(f"unknown requirement evidence {eid}")
    components = unique_records(solution.get("components"), "components")
    component_areas = {}
    for c in components.values():
        reject_unknown_keys(c, {"id", "name", "requirement_ids", "parent_id", "dimensions", "quantity", "unit", "status", "evidence_ids"}, "component")
        required(c, "name", str, "component")
        if c.get("status") not in STATUSES:
            raise ContractError("invalid component status")
        if not c.get("requirement_ids"):
            raise ContractError(f"component {c['id']} has no linked requirement")
        for rid in c["requirement_ids"]:
            if rid not in reqs: raise ContractError(f"unknown component requirement {rid}")
        for eid in c.get("evidence_ids", []):
            if eid not in evidence: raise ContractError(f"unknown component evidence {eid}")
        parent = c.get("parent_id")
        if parent is not None and (parent not in components or parent == c["id"]):
            raise ContractError("invalid component parent")
        if c.get("quantity") is not None: d(c["quantity"], "component.quantity")
        if c.get("quantity") is not None: required(c, "unit", str, "component")
        if c.get("dimensions") is not None:
            if c.get("status") == "unknown":
                raise ContractError("unknown component may not declare measured dimensions")
            component_areas[c["id"]] = compute_area(c)
    for start in components:
        seen = set(); cur = start
        while cur is not None:
            if cur in seen: raise ContractError("component parent cycle")
            seen.add(cur); cur = components[cur].get("parent_id")
    relations = solution.get("relations", [])
    if not isinstance(relations, list): raise ContractError("relations must be array")
    relseen = set()
    for rel in relations:
        reject_unknown_keys(rel, {"from", "to", "type", "reason"}, "relation")
        a = required(rel, "from", str, "relation"); b = required(rel, "to", str, "relation")
        if a not in components or b not in components or a == b:
            raise ContractError("invalid relation endpoints")
        if rel.get("type") not in policy.get("relationship_types", []):
            raise ContractError("invalid relationship type")
        required(rel, "reason", str, "relation")
        pair = tuple(sorted((a,b)))
        if pair in relseen: raise ContractError("duplicate relation pair")
        relseen.add(pair)
    alts = unique_records(solution.get("alternatives", []), "alternatives")
    for alt in alts.values():
        reject_unknown_keys(alt, {"id", "description", "component_ids", "status"}, "alternative")
        required(alt, "description", str, "alternative")
        for cid in alt.get("component_ids", []):
            if cid not in components: raise ContractError("unknown alternative component")
        if alt.get("status") not in STATUSES:
            raise ContractError("invalid alternative status")
    selected = solution.get("selected_alternative_id")
    if selected is not None and selected not in alts:
        raise ContractError("selected alternative not in alternatives")
    declared_gates = unique_records(solution.get("gates", []), "gates")
    if set(declared_gates) - set(policy.get("gate_ids", [])):
        raise ContractError("unknown gate")
    for gate in declared_gates.values():
        reject_unknown_keys(gate, {"id", "status", "reason"}, "gate")
        if gate.get("status") not in GATES: raise ContractError("invalid gate status")
        required(gate, "reason", str, "gate")
    critical_unknown = sorted(x["id"] for x in reqs.values() if x["critical"] and x["status"] in ["unknown", "estimated"])
    critical_component_unknown = sorted(x["id"] for x in components.values() if x["status"] == "unknown")
    blockers = []
    if critical_unknown: blockers.append("critical_requirements_unresolved")
    if critical_component_unknown: blockers.append("unknown_components")
    if selected is None: blockers.append("no_selected_alternative")
    failed_gates = sorted(x["id"] for x in declared_gates.values() if x["status"] != "pass")
    if failed_gates: blockers.append("unpassed_gates")
    if set(policy["gate_ids"]) - set(declared_gates): blockers.append("gates_not_recorded")
    computed_gates = []
    for gid in policy["gate_ids"]:
        g = declared_gates.get(gid)
        proposed = g["status"] if g else "pending"
        actual = proposed
        if gid == "G-S2" and critical_unknown: actual = "pending"
        if gid == "G-S3" and critical_component_unknown: actual = "pending"
        if gid == "G-S4" and selected is None: actual = "pending"
        if gid == "G-S5" and (critical_unknown or critical_component_unknown or selected is None): actual = "pending"
        if proposed == "pass" and actual != "pass": blockers.append(f"gate_overridden:{gid}")
        computed_gates.append({"id":gid,"status":actual,"declared":proposed})
    ready = not blockers and all(x["status"] == "pass" for x in computed_gates)
    return {"schema_version":"SPEKTR-VALIDATION-0.2.0", "case_id":solution["case_id"], "revision":solution["revision"], "solution_sha256":sha256(solution), "component_areas_m2":component_areas, "critical_unknown_requirement_ids":critical_unknown, "blockers":sorted(set(blockers)), "gates":computed_gates, "handoff_eligible":ready, "human_approval_required":True}


def validate_file(solution_path: str | Path, policy_path: str | Path = ROOT / "policies" / "policy.json") -> dict:
    return validate_solution(read_json(solution_path), read_json(policy_path))
