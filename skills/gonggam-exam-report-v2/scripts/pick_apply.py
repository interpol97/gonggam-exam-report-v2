#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""고르기 화면에서 받은 design.json → exam.json 에 적는다.

    python pick_apply.py exam.json design.json
    python pick_apply.py exam.json --downloads[=견본판.html]

--downloads 는 내려받기 폴더(~/Downloads)에서 가장 새 design*.json 을 스스로 찾아 적는다.
견본판.html 을 붙이면 그 화면을 지은 뒤에 저장한 것만 본다(지난 시험의 것을 집지 않게).

design.json 은 고르기 화면(견본판.html)의 「저장」이 내려 준 파일이다:
    {"charts": {자리: 꼴, ...}, "theme": "gonggam"}
모르는 자리·꼴·테마는 여기서 막는다. 적은 뒤에는 report_build.py 부터 다시 돈다.
"""

import glob
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import charts                      # noqa: E402
import render_report as R          # noqa: E402


def latest(since=None):
    """내려받기 폴더에서 가장 새 design*.json. 브라우저가 붙이는 「design (1).json」도 본다."""
    folder = os.path.join(os.path.expanduser("~"), "Downloads")
    found = glob.glob(os.path.join(folder, "design*.json"))
    if since:
        try:
            floor = os.path.getmtime(since)
        except OSError as e:
            raise SystemExit("기준 파일을 읽지 못했습니다: %s" % e)
        found = [f for f in found if os.path.getmtime(f) >= floor]
    if not found:
        raise SystemExit("내려받기 폴더(%s)에 %sdesign.json 이 없습니다 — 고르기 화면에서 「design.json 저장」을 눌러 주세요"
                         % (folder, "이 고르기 화면을 지은 뒤에 저장한 " if since else ""))
    return max(found, key=os.path.getmtime)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    pull = [a for a in sys.argv[1:] if a.split("=")[0] == "--downloads"]
    if pull and len(args) == 1:
        args.append(latest(pull[0].partition("=")[2] or None))
        print("  내려받기 폴더에서 찾음: %s" % args[1])
    if len(args) != 2:
        raise SystemExit(__doc__)
    try:
        exam = json.load(io.open(args[0], encoding="utf-8"))
        picked = json.load(io.open(args[1], encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise SystemExit("읽지 못했습니다: %s" % e)
    if not isinstance(picked, dict) or not isinstance(picked.get("charts"), dict):
        raise SystemExit("design.json 의 꼴이 다릅니다 — {\"charts\": {...}, \"theme\": \"...\"}")
    try:
        full = charts.choices({"design": {"charts": picked["charts"]}})
        theme = picked.get("theme")
        if theme:
            R.theme_css(theme)
    except (charts.ChartError, R.RenderError) as e:
        raise SystemExit(str(e))
    exam["design"] = {"charts": full}
    if theme:
        exam.setdefault("brand", {})["theme"] = theme
    io.open(args[0], "w", encoding="utf-8", newline="\n").write(json.dumps(exam, ensure_ascii=False, indent=2) + "\n")
    print("  그림 %d자리 · 색 %s" % (len(full), theme or "(그대로)"))
    print("pick apply ok")


if __name__ == "__main__":
    main()
