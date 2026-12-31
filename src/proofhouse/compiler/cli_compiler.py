"""The one ``proofhouse`` command tree: compile, validate, inspect, adapters, doctor,
evaluate-product, closed-loop-bridged-008, hosted-compile/view/export/delete,
missionrig-generate, workspace-consume, execute-openai, route/assay/proof, plus
``case`` (and its ``optimize`` alias), ``models``, ``install-skill``,
``uninstall-skill``, ``demo`` (``optimize.cli``) and ``eval``, ``scan``,
``parts`` (``proofhouse.cli``, whose ``main`` both console scripts call).

The CLI owns argument parsing, file/stdin/stdout handling, envelope
serialization, and exit-code mapping only. All parsing, normalization,
validation, compilation, capability resolution, and environment checks
live in `api.py`; this module never duplicates that logic
(Compiler Invariant #13). The legacy harness commands (`report`, `loadouts`,
`compile-loadout`, `generate`, `validate --dataset`) live under `eval`; their
old top-level forms fail with a one-line pointer.
`execute-openai` is fail-closed opt-in live execution, not closed-loop.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import asdict
from pathlib import Path

from ..cli import LEGACY_FORMS, add_harness_commands, legacy_form_pointer
from ..optimize.cli import add_local_commands, LOCAL_COMMANDS
from . import api, paths
from .contracts import CONTRACT_VERSION, CompileOptions, Diagnostic, ResultEnvelope
from .diagnostics import DiagnosticFactory, DiagnosticRegistry
from .eval_aggregate import Aggregation
from .eval_dataset import reject_duplicate_keys
from .eval_product import ProductEvalRequest, evaluate_product
from .execution import LiveOpenAIRequest, LiveRunRequest, execute_on_provider, execute_openai
from ..hosts_cli import add_host_commands
from ..live_cli import add_live_commands
from ..loop_cli import add_loop_commands
from ..referee_cli import add_referee_commands
from ..compare_cli import add_compare_commands
from ..train_cli import add_train_commands
from ..addons_cli import add_addon_commands
from ..deploy_cli import add_deploy_commands
from ..setup_cli import add_setup_commands
from ..agent_server import add_agent_server_command
from ..mcp_server import add_mcp_command
from ..connect import add_connect_command
from ..ui import add_ui_command
from ..media_cli import add_media_commands
from ..watch_cli import add_watch_commands
from .hosted_slice import HostedSlice, HostedSliceError, HostedStore, ViewMode
from .missionrig import (
    WorkspaceWritebackError,
    generate_mission,
    render_mission,
    workspace_consume,
    workspace_writeback_ir,
)
from .resource_bounds import MAX_INPUT_BYTES
from .sink import DirectorySink, InMemorySink

EXIT_SUCCESS = 0
EXIT_USAGE_ERROR = 2
EXIT_VALIDATION_FAILURE = 3
EXIT_CAPABILITY_UNSUPPORTED = 4
EXIT_COMPILATION_FAILURE = 5
EXIT_ADAPTER_FAILURE = 6
EXIT_ENVIRONMENT_FAILURE = 7
EXIT_INTERNAL_ERROR = 8

EXPERIMENTAL_COMMANDS = frozenset({
    "hosted-compile", "hosted-view", "hosted-export", "hosted-delete",
    "missionrig-generate", "workspace-consume",
})

_CODE_TO_EXIT: dict[str, int] = {
    "PRG-NORMALIZATION-0001": EXIT_VALIDATION_FAILURE,
    "PRG-VALIDATION-0001": EXIT_VALIDATION_FAILURE,
    "PRG-VALIDATION-0002": EXIT_VALIDATION_FAILURE,
    "PRG-VALIDATION-0003": EXIT_VALIDATION_FAILURE,
    "PRG-VALIDATION-0004": EXIT_VALIDATION_FAILURE,
    "PRG-CAPABILITY-0001": EXIT_CAPABILITY_UNSUPPORTED,
    "PRG-OPTIMIZATION-0001": EXIT_COMPILATION_FAILURE,
    "PRG-SAFETY-0001": EXIT_COMPILATION_FAILURE,
    "PRG-ADAPTER-0001": EXIT_ADAPTER_FAILURE,
    "PRG-ADAPTER-0002": EXIT_ADAPTER_FAILURE,
    "PRG-ENVIRONMENT-0001": EXIT_ENVIRONMENT_FAILURE,
    "PRG-CLI-0001": EXIT_USAGE_ERROR,
}


def _exit_code_for(diagnostics: tuple[Diagnostic, ...]) -> int:
    errors = [d for d in diagnostics if d.severity == "error"]
    if not errors:
        return EXIT_SUCCESS
    codes = {_CODE_TO_EXIT.get(d.code, EXIT_INTERNAL_ERROR) for d in errors}
    return min(codes)


def _read_input(input_arg: str) -> bytes:
    if input_arg == "-":
        data = sys.stdin.buffer.read(MAX_INPUT_BYTES + 1)
    else:
        path = Path(input_arg)
        if path.stat().st_size > MAX_INPUT_BYTES:
            raise ValueError("EVR-RES-0001: input exceeds MAX_INPUT_BYTES")
        data = path.read_bytes()
    if len(data) > MAX_INPUT_BYTES:
        raise ValueError("EVR-RES-0001: input exceeds MAX_INPUT_BYTES")
    return data


def _emit(envelope: ResultEnvelope, *, as_json: bool) -> None:
    if as_json:
        sys.stdout.write(json.dumps(envelope.to_dict(), sort_keys=True))
        sys.stdout.write("\n")
        return

    print(f"{envelope.command}: {envelope.status}", file=sys.stdout)
    for diag in envelope.diagnostics:
        print(f"  [{diag.severity}] {diag.code} {diag.source.json_pointer}: {diag.message}", file=sys.stdout)
    if envelope.command == "compile" and envelope.status != "error":
        for artifact in envelope.data.get("artifacts", []):
            location = artifact.get("path") or f"<in-memory sha256:{artifact['sha256'][:12]}...>"
            print(f"  artifact: {artifact['name']} -> {location}", file=sys.stdout)


def _cli_diagnostic(message: str, document: str) -> Diagnostic:
    factory = DiagnosticFactory(
        DiagnosticRegistry(paths.DIAGNOSTIC_REGISTRY_PATH),
        paths.DIAGNOSTIC_CONTRACT_SCHEMA_PATH,
    )
    return factory.emit(
        code="PRG-CLI-0001",
        phase="cli",
        message=message,
        document=document,
        json_pointer="",
    )


def _cli_error(command: str, message: str, document: str, *, as_json: bool) -> int:
    diagnostic = _cli_diagnostic(message, document)
    envelope = ResultEnvelope(
        contract_version=CONTRACT_VERSION,
        command=command,
        status="error",
        data={},
        diagnostics=(diagnostic,),
    )
    _emit(envelope, as_json=as_json)
    return _exit_code_for(envelope.diagnostics)


def _load_strict_json(raw: bytes) -> object:
    """Parse input JSON; a repeated key, bad UTF-8, bad JSON or runaway nesting is a ValueError."""
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=reject_duplicate_keys)
    except RecursionError:
        raise ValueError("invalid JSON (nested too deeply)") from None
    except ValueError as exc:
        raise ValueError(f"invalid JSON ({exc})") from None


def _product_result_to_data(result: object) -> dict:
    return json.loads(json.dumps(asdict(result)))


def _closed_loop_product_eval(args: argparse.Namespace) -> ProductEvalRequest | int | None:
    dataset = args.product_eval_dataset
    rubric = args.product_eval_rubric
    if dataset is None and rubric is None:
        return None
    if dataset is None or rubric is None:
        present = dataset if dataset is not None else rubric
        return _cli_error(
            "closed-loop",
            "closed-loop product eval requires both --product-eval-dataset and --product-eval-rubric",
            str(present),
            as_json=args.json,
        )
    dataset_path = Path(dataset)
    rubric_path = Path(rubric)
    if not dataset_path.is_file():
        return _cli_error(
            "closed-loop",
            f"product-eval dataset not found: {dataset_path}",
            str(dataset_path),
            as_json=args.json,
        )
    if not rubric_path.is_file():
        return _cli_error(
            "closed-loop",
            f"product-eval rubric not found: {rubric_path}",
            str(rubric_path),
            as_json=args.json,
        )
    aggregation: Aggregation = "any_fail"
    return ProductEvalRequest(
        baseline_digest=None,
        candidate_digest="sha256:pending",
        dataset_path=dataset_path,
        rubric_path=rubric_path,
        aggregation=aggregation,
        baseline_required=False,
        baseline_primary=None,
        network_used=False,
        compile_ok=True,
        security_ok=True,
    )


def _cmd_validate(args: argparse.Namespace) -> int:
    raw = _read_input(args.input)
    envelope = api.validate(raw, source_document=args.input)
    _emit(envelope, as_json=args.json)
    return _exit_code_for(envelope.diagnostics)


def _cmd_inspect(args: argparse.Namespace) -> int:
    raw = _read_input(args.input)
    envelope = api.inspect(raw, source_document=args.input)
    _emit(envelope, as_json=args.json)
    return _exit_code_for(envelope.diagnostics)


def _cmd_compile(args: argparse.Namespace) -> int:
    raw = _read_input(args.input)
    sink = DirectorySink(args.output) if args.output else InMemorySink()
    envelope = api.compile(
        raw,
        adapter_id=args.adapter,
        adapter_version=args.adapter_version,
        options=CompileOptions(offline=True),
        sink=sink,
        source_document=args.input,
    )
    _emit(envelope, as_json=args.json)
    return _exit_code_for(envelope.diagnostics)


def _cmd_adapters(args: argparse.Namespace) -> int:
    envelope = api.list_adapters()
    _emit(envelope, as_json=args.json)
    return EXIT_SUCCESS


def _cmd_doctor(args: argparse.Namespace) -> int:
    envelope = api.doctor()
    _emit(envelope, as_json=args.json)
    return _exit_code_for(envelope.diagnostics)


def _cmd_closed_loop(args: argparse.Namespace) -> int:
    from .closed_loop import ClosedLoopOptions, closed_loop_from_json

    product_eval = _closed_loop_product_eval(args)
    if isinstance(product_eval, int):
        return product_eval

    raw = _read_input(args.input)
    result = closed_loop_from_json(
        raw,
        ClosedLoopOptions(
            repair_budget=args.repair_budget,
            network_allowed=False,
            enable_model_suggestions=args.enable_model_suggestions,
            product_eval=product_eval,
        ),
    )
    payload = {
        "command": "closed-loop",
        "status": result.status,
        "diagnostics": result.diagnostics,
        "evidence_bundle": result.evidence_bundle,
    }
    if args.json:
        sys.stdout.write(json.dumps(payload, sort_keys=True))
        sys.stdout.write("\n")
    else:
        print(f"closed-loop: {result.status}")
        for code in result.diagnostics:
            print(f"  [{code}]")
        print(f"  requirements: {result.evidence_bundle.get('requirement_ids')}")
        product_stage = (result.evidence_bundle.get("stages") or {}).get("product_evaluation") or {}
        if product_stage.get("candidate_binding"):
            print(f"  candidate_binding: {product_stage['candidate_binding']}")
        print(f"  failed_attempts: {len(result.failed_attempts)}")
    if result.status == "PASS":
        return EXIT_SUCCESS
    if result.status in {"BLOCKED", "UNRESOLVED_DEFECT"}:
        return EXIT_COMPILATION_FAILURE
    return EXIT_VALIDATION_FAILURE


def _cmd_closed_loop_bridged_008(args: argparse.Namespace) -> int:
    from .closed_loop import ClosedLoopOptions
    from .requirements_ir_bridge import closed_loop_from_bridged_008

    raw = _read_input(args.input)
    try:
        artifacts = _load_strict_json(raw)
    except ValueError as exc:
        return _cli_error("closed-loop-bridged-008", str(exc), args.input, as_json=args.json)
    result = closed_loop_from_bridged_008(
        artifacts,
        ClosedLoopOptions(repair_budget=args.repair_budget, network_allowed=False),
    )
    payload = {
        "command": "closed-loop-bridged-008",
        "status": result.status,
        "requirements_compile_status": result.requirements_compile_status,
        "diagnostics": result.diagnostics,
        "evidence_bundle": result.evidence_bundle,
    }
    if args.json:
        sys.stdout.write(json.dumps(payload, sort_keys=True))
        sys.stdout.write("\n")
    else:
        print(f"closed-loop-bridged-008: {result.status}")
        print(f"  requirements_compile_status: {result.requirements_compile_status}")
        for code in result.diagnostics:
            print(f"  [{code}]")
        print(f"  requirements: {result.evidence_bundle.get('requirement_ids')}")
    if result.status == "PASS":
        return EXIT_SUCCESS
    if result.status in {"BLOCKED", "UNRESOLVED_DEFECT", "REFUSED"}:
        return EXIT_COMPILATION_FAILURE
    return EXIT_VALIDATION_FAILURE


def _cmd_compile_requirements(args: argparse.Namespace) -> int:
    from .api import compile_requirements_input

    raw = _read_input(args.input)
    try:
        payload = _load_strict_json(raw)
    except ValueError as exc:
        return _cli_error("compile-requirements", str(exc), args.input, as_json=args.json)
    result = compile_requirements_input(payload)
    payload_out = result.to_dict()
    if args.json:
        sys.stdout.write(json.dumps(payload_out, sort_keys=True))
        sys.stdout.write("\n")
    else:
        print(f"compile-requirements: {result.status}")
        for code in result.reason_codes:
            print(f"  [{code}]")
    if result.status in {"SUCCESS", "PARTIAL"}:
        return EXIT_SUCCESS
    if result.status == "INVALID_OUTPUT":
        return EXIT_VALIDATION_FAILURE
    return EXIT_COMPILATION_FAILURE


def _cmd_evaluate_product(args: argparse.Namespace) -> int:
    dataset_path = Path(args.dataset)
    rubric_path = Path(args.rubric)
    if not dataset_path.is_file():
        return _cli_error(
            "evaluate-product",
            f"dataset not found: {dataset_path}",
            str(dataset_path),
            as_json=args.json,
        )
    if not rubric_path.is_file():
        return _cli_error(
            "evaluate-product",
            f"rubric not found: {rubric_path}",
            str(rubric_path),
            as_json=args.json,
        )
    aggregation: Aggregation = args.aggregation
    request = ProductEvalRequest(
        baseline_digest=args.baseline_digest,
        candidate_digest=args.candidate_digest,
        dataset_path=dataset_path,
        rubric_path=rubric_path,
        aggregation=aggregation,
        baseline_required=args.baseline_digest is not None or args.baseline_primary is not None,
        baseline_primary=args.baseline_primary,
        network_used=False,
        compile_ok=True,
        security_ok=True,
        required_req_ids=tuple(args.require_req),
    )
    try:
        result = evaluate_product(request)
    except (OSError, ValueError) as exc:
        return _cli_error(
            "evaluate-product",
            str(exc),
            str(dataset_path),
            as_json=args.json,
        )
    data = _product_result_to_data(result)
    envelope = ResultEnvelope(
        contract_version=CONTRACT_VERSION,
        command="evaluate-product",
        status="success",
        data=data,
        diagnostics=(),
    )
    _emit(envelope, as_json=args.json)
    return EXIT_SUCCESS


def _cmd_hosted_compile(args: argparse.Namespace) -> int:
    raw = _read_input(args.input)
    try:
        intake = _load_strict_json(raw)
    except ValueError as exc:
        return _cli_error("hosted-compile", str(exc), args.input, as_json=args.json)
    store = HostedStore(Path(args.store), tenant_id=args.tenant)
    slice_ = HostedSlice(store)
    try:
        record = slice_.compile_intake(intake, tenant_id=args.tenant)
    except HostedSliceError as exc:
        return _cli_error("hosted-compile", f"{exc.code}: {exc.message}", args.input, as_json=args.json)
    payload = record.to_dict()
    if args.json:
        sys.stdout.write(json.dumps(payload, sort_keys=True) + "\n")
    else:
        print(f"hosted-compile: {record.status} {record.project_id}")
    return EXIT_SUCCESS if record.status == "PASS" else EXIT_COMPILATION_FAILURE


def _cmd_hosted_view(args: argparse.Namespace) -> int:
    mode: ViewMode = args.mode
    store = HostedStore(Path(args.store), tenant_id=args.tenant)
    slice_ = HostedSlice(store)
    try:
        view = slice_.view(args.project_id, mode, tenant_id=args.tenant)
    except HostedSliceError as exc:
        return _cli_error("hosted-view", f"{exc.code}: {exc.message}", args.project_id, as_json=args.json)
    if args.json:
        sys.stdout.write(json.dumps(view, sort_keys=True) + "\n")
    else:
        print(f"hosted-view: {view['mode']} {view['project_id']} {view.get('ir_sha256')}")
    return EXIT_SUCCESS


def _cmd_hosted_export(args: argparse.Namespace) -> int:
    store = HostedStore(Path(args.store), tenant_id=args.tenant)
    slice_ = HostedSlice(store)
    try:
        package = slice_.export_project(args.project_id, tenant_id=args.tenant)
    except HostedSliceError as exc:
        return _cli_error("hosted-export", f"{exc.code}: {exc.message}", args.project_id, as_json=args.json)
    if args.json:
        sys.stdout.write(json.dumps(package, sort_keys=True) + "\n")
    else:
        print(f"hosted-export: {package['project_id']}")
    return EXIT_SUCCESS


def _cmd_hosted_delete(args: argparse.Namespace) -> int:
    store = HostedStore(Path(args.store), tenant_id=args.tenant)
    slice_ = HostedSlice(store)
    try:
        slice_.delete_project(args.project_id, tenant_id=args.tenant)
    except HostedSliceError as exc:
        return _cli_error("hosted-delete", f"{exc.code}: {exc.message}", args.project_id, as_json=args.json)
    if args.json:
        sys.stdout.write(json.dumps({"status": "DELETED", "project_id": args.project_id}, sort_keys=True) + "\n")
    else:
        print(f"hosted-delete: {args.project_id}")
    return EXIT_SUCCESS


def _cmd_missionrig_generate(args: argparse.Namespace) -> int:
    evidence = json.loads(Path(args.evidence).read_text(encoding="utf-8"))
    intake = json.loads(Path(args.intake).read_text(encoding="utf-8"))
    mission = generate_mission(evidence, intake)
    if args.output:
        Path(args.output).write_text(json.dumps(mission, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    if args.json:
        sys.stdout.write(json.dumps(mission, sort_keys=True) + "\n")
    else:
        sys.stdout.write(render_mission(mission))
    return EXIT_SUCCESS


def _cmd_workspace_consume(args: argparse.Namespace) -> int:
    mission = json.loads(Path(args.mission).read_text(encoding="utf-8"))
    if args.writeback_ir:
        try:
            workspace_writeback_ir({}, {})
        except WorkspaceWritebackError as exc:
            return _cli_error("workspace-consume", f"{exc.code}: {exc.message}", args.mission, as_json=args.json)
    consumed = workspace_consume(mission)
    if args.json:
        sys.stdout.write(json.dumps(consumed, sort_keys=True) + "\n")
    else:
        print(f"workspace-consume: {consumed['status']} mutate_ir={consumed['may_mutate_ir']}")
    return EXIT_SUCCESS


COMPILER_COMMANDS = frozenset({
    "validate",
    "inspect",
    "compile",
    "adapters",
    "doctor",
    "closed-loop",
    "compile-requirements",
    "evaluate-product",
    "closed-loop-bridged-008",
    "execute-openai",
    "route",
    "assay",
    "proof",
    "hosted-compile",
    "hosted-view",
    "hosted-export",
    "hosted-delete",
    "missionrig-generate",
    "workspace-consume",
    "eval",
    "scan",
    "parts",
}) | LOCAL_COMMANDS | frozenset(LEGACY_FORMS)


def _ask_on_terminal(question: str, options: tuple[str, ...]) -> str:
    print(f"{question} ({' / '.join(options)})", file=sys.stderr)
    sys.stderr.write("> ")
    sys.stderr.flush()
    return sys.stdin.readline().strip()


def _overseer(argv_list: list[str]) -> int:
    """``proofhouse "<objective>" [--provider ID --model NAME [--max-cost-usd N]] [--case DIR] [--json]``.

    With ``--provider`` the model picks the kind of thing to make (through the
    spend gate); without it the built-in rules pick, offline. When the goal
    could fairly be two kinds and a person is at the terminal, one short
    question is asked on stderr. Stdout is the decision, as ``route`` prints
    it; what the overseer then did (a case opened, or a "no part yet" demand
    record) is one line on stderr.
    """
    from ..optimize.case import CaseError
    from .orchestration.overseer import DEFAULT_MODEL, oversee

    parser = argparse.ArgumentParser(prog='proofhouse "<objective>"', add_help=False)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--case", default=None)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--provider", default=None)
    parser.add_argument("--max-cost-usd", default=None)
    try:
        args = parser.parse_args(argv_list[1:])
    except SystemExit:
        return EXIT_USAGE_ERROR
    if args.provider and args.model == DEFAULT_MODEL:
        print("error: name the model that picks (--model)", file=sys.stderr)
        return EXIT_USAGE_ERROR
    try:
        result = oversee(
            argv_list[0],
            case_dir=Path(args.case) if args.case else None,
            model=args.model,
            provider=args.provider,
            max_cost_usd=args.max_cost_usd,
            ask=_ask_on_terminal if sys.stdin.isatty() else None,
        )
    except CaseError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE_ERROR
    code = _emit_route_decision(result.decision, as_json=args.json)
    if result.case_dir is not None:
        print(
            f"overseer: opened a {result.decision.artifact_class} case at {result.case_dir.resolve()}; "
            "continue it with proofhouse case ...",
            file=sys.stderr,
        )
    elif result.note is not None:
        print(f"overseer: {result.note}; recorded in {result.demand_record}", file=sys.stderr)
    elif result.demand_record is not None:
        print(
            f"overseer: no part yet for {result.decision.artifact_class}; recorded in {result.demand_record}",
            file=sys.stderr,
        )
    return code


def _emit_route_decision(decision: object, *, as_json: bool) -> int:
    payload = decision.to_dict()  # type: ignore[attr-defined]
    if as_json:
        sys.stdout.write(json.dumps(payload, sort_keys=True))
        sys.stdout.write("\n")
    else:
        print(f"route: {payload['artifact_class']}")
        print(f"  ship_walk: {payload['ship_walk']}")
        print(f"  {payload['rationale']}")
    return EXIT_SUCCESS


def _cmd_route(args: argparse.Namespace) -> int:
    from .orchestration.route import RouteRequest, route

    try:
        constraints = json.loads(args.constraints) if args.constraints else {}
    except json.JSONDecodeError:
        return _cli_error("route", "constraints must be a JSON object", "-", as_json=args.json)
    if not isinstance(constraints, dict):
        return _cli_error("route", "constraints must be a JSON object", "-", as_json=args.json)
    return _emit_route_decision(route(RouteRequest(args.objective, constraints)), as_json=args.json)


def _load_claims(path: str) -> tuple["Claim", ...]:
    """Read a claims file: a JSON array of claim objects, each with every Claim field."""
    from .orchestration.claim_ledger import Claim

    try:
        raw = json.loads(Path(path).read_bytes().decode("utf-8"))
    except ValueError as exc:  # bad UTF-8 or bad JSON
        raise ValueError(f"claims file {path} is not valid JSON: {exc}") from None
    if not isinstance(raw, list):
        raise ValueError(f"claims file {path} must hold a JSON array of claims, not {type(raw).__name__}")
    claims = []
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ValueError(f"claim {index} in {path} must be a JSON object, not {type(item).__name__}")
        try:
            claims.append(Claim(**item))
        except TypeError as exc:
            raise ValueError(f"claim {index} in {path} is malformed: {exc}") from None
    return tuple(claims)


def _cmd_assay(args: argparse.Namespace) -> int:
    from .orchestration.assay import assay

    try:
        claims = _load_claims(args.claims)
    except ValueError as exc:
        return _cli_error("assay", str(exc), args.claims, as_json=args.json)
    result = assay(claims, rotten_fields=bool(args.rotten_fields))
    payload = {"status": result.status, "claim_ids": [claim.id for claim in result.claims]}
    if args.json:
        sys.stdout.write(json.dumps(payload, sort_keys=True))
        sys.stdout.write("\n")
    else:
        print(f"assay: {result.status}")
    return EXIT_SUCCESS if result.status == "PASS" else EXIT_COMPILATION_FAILURE


def _cmd_proof(args: argparse.Namespace) -> int:
    from .orchestration.proof import run_proof

    # The CLI has no reviewer to run either pass, so no real pass runs and the verdict is UNJUDGED, never SHIP.
    result = run_proof(args.artifact, args.spec, drafting_rationale="", pass_a=None, pass_b=None)
    payload = {"status": result.status, "passes": result.passes, "findings": []}
    if args.json:
        sys.stdout.write(json.dumps(payload, sort_keys=True))
        sys.stdout.write("\n")
    else:
        print(f"proof: {result.status}")
        if result.status == "UNJUDGED":
            print("  no review pass ran (none is wired to this command); nothing was judged")
    return EXIT_SUCCESS if result.status == "SHIP" else EXIT_VALIDATION_FAILURE


def _cmd_execute_openai(args: argparse.Namespace) -> int:
    if args.provider and args.target_url:
        print("error: --target-url cannot be used with --provider", file=sys.stderr)
        return EXIT_USAGE_ERROR
    raw = _read_input(args.input)
    result = execute_on_provider(
        raw,
        LiveRunRequest(
            opt_in=bool(args.opt_in),
            provider=args.provider,
            model=args.model,
            credential_env_name=args.credential_env,
            max_output_tokens=args.max_output_tokens,
            max_cost_usd=args.max_cost_usd,
        ),
    ) if args.provider else execute_openai(
        raw,
        LiveOpenAIRequest(
            opt_in=bool(args.opt_in),
            model=args.model,
            credential_env_name=args.credential_env,
            max_output_tokens=args.max_output_tokens,
            max_cost_usd=args.max_cost_usd,
            target_url=args.target_url,
        ),
    )
    payload = result.to_dict()
    warning = result.envelope.get("cost_warning")
    if isinstance(warning, str):
        print(warning, file=sys.stderr)  # the worst-case bound did not hold for this call
    if args.json:
        sys.stdout.write(json.dumps(payload, sort_keys=True))
        sys.stdout.write("\n")
    else:
        gate = result.envelope.get("admission", {}).get("cost_ceiling", {})
        if gate.get("decision") == "refused" and isinstance(gate.get("message"), str):
            print(gate["message"], file=sys.stdout)  # the spend gate's one-line refusal; nothing was sent
        else:
            print(f"execute-openai: {result.status}", file=sys.stdout)
            for code in result.diagnostics:
                print(f"  [{code}]", file=sys.stdout)
    if result.status == "success":
        return EXIT_SUCCESS
    return EXIT_ENVIRONMENT_FAILURE


def build_parser() -> argparse.ArgumentParser:
    from proofhouse import __version__

    parser = argparse.ArgumentParser(
        prog="proofhouse",
        description="Say what you want, pick any model; Proofhouse makes it, runs it, improves it and keeps every version.",
    )
    parser.add_argument("--version", action="version", version=f"proofhouse {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_validate = subparsers.add_parser("validate", help="Validate a Proofhouse IR document.")
    p_validate.add_argument("input", help="Path to an IR JSON file, or '-' for stdin.")
    p_validate.add_argument("--json", action="store_true", help="Emit a single JSON result envelope.")
    p_validate.set_defaults(func=_cmd_validate)

    p_inspect = subparsers.add_parser("inspect", help="Inspect a Proofhouse IR document without compiling it.")
    p_inspect.add_argument("input", help="Path to an IR JSON file, or '-' for stdin.")
    p_inspect.add_argument("--json", action="store_true", help="Emit a single JSON result envelope.")
    p_inspect.set_defaults(func=_cmd_inspect)

    p_compile = subparsers.add_parser("compile", help="Compile a Proofhouse IR document with a selected adapter.")
    p_compile.add_argument("input", help="Path to an IR JSON file, or '-' for stdin.")
    p_compile.add_argument("--adapter", default="fake", help="Adapter id to compile with (default: fake).")
    p_compile.add_argument("--adapter-version", required=True, help="Exact registered adapter version.")
    p_compile.add_argument("--output", default=None, help="Directory to write artifacts into (default: in-memory).")
    p_compile.add_argument("--json", action="store_true", help="Emit a single JSON result envelope.")
    p_compile.set_defaults(func=_cmd_compile)

    p_adapters = subparsers.add_parser("adapters", help="List registered adapters.")
    p_adapters.add_argument("--json", action="store_true", help="Emit a single JSON result envelope.")
    p_adapters.set_defaults(func=_cmd_adapters)

    p_doctor = subparsers.add_parser("doctor", help="Check the offline compiler environment.")
    p_doctor.add_argument("--json", action="store_true", help="Emit a single JSON result envelope.")
    p_doctor.set_defaults(func=_cmd_doctor)

    p_loop = subparsers.add_parser(
        "closed-loop",
        help=(
            "Offline closed loop (the tested offline path): structured requirements or "
            "plain_language_v0 envelope -> IR -> fake adapter -> eval/repair -> evidence. "
            "Structural checks only; not a live provider and not the full requirements contract."
        ),
    )

    p_loop.add_argument(
        "input",
        help="Path to structured requirements JSON or plain_language_v0 envelope, or '-' for stdin.",
    )
    p_loop.add_argument("--repair-budget", type=int, choices=(0, 1, 2), default=1)
    p_loop.add_argument(
        "--enable-model-suggestions",
        action="store_true",
        default=False,
        help="Opt-in fake model-suggestion sidecar (proposals are not canonical).",
    )
    p_loop.add_argument("--json", action="store_true", help="Emit a single JSON evidence envelope.")
    p_loop.add_argument(
        "--product-eval-dataset",
        default=None,
        help="Opt-in product-eval JSONL dataset (requires --product-eval-rubric).",
    )
    p_loop.add_argument(
        "--product-eval-rubric",
        default=None,
        help="Opt-in product-eval JSON rubric (requires --product-eval-dataset).",
    )
    p_loop.set_defaults(func=_cmd_closed_loop)

    p_req = subparsers.add_parser(
        "compile-requirements",
        help=(
            "Evaluate a canonical requirements-contract artifact JSON, a file/api/simple/developer/prs "
            "envelope, or a plain_language_v0 text envelope (constrained prose; not freeform NLP; "
            "not closed-loop)."
        ),
    )
    p_req.add_argument(
        "input",
        help=(
            "Path to canonical artifact JSON, file/api/simple/developer/prs envelope, "
            "or plain_language_v0 text envelope, or '-' for stdin."
        ),
    )
    p_req.add_argument("--json", action="store_true", help="Emit a single JSON result object.")
    p_req.set_defaults(func=_cmd_compile_requirements)

    p_pe = subparsers.add_parser(
        "evaluate-product",
        help=(
            "Experimental: evaluate imported observations (JSONL cases + rubric) against a candidate. "
            "Oracle compile/security/network checks still rank first; duplicate ids are rejected."
        ),
    )
    p_pe.add_argument("--dataset", required=True, help="Path to JSONL dataset.")
    p_pe.add_argument("--rubric", required=True, help="Path to JSON rubric.")
    p_pe.add_argument("--candidate-digest", required=True, help="Candidate digest (sha256:...).")
    p_pe.add_argument("--baseline-digest", default=None, help="Optional baseline digest.")
    p_pe.add_argument(
        "--baseline-primary",
        type=float,
        default=None,
        help="Optional baseline primary score for regression comparison.",
    )
    p_pe.add_argument(
        "--aggregation",
        default="any_fail",
        choices=("min", "max", "mean", "any_fail", "all_pass"),
        help="Score aggregation (default: any_fail).",
    )
    p_pe.add_argument(
        "--require-req",
        action="append",
        default=[],
        metavar="REQ-ID",
        help="Requirement id the dataset must cover (repeatable); a miss blocks the result.",
    )
    p_pe.add_argument("--json", action="store_true", help="Emit a single JSON result envelope.")
    p_pe.set_defaults(func=_cmd_evaluate_product)

    p_bridge = subparsers.add_parser(
        "closed-loop-bridged-008",
        help=(
            "Bridge a canonical requirements-contract artifact JSON (compile-requirements SUCCESS "
            "or representable PARTIAL) into structured_minimal_v0, then fake closed-loop. "
            "Does not teach closed-loop to parse 008 envelopes; unbridged closed-loop "
            "stays EVR-RQC-0001."
        ),
    )
    p_bridge.add_argument(
        "input",
        help="Path to a canonical requirements-contract artifact JSON, or '-' for stdin.",
    )
    p_bridge.add_argument("--repair-budget", type=int, choices=(0, 1, 2), default=1)
    p_bridge.add_argument("--json", action="store_true", help="Emit a single JSON evidence envelope.")
    p_bridge.set_defaults(func=_cmd_closed_loop_bridged_008)

    p_route = subparsers.add_parser(
        "route",
        help="Experimental: classify the artifact class upstream of IR. Does not compile IR.",
    )
    p_route.add_argument("--objective", required=True, help="Natural-language objective to classify.")
    p_route.add_argument(
        "--constraints",
        default="{}",
        help="JSON object of routing constraints (not IR).",
    )
    p_route.add_argument("--json", action="store_true", help="Emit RouteDecision JSON.")
    p_route.set_defaults(func=_cmd_route)

    p_assay = subparsers.add_parser(
        "assay",
        help="Experimental: evaluate an in-run claim ledger. Offline; caller supplies evidence text.",
    )
    p_assay.add_argument("--claims", required=True, help="Path to JSON array of Claim objects.")
    p_assay.add_argument(
        "--rotten-fields",
        action="store_true",
        default=False,
        help="Require freshness stamps (model IDs, API params, library versions, stack profiles).",
    )
    p_assay.add_argument("--json", action="store_true", help="Emit assay JSON.")
    p_assay.set_defaults(func=_cmd_assay)

    p_proof = subparsers.add_parser(
        "proof",
        help="Experimental: two-pass expand/contract audit. No review pass is wired here, so it reports UNJUDGED.",
    )
    p_proof.add_argument("--artifact", required=True, help="Artifact text to audit.")
    p_proof.add_argument("--spec", required=True, help="Spec text the artifact must satisfy.")
    p_proof.add_argument("--json", action="store_true", help="Emit proof JSON.")
    p_proof.set_defaults(func=_cmd_proof)

    p_exec = subparsers.add_parser(
        "execute-openai",
        help=(
            "Fail-closed opt-in single-request live OpenAI execution. "
            "Not closed-loop. Model, ceilings, and credential env name are "
            "required at call time; --model has no default. Refused before sending when the worst-case "
            "cost estimate is over --max-cost-usd or the model has no price."
        ),
    )
    p_exec.add_argument("input", help="Path to an IR JSON file, or '-' for stdin.")
    p_exec.add_argument("--provider", default=None, help="Configured provider id for the compiled artifact.")
    p_exec.add_argument(
        "--opt-in",
        action="store_true",
        default=False,
        help="Required opt-in. Without this flag the command fail-closes.",
    )
    p_exec.add_argument(
        "--model",
        default=None,
        help="Caller-supplied model id (required at call time; no default).",
    )
    p_exec.add_argument(
        "--credential-env",
        default=None,
        dest="credential_env",
        help="Caller-supplied env var name holding the credential (not a vault).",
    )
    p_exec.add_argument(
        "--max-output-tokens",
        type=int,
        default=None,
        help="Caller-supplied output token ceiling (required at call time).",
    )
    p_exec.add_argument(
        "--max-cost-usd",
        default=None,
        help="Cost ceiling in USD (required). Refused before sending when the worst-case estimate is over it.",
    )
    p_exec.add_argument(
        "--target-url",
        default=None,
        help="Optional URL; must be an allowlisted OpenAI API URL.",
    )
    p_exec.add_argument("--json", action="store_true", help="Emit a JSON execution envelope.")
    p_exec.set_defaults(func=_cmd_execute_openai)

    add_local_commands(subparsers)
    add_live_commands(subparsers)
    add_loop_commands(subparsers)
    add_referee_commands(subparsers)
    add_compare_commands(subparsers)
    add_train_commands(subparsers)
    add_addon_commands(subparsers)
    add_deploy_commands(subparsers)
    add_host_commands(subparsers)
    add_setup_commands(subparsers)
    add_media_commands(subparsers)
    add_watch_commands(subparsers)
    add_agent_server_command(subparsers)
    add_mcp_command(subparsers)
    add_connect_command(subparsers)
    add_ui_command(subparsers)
    add_harness_commands(subparsers)

    if os.environ.get("PROOFHOUSE_EXPERIMENTAL") == "1":
        p_hc = subparsers.add_parser(
            "hosted-compile",
            help="Compile intake through the hosted slice store (stdlib transport; not FastAPI/Next.js).",
        )
        p_hc.add_argument("input", help="Path to structured intake JSON, or '-' for stdin.")
        p_hc.add_argument("--store", required=True, help="Hosted project store directory.")
        p_hc.add_argument(
            "--tenant",
            default="alpha",
            help="Single-tenant alpha label (not isolation). Default: alpha.",
        )
        p_hc.add_argument("--json", action="store_true", help="Emit JSON.")
        p_hc.set_defaults(func=_cmd_hosted_compile)

        p_hv = subparsers.add_parser(
            "hosted-view",
            help="Simple or Developer view of one hosted project. Same IR digest as CLI closed-loop.",
        )
        p_hv.add_argument("project_id", help="Hosted project id.")
        p_hv.add_argument("--mode", required=True, choices=("simple", "developer"))
        p_hv.add_argument("--store", required=True, help="Hosted project store directory.")
        p_hv.add_argument(
            "--tenant",
            default="alpha",
            help="Single-tenant alpha label (not isolation). Default: alpha.",
        )
        p_hv.add_argument("--json", action="store_true", help="Emit JSON.")
        p_hv.set_defaults(func=_cmd_hosted_view)

        p_he = subparsers.add_parser("hosted-export", help="Export a hosted project package.")
        p_he.add_argument("project_id")
        p_he.add_argument("--store", required=True)
        p_he.add_argument(
            "--tenant",
            default="alpha",
            help="Single-tenant alpha label (not isolation). Default: alpha.",
        )
        p_he.add_argument("--json", action="store_true", help="Emit JSON.")
        p_he.set_defaults(func=_cmd_hosted_export)

        p_hd = subparsers.add_parser("hosted-delete", help="Delete a hosted project so the compiler cannot see it.")
        p_hd.add_argument("project_id")
        p_hd.add_argument("--store", required=True)
        p_hd.add_argument(
            "--tenant",
            default="alpha",
            help="Single-tenant alpha label (not isolation). Default: alpha.",
        )
        p_hd.add_argument("--json", action="store_true", help="Emit JSON.")
        p_hd.set_defaults(func=_cmd_hosted_delete)

        p_mg = subparsers.add_parser(
            "missionrig-generate",
            help="Generate a MissionRig mission from Proofhouse evidence (read-only; one profile).",
        )
        p_mg.add_argument("--evidence", required=True, help="Path to evidence bundle JSON.")
        p_mg.add_argument("--intake", required=True, help="Path to intake JSON.")
        p_mg.add_argument("--output", default=None, help="Optional mission JSON output path.")
        p_mg.add_argument("--json", action="store_true", help="Emit JSON instead of markdown.")
        p_mg.set_defaults(func=_cmd_missionrig_generate)

        p_ws = subparsers.add_parser(
            "workspace-consume",
            help="Read-only workspace consume of a MissionRig mission. --writeback-ir fails closed.",
        )
        p_ws.add_argument("--mission", required=True, help="Path to mission JSON.")
        p_ws.add_argument(
            "--writeback-ir",
            action="store_true",
            default=False,
            help="Fail-closed demo: always raises EVR-WS-0001; does not write IR.",
        )
        p_ws.add_argument("--json", action="store_true", help="Emit JSON.")
        p_ws.set_defaults(func=_cmd_workspace_consume)

    return parser


def _make_console_safe() -> None:
    """A narrow Windows console must print a name it cannot encode as ``?``, never crash with a Traceback."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(errors="replace")


