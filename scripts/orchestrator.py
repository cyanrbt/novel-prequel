#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

# 允许用户从项目根目录直接执行 ``python3 scripts/orchestrator.py``。
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.prequel.errors import PrequelError, StateValidationError
from scripts.prequel.pipeline import (
    accept_dry_run,
    formal_chapter_paths,
    formal_review_binding_status,
    import_manual_candidate,
    load_config,
    load_voice_profile_status,
    merge_formal_chapters,
    promote_human_draft,
    run_preflight,
)
from scripts.prequel.quality import scan_draft
from scripts.prequel.scene_experiment import (
    load_json_object as load_scene_experiment_json,
    prepare_blind_bundle,
    validate_scene_packet,
)
from scripts.prequel.state_store import load_state
from scripts.prequel.taste_contract import load_taste_contract
from scripts.prequel.prompt_native import validate_prompt_native_project
from scripts.prequel.project import (
    activate_project,
    load_project_spec,
    project_path,
    reset_active_project,
)


def _era_bans(year: int) -> dict:
    registry = json.loads(project_path(PROJECT_ROOT, "canon_registry").read_text(encoding="utf-8"))
    for interval, bans in registry.get("era_bans", {}).items():
        start, end = (int(value) for value in interval.split("-", 1))
        if start <= year <= end:
            return bans
    return {"characters": [], "terms": []}


def command_status(args) -> int:
    spec = load_project_spec(PROJECT_ROOT)
    state = load_state(spec.path("state"))
    chapter = state["chapter"]
    config = load_config(PROJECT_ROOT)
    binding = formal_review_binding_status(PROJECT_ROOT, state, config)
    voice_status = load_voice_profile_status(PROJECT_ROOT, config)
    print(f"{spec.title} 创作状态")
    print(f"状态: {state['machine_state']}")
    if binding["status"] == "VALID":
        print(f"进度: 第{chapter['last_chapter']}章完成 → 第{chapter['next_chapter']}章待写")
        print("正式稿审核绑定: VALID")
    else:
        print(
            f"进度: 第{chapter['last_chapter']}章正式文件存在，"
            f"但不能开始第{chapter['next_chapter']}章"
        )
        print(f"正式稿审核绑定: STALE / {binding.get('reason')}")
    print(f"当前事件: {chapter['current_event_name']} / {chapter['current_phase']}")
    print(f"时间地点: {state['timeline']['current_year']}年 / {state['protagonist']['location']}")
    if voice_status is not None:
        print(f"正向文风画像: {voice_status}")
        if voice_status == "CALIBRATING":
            print("安全下一步: 按 next-chapter 起草试读，或执行 style-calibration 盲选")
    volume = chapter.get("current_volume", 1)
    draft_candidate = (
        spec.path("chapters_dir")
        / f"vol_{volume:02d}"
        / f"draft_chapter_{chapter['next_chapter']:03d}.txt"
    )
    if draft_candidate.is_file():
        rel_draft = draft_candidate.relative_to(PROJECT_ROOT)
        print(f"待审草稿: {rel_draft}（人读通过后可执行 accept --draft 晋升）")
    human_close_read = (
        config.get("workflow_policy", {}).get("production_mode")
        == "human_close_read"
    )
    if not human_close_read:
        chapter_work = spec.path("work_dir") / f"chapter_{chapter['next_chapter']:03d}"
        for attempt in sorted(chapter_work.glob("attempt_*"), reverse=True):
            manifest = attempt / "run_manifest.json"
            if not manifest.exists():
                continue
            runtime = json.loads(manifest.read_text(encoding="utf-8"))
            print(f"运行: {runtime.get('status')} / {runtime.get('current_stage')}")
            print(f"有效候选: {runtime.get('valid_candidates', 0)}")
            if runtime.get("waiting_reason"):
                print(f"等待原因: {runtime['waiting_reason']}")
            break
    return 0


def command_preflight(args) -> int:
    for check in run_preflight(PROJECT_ROOT):
        print(f"[OK] {check}")
    return 0


def command_workflow_check(args) -> int:
    for check in validate_prompt_native_project(PROJECT_ROOT):
        print(f"[OK] {check}")
    return 0


