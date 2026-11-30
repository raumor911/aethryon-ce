"""Interoperability handoff. FORGARYON owns all price, CapEx/OpEx and deployment math.

Calls the *existing* FORGARYON Universal 0.2.0 engine when an independently
complete FORGARYON execution plan is provided. It never invents unit prices.
"""
from __future__ import annotations
from copy import deepcopy
import json
from pathlib import Path
from typing import Any
from .core import ContractError, sha256, validate_solution, d


def make_handoff(solution: dict, policy: dict, *, mapping: list[dict], forgaryon_plan: dict | None = None, review_verified: bool = False) -> dict:
    verdict = validate_solution(solution, policy)
    components = {x["id"]: x for x in solution["components"]}
    used = set()
    pairs = []
    for pair in mapping:
        if set(pair) != {"spektr_component_id", "forgaryon_node_id"}:
            raise ContractError("mapping keys must be explicit")
        sid = pair["spektr_component_id"]; fid = pair["forgaryon_node_id"]
        if sid not in components or sid in used or not isinstance(fid, str) or not fid:
            raise ContractError("invalid or duplicate SPEKTR mapping")
        used.add(sid); pairs.append({"spektr_component_id":sid,"forgaryon_node_id":fid})
    missing = sorted(x["id"] for x in components.values() if x.get("quantity") is not None and x["id"] not in used)
    blockers = list(verdict["blockers"])
    if missing: blockers.append("unmapped_quantified_components")
    if review_verified is not True: blockers.append("aethryon_review_not_verified")
    if forgaryon_plan is None: blockers.append("forgaryon_plan_missing")
    else:
        if forgaryon_plan.get("schema_version") != "FORGARYON-UQ-2.0.0":
            raise ContractError("FORGARYON plan must use Universal 2.0.0 namespace")
        node_ids = {n["id"] for n in forgaryon_plan.get("nodes", [])}
        if not all(x["forgaryon_node_id"] in node_ids for x in pairs):
            raise ContractError("mapping references missing FORGARYON nodes")
        nodes = {n["id"]: n for n in forgaryon_plan["nodes"]}
        variables = {v["id"]: v for v in forgaryon_plan.get("variables", [])}
        resources = {r["id"]: r for r in forgaryon_plan.get("resources", [])}
        for pair in pairs:
            c = components[pair["spektr_component_id"]]
            n = nodes[pair["forgaryon_node_id"]]
            if "quantity" not in c:
                continue
            if n.get("kind") != "resource_use":
                blockers.append("quantity_mapping_not_resource_use")
                continue
            variable = variables.get(n.get("quantity_variable_id"))
            resource = resources.get(n.get("resource_id"))
            if not variable or not resource:
                raise ContractError("FORGARYON resource/quantity variable missing")
            if c.get("unit") != resource.get("unit"):
                blockers.append("mapped_unit_mismatch")
            if d(c["quantity"], "SPEKTR quantity") != d(variable.get("values", {}).get("base"), "FORGARYON base quantity"):
                blockers.append("mapped_quantity_mismatch")
    return {"schema_version":"AF-SPEKTR-HANDOFF-0.2.0", "case_id":solution["case_id"], "spektr_solution_sha256":verdict["solution_sha256"], "forgaryon_plan_sha256":sha256(forgaryon_plan) if forgaryon_plan is not None else None, "mapping":pairs, "missing_component_ids":missing, "status":"READY_FOR_ENGINE" if not blockers else "BLOCKED", "blockers":sorted(set(blockers)), "external_action_authorized":False, "human_approval_required":True, "aethryon_review_verified":review_verified}


def execute_with_existing_forgaryon(solution: dict, policy: dict, plan: dict, mapping: list[dict], *, review_verified: bool = False) -> dict:
    handoff = make_handoff(solution, policy, mapping=mapping, forgaryon_plan=plan, review_verified=review_verified)
    if handoff["status"] != "READY_FOR_ENGINE":
        return {"handoff":handoff,"forgaryon_result":None}
    try:
        from forgaryon.universal_engine import quantify  # External existing FORGARYON v0.2.0
    except ImportError as exc:
        raise ContractError("Install or add FORGARYON Universal 0.2.0 package on PYTHONPATH") from exc
    result = quantify(deepcopy(plan))
    return {"handoff":handoff,"forgaryon_result":result}
