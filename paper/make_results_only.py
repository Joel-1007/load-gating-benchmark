"""Writes paper/results_only.tex: the Results section of manuscript.tex plus a page for co-authors and extra figures. Edit the text in manuscript.tex, not in the output."""
s = open("paper/manuscript.tex").read()
s = s[s.index(r"\section{Results}"):s.index(r"\section{Discussion}")]


INTRO = r"""\title{Does Error-Variability Gating Improve Day-Ahead Load Forecasting?\\[4pt]\large Results for co-author review}
\author{Joel John}
\date{17 December 2026}
\maketitle

\noindent\textbf{Target journal:} \emph{Forecasting} (MDPI, open access). \textbf{Status:} the results are final; the full manuscript is a draft.

\section{Background}
\textbf{Question.} Electricity load is hard to forecast on unusually cold or hot days. We tested whether a small neural network forecasts these days better when a \emph{gate} scales its hidden units. The gate is driven by a signal, $z$: how much the errors of a simple regression forecast varied over the past week.

\textbf{Main result.} The hypothesis is \textbf{not supported}. The gate passed 1 of 12 comparisons fixed in advance, and none on cold or hot days. Further analyses suggest why: the signal shows which days will be hard, but this did not make the forecasts better. We plan to publish this as a careful negative result, not as a new model.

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

\textbf{Two kinds of results.} Section~\ref{sec:conf} is the planned test and gives the verdict. Section~\ref{sec:expl} was planned after we knew the verdict. It is exploratory: it helps to explain the result but cannot change it.

\section{What we need from you}
\begin{enumerate}\setlength{\itemsep}{0pt}
\item Are the results clear, and do you agree with how we interpret them?
\item Is the explanation in Section~\ref{sec:expl} convincing, especially the simulation in Figure~\ref{fig:control}?
\item Do you agree to submit to \emph{Forecasting}? Its fee is CHF 1,800 if the paper is accepted.
\item Do you agree to make the code public with the paper?
\item Please send your full name, affiliation, contribution, funding and any conflicts of interest.
\end{enumerate}
\textbf{Please also note.} Joel John approved the final protocol alone before the test was run; the co-authors had not approved it. Please say if you disagree with any part of it. Generative AI (Claude) was used for code, analysis, figures and drafting; the paper will say so. Main limitations: few cold days in Italy (11), final instead of first-published load values, and only one signal and one small network.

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
before(r"\subsection{Exploratory Analyses}", fig("seeds", "seeds", "Stress-day MAE of the ten single seeds and of their mean forecast, which is the primary forecast. The axes do not start at zero.")
       + r"""\textbf{Time of day and course of the test period.} These figures are descriptive. On all days the error curves of the three networks almost coincide (Figure~\ref{fig:hours}). The clearest gap is on Italian stress days around midday and in the afternoon, where the real gate has the highest error. The disadvantage against the ungated network does not come from one short episode (Figure~\ref{fig:cumulative}): in France it builds up mainly from early 2025, and in Italy in several steps.
"""
       + fig("hours", "hours", "MAE by local hour on all days and on stress days.")
       + fig("cumulative", "cumulative", "Cumulative difference in daily MAE between the real gate and two controls, divided by the number of test days. The last point of each line is the mean difference over all days. A rising line means that the real gate is doing worse."))
before(r"\subsubsection{Can the Gate Work at All?}", r"Figure~\ref{fig:gate} shows this for every day." + fig("gate_response", "gate",
       r"Change in the forecast when $z$ is replaced by its training mean, for each test day (mean over hours and seeds). The change is zero at $z=0$ by definition."))
s = s.replace(r"\subsection{Confirmatory Results}", r"\subsection{Confirmatory Results}\label{sec:conf}").replace(r"\subsection{Exploratory Analyses}", r"\subsection{Exploratory Analyses}\label{sec:expl}")
assert r"\cite" not in s and r"\todo" not in s
open("paper/results_only.tex", "w").write(r"""\documentclass[11pt]{article}
\usepackage[margin=2.3cm]{geometry}
\usepackage{amsmath,amssymb,booktabs,tabularx,graphicx,float}
\usepackage[hidelinks]{hyperref}
\graphicspath{{figures/}{../exploratory/figures/}}
\begin{document}
""" + INTRO + s + "\n\\end{document}\n")
