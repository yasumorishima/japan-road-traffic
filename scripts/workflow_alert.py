"""Turn the result of a scheduled workflow run on main into one labelled GitHub issue per workflow.

A failed run opens the issue (or updates it); later failures of the same steps only update the body (count and
last run), and a comment is added only when the set of failed steps changes. The next successful run comments that
the workflow recovered and closes the issue. Cancelled and skipped runs change nothing.

The decision is a pure function (decide) so it can be tested without GitHub; main() talks to GitHub through `gh api`.
Any error here must never make the watched workflow look broken: the alert workflow is separate from it.
"""
import json, os, re, subprocess, sys

LABEL = "workflow-alert"
STATE_RE = re.compile(r"<!-- alert-state: (\{.*?\}) -->")


def marker(workflow):
    return f"<!-- workflow-alert: {workflow} -->"


def read_state(body):
    m = STATE_RE.search(body or "")
    return json.loads(m.group(1)) if m else None


def decide(issue_open, state, conclusion, failed):
    """issue_open: an open alert issue exists for this workflow; state: the state stored in its body (or None);
    conclusion: the run's conclusion; failed: sorted list of "job / step" that failed in this run.
    Returns (action, new_state) with action one of: none, open, update, update_comment, close."""
    if conclusion in ("failure", "timed_out", "startup_failure"):
        if not issue_open:
            return "open", {"failed": failed, "count": 1}
        prev = state or {"failed": None, "count": 0}
        new = {"failed": failed, "count": prev.get("count", 0) + 1}
        return ("update" if prev.get("failed") == failed else "update_comment"), new
    if conclusion == "success" and issue_open:
        return "close", None
    return "none", None


def body_text(workflow, state, run_url, when):
    steps = "\n".join(f"- {s}" for s in state["failed"]) or "- （失敗したステップを特定できませんでした）"
    return (f"{marker(workflow)}\n<!-- alert-state: {json.dumps(state, ensure_ascii=False)} -->\n"
            f"**{workflow}** が main で失敗しています。\n\n"
            f"失敗したステップ：\n{steps}\n\n"
            f"- 連続した失敗：{state['count']} 回\n- 最後に失敗した run：{run_url}（{when}）\n\n"
            "次に成功した run で、このイシューは自動で閉じます。")


def gh(*args, data=None):
    cmd = ["gh", "api", *args]
    if data is not None:
        cmd += ["--input", "-"]
    out = subprocess.run(cmd, input=json.dumps(data) if data is not None else None,
                         capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"gh api {' '.join(args)}: {out.stderr.strip()}")
    return json.loads(out.stdout) if out.stdout.strip() else None


def failed_steps(repo, run_id):
    jobs = gh(f"repos/{repo}/actions/runs/{run_id}/jobs?per_page=100")["jobs"]
    out = []
    for j in jobs:
        if j.get("conclusion") not in ("failure", "timed_out"):
            continue
        steps = [s["name"] for s in j.get("steps") or [] if s.get("conclusion") in ("failure", "timed_out")]
        out += [f"{j['name']} / {s}" for s in steps] or [f"{j['name']} / ({j['conclusion']})"]
    return sorted(set(out))


def main():
    repo, workflow = os.environ["REPO"], os.environ["WORKFLOW"]
    conclusion, run_id, run_url = os.environ["CONCLUSION"], os.environ["RUN_ID"], os.environ["RUN_URL"]
    when = os.environ.get("RUN_TIME", "")
    issues = gh(f"repos/{repo}/issues?labels={LABEL}&state=open&per_page=100")
    mine = [i for i in issues if marker(workflow) in (i.get("body") or "")]
    issue = mine[0] if mine else None
    failed = failed_steps(repo, run_id) if conclusion in ("failure", "timed_out", "startup_failure") else []
    action, state = decide(issue is not None, read_state(issue["body"]) if issue else None, conclusion, failed)
    print(f"{workflow}: {conclusion}, failed={failed}, action={action}")
    if action == "open":
        try:
            gh(f"repos/{repo}/labels", data={"name": LABEL, "color": "d73a4a",
                                               "description": "A scheduled workflow failed on main"})
        except RuntimeError:
            pass  # the label exists already
        gh(f"repos/{repo}/issues", data={"title": f"[alert] {workflow} が失敗しています", "labels": [LABEL],
                                         "body": body_text(workflow, state, run_url, when)})
    elif action in ("update", "update_comment"):
        n = issue["number"]
        gh("-X", "PATCH", f"repos/{repo}/issues/{n}", data={"body": body_text(workflow, state, run_url, when)})
        if action == "update_comment":
            steps = "\n".join(f"- {s}" for s in failed) or "- （特定できず）"
            gh(f"repos/{repo}/issues/{n}/comments",
               data={"body": f"失敗したステップが変わりました（{run_url}）：\n{steps}"})
    elif action == "close":
        n = issue["number"]
        gh(f"repos/{repo}/issues/{n}/comments", data={"body": f"復旧しました：{run_url} が成功しました。"})
        gh("-X", "PATCH", f"repos/{repo}/issues/{n}", data={"state": "closed", "state_reason": "completed"})


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # never fail loudly: report and stop
        print(f"::warning::workflow alert could not be handled: {e}")
        sys.exit(0)
