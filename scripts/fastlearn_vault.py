#!/usr/bin/env python3
"""Manage Fastlearn Obsidian learning artifacts."""

from __future__ import annotations

import argparse
import re
from datetime import datetime, timedelta
from pathlib import Path


ROOT = "Fastlearn"

FILES_ZH = {
    "00-首页.md": """---
topic: "{topic}"
level: "{level}"
status: "进行中"
score: ""
next_review: ""
tags:
  - fastlearn
  - 面试级学习
---

# {topic}

创建时间：{created}
目录：`{path}`

## 范围

- 主题：{topic}
- 目标级别：{level}
- 时间线：{timeline}
- 假设：{assumptions}

## 当前分数

- 平均分：
- 低于 3 分的关键概念：
- 结论：

## 来源列表

<!-- 对现代技术、争议事实、版本相关内容，记录官方或一手来源。格式：事实 | 来源 | 访问日期。 -->

| 事实 | 来源 | 访问日期 |
| --- | --- | --- |

## 下一步

- [ ] 建立知识地图
- [ ] 完成诊断面试
- [ ] 记录错题与漏洞
- [ ] 完成练习与实验
- [ ] 完成模拟面试

## 学习记录
""",
    "01-知识地图.md": """# 知识地图：{topic}

## 先修知识

## 必会概念

## 心智模型

## 核心机制与不变量

## 边界条件

## 权衡与对比

## 面试陷阱

## 生产环境关注点

## 通过检查清单

- [ ] 能精确定义主题边界
- [ ] 能从第一性原理解释机制
- [ ] 能实现或落地核心思想
- [ ] 能调试常见故障
- [ ] 能比较替代方案
- [ ] 能分析规模、可靠性和安全影响
""",
    "02-核心笔记.md": """# 核心笔记：{topic}

## 一句话解释

## 五分钟解释

## 第一性原理模型

## 关键机制

## 例子

## 反例

## Mermaid 图

```mermaid
flowchart TD
    A[概念] --> B[机制]
    B --> C[权衡]
```

## 本轮新增
""",
    "03-面试题库.md": """# 面试题库：{topic}

## Level 1：基础定义

## Level 2：核心机制

## Level 3：实现与推导

## Level 4：边界与故障

## Level 5：高级综合

## 强信号

## 红旗
""",
    "04-练习与实验.md": """# 练习与实验：{topic}

## 主动回忆

## 实现练习

## 调试练习

## 设计练习

## 对比练习

## 复测队列
""",
    "05-错题与漏洞.md": """# 错题与漏洞：{topic}

| 日期 | 问题 | 漏洞 | 严重程度 | 修复任务 | 复测日期 | 状态 |
| --- | --- | --- | --- | --- | --- | --- |
""",
    "06-模拟面试.md": """# 模拟面试：{topic}

## 记录

## 分数

| 维度 | 0-4 分 | 证据 |
| --- | --- | --- |
| 定义和边界 | | |
| 核心机制 | | |
| 实现能力 | | |
| 边界条件 | | |
| 权衡比较 | | |
| 生产推理 | | |

## Verdict

Decision:
Average score:
Critical gaps:
Required remediation:
Next retest:
""",
}


