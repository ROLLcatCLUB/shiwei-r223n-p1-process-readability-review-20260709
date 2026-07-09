from __future__ import annotations

import hashlib
import html
import json
import re
import zipfile
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parents[2]
SOURCE_DIR = REPO_ROOT / "outputs" / "PREP_ROOM_RENDER_CANVAS_DEEPEN_V1" / "1013R_R223N_CROSS_SAMPLE_CLASSROOM_EVENT_EXPANSION_VALIDATION"
STAGE_ID = "1013R_R223N_P1_PROCESS_READABILITY_STRUCTURING"
SOURCE_STAGE_ID = "1013R_R223N_CROSS_SAMPLE_CLASSROOM_EVENT_EXPANSION_VALIDATION"
STANDARD_ID = "GOLDEN_CLASSROOM_EVENT_EXPANSION_STANDARD_V0.1_LOCK_CANDIDATE"
CN_NUM = ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十"]


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def clean(text):
    return str(text).strip().rstrip("。；;")


def join_items(items, limit=None):
    subset = items[:limit] if limit else items
    return "；".join(clean(item) for item in subset)


def md_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(str(cell).replace("\n", "<br>") for cell in row) + " |")
    return "\n".join(lines)


def process_steps(event):
    expected = clean(event["expected_student_responses"][0])
    follow = event["teacher_follow_up_questions"][0]
    scaffold = clean(event["teacher_scaffolding_moves"][0])
    screen = clean(event["screen_trigger"]["content"])
    component = event["component_trigger"]["component_name"]
    solved = clean(event["component_trigger"]["student_problem_solved"])
    evidence = clean(event["evidence_trigger"]["minimum_evidence"])
    return [
        ("① 任务释放", f"教师用一句任务语把问题抛出来：“{event['task_release']}”"),
        ("② 学生观察 / 操作", f"学生先做最小动作，预期能出现：{expected}。教师让学生把看到、摸到或试到的证据指出来。"),
        ("③ 教师追问 / 调控", f"学生说得含糊时，教师追问：“{follow}”追问只抓一个关键点，避免把环节讲散。"),
        ("④ 投屏 / 对比 / 示范", f"需要统一观察标准时，大屏只呈现：{screen}。这里可嵌入一次“{component}”，用于{solved}。"),
        ("⑤ 小结 / 过渡", f"本环节至少留下：{evidence}。随后过渡到下一环节。"),
    ]


def event_section(index, event):
    misconceptions = event["likely_misconceptions_or_failures"][:2]
    rescues = [event["teacher_rescue_strategy"]]
    if len(event["teacher_scaffolding_moves"]) > 1:
        rescues.append(event["teacher_scaffolding_moves"][1])
    step_lines = []
    for title, content in process_steps(event):
        step_lines.append(f"**{title}。** {content}")
    rescue_primary = clean(rescues[0])
    rescue_secondary = clean(rescues[1]) if len(rescues) > 1 else ""
    rescue_block = f"教师应对：{rescue_primary}。"
    if rescue_secondary:
        rescue_block += f"\n\n补充支架：{rescue_secondary}。"
    assessment = join_items(event["assessment_alignment"])
    return f"""
### （{CN_NUM[index - 1]}）{event['event_name']}

**本环节在做什么：** {event['teaching_responsibility']}

**教师关注：** {event['teacher_visible_note']}

**课堂展开：**

{chr(10).join(step + chr(10) for step in step_lines)}

**可能偏差与应对：** 常见偏差：{join_items(misconceptions)}。

{rescue_block}

**证据收束与过渡：** {clean(event['evidence_trigger']['minimum_evidence'])}。{event['transition_chain']}

**下游影响：** 大屏：{clean(event['screen_trigger']['content'])}；学习单：{event['learning_sheet_trigger']['field']}；评价证据：{assessment}。
""".strip()


