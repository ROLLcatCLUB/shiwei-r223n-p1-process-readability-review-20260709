from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

REQUIRED = [
    "R223N_P1_teacher_default_reading_draft_v2.md",
    "R223N_P1_teacher_default_reading_draft_v2.html",
    "R223N_P1_process_readability_rules.md",
    "R223N_P1_before_after_compare_with_R223N.md",
    "R223N_P1_report.md",
    "validate_1013R_R223N_P1_process_readability_structuring.py",
    "PACKAGE_MANIFEST.json",
    "README_FOR_GPT_REVIEW.md",
]

BANNED_DEFAULT = ["【小教判断】", "review_view_only", "xiaojiao_judgement_full", "完整组件触发矩阵", "聊天"]
BOUNDARY_FALSE = ["r97b_modified", "ui_modified", "runtime_connected", "provider_model_connected", "database_written", "formal_apply_allowed"]


def strip_code(md):
    return re.sub(r"```.*?```", "", md, flags=re.S)


def paras(md):
    md = strip_code(md)
    return [p.strip() for p in re.split(r"\n\s*\n", md) if p.strip()]


def long_count(md):
    ps = paras(md)
    return sum(1 for p in ps if len(p) > 230), max((len(p) for p in ps), default=0)


def check(cond, msg, failures):
    if not cond:
        failures.append(msg)


def main():
    failures = []
    check_count = 0
    for name in REQUIRED:
        check_count += 1
        check((ROOT / name).exists(), f"missing {name}", failures)

    md = (ROOT / "R223N_P1_teacher_default_reading_draft_v2.md").read_text(encoding="utf-8")
    html = (ROOT / "R223N_P1_teacher_default_reading_draft_v2.html").read_text(encoding="utf-8")
    report = (ROOT / "R223N_P1_report.md").read_text(encoding="utf-8")
    manifest = json.loads((ROOT / "PACKAGE_MANIFEST.json").read_text(encoding="utf-8"))
    source_path = ROOT.parent / "1013R_R223N_CROSS_SAMPLE_CLASSROOM_EVENT_EXPANSION_VALIDATION" / "R223N_teacher_default_reading_draft.md"
    source_md = source_path.read_text(encoding="utf-8")

    check_count += 1
    check(md.count("### （") == 7, "expected 7 event sections", failures)
    check_count += 1
    check(md.count("**课堂展开：**") == 7, "expected 7 classroom expansion blocks", failures)
    for marker in ["① 任务释放", "② 学生观察 / 操作", "③ 教师追问 / 调控", "④ 投屏 / 对比 / 示范", "⑤ 小结 / 过渡"]:
        check_count += 1
        check(md.count(marker) == 7, f"expected marker 7 times: {marker}", failures)
    check_count += 1
    check(md.count("**可能偏差与应对：**") == 7, "expected 7 misconception response blocks", failures)
    check_count += 1
    check(md.count("**下游影响：**") == 7, "expected 7 downstream impact blocks", failures)

    for term in BANNED_DEFAULT:
        check_count += 1
        check(term not in md, f"default draft exposes banned term: {term}", failures)

    src_long, src_max = long_count(source_md)
    p1_long, p1_max = long_count(md)
    check_count += 1
    check(p1_long <= src_long, "long paragraph count increased", failures)
    check_count += 1
    check(p1_max < src_max, "max paragraph length did not decrease", failures)
    check_count += 1
    check("process_readability_structured_teacher_default_draft" in md, "status missing", failures)
    check_count += 1
    check("formal_ui=blocked" in report, "formal UI boundary missing", failures)
    check_count += 1
    check("<div class='process'>" in html, "html lacks process styling", failures)

    boundary = manifest.get("boundary", {})
    for key in BOUNDARY_FALSE:
        check_count += 1
        check(boundary.get(key) is False, f"boundary {key} must be false", failures)

    result = {
        "passed": not failures,
        "check_count": check_count,
        "failed": len(failures),
        "failures": failures,
        "event_count": 7,
        "source_long_paragraphs": src_long,
        "p1_long_paragraphs": p1_long,
        "source_max_paragraph_chars": src_max,
        "p1_max_paragraph_chars": p1_max,
    }
    (ROOT / "validate_1013R_R223N_P1_process_readability_structuring_result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
