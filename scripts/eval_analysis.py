#!/usr/bin/env python3
"""Eval harness for the Step 1 analysis — measures quality, not just format.

The cases in evals/cases/*.json are fictional requests with what a good analysis must do:
which gaps it must ask about, which contradictions it must catch, what it must never write.

  python3 scripts/eval_analysis.py --selftest            # check the scorer itself (no engine, no network)
  python3 scripts/eval_analysis.py --live                # run every case through the local Claude Code CLI
  python3 scripts/eval_analysis.py --live --case saved-cards
  python3 scripts/eval_analysis.py --score out.md --case return-tracking   # score a saved output

--live uses your own Claude Code CLI sign-in, exactly like the panel does, and sends only the
fictional case text. It never talks to your board. Results go to evals/results/ (gitignored).
Run it before and after every prompt change and compare the scores.
"""
import argparse, datetime, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
CASES_DIR    = os.path.join(ROOT, "evals", "cases")
FIXTURES_DIR = os.path.join(ROOT, "evals", "fixtures")
RESULTS_DIR  = os.path.join(ROOT, "evals", "results")

import app  # noqa: E402  (importing does not start the server)


def load_cases(only=None):
    cases = []
    for path in sorted(glob.glob(os.path.join(CASES_DIR, "*.json"))):
        with open(path, encoding="utf-8") as f:
            c = json.load(f)
        if only and c["id"] != only:
            continue
        cases.append(c)
    if only and not cases:
        sys.exit(f"no case named {only!r} in {CASES_DIR}")
    return cases


def _has_any(text, words):
    t = (text or "").lower()
    return any(w.lower() in t for w in words)


def score(case, md):
    """Score one analysis against one case. Returns a dict; 'passed' is the verdict."""
    exp = case.get("expect") or {}
    parsed = app.parse_analysis(md)
    sources = " ".join([case.get("description") or ""] +
                       [a.get("text", "") for a in case.get("attachments") or []] +
                       [c.get("text", "") for c in case.get("comments") or []])
    contract = app.validate_analysis(md, sources_text=sources, expected_sections=len(app.decision_pack_sections))
    q_texts = [q["text"] for q in parsed["questions"]]
    all_q = "\n".join(q_texts)

    must_ask = exp.get("must_ask") or []
    asked = [any(_has_any(q, group) for q in q_texts) for group in must_ask]
    missed_asks = [group[0] for group, ok in zip(must_ask, asked) if not ok]

    must_c = exp.get("must_flag_contradiction") or []
    c_lines = parsed["contradictions"]
    caught = [any(all(k.lower() in ln.lower() for k in group) for ln in c_lines) for group in must_c]
    missed_c = [" + ".join(group) for group, ok in zip(must_c, caught) if not ok]

    forbidden = []
    for pat in exp.get("forbidden_patterns") or []:
        for ln in md.split("\n"):
            if re.search(pat, ln, re.M):
                forbidden.append(ln.strip()[:120])
                break

    nq = len(q_texts)
    count_ok = exp.get("min_questions", 1) <= nq <= exp.get("max_questions", 99)
    extra_c = len(c_lines) - len(must_c)
    false_pos_ok = extra_c <= exp.get("max_contradictions", 99)
    inf_ok = parsed["inferences"] >= exp.get("min_inferences", 0)

    coverage = (sum(asked) / len(asked)) if asked else 1.0
    c_recall = (sum(caught) / len(caught)) if caught else 1.0
    checks = {
        "contract":        contract["ok"],
        "no_forbidden":    not forbidden,
        "coverage>=0.67":  coverage >= 0.67,
        "contradictions":  c_recall == 1.0,
        "question_count":  count_ok,
        "few_false_flags": false_pos_ok,
        "inferences":      inf_ok,
        "groundedness":    bool(parsed["groundedness"]),
    }
    hard = ("contract", "no_forbidden", "coverage>=0.67", "contradictions")
    pts = (0.25 * contract["ok"] + 0.20 * (not forbidden) + 0.25 * coverage + 0.15 * c_recall +
           0.05 * count_ok + 0.05 * false_pos_ok + 0.05 * bool(parsed["groundedness"]))
    return {
        "case": case["id"], "passed": all(checks[k] for k in hard), "score": round(pts, 3),
        "checks": checks, "questions": nq, "coverage": round(coverage, 2), "contradiction_recall": c_recall,
        "missed_asks": missed_asks, "missed_contradictions": missed_c, "forbidden_hits": forbidden,
        "contract_errors": contract["errors"], "contract_warnings": contract["warnings"],
        "metrics": contract["metrics"],
    }