def build_teacher_md(chain):
    sections = "\n\n".join(event_section(i + 1, event) for i, event in enumerate(chain["events"]))
    return f"""# 《有趣的纸印》课堂事件展开教师稿 v2

```text
stage_id={STAGE_ID}
source_stage_id={SOURCE_STAGE_ID}
standard_id={STANDARD_ID}
status=process_readability_structured_teacher_default_draft
preview_only=true
teacher_confirmed=false
formal_apply_allowed=false
R97B / UI / runtime / prompt / model / db = untouched
```

## 一、阅读说明

R223N 已证明课堂事件展开标准可以迁移到《有趣的纸印》，但默认稿存在长段落阅读疲劳。P1 不改推理链、不删课堂深度，只把教师默认稿整理成“正文态结构化”：每个环节保留连续教案语气，同时用轻编号帮助教师快速抓住任务释放、学生反应、教师追问、投屏示范、证据收束和过渡。

## 二、课时定位

本稿围绕“印痕是版画的独特语言”展开。学生从纸材观察进入肌理制造，再通过试印、印法比较和作品展评，理解纸材、印法和印痕效果之间的关系。教师阅读时先看每个环节的课堂展开轻编号，完整 review ledger 仍在审核包中，不压进默认正文。

## 三、教学过程

{sections}

## 四、确认门

本稿仍为 preview-only。大屏、学习单、组件和评价证据只作为预览建议，不写入正式备课本；教师确认前不得进入正式 UI、R97B 路由、runtime、prompt、provider/model 或数据库。
"""


def build_rules_md():
    return f"""# R223N-P1 课堂过程可读性整理规则

```text
stage_id={STAGE_ID}
target=teacher_default_reading_layer
change_type=process_readability_structuring_only
```

## 目标

把 R223N 的长段落教师默认稿改为正文态结构化，不改变课堂事件链和教学推理。

## 每个环节固定阅读节奏

1. 本环节在做什么：1 到 2 句，说明教学责任；
2. 教师关注：1 句，说明教师最要卡住的点；
3. 课堂展开：用 ① 到 ⑤ 轻编号呈现任务释放、学生动作、教师追问、投屏/示范、证据收束；
4. 可能偏差与应对：只保留 1 到 2 个最高频偏差；
5. 证据收束与过渡：说明最低证据和进入下一环节的路；
6. 下游影响：大屏、学习单、评价证据各一句。

## 禁止

- 不把正文改成卡片墙；
- 不暴露完整 review ledger；
- 不列完整组件触发矩阵；
- 不改 R97B；
- 不接 runtime/model/prompt/db；
- 不 formal apply。
"""


def count_long_paragraphs(md):
    md = re.sub(r"```.*?```", "", md, flags=re.S)
    paras = [p.strip() for p in re.split(r"\n\s*\n", md) if p.strip()]
    return sum(1 for p in paras if len(p) > 230), max((len(p) for p in paras), default=0)


def build_compare_md(source_md, p1_md):
    source_long, source_max = count_long_paragraphs(source_md)
    p1_long, p1_max = count_long_paragraphs(p1_md)
    rows = [
        ["正文长段落数量（>230 字符）", source_long, p1_long, "未增加"],
        ["正文最长段落字符数", source_max, p1_max, "降低单段阅读负担"],
        ["课堂展开轻编号", "无固定编号", "每环节 ①-⑤", "教师能扫读节奏"],
        ["偏差应对", "嵌在长段中", "独立短段", "保留但不压迫"],
        ["下游影响", "完整句较长", "三项短句", "大屏/学习单/评价更易扫读"],
    ]
    return f"""# R223N-P1 与 R223N 默认稿对比

```text
stage_id={STAGE_ID}
source_stage_id={SOURCE_STAGE_ID}
comparison_focus=readability_not_logic_change
```

{md_table(["项目", "R223N", "R223N-P1", "判断"], rows)}

## 结论

P1 没有重写课堂推理链，也没有把教师稿改成卡片墙。它只把长段落改成更稳定的课堂阅读节奏，让教师先抓“我先做什么、学生可能怎样、我怎么接、证据在哪里”。
"""