START_SCREEN = """\
Proofhouse: say what you want, pick any model, and it asks, makes, tries, judges and improves it.

Start here:
  proofhouse demo make     See a whole make, start to finish. No key, no model, nothing spent.
  proofhouse setup         See what this machine already has (keys, local models, AI apps).
  proofhouse connect       Put Proofhouse inside Claude Code, Cursor or Codex, then just ask in chat.
  proofhouse ui            Open a local page that asks the same questions, with no AI app.

Make your first thing (a model on this machine costs nothing):
  proofhouse make "a skill that writes release notes" --kind skill --provider ollama --model <model>

It makes prompts, skills, agents, rules, MCP servers, hooks, sites, apps, images, video, voice and music.
Every command: proofhouse --help"""


def main(argv: list[str] | None = None) -> int:
    _make_console_safe()
    argv_list = list(sys.argv[1:] if argv is None else argv)
    if not argv_list:  # a bare `proofhouse` is someone's first look: show where to start, not a usage error
        print(START_SCREEN)
        return 0
    if (
        argv_list
        and not argv_list[0].startswith("-")
        and argv_list[0] not in COMPILER_COMMANDS
        and " " in argv_list[0]
    ):
        return _overseer(argv_list)

    pointer = legacy_form_pointer(argv_list)
    if pointer is not None:
        print(pointer, file=sys.stderr)
        return EXIT_USAGE_ERROR

    parser = build_parser()
    try:
        args = parser.parse_args(argv_list)
    except SystemExit as exc:
        # argparse calls sys.exit(2) on usage errors; normalize to our usage exit code.
        return exc.code if isinstance(exc.code, int) else EXIT_USAGE_ERROR
    notice = getattr(args, "deprecation_notice", None)
    if notice:
        print(notice, file=sys.stderr)

    try:
        return args.func(args)
    except (FileNotFoundError, PermissionError, IsADirectoryError, NotADirectoryError, FileExistsError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_USAGE_ERROR
    except ValueError as exc:
        if str(exc).startswith("EVR-RES-0001"):
            print(f"error: {exc}", file=sys.stderr)
            return EXIT_USAGE_ERROR
        raise
    except Exception as exc:  # noqa: BLE001 -- last-resort boundary, never a silent failure
        print(f"internal error: {exc}", file=sys.stderr)
        return EXIT_INTERNAL_ERROR


if __name__ == "__main__":
    raise SystemExit(main())