def now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def today() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def retest_date(days: int = 1) -> str:
    return (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")


def slugify(value: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9\u4e00-\u9fff]+", "-", value.strip()).strip("-")
    return slug[:80] or "topic"


def topic_dir(vault: str, topic: str) -> Path:
    return Path(vault).expanduser() / ROOT / slugify(topic)


def write_if_missing(path: Path, content: str) -> bool:
    if path.exists():
        return False
    path.write_text(content, encoding="utf-8")
    return True


def append(path: Path, content: str) -> None:
    with path.open("a", encoding="utf-8") as handle:
        handle.write(content)


def insert_before(path: Path, anchor: str, content: str) -> None:
    text = path.read_text(encoding="utf-8")
    index = text.find(anchor)
    if index == -1:
        path.write_text(text + content, encoding="utf-8")
        return
    path.write_text(text[:index] + content + text[index:], encoding="utf-8")


def replace_prefixed_line(text: str, prefix: str, replacement: str) -> str:
    return re.sub(rf"^{re.escape(prefix)}.*$", replacement, text, count=1, flags=re.MULTILINE)


def update_home_score(path: Path, average: str, verdict: str, critical: str, next_review: str) -> None:
    text = path.read_text(encoding="utf-8")
    text = replace_prefixed_line(text, "score: ", f'score: "{average}"')
    text = replace_prefixed_line(text, "next_review: ", f'next_review: "{next_review}"')
    text = replace_prefixed_line(text, "status: ", f'status: "{verdict}"')
    current_score = (
        "## 当前分数\n\n"
        f"- 平均分：{average}\n"
        f"- 低于 3 分的关键概念：{critical}\n"
        f"- 结论：{verdict}"
    )
    text = re.sub(
        r"## 当前分数\n\n- 平均分：.*\n- 低于 3 分的关键概念：.*\n- 结论：.*",
        current_score,
        text,
        count=1,
    )
    path.write_text(text, encoding="utf-8")


def cell(value: str) -> str:
    return value.replace("\n", "<br>").replace("|", "\\|").strip()


def ensure_initialized(args: argparse.Namespace) -> Path:
    root = topic_dir(args.vault, args.topic)
    if not root.exists():
        init(args)
    return root


def init(args: argparse.Namespace) -> Path:
    root = topic_dir(args.vault, args.topic)
    root.mkdir(parents=True, exist_ok=True)
    made = []
    for filename, template in FILES_ZH.items():
        path = root / filename
        content = template.format(
            topic=args.topic,
            created=now(),
            path=root,
            level=args.level,
            timeline=args.timeline,
            assumptions=args.assumptions,
        )
        if write_if_missing(path, content):
            made.append(filename)

    print(root)
    print("created: " + ", ".join(made) if made else "all files already existed")
    return root


def session(args: argparse.Namespace) -> None:
    root = ensure_initialized(args)
    entry = f"""

### {now()}

- 模式：{args.mode}
- 摘要：{args.summary}
- 分数：{args.score}
- 下一步：{args.next}
"""
    append(root / "00-首页.md", entry)
    if args.notes:
        append(root / "02-核心笔记.md", f"\n\n### {now()}\n\n{args.notes}\n")
    print(root / "00-首页.md")


def gap(args: argparse.Namespace) -> None:
    root = ensure_initialized(args)
    row = (
        f"| {today()} | {cell(args.question)} | {cell(args.issue)} | "
        f"{cell(args.severity)} | {cell(args.fix)} | {args.retest} | 未复测 |\n"
    )
    append(root / "05-错题与漏洞.md", row)
    print(root / "05-错题与漏洞.md")


def score(args: argparse.Namespace) -> None:
    root = ensure_initialized(args)
    home = root / "00-首页.md"
    update_home_score(home, args.average, args.verdict, args.critical, args.next_review)
    entry = f"""

## 分数更新：{now()}

- 平均分：{args.average}
- 结论：{args.verdict}
- 低于 3 分的关键概念：{args.critical}
- 下一次复测：{args.next_review}
"""
    append(home, entry)
    print(home)


def source(args: argparse.Namespace) -> None:
    root = ensure_initialized(args)
    row = f"| {cell(args.fact)} | {cell(args.url)} | {args.accessed} |\n"
    home = root / "00-首页.md"
    insert_before(home, "\n## 下一步", row)
    print(home)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.set_defaults(func=None)
    sub = parser.add_subparsers(dest="command", required=True)

    base = argparse.ArgumentParser(add_help=False)
    base.add_argument("topic", help="学习主题，例如：LSM Tree、Kubernetes 网络、Raft")
    base.add_argument("--vault", default="~/obsidian/obsidian_ubuntu", help="Obsidian vault 路径")
    base.add_argument("--level", default="大厂面试通过", help="目标掌握级别")
    base.add_argument("--timeline", default="最快可辩护路径", help="学习时间线")
    base.add_argument("--assumptions", default="根据用户请求推断；证据变化时修正", help="当前假设")

    init_parser = sub.add_parser("init", parents=[base], help="初始化主题学习目录")
    init_parser.set_defaults(func=init)

    session_parser = sub.add_parser("session", parents=[base], help="追加一轮学习记录")
    session_parser.add_argument("--mode", default="learn", choices=["diagnose", "learn", "drill", "retest", "mock"])
    session_parser.add_argument("--summary", required=True, help="本轮摘要")
    session_parser.add_argument("--score", default="", help="本轮分数")
    session_parser.add_argument("--next", default="", help="下一步")
    session_parser.add_argument("--notes", default="", help="追加到核心笔记的内容")
    session_parser.set_defaults(func=session)

    gap_parser = sub.add_parser("gap", parents=[base], help="追加错题或知识漏洞")
    gap_parser.add_argument("--question", required=True, help="暴露漏洞的问题")
    gap_parser.add_argument("--issue", required=True, help="具体漏洞")
    gap_parser.add_argument("--severity", default="中", choices=["低", "中", "高", "致命"], help="严重程度")
    gap_parser.add_argument("--fix", required=True, help="修复任务")
    gap_parser.add_argument("--retest", default=retest_date(), help="复测日期")
    gap_parser.set_defaults(func=gap)

    score_parser = sub.add_parser("score", parents=[base], help="追加分数更新")
    score_parser.add_argument("--average", required=True, help="平均分")
    score_parser.add_argument("--verdict", required=True, choices=["Pass", "Borderline", "Fail"])
    score_parser.add_argument("--critical", default="", help="低于 3 分的关键概念")
    score_parser.add_argument("--next-review", default=retest_date(), help="下次复测日期")
    score_parser.set_defaults(func=score)

    source_parser = sub.add_parser("source", parents=[base], help="追加官方或一手来源")
    source_parser.add_argument("--fact", required=True, help="来源支持的事实")
    source_parser.add_argument("--url", required=True, help="官方或一手来源 URL/引用")
    source_parser.add_argument("--accessed", default=today(), help="访问日期")
    source_parser.set_defaults(func=source)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