def command_scene_experiment(args) -> int:
    packet = load_scene_experiment_json(args.packet, "场景实验输入")
    checks = validate_scene_packet(PROJECT_ROOT, packet)
    if args.action == "validate":
        for check in checks:
            print(f"[OK] {check}")
        return 0

    required = {
        "contract_first": args.contract_first,
        "simulation_fixed": args.simulation_fixed,
        "simulation_rolling": args.simulation_rolling,
    }
    missing = [name for name, path in required.items() if path is None]
    if missing:
        raise StateValidationError(
            "blind 操作缺少候选路径: " + ", ".join(missing)
        )
    candidates = {
        name: path.read_text(encoding="utf-8")
        for name, path in required.items()
    }
    output = args.output or (
        project_path(PROJECT_ROOT, "work_dir") / "scene-experiments" / packet["experiment_id"]
    )
    bundle = prepare_blind_bundle(
        PROJECT_ROOT,
        packet,
        candidates,
        output,
        seed=args.seed,
    )
    print("[OK] 三候选已匿名化，正式章节与状态未修改")
    print(f"盲评包: {output / 'blind/blind_packet.json'}")
    print(f"状态: {bundle['blind_packet']['workflow_state']}")
    return 0


def _print_review(result: dict) -> None:
    for issue in result["issues"]:
        print(f"[{issue['severity']}] {issue['code']}: {issue['message']} — {issue['evidence']}")
    print(json.dumps(result["metrics"], ensure_ascii=False, indent=2))


def command_lint(args) -> int:
    text = args.path.read_text(encoding="utf-8")
    length_policy = load_config(PROJECT_ROOT).get("chapter_length")
    result = scan_draft(
        text,
        [],
        _era_bans(args.year),
        {"chapter_number": args.chapter, "prohibited_elements": []},
        length_policy=length_policy,
        taste_contract=load_taste_contract(PROJECT_ROOT),
    )
    _print_review(result)
    return 0 if result["passed"] else 2


def command_review(args) -> int:
    state = load_state(project_path(PROJECT_ROOT, "state"))
    length_policy = load_config(PROJECT_ROOT).get("chapter_length")
    paths = formal_chapter_paths(PROJECT_ROOT)
    selected = paths[-args.last :] if args.last else paths
    previous: list[str] = []
    failed = False
    for path in selected:
        number = int(path.stem.split("_")[1])
        result = scan_draft(
            path.read_text(encoding="utf-8"),
            previous[-5:],
            _era_bans(state["timeline"]["current_year"]),
            {"chapter_number": number, "prohibited_elements": []},
            length_policy=length_policy,
            taste_contract=load_taste_contract(PROJECT_ROOT),
        )
        print(f"\n第{number}章: {'PASS' if result['passed'] else 'FAIL'}")
        _print_review(result)
        failed = failed or not result["passed"]
        previous.append(path.read_text(encoding="utf-8"))
    return 2 if failed else 0


def command_merge(args) -> int:
    target, count = merge_formal_chapters(PROJECT_ROOT)
    print(f"[OK] 已原子生成合订本，共{count}章: {target}")
    return 0


def command_accept(args) -> int:
    if args.draft is not None:
        draft_path = None if args.draft is True else Path(args.draft)
        result = promote_human_draft(
            PROJECT_ROOT,
            draft_path=draft_path,
            state_delta_path=args.state_delta,
        )
        print(f"[OK] 已校验红线并原子晋升正式第{result.chapter_number}章")
        print(f"归档记录: {result.workspace}")
        return 0
    result = accept_dry_run(
        PROJECT_ROOT, attempt=args.attempt, candidate=args.candidate
    )
    print(f"[OK] 已重新校验并提升第{result.chapter_number}章")
    print(f"来源工作区: {result.workspace}")
    return 0


def command_manual_import(args) -> int:
    result = import_manual_candidate(
        PROJECT_ROOT,
        args.path,
        plan_attempt=args.plan_attempt,
    )
    manifest = json.loads(
        (result.workspace / "run_manifest.json").read_text(encoding="utf-8")
    )
    provenance = manifest["manual_import"]
    print(f"[OK] 手工稿已导入全新尝试: {result.workspace}")
    print(f"正文SHA-256: {provenance['imported_draft_sha256']}")
    print(
        "下一步: 告诉当前 Agent 阅读 WORKFLOW.md，按 accept-candidate "
        "工作流补齐语义审查、盲读和状态结算工件"
    )
    return 0


