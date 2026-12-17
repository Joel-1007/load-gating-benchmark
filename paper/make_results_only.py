"""Writes paper/results_only.tex: the Results section of manuscript.tex plus extra figures. Edit the text in manuscript.tex, not in the output."""
s = open("paper/manuscript.tex").read()
s = s[s.index(r"\section{Results}"):s.index(r"\section{Discussion}")]


def fig(name, label, cap):
    return f"\n\\begin{{figure}}[H]\n\\includegraphics[width=\\textwidth]{{{name}}}\n\\caption{{{cap}}}\\label{{fig:{label}}}\n\\end{{figure}}\n\n"


def before(anchor, text):
    global s
    assert s.count(anchor) == 1, anchor
    s = s.replace(anchor, text + anchor)


before(r"\textbf{Stress days.}", r"Figure~\ref{fig:comparisons} shows the same comparisons." + fig("comparisons", "comparisons",
       r"Change in MAE from the real gate against each control, in per cent of the control's MAE, with 90\% intervals. Above zero, the real gate is worse."))
before(r"\textbf{Seeds.}", r"Figure~\ref{fig:accuracy} shows these values without the weekly repeat." + fig("accuracy", "accuracy",
       "MAE of the models. The repeat of the same hour a week earlier is left out because its larger error would stretch the axes."))
before(r"\subsection{Exploratory Analyses}", fig("seeds", "seeds", "Stress-day MAE of the ten single seeds and of their mean forecast, which is the primary forecast. The axes do not start at zero.")
       + r"""\textbf{Time of day and course of the test period.} These figures are descriptive. On all days the error curves of the three networks almost coincide (Figure~\ref{fig:hours}). The clearest gap is on Italian stress days around midday and in the afternoon, where the real gate has the highest error. The disadvantage against the ungated network does not come from one short episode (Figure~\ref{fig:cumulative}): in France it builds up mainly from early 2025, and in Italy in several steps.
"""
       + fig("hours", "hours", "MAE by local hour on all days and on stress days.")
       + fig("cumulative", "cumulative", "Cumulative difference in daily MAE between the real gate and two controls, divided by the number of test days. The last point of each line is the mean difference over all days. A rising line means that the real gate is doing worse."))
before(r"\subsubsection{Can the Gate Work at All?}", r"Figure~\ref{fig:gate} shows this for every day." + fig("gate_response", "gate",
       r"Change in the forecast when $z$ is replaced by its training mean, for each test day (mean over hours and seeds). The change is zero at $z=0$ by definition."))
assert r"\cite" not in s and r"\todo" not in s
open("paper/results_only.tex", "w").write(r"""\documentclass[11pt]{article}
\usepackage[margin=2.3cm]{geometry}
\usepackage{amsmath,amssymb,booktabs,tabularx,graphicx,float}
\usepackage[hidelinks]{hyperref}
\graphicspath{{figures/}{../exploratory/figures/}}
\begin{document}

""" + s + "\n\\end{document}\n")