def build_report_md(source_md, p1_md):
    source_long, source_max = count_long_paragraphs(source_md)
    p1_long, p1_max = count_long_paragraphs(p1_md)
    return f"""# R223N-P1 过程可读性结构化报告

```text
stage_id={STAGE_ID}
R223N=PASS_INITIAL_CROSS_SAMPLE_VALIDATION_WITH_READABILITY_NOTES
R223N-P1=PROCESS_READABILITY_STRUCTURED
teacher_default_reading_layer=IMPROVED_NOT_FINAL_UI
formal_ui=blocked
R97B / UI / runtime / prompt / model / db = untouched
```

## 一、处理内容

P1 只处理教师默认阅读层，不改 R223N 的事件链、来源证据、review ledger 或 23/25 迁移判断。

## 二、可读性变化

```text
source_body_long_paragraphs={source_long}
p1_body_long_paragraphs={p1_long}
source_body_max_paragraph_chars={source_max}
p1_body_max_paragraph_chars={p1_max}
event_count=7
light_numbered_process_sections=7
```

## 三、通过点

- 每个环节都有“本环节在做什么”和“教师关注”；
- 每个环节都有 ① 到 ⑤ 的课堂展开轻编号；
- 学生可能反应、教师追问、投屏/对比/示范、证据收束没有被删掉；
- 偏差应对被压成 1 到 2 个最高频点；
- 下游影响按大屏、学习单、评价证据三句呈现；
- 默认稿没有暴露完整 review ledger 或小教判断。

## 四、边界

不改 R97B，不新增正式 route，不改 frontend/backend，不接 runtime、provider/model、prompt 或 db，不写回 lesson body，不 formal apply。
"""


def md_to_html(md, title):
    body = []
    in_code = False
    in_process = False
    for raw in md.splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if stripped.startswith("```"):
            if in_process:
                body.append("</div>")
                in_process = False
            if not in_code:
                body.append("<pre><code>")
                in_code = True
            else:
                body.append("</code></pre>")
                in_code = False
            continue
        if in_code:
            body.append(html.escape(line) + "\n")
            continue
        if not stripped:
            if in_process:
                body.append("</div>")
                in_process = False
            continue
        if stripped.startswith("#"):
            if in_process:
                body.append("</div>")
                in_process = False
            level = len(stripped) - len(stripped.lstrip("#"))
            text = stripped[level:].strip()
            body.append(f"<h{level}>{html.escape(text)}</h{level}>")
            continue
        if stripped == "**课堂展开：**":
            if in_process:
                body.append("</div>")
            body.append("<div class='process'><p class='process-title'>课堂展开</p>")
            in_process = True
            continue
        if stripped.startswith("**") and "：**" in stripped:
            if in_process:
                body.append("</div>")
                in_process = False
            label, rest = stripped.split("：**", 1)
            label = label.strip("*") + "："
            cls = "focus" if "教师关注" in label else "meta"
            body.append(f"<p class='{cls}'><strong>{html.escape(label)}</strong>{html.escape(rest.strip())}</p>")
            continue
        if stripped.startswith("**①") or stripped.startswith("**②") or stripped.startswith("**③") or stripped.startswith("**④") or stripped.startswith("**⑤"):
            label, rest = stripped.split("**", 2)[1:]
            body.append(f"<p class='step'><span>{html.escape(label)}</span>{html.escape(rest.strip())}</p>")
            continue
        body.append(f"<p>{html.escape(stripped)}</p>")
    if in_process:
        body.append("</div>")
    css = """
body{margin:0;background:#f6f7f4;color:#24312d;font-family:"Microsoft YaHei","PingFang SC",Arial,sans-serif;line-height:1.68}
.page{max-width:1020px;margin:0 auto;padding:34px 28px 72px}
article{background:#fffdf8;border:1px solid #d9e3dc;border-radius:10px;padding:38px 50px;box-shadow:0 18px 48px rgba(38,83,72,.08)}
h1{font-size:30px;line-height:1.25;margin:0 0 20px;color:#1f6f61}
h2{font-size:21px;margin:34px 0 14px;border-top:1px solid #e7eee9;padding-top:26px;color:#245f56}
h3{font-size:18px;margin:30px 0 14px;color:#26362f}
p{font-size:15.5px;margin:10px 0}
pre{background:#263832;color:#eef8f2;padding:14px 16px;border-radius:8px;overflow:auto;font-size:13px}
.meta{background:#f3faf6;border-left:4px solid #2b7c6e;padding:9px 14px;border-radius:6px}
.focus{background:#edf7f4;border-left:4px solid #1f7b6c;padding:9px 14px;border-radius:6px}
.process{border:1px solid #e0ebe5;background:#fbfffc;border-radius:8px;padding:14px 16px;margin:12px 0}
.process-title{font-weight:700;color:#1f6f61;margin-top:0}
.step{margin:8px 0;padding-left:0}
.step span{font-weight:700;color:#245f56;margin-right:4px}
@media(max-width:760px){.page{padding:16px}article{padding:24px 20px}h1{font-size:24px}}
"""
    return f"<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'><title>{html.escape(title)}</title><style>{css}</style></head><body><main class='page'><article>{''.join(body)}</article></main></body></html>"


