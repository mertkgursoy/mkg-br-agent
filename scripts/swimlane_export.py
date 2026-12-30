#!/usr/bin/env python3
"""Swimlane PNG generator — horizontal-lane diagram from parsed workflow steps.

Input:  [(actor, system, description), ...] triples (extracted from the §10
        Workflow section by app.py).
Output: one pastel horizontal band per actor; steps left-to-right as white
        rounded boxes; solid arrow = progress, dashed arrow = condition/return;
        Request ID + title in the header.

Dependency: matplotlib (optional — without it app.py silently skips swimlane
generation).
Standalone:  python3 scripts/swimlane_export.py steps.json out.png "Title"
             (steps.json = [["Actor","System","Description"], ...])
"""
import json
import re
import sys

# Pastel lane colors (cycled in order)
_LANE_COLORS = ["#dbeafe", "#dcfce7", "#fef9c3", "#fce7f3", "#e0e7ff", "#fee2e2", "#d1fae5", "#fef3c7"]
_LANE_EDGE   = ["#3b82f6", "#22c55e", "#eab308", "#ec4899", "#6366f1", "#ef4444", "#10b981", "#f59e0b"]

# Steps containing these words get a DASHED incoming arrow (return/condition/rejection flow)
_COND_RX = re.compile(r"otherwise|condition|if not|back|return|refund|reject|not approved|error|rollback|fail", re.I)


def _wrap(text, width=26, max_lines=3):
    words, lines, cur = str(text or "").split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= width:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur)
            cur = w
            if len(lines) == max_lines - 1:
                break
    if cur:
        lines.append(cur)
    rest = " ".join(words[sum(len(l.split()) for l in lines):])
    if rest and lines:
        lines[-1] = (lines[-1][: width - 1] + "…") if len(lines[-1]) >= width else (lines[-1] + " …")
    return "\n".join(lines[:max_lines])


def generate_swimlane(steps, out_path, title=""):
    """steps: [(actor, system, description)] → writes a PNG to out_path. Requires matplotlib."""
    import matplotlib
    matplotlib.use("Agg")  # headless (server) mode
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

    steps = [(a or "Flow", s or "", d or "") for a, s, d in steps if (d or s or a)]
    if len(steps) < 2:
        raise ValueError("a swimlane needs at least 2 steps")

    # Lanes: actors ordered by FIRST APPEARANCE
    actors = []
    for a, _s, _d in steps:
        if a not in actors:
            actors.append(a)
    lane_of = {a: i for i, a in enumerate(actors)}

    n, L = len(steps), len(actors)
    BOX_W, GAP_X, LANE_H = 2.6, 0.9, 1.7
    fig_w = max(9.0, 1.8 + n * (BOX_W + GAP_X))
    fig_h = max(3.6, 1.2 + L * LANE_H)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=150)
    ax.set_xlim(0, fig_w)
    ax.set_ylim(0, fig_h)
    ax.axis("off")

    # Lane bands + actor labels
    top = fig_h - 0.85
    for i, a in enumerate(actors):
        y0 = top - (i + 1) * LANE_H
        ax.add_patch(FancyBboxPatch((0.15, y0), fig_w - 0.3, LANE_H - 0.12,
                                    boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=_LANE_COLORS[i % len(_LANE_COLORS)],
                                    ec=_LANE_EDGE[i % len(_LANE_EDGE)], lw=1.0, alpha=0.55))
        ax.text(0.32, y0 + (LANE_H - 0.12) / 2, _wrap(a, 14, 2),
                fontsize=9, fontweight="bold", va="center", ha="left",
                color=_LANE_EDGE[i % len(_LANE_EDGE)])

    # Step boxes
    x_start = 2.9   # keep clear of the lane label strip on the left
    centers = []
    for k, (a, s, d) in enumerate(steps):
        li = lane_of[a]
        y0 = top - (li + 1) * LANE_H
        cx = x_start + k * (BOX_W + GAP_X)
        cy = y0 + (LANE_H - 0.12) / 2
        ax.add_patch(FancyBboxPatch((cx - BOX_W / 2, cy - 0.62), BOX_W, 1.24,
                                    boxstyle="round,pad=0.03,rounding_size=0.14",
                                    fc="white", ec="#334155", lw=1.1, zorder=3))
        label = f"{k + 1}. " + (f"[{s}] " if s else "") + d
        ax.text(cx, cy, _wrap(label, 30, 4), fontsize=7.4, ha="center", va="center",
                color="#0f172a", zorder=4)
        centers.append((cx, cy))

    # Arrows: solid = progress; dashed if the step contains a condition/return
    for k in range(1, n):
        (x1, y1), (x2, y2) = centers[k - 1], centers[k]
        dashed = bool(_COND_RX.search(steps[k][2]))
        ax.add_patch(FancyArrowPatch((x1 + BOX_W / 2, y1), (x2 - BOX_W / 2, y2),
                                     arrowstyle="-|>", mutation_scale=13,
                                     lw=1.4, color="#475569" if not dashed else "#b45309",
                                     linestyle="--" if dashed else "-",
                                     connectionstyle="arc3,rad=0.12" if y1 != y2 else "arc3,rad=0",
                                     zorder=2))

    ax.text(0.2, fig_h - 0.42, title or "Workflow (Swimlane)",
            fontsize=12, fontweight="bold", color="#1e293b", ha="left")
    ax.text(0.2, fig_h - 0.68, "solid arrow = progress · dashed arrow = condition/return",
            fontsize=7.5, color="#64748b", ha="left")

    fig.savefig(out_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as f:
        raw = json.load(f)
    triples = [tuple(x)[:3] for x in raw]
    out = generate_swimlane(triples, sys.argv[2], title=sys.argv[3] if len(sys.argv) > 3 else "")
    print(f"OK → {out}")
