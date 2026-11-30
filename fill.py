"""Fill a scratch copy of the template with an illustrative example (for the org README screenshots only)."""
import re
from pathlib import Path

HYP = ("Sampling training tasks by their current success rate beats uniform sampling for "
       "multi-task contact-rich RL, at equal compute.")
KEY = {
    "The hypothesis in one sentence:": HYP,
    "Hypothesis (a testable claim):": HYP,
    "Why it matters to the robotics community:": "one policy for many assembly variants, without a hand-tuned curriculum.",
    "Why existing work does not already settle it:": "curricula are hand-designed, or tested only on tasks without contact.",
    "Enumerate the contributions:": "(1) a success-guided task sampler; (2) an equal-compute comparison against uniform and hand curricula; (3) real-robot transfer.",
    "Closest prior work and how it bears on the hypothesis:": "prioritized level replay picks tasks by learning progress; we test whether success rate alone suffices.",
    "Approach used to test the hypothesis:": "track per-task success in parallel simulation; sample the next batch toward tasks near 50\\% success.",
    "Why it is a fair test (not built to confirm it):": "same policy, reward, compute and seeds for every sampler; only the sampler changes.",
    "Experiment that could support or falsify the hypothesis:": "share of held-out configurations solved: success-guided vs. uniform vs. hand curriculum.",
    "What a negative result would show:": "if uniform matches it, task choice is not the bottleneck at this scale.",
    "Evidence that would convince a skeptical reviewer:": "gains on held-out configurations and on the real robot, over 5 seeds.",
    "If the experiments support the hypothesis, we conclude:": "where to train matters as much as how; success rate is a cheap, sufficient signal.",
    "If they refute it, we still learn:": "the bottleneck is exploration or reward, which narrows the next study.",
    "Limitations, and what the final paper adds (Extension Charter candidates):": "one task family so far; the final paper adds two more and a sim-to-real ablation.",
}


def sub(path, old, new, count=1):
    p = Path(path)
    s = p.read_text()
    assert old in s, (path, old)
    p.write_text(s.replace(old, new, count))


for f in Path(".").glob("0[4-9]_*.tex"):
    s = f.read_text()
    for k, v in KEY.items():
        s = s.replace(f"\\textbf{{{k}}} ...", f"\\textbf{{{k}}} {v}")
    f.write_text(s)

sub("05_introduction.tex", "State the paper's hypothesis as a single testable claim.", HYP)
sub("04_abstract.tex", "\\begin{abstract}\n", "\\begin{abstract}\n" + HYP +
    " We train one policy over many assembly configurations and compare samplers at equal compute.\n")

# self-review: example scores and justifications
sub("11_self_review.tex", "\\hypscore{0}", "\\hypscore{3}")
sub("11_self_review.tex", "\\feasscore{0}", "\\feasscore{3}")
fills = [
    "Multi-task assembly is a common need; a sampler that removes hand curricula matters to most RL-for-manipulation groups.",
    "Test whether the same sampler helps locomotion, not only assembly.",
    "Yes: uniform matching it on held-out configurations would falsify it.",
    "Three samplers, five seeds each, identical compute; report held-out success with confidence intervals.",
    "The real-robot evaluation covers few configurations.",
    "A second task family, and an ablation of the 50\\% target.",
]
p = Path("11_self_review.tex")
s = p.read_text()
for t in fills:
    s = re.sub(r"(?<=[:?.]) \.\.\.$|^(\s*\\item) \.\.\.$",
               lambda m: (m.group(1) or "") + " " + t, s, count=1, flags=re.M)
p.write_text(s)
for f in ("13_checklists.tex",):
    p = Path(f)
    p.write_text(re.sub(r"\\(saplingcheck|herocheck|selfcheck)\{0\}", r"\\\1{1}", p.read_text()))
