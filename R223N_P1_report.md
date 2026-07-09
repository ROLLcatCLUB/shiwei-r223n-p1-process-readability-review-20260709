# R223N-P1 过程可读性结构化报告

```text
stage_id=1013R_R223N_P1_PROCESS_READABILITY_STRUCTURING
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
source_body_long_paragraphs=0
p1_body_long_paragraphs=0
source_body_max_paragraph_chars=203
p1_body_max_paragraph_chars=134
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

## 四、浏览器 smoke

```text
url=http://127.0.0.1:8905/R223N_P1_teacher_default_reading_draft_v2.html
h3_count=7
process_blocks=7
step_count=35
includes_xiaojiao=false
includes_chat=false
horizontal_overflow=false
screenshot=R223N_P1_teacher_default_reading_draft_v2_screenshot.png
```

## 五、边界

不改 R97B，不新增正式 route，不改 frontend/backend，不接 runtime、provider/model、prompt 或 db，不写回 lesson body，不 formal apply。