VALIDATOR = r'''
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
'''


def write(name, content):
    (ROOT / name).write_text(content.strip() + "\n", encoding="utf-8")


def main():
    chain = read_json(SOURCE_DIR / "R223N_classroom_event_expansion_chain.json")
    source_md = (SOURCE_DIR / "R223N_teacher_default_reading_draft.md").read_text(encoding="utf-8")
    teacher_md = build_teacher_md(chain)

    write("R223N_P1_teacher_default_reading_draft_v2.md", teacher_md)
    write("R223N_P1_teacher_default_reading_draft_v2.html", md_to_html(teacher_md, "R223N-P1 有趣的纸印教师稿 v2"))
    write("R223N_P1_process_readability_rules.md", build_rules_md())
    write("R223N_P1_before_after_compare_with_R223N.md", build_compare_md(source_md, teacher_md))
    write("R223N_P1_report.md", build_report_md(source_md, teacher_md))
    write("validate_1013R_R223N_P1_process_readability_structuring.py", VALIDATOR)

    manifest = {
        "stage_id": STAGE_ID,
        "source_stage_id": SOURCE_STAGE_ID,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "change_type": "teacher_default_process_readability_structuring_only",
        "files": [
            "R223N_P1_teacher_default_reading_draft_v2.md",
            "R223N_P1_teacher_default_reading_draft_v2.html",
            "R223N_P1_process_readability_rules.md",
            "R223N_P1_before_after_compare_with_R223N.md",
            "R223N_P1_report.md",
            "validate_1013R_R223N_P1_process_readability_structuring.py",
            "validate_1013R_R223N_P1_process_readability_structuring_result.json",
            "PACKAGE_MANIFEST.json",
            "README_FOR_GPT_REVIEW.md",
        ],
        "boundary": {
            "preview_only": True,
            "teacher_confirmed": False,
            "formal_apply_allowed": False,
            "r97b_modified": False,
            "ui_modified": False,
            "runtime_connected": False,
            "provider_model_connected": False,
            "database_written": False,
        },
    }
    write("PACKAGE_MANIFEST.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    readme = f"""# R223N-P1 Process Readability Structuring Review

```text
stage_id={STAGE_ID}
source_stage_id={SOURCE_STAGE_ID}
status=review_package
formal_ui=blocked
```

## Open first

1. `R223N_P1_teacher_default_reading_draft_v2.html`
2. `R223N_P1_teacher_default_reading_draft_v2.md`
3. `R223N_P1_before_after_compare_with_R223N.md`
4. `R223N_P1_report.md`

## Review question

Does the teacher default draft become easier to read through process structuring without turning into a card wall or losing student response, teacher response, evidence, screen, learning sheet, and assessment signals?

## Boundaries

No R97B change, no formal UI, no frontend/backend change, no runtime/provider/model/prompt/db connection, no lesson body writeback, no formal apply.
"""
    write("README_FOR_GPT_REVIEW.md", readme)


if __name__ == "__main__":
    main()
