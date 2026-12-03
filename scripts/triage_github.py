#!/usr/bin/env python3
"""每日巡检：拉取仓库新增/更新的 Issue 与 PR，生成分诊报告。

只读脚本：不评论、不打标签、不改代码。报告供 Agent（或人工）随后处理。
状态文件 .agent/state.json 记录上次水位，避免重复；每次回看 1 小时重叠窗口防漏。
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = os.environ.get("GITHUB_REPO", "Chris-Lea/dolphinscheduler-mcp")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = ROOT / ".agent" / "state.json"
REPORT_DIR = ROOT / ".agent" / "reports"
OVERLAP = timedelta(hours=1)
FIRST_RUN_LOOKBACK = timedelta(days=7)

PR_LABEL_HINT = {"bug": "bug", "enhancement": "feature", "documentation": "docs", "question": "question"}
BUG_WORDS = ("报错", "异常", "失败", "崩溃", "无法", "error", "exception", "traceback", "bug", "crash", "fail")
FEATURE_WORDS = ("建议", "希望", "支持", "能否", "feature", "request", "support", "add ")
QUESTION_WORDS = ("如何", "怎么", "为什么", "请问", "咨询", "疑问", "how ", "why ", "?")
DOC_WORDS = ("文档", "readme", "示例", "说明", "doc")


def log(msg: str) -> None:
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}", flush=True)


def api(path: str, params: dict = None) -> object:
    url = f"https://api.github.com{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "ds-mcp-triage")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"GitHub API {path} 失败: HTTP {e.code} {e.read().decode()[:300]}") from e


def classify(item: dict) -> str:
    if "pull_request" in item:
        return "pr"
    labels = {lbl["name"].lower() for lbl in item.get("labels", [])}
    for name, kind in PR_LABEL_HINT.items():
        if name in labels:
            return kind
    text = f"{item.get('title', '')} {item.get('body') or ''}".lower()
    if any(w in text for w in DOC_WORDS):
        return "docs"
    if any(w in text for w in BUG_WORDS):
        return "bug"
    if any(w in text for w in FEATURE_WORDS):
        return "feature"
    if any(w in text for w in QUESTION_WORDS):
        return "question"
    return "unknown"


def load_state() -> dict:
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {}


def main() -> int:
    now = datetime.now(timezone.utc)
    state = load_state()
    last_run = state.get("last_run")
    if last_run:
        since = datetime.fromisoformat(last_run) - OVERLAP
    else:
        since = now - FIRST_RUN_LOOKBACK
    log(f"仓库 {REPO}，增量起点 {since.isoformat()}，鉴权={'有' if TOKEN else '无(限流60次/时)'}")

    items = []
    page = 1
    while True:
        batch = api(
            f"/repos/{REPO}/issues",
            {"state": "all", "sort": "updated", "direction": "desc", "per_page": 100, "page": page,
             "since": since.strftime("%Y-%m-%dT%H:%M:%SZ")},
        )
        if not batch:
            break
        items.extend(batch)
        if len(batch) < 100 or page >= 10:
            break
        page += 1

    handled = state.get("handled") or {}
    if isinstance(handled, list):
        handled = {str(n): "" for n in handled}
    # 已处理过但之后又有新评论/改动的条目要重新进报告
    fresh = [it for it in items if it["updated_at"] > (handled.get(str(it["number"])) or "")]
    log(f"拉到 {len(items)} 条，其中未处理 {len(fresh)} 条")

    rows = []
    for it in fresh:
        kind = classify(it)
        rows.append({
            "number": it["number"],
            "kind": kind,
            "title": it["title"],
            "user": it["user"]["login"],
            "state": it["state"],
            "created": it["created_at"],
            "updated": it["updated_at"],
            "comments": it.get("comments", 0),
            "url": it["html_url"],
            "labels": [lbl["name"] for lbl in it.get("labels", [])],
            "body": (it.get("body") or "").strip()[:800],
        })

    order = {"bug": 0, "pr": 1, "feature": 2, "docs": 3, "question": 4, "unknown": 5}
    rows.sort(key=lambda r: (order.get(r["kind"], 9), r["updated"]))

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")
    report = REPORT_DIR / f"{today}.md"
    lines = [f"# 仓库巡检报告 {today}", "", f"- 仓库：https://github.com/{REPO}",
             f"- 增量起点：{since.isoformat()}", f"- 待处理条目：{len(rows)}", ""]
    if rows:
        lines += ["| # | 类型 | 标题 | 作者 | 状态 | 评论 | 标签 |", "|---|---|---|---|---|---|---|"]
        for r in rows:
            lines.append(f"| [{r['number']}]({r['url']}) | {r['kind']} | {r['title']} | {r['user']} | "
                         f"{r['state']} | {r['comments']} | {','.join(r['labels'])} |")
        lines.append("")
        for r in rows:
            lines += [f"## #{r['number']} [{r['kind']}] {r['title']}", "", f"- 作者：{r['user']}｜更新：{r['updated']}",
                      f"- 链接：{r['url']}", "", r["body"] or "(无正文)", "", "---", ""]
    else:
        lines.append("无新增或更新的 Issue/PR。")
    report.write_text("\n".join(lines), encoding="utf-8")

    state["last_run"] = now.isoformat()
    for r in rows:
        handled[str(r["number"])] = r["updated_at"]
    state["handled"] = handled
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"报告已写入 {report}")

    counts = {}
    for r in rows:
        counts[r["kind"]] = counts.get(r["kind"], 0) + 1
    print(json.dumps({"report": str(report), "counts": counts}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