def command_recover(args) -> int:
    state_file = project_path(PROJECT_ROOT, "state")
    backup = state_file.with_suffix(".json.bak")
    if not backup.exists():
        raise StateValidationError("没有可用的current.json.bak")
    load_state(backup)
    shutil.copy2(backup, state_file)
    print("[OK] 已从current.json.bak恢复状态")
    return 0


def _positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("必须是正整数")
    return number


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="可配置的事务型创作管道")
    parser.add_argument(
        "--project",
        type=Path,
        help="项目清单或包含 project.json 的故事目录；默认读取根目录 project.json",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    status = sub.add_parser("status", help="查看当前进度")
    status.set_defaults(handler=command_status)

    preflight = sub.add_parser("preflight", help="写作前完整预检")
    preflight.set_defaults(handler=command_preflight)

    workflow_check = sub.add_parser(
        "workflow-check", help="检查平台无关工作流与任务/结果协议"
    )
    workflow_check.set_defaults(handler=command_workflow_check)

    scene_experiment = sub.add_parser(
        "scene-experiment",
        help="验证场景生成机制实验，或把三条路线匿名化后停在人工盲选",
    )
    scene_experiment.add_argument("action", choices=("validate", "blind"))
    scene_experiment.add_argument("--packet", type=Path, required=True)
    scene_experiment.add_argument("--contract-first", type=Path)
    scene_experiment.add_argument("--simulation-fixed", type=Path)
    scene_experiment.add_argument("--simulation-rolling", type=Path)
    scene_experiment.add_argument("--output", type=Path)
    scene_experiment.add_argument("--seed")
    scene_experiment.set_defaults(handler=command_scene_experiment)

    merge = sub.add_parser("merge", help="从已校验的正式章节生成合订本")
    merge.set_defaults(handler=command_merge)

    accept = sub.add_parser("accept", help="重新校验并提升已通过的草稿或工作区尝试")
    accept.add_argument(
        "--draft",
        nargs="?",
        const=True,
        default=None,
        help="直接校验红线并晋升人读草稿（默认当前卷 draft_chapter_NNN.txt，或指定路径）",
    )
    accept.add_argument(
        "--state-delta",
        type=Path,
        help="配合 --draft 使用的可选轻量状态增量 JSON 路径",
    )
    accept.add_argument("--attempt", type=int, help="指定尝试序号；默认选择最新PASS")
    accept.add_argument("--candidate", type=_positive_int, help="人工选择工作区中已通过硬门禁的候选")
    accept.set_defaults(handler=command_accept)

    manual_import = sub.add_parser(
        "manual-import", help="把手工精修稿导入全新、可审计的章节尝试"
    )
    manual_import.add_argument("path", type=Path, help="UTF-8手工精修正文路径")
    manual_import.add_argument(
        "--plan-attempt",
        type=_positive_int,
        required=True,
        help="显式复制并重新验证该尝试的plan.json",
    )
    manual_import.set_defaults(handler=command_manual_import)

    lint = sub.add_parser("lint", help="对指定正文执行确定性检查")
    lint.add_argument("path", type=Path)
    lint.add_argument("--year", type=int, required=True)
    lint.add_argument("--chapter", type=int, required=True)
    lint.set_defaults(handler=command_lint)

    review = sub.add_parser("review", help="批量静态审查正式章节")
    review.add_argument("--last", type=int, default=5)
    review.set_defaults(handler=command_review)

    recover = sub.add_parser("recover", help="从已验证的状态备份恢复")
    recover.set_defaults(handler=command_recover)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    token = None
    try:
        spec = load_project_spec(PROJECT_ROOT, args.project)
        token = activate_project(spec)
        return args.handler(args)
    except PrequelError as exc:
        print(f"[STOP] {exc}", file=sys.stderr)
        return 2
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[STOP] 项目文件无法读取: {exc}", file=sys.stderr)
        return 2
    finally:
        if token is not None:
            reset_active_project(token)


if __name__ == "__main__":
    raise SystemExit(main())
