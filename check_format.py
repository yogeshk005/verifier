#!/usr/bin/env python3
"""Format checker for Problem B.

Checks that answers.json is well-formed. It does NOT tell you your score,
and it does not look at whether your verdicts are correct.

    python3 check_format.py answers.json claims.json
"""
import json
import math
import sys
from collections import Counter

VERDICTS = {"supported", "contradicted", "unverifiable"}
REQUIRED = {"claim_id", "verdict", "confidence", "primary_source", "reasoning"}


def main(answers_path, claims_path):
    problems = []

    try:
        with open(answers_path, encoding="utf-8") as f:
            answers = json.load(f)
    except FileNotFoundError:
        print(f"FAIL: no such file: {answers_path}")
        return 1
    except json.JSONDecodeError as e:
        print(f"FAIL: {answers_path} is not valid JSON — {e}")
        return 1
    except UnicodeDecodeError as e:
        print(f"FAIL: {answers_path} is not UTF-8 text — {e}")
        return 1
    except OSError as e:
        print(f"FAIL: cannot read {answers_path}: {e}")
        return 1

    try:
        with open(claims_path, encoding="utf-8") as f:
            claims = json.load(f)
    except FileNotFoundError:
        print(f"FAIL: no such file: {claims_path}")
        return 1
    except json.JSONDecodeError as e:
        print(f"FAIL: {claims_path} is not valid JSON — {e}")
        return 1
    except UnicodeDecodeError as e:
        print(f"FAIL: {claims_path} is not UTF-8 text — {e}")
        return 1
    except OSError as e:
        print(f"FAIL: cannot read {claims_path}: {e}")
        return 1

    if not isinstance(answers, list):
        print(f"FAIL: {answers_path} must be a JSON array of objects")
        return 1
    if not isinstance(claims, list):
        print(f"FAIL: {claims_path} must be a JSON array of objects")
        return 1
    if not claims:
        print(f"FAIL: {claims_path} must contain at least one claim")
        return 1

    want = []
    for i, claim in enumerate(claims):
        if not isinstance(claim, dict):
            problems.append(f"claim entry {i}: not a JSON object")
            continue
        cid = claim.get("claim_id")
        if not isinstance(cid, str) or not cid.strip():
            problems.append(f"claim entry {i}: claim_id must be a non-empty string")
            continue
        want.append(cid)

    if len(set(want)) != len(want):
        problems.append("claims.json contains duplicate claim_id values")

    got = []
    for i, answer in enumerate(answers):
        if not isinstance(answer, dict):
            problems.append(f"entry {i}: not a JSON object")
            continue
        cid = answer.get("claim_id")
        if not isinstance(cid, str) or not cid.strip():
            problems.append(f"entry {i}: claim_id must be a non-empty string")
            continue
        got.append(cid)

    want_set = set(want)
    got_counts = Counter(got)
    for cid in want:
        if got_counts[cid] == 0:
            problems.append(f"missing an answer for {cid}")
    for cid in got_counts:
        if cid not in want_set:
            problems.append(f"{cid} is not a claim in claims.json")
        if got_counts[cid] > 1:
            problems.append(f"{cid} answered more than once")

    for i, a in enumerate(answers):
        where = a.get("claim_id", f"entry {i}") if isinstance(a, dict) else f"entry {i}"
        if not isinstance(a, dict):
            continue
        for k in sorted(REQUIRED - set(a)):
            problems.append(f"{where}: missing field {k!r}")
        v = a.get("verdict")
        if not isinstance(v, str) or v not in VERDICTS:
            problems.append(f"{where}: verdict {v!r} must be one of {sorted(VERDICTS)}")
        c = a.get("confidence")
        if not isinstance(c, (int, float)) or isinstance(c, bool):
            problems.append(f"{where}: confidence must be a number, got {c!r}")
        elif (
            (isinstance(c, float) and not math.isfinite(c))
            or not (0.34 <= c <= 1.0)
        ):
            problems.append(f"{where}: confidence {c} is outside 0.34 to 1.0")
        r = a.get("reasoning")
        if not isinstance(r, str) or not r.strip():
            problems.append(f"{where}: reasoning must be a non-empty string")
        elif "\n" in r or "\r" in r:
            problems.append(f"{where}: reasoning must be one line")
        src = a.get("primary_source")
        if not isinstance(src, str) or not src.strip():
            problems.append(f"{where}: primary_source must be a non-empty string")

    if problems:
        print(f"FAIL: {len(problems)} problem(s) in {answers_path}\n")
        for p in problems[:30]:
            print("  " + p)
        if len(problems) > 30:
            print(f"  ... and {len(problems) - 30} more")
        return 1

    print(f"OK: {answers_path} is well-formed — {len(answers)} answers.")
    print("This says nothing about whether they are correct.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))
