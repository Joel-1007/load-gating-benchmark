"""Writes paper/results_only.tex: the results of Studies 1 and 2 from manuscript.tex plus a page for co-authors and extra figures. Edit the text in manuscript.tex, not in the output."""
s = open("paper/manuscript.tex").read()
s = s[s.index(r"\subsection{Results}"):s.index(r"\section{Discussion}")]
s = s.replace(r"\subsection{Results}", r"\section{Study 1: Confirmatory Results}\label{sec:conf}")
s = s.replace(r"\section{Study 2: Exploratory Diagnosis}", r"\section{Study 2: Exploratory Diagnosis}\label{sec:expl}")
s = s.replace(r" \citep{diebold1995}", "").replace(r" \citep{newey1987}", "")


INTRO = r"""\title{Recent Forecast Errors Predict Hard Days but Do Not Improve Day-Ahead Load Forecasts\\[4pt]\large Results of Studies 1 and 2 for co-author review}
\author{Joel John}
\date{29 December 2026}
\maketitle

\noindent\textbf{Target journal:} \emph{Forecasting} (MDPI, open access). \textbf{Status:} the results are final; the full manuscript is a draft.

\section{Background}
\textbf{Question.} Electricity load is hard to forecast on unusually cold or hot days. We tested whether a small neural network forecasts these days better when a \emph{gate} scales its hidden units. The gate is driven by a signal, $z$: how much the errors of a simple regression forecast varied over the past week.

\textbf{Main result.} The hypothesis is \textbf{not supported}. The gate passed 1 of 12 comparisons fixed in advance, and none on cold or hot days. Study 2 (exploratory, no retraining) suggests why: a gate given no signal was already about 1\% worse than no gate; the signal shows which days will be hard, but mostly repeats recent baseline failures, many after public holidays; and the frozen rule could reliably detect only gains of about 10\%. We plan to publish this as a careful negative result with a diagnosis, not as a new model.

\textbf{Task and data.} At 10:00 we forecast all 24 hours of the next day.

\begin{center}\small
\begin{tabular}{@{}llll@{}}
\toprule
 & France & Italy & US (secondary) \\
\midrule
Load data & ENTSO-E & ENTSO-E & GEFCom2014 \\
Temperature & Archived forecasts & Archived forecasts & Observed \\
Training & Feb 2016--2022 & Feb 2016--2022 & Feb 2006--2008 \\
Validation & 2023 & 2023 & 2009 \\
Test & 2024--2025 & 2024--2025 & 2010--2011 \\
Test days (stress days) & 727 (85) & 730 (56) & 730 (128) \\
\bottomrule
\end{tabular}
\end{center}

\textbf{Stress days} are test days colder or hotter than the 5\% most extreme training days at either end.

\textbf{What is compared.} All networks are the same except for how they use the signal:
\begin{itemize}\setlength{\itemsep}{0pt}
\item \textbf{Real gate:} the method we test.
\item \textbf{No gate} (ungated): shows whether the gate helps at all.
\item \textbf{Shuffled gate:} the gate gets signal values from other days. This is the placebo.
\item \textbf{Signal as input:} no gate; the signal is an ordinary input.
\item \textbf{Constant gate:} a technical check only.
\end{itemize}
Each forecast is the average of ten networks with different random starts (\emph{seeds}).

\textbf{Success rule.} Errors are mean absolute errors (MAE), so lower is better. In both France and Italy, and against each of the first three alternatives, the real gate had to be better on stress days (upper 95\% bound below zero) and less than 1\% worse on all days. Data, code and this rule were frozen before the test.

\textbf{Two kinds of results.} Section~\ref{sec:conf} (Study 1) is the planned test and gives the verdict. Section~\ref{sec:expl} (Study 2) was planned after we knew the verdict, in two written plans committed before their analyses were run. It is exploratory: it helps to explain the result but cannot change it.

\section{Questions for you}
\begin{enumerate}\setlength{\itemsep}{0pt}
\item Are the results clear, and do you agree with how we interpret them?
\item Is the diagnosis in Section~\ref{sec:expl} convincing, especially the gate split (Table~\ref{tab:split}), the holiday echo (Figure~\ref{fig:timeline}) and the power analysis (Table~\ref{tab:power})?
\end{enumerate}
\textbf{Main limitations:} few cold days in Italy (11), final instead of first-published load values, and only one signal and one small network.

"""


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
before(r"\section{Study 2: Exploratory Diagnosis}\label{sec:expl}", fig("seeds", "seeds", "Stress-day MAE of the ten single seeds and of their mean forecast, which is the primary forecast. The axes do not start at zero.")
       + r"""\textbf{Time of day and course of the test period.} These figures are descriptive. On all days the error curves of the three networks almost coincide (Figure~\ref{fig:hours}). The clearest gap is on Italian stress days around midday and in the afternoon, where the real gate has the highest error. The disadvantage against the ungated network does not come from one short episode (Figure~\ref{fig:cumulative}): in France it builds up mainly from early 2025, and in Italy in several steps.
"""
       + fig("hours", "hours", "MAE by local hour on all days and on stress days.")
       + fig("cumulative", "cumulative", "Cumulative difference in daily MAE between the real gate and two controls, divided by the number of test days. The last point of each line is the mean difference over all days. A rising line means that the real gate is doing worse."))
before(r"\subsection{Can the Gate Work at All?}", r"Figure~\ref{fig:gate} shows this for every day." + fig("gate_response", "gate",
       r"Change in the forecast when $z$ is replaced by its training mean, for each test day (mean over hours and seeds). The change is zero at $z=0$ by definition."))
assert r"\cite" not in s and r"\todo" not in s
open("paper/results_only.tex", "w").write(r"""\documentclass[11pt]{article}
\usepackage[margin=2.3cm]{geometry}
\usepackage{amsmath,amssymb,booktabs,tabularx,graphicx,float}
\usepackage[hidelinks]{hyperref}
\graphicspath{{figures/}{../exploratory/figures/}{../followup_analysis/figures/}}
\begin{document}
""" + INTRO + s + "\n\\end{document}\n")