def _patch_for_case(case):
    """Feed the case to the real prompt builder without touching any board."""
    app.ado_get_comments = lambda _id: [
        {"createdBy": {"displayName": c.get("author", "?")}, "createdDate": c.get("date", ""), "text": c.get("text", "")}
        for c in case.get("comments") or []]
    app.extract_attachment_text = lambda att: att.get("text", "")
    app._is_image_attachment = lambda att: False
    app._vision_active = lambda: False


def run_live(case):
    _patch_for_case(case)
    fields = {"System.Title": case["title"], "System.Description": case.get("description") or "",
              "System.CreatedBy": {"displayName": case.get("requester", "")}}
    meta = {}
    t0 = datetime.datetime.now()
    try:
        md = app.analyze_br(fields, attachments=case.get("attachments") or [], br_id=90000, meta_out=meta)
    except Exception as e:
        return None, {"case": case["id"], "passed": False, "score": 0.0, "error": str(e)[:300]}
    res = score(case, md)
    res["seconds"] = round((datetime.datetime.now() - t0).total_seconds(), 1)
    res["repaired"] = bool(meta.get("repaired"))
    res["prompt_version"] = meta.get("prompt_version")
    return md, res


def print_table(results):
    print(f"\n{'case':<20} {'pass':<5} {'score':>5}  {'q':>3} {'cov':>5} {'contr':>5}  notes")
    print("-" * 78)
    for r in results:
        notes = r.get("error") or "; ".join(
            [f"missed ask: {', '.join(r['missed_asks'])}" if r.get("missed_asks") else "",
             f"missed contradiction: {', '.join(r['missed_contradictions'])}" if r.get("missed_contradictions") else "",
             f"forbidden: {r['forbidden_hits'][0]}" if r.get("forbidden_hits") else "",
             f"contract: {r['contract_errors'][0]}" if r.get("contract_errors") else ""]).strip("; ")
        print(f"{r['case']:<20} {'✅' if r['passed'] else '❌':<5} {r['score']:>5.2f}  "
              f"{r.get('questions', 0):>3} {r.get('coverage', 0):>5.2f} {r.get('contradiction_recall', 0):>5.2f}  {notes[:60]}")
    n = len(results)
    if n:
        print("-" * 78)
        print(f"passed {sum(r['passed'] for r in results)}/{n} · mean score "
              f"{sum(r['score'] for r in results) / n:.2f}")


def selftest():
    """The scorer must pass the good fixture and fail the bad one — no engine involved."""
    case = load_cases("return-tracking")[0]
    good = open(os.path.join(FIXTURES_DIR, "return-tracking.good.md"), encoding="utf-8").read()
    bad  = open(os.path.join(FIXTURES_DIR, "return-tracking.bad.md"), encoding="utf-8").read()
    g, b = score(case, good), score(case, bad)
    print_table([dict(g, case="fixture:good"), dict(b, case="fixture:bad")])
    ok = g["passed"] and not b["passed"] and b["forbidden_hits"] and b["contract_errors"]
    print("\nselftest:", "✅ scorer behaves" if ok else "❌ scorer is wrong")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--live", action="store_true", help="run the cases through the local Claude Code CLI")
    ap.add_argument("--case", help="only this case id")
    ap.add_argument("--score", metavar="FILE", help="score a saved analysis (needs --case)")
    ap.add_argument("--selftest", action="store_true", help="check the scorer on the fixtures")
    a = ap.parse_args()

    if a.selftest:
        return selftest()
    if a.score:
        if not a.case:
            sys.exit("--score needs --case")
        r = score(load_cases(a.case)[0], open(a.score, encoding="utf-8").read())
        print_table([r]); print(json.dumps(r, indent=2, ensure_ascii=False))
        return 0 if r["passed"] else 1
    if a.live:
        if not app.find_claude_cli():
            sys.exit(app.CLI_MISSING_MSG)
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        out_dir = os.path.join(RESULTS_DIR, stamp)
        os.makedirs(out_dir, exist_ok=True)
        results = []
        for case in load_cases(a.case):
            print(f"… {case['id']}", flush=True)
            md, r = run_live(case)
            results.append(r)
            if md:
                with open(os.path.join(out_dir, case["id"] + ".md"), "w", encoding="utf-8") as f:
                    f.write(md)
        with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as f:
            json.dump({"at": stamp, "prompt_version": app.ANALYSIS_PROMPT_VERSION, "results": results},
                      f, indent=2, ensure_ascii=False)
        print_table(results)
        print(f"\noutputs + summary: {out_dir}")
        return 0 if all(r["passed"] for r in results) else 1
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
