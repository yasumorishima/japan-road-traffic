"""Tests of workflow_alert.decide and the state stored in the issue body."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from workflow_alert import decide, read_state, body_text, marker

A, B = ["collect / Fetch missing days"], ["collect / Upload"]
# a failure with no open issue opens one
assert decide(False, None, "failure", A) == ("open", {"failed": A, "count": 1})
assert decide(False, None, "timed_out", A)[0] == "open"
# the same steps failing again: update the body only, count goes up
assert decide(True, {"failed": A, "count": 1}, "failure", A) == ("update", {"failed": A, "count": 2})
# different steps: update and comment
assert decide(True, {"failed": A, "count": 2}, "failure", B) == ("update_comment", {"failed": B, "count": 3})
# an issue whose state could not be read still gets updated with a comment
assert decide(True, None, "failure", A) == ("update_comment", {"failed": A, "count": 1})
# success closes an open issue and does nothing otherwise
assert decide(True, {"failed": A, "count": 4}, "success", []) == ("close", None)
assert decide(False, None, "success", []) == ("none", None)
# cancelled and skipped runs change nothing, open issue or not
for c in ("cancelled", "skipped", "neutral", "action_required"):
    assert decide(True, {"failed": A, "count": 1}, c, []) == ("none", None), c
    assert decide(False, None, c, []) == ("none", None), c
# the state survives the round trip through the body, and the marker is in it
st = {"failed": A + ["police / 日本語のステップ"], "count": 3}
b = body_text("Collect traffic volume", st, "https://example/run/1", "2026-12-04T09:23:00Z")
assert read_state(b) == st and marker("Collect traffic volume") in b
assert marker("Publish to Kaggle") not in b
assert read_state("no state here") is None and read_state(None) is None
print("test_workflow_alert: all passed")
