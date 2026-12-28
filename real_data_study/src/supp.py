"""Supplement: plan, changes to the plan, full sensitivity table, checks."""
import json,os
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));J=lambda n:json.load(open(f'{W}/out/{n}.json'));SE,EX,MA=J('sens'),J('extra'),J('main')
esc=lambda s:s.replace('%','\\%');iv=lambda v:f"${v[0]:+.2f}$ [${v[1]:.2f}$, ${v[2]:.2f}$]"
rows=''.join(f"{esc(s['name'])} & {s['k']:g} & "+' & '.join(f"{s['env'][e]['buffer']:.2f} & {iv(s['env'][e]['s1'])}" for e in 'NLC')+'\\\\\n' for s in SE)
cv=''.join(f"{q['k']:g} & "+' & '.join(f"{q[e]['stock']:.1f} & {q[e]['lost']:.2f} & {q[e]['lost_s']:.2f} & {q[e]['cost'][0]:.2f} & {q[e]['cost_s'][0]:.2f}" for e in 'NLC')+'\\\\\n' for q in EX['curve'])
rs=''.join(f"{q['r']} & "+' & '.join(f"{q[e][0]:.2f} & {q[e][1]:.2f}" for e in 'NLC')+'\\\\\n' for q in EX['reserve'])
plan=open(W+'/PROTOCOL.md').read().replace('\\','')
T=r'''\newif\ifblind\ifdefined\BLIND\blindtrue\else\blindfalse\fi
\documentclass[10pt,a4paper]{article}\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{mathptmx,courier}\usepackage[margin=2cm]{geometry}\usepackage{booktabs,longtable,pdflscape,enumitem,listings,amsmath}\usepackage[font=small,labelfont=bf]{caption}
\lstset{basicstyle=\ttfamily\footnotesize,breaklines=true,columns=fullflexible,breakindent=0pt,keepspaces=true}
\renewcommand{\thetable}{S\arabic{table}}\renewcommand{\thefigure}{S\arabic{figure}}\usepackage{graphicx}\renewcommand{\thesection}{S\arabic{section}}
\title{\textbf{Supplementary material}\\[4pt]\large When does sharing stock protect food distributors? A simulation using retail sales, port traffic and customs records}\date{}
\author{\ifblind [Author details removed for anonymous review]\else Mohamed Ayari, Andrea Tancio, Mezna Gawas, Mohammed Ali\fi}
\begin{document}\maketitle
\section{Changes and additions to the analysis plan}
Section S7 reproduces the historical internal plan. It is retained verbatim for comparison, including original dates and parameter assumptions. The protocol and code have since changed. The archived fingerprints do not establish priority or independent preregistration.
\begin{itemize}[itemsep=1pt]
\item Before the plan was written, an error was found on the tuning data and corrected: the forecast covered one day too many, which gave the plan without safety stock an extra day of cover.
\item The trigger of the emergency supplier was first searched up to two days of cover, and the best value was the largest. The range was widened to ten days. Two cheaper emergency suppliers were added at the same time. The result for the planned supplier did not change.
\item A disruption rate of 20 times the observed one was dropped, because the chances of a local and a common disruption then add to more than one.
\item Added after the main comparisons were known: Proposition 1 and its test against spare supply, results by length of the disruption and for each disruption, the rule applied to the recorded paths, the distribution of gains between firms, the worst tenth of the runs, partners that keep larger reserves, runs without the Gulf ports, and the Hamad Port example.
\item The addendum on real importers and sourced values (end of Section S7) was written after the main results and after counting how many importers each product has, but before any fall in receipts or any run with these values was looked at. The firm-level results with sourced costs (premium) were added afterwards.
\end{itemize}
\section{Checks}
\begin{itemize}[itemsep=1pt]
\item \textbf{Two simulators.} The fast version is written in C and the check in plain Python. On 12 random tuning runs, three environments and six policies, demand, lost sales, transfers and stockout days agree to within $10^{-10}$ units. On 60 random test runs, three environments and five policies the largest gap is @@GAP@@ units.
\item \textbf{No use of the future.} Setting all demand after day 900 to zero leaves every forecast up to that day unchanged.
\item \textbf{Plan without safety stock.} A 14-day linear programme solved again every day orders the same quantity in 1,160 of 1,200 decisions. Over all days the two order almost the same amount: the means differ by 0.4\%.
\item \textbf{Delivery delay in practice.} In the distributor orders from Bangladesh, the average backlog corresponds to a delay of @@DL@@ days for the median product (quartiles @@D1@@ and @@D3@@). The lead times tested here are 3 to 28 days.
\item \textbf{Lower bound.} On 120 test runs in each environment, no policy costs less than the plan with perfect knowledge, and sharing never raises the cost of that plan.
\end{itemize}
\section{Additional figures}
\begin{figure}[h!]\centering\includegraphics[width=.86\textwidth]{figures/figS_runs.pdf}\caption{Lost sales of the group in all 1,855 test runs of each environment. The further left a curve, the better.}\end{figure}
\begin{figure}[h!]\centering\includegraphics[width=.86\textwidth]{figures/figS_tuning.pdf}\caption{Choice of the parameters on the tuning data. The chosen values are marked. Cost is the expected cost of a year in \% of purchase cost. Without sharing it is @@NONE@@\%.}\end{figure}
\begin{figure}[h!]\centering\includegraphics[width=.86\textwidth]{figures/figS_variability.pdf}\caption{Variability of 178 store series used here and of recorded distributor orders for 27 products in Bangladesh. Days on which the company was closed make daily orders look more variable, so the weekly comparison is the fairer one.}\end{figure}
\clearpage
\begin{landscape}
\section{Full results}
\begin{longtable}{@{}lrrrrrrr@{}}
\caption{Sensitivity. Cost without sharing and change from sharing, tuned safety stock, points of purchase cost, 95\% interval (4,000 draws)}\\\toprule
 & & \multicolumn{2}{c}{No disruption} & \multicolumn{2}{c}{One firm hit} & \multicolumn{2}{c}{All firms hit}\\
Setting & $k$ & Cost & Change & Cost & Change & Cost & Change\\\midrule\endhead
'''+rows+r'''\bottomrule\end{longtable}
\begin{longtable}{@{}r*{3}{rrrrr}@{}}
\caption{Results by safety stock $k$. Stock in days of demand; lost sales (\%) and cost (\% of purchase cost) without and with sharing}\\\toprule
 & \multicolumn{5}{c}{No disruption} & \multicolumn{5}{c}{One firm hit} & \multicolumn{5}{c}{All firms hit}\\
$k$ & Stock & Lost & Lost, sh. & Cost & Cost, sh. & Stock & Lost & Lost, sh. & Cost & Cost, sh. & Stock & Lost & Lost, sh. & Cost & Cost, sh.\\\midrule\endhead
'''+cv+r'''\bottomrule\end{longtable}
\begin{table}[h]\centering\caption{Days of demand that each partner keeps for itself. Cost and lost sales (\%), tuned safety stock}
\begin{tabular}{@{}rrrrrrr@{}}\toprule & \multicolumn{2}{c}{No disruption} & \multicolumn{2}{c}{One firm hit} & \multicolumn{2}{c}{All firms hit}\\Days & Cost & Lost & Cost & Lost & Cost & Lost\\\midrule
'''+rs+r'''\bottomrule\end{tabular}\end{table}
\end{landscape}
\section{How the port disruptions were found}
\textbf{Data.} IMF PortWatch estimates daily calls of cargo ships at each port from ship positions. We added them up by week, from January 2019 to 14 December 2026, and kept the 288 ports with enough regular traffic.

\textbf{Rule.} The baseline is the median of weekly calls from 56 to 5 weeks earlier. A disruption starts when calls are below a threshold share of this baseline, and of the average for the same three weeks one year earlier, for two weeks in a row. The second condition removes ordinary seasonal lows. The baseline is then frozen. The disruption ends at the first of two consecutive weeks at or above 85\% of it. Weekly supply is the ratio of calls to the frozen baseline. Disruptions still open on 14 December 2026 are used up to that date.

\textbf{Threshold.} A noisy port needs a lower threshold than a steady one. It is $\min(0.75,e^{-4\sigma_i})$, where $\sigma_i$ is the standard deviation of log calls at port $i$ around its own level and season. The factor 4 was chosen with artificial histories that contain no disruptions. They copy each port's level, season and noise under three noise models. The factor was raised until false alarms fell below 10\% of the number of events found in the recorded data, under the worst of the three. The rule then finds 78 disruptions, with a false-alarm share of 9.6\%; a later check with 700 new histories gave 10.1\%. So about eight of the 78 may be false, and most of those would be short. The artificial histories served only to set this threshold. They are not used anywhere else. With a flat threshold of 75\% the rule would have found 513 events, many of them noise.

\textbf{Effect on the main result.} @@SH@@ The code of the rule is in \texttt{src/ports}.
\section{Real importers: checks and results by product}
\begin{table}[h]\centering\small\caption{Recorded cuts under other definitions. Shares in \% of cuts, with 95\% intervals that resample products}
\begin{tabular}{@{}lrrrrrrr@{}}\toprule
 & Products & Firms & Cuts & \multicolumn{2}{c}{Others at 80\% or more} & \multicolumn{2}{c}{Gap filled by extra supply of}\\
Definition & & & & In a cut & No cut & 20\% & 50\%\\\midrule
@@FT@@\bottomrule\end{tabular}\end{table}
\begin{table}[h]\centering\small\caption{Main definition, by product. Receipts of the other regular importers in \% of usual (median)}
\begin{tabular}{@{}llrrrrr@{}}\toprule
Code & Product & Imports, million US\$ & Cuts & In a cut & No cut & Others at 80\% or more, \% of cuts\\\midrule
@@FP@@\bottomrule\end{tabular}\end{table}
A cut lasts a median of @@FM@@ months, and a regular importer has on average @@FY@@ cuts a year. This is far more often than ports are disrupted (0.039 a year), because it includes uneven buying and falls that the firm chose. We therefore do not use it as the rate of disruptions.

\textbf{Checks.} The counts were repeated with a second program that shares no code with the first, with identical results (\texttt{src/recheck\_firms.py}). We compared 56 records from the official files for May 2019 and May 2024 with the copy: declaration number, item, quantity, value and product code were the same in all of them.
\clearpage
\section{Analysis plan as written}
\begin{lstlisting}
'''+plan+r'''
\end{lstlisting}
\clearpage
\section{Revision analyses and interpretation}
These checks were designed after inspecting the original results. They are exploratory. The historical plan above is not a description of these additional checks.

\textbf{Selection.} The two thresholds in the original code use days 366--1,941 for mean sales and 310--1,941 for zero runs. The broader screen ends both on day 1,085. The evaluation start range remains 1,251--1,571. The first 53 groups retain their positions for paired comparison. The remaining 74 follow in item and state order. Original training and evaluation seeds are 11 and 2027. The full-sample port weights remain fixed. With assumed costs, $(k,a,r)=(4,2,1)$ on the broader screen. The two alternative scenarios use $(4,1.5,1)$.

\textbf{Uncertainty.} For each scenario we sum costs by item and country separately for each policy. Each of 10,000 draws independently resamples items and countries, preserving their original counts. The same multiplicities apply to both policies. Savings are $100(1-C_{share}/C_{alone})$ for the weighted sums. We report the 2.5th and 97.5th percentiles. These are pointwise intervals without correction for exploratory scenario selection. In the normal scenario, country indexes matched run blocks rather than a physical shock. The original parameter grid used 4,000 draws for its differences.

\textbf{Customs.} The primary implementation allows two inactive months among observed baseline months and uses the available months in each window. The stricter variants require ten positive baseline months, then also complete cut and recovery windows. Resampling product codes 10,000 times gives intervals of 52.4--72.5\%, 52.1--73.2\% and 53.6--75.0\%, respectively. The main measure uses dollar values. The weight analysis is a separate check. The annualized count divides retained events by eligible observations outside blocked spells and multiplies by twelve.

\textbf{Port data.} The simulation uses the archived weekly paths, including observations above 100\%. Nine episodes have such weeks. Summary percentages may differ from uncapped means. The original false-alarm estimates in Section S5 are model-based calibration results, not independently observed error rates. Recovery beyond the observation cutoff is unknown. After the last available week, the model resumes ordinary supplier limits. The complete-episode check excludes nine test paths and retains 1,378 group--episode pairs.

\textbf{Economics.} The historical 1.20 limit and the 27-day inventory assumption serve as scenarios. The revised 1.18 scenario uses $100/84.8456$ rounded to two decimals. Industrial capacity utilization need not translate into available orders. Handling at both ends, travel distance, truck load and pallet weight are assumptions. Cost comparisons exclude unchanged purchase expenditure.

\textbf{Replication.} The additional code is in \texttt{src/revision.py}. Numerical outputs are in \texttt{out/revision.csv} and \texttt{out/revision\_customs.json}. The historical scripts and original outcomes are retained for comparison.
\end{document}
'''
import re
g=re.search(r'over 900 comparisons: ([\d.e+-]+)',open(W+'/out/recheck.txt').read()).group(1);m=float(g);e=0
while m<1:m*=10;e+=1
_F=J('firms');_c=lambda v:f"{100*v[0]:.0f} [{100*v[1]:.0f}, {100*v[2]:.0f}]";_ft=''
for _k,_l in(('main','Main definition'),('below 25%','Below 25\\% of usual'),('three-month window','Three-month window'),('all events','Also firms that did not return'),('weight','Weight in place of value'),('all edible codes','All edible codes')):_v=_F[_k];_ft+=f"{_l} & {_v['products']} & {_v['firms']} & {_v['events']} & {_c(_v['others80'])} & {_c(_v['others80_norm'])} & {_c(_v['need20'])} & {_c(_v['need50'])}\\\\\n"
_fp=''.join(f"{_k} & {_v['name']} & {_v['usd']:,.0f} & {_v['events']} & {100*_v['others']:.0f} & {100*_v['normal']:.0f} & {100*_v['others80']:.0f}\\\\\n" for _k,_v in _F['by_product'].items())
for _k,_v in(('@@FT@@',_ft),('@@FP@@',_fp),('@@FM@@',f"{_F['main']['months']:.0f}"),('@@FY@@',f"{_F['main']['per_year']:.1f}")):T=T.replace(_k,_v)
_s=J('short');T=T.replace('@@SH@@',f"Without the {35-_s['5']['n']} test disruptions of up to four weeks, sharing saves {abs(_s['5']['L'][2]):.0f}\\% when one firm is hit and {abs(_s['5']['C'][2]):.1f}\\% when all are. With only those of eight weeks or more ({_s['8']['n']}) it saves {abs(_s['8']['L'][2]):.0f}\\% and {abs(_s['8']['C'][2]):.1f}\\%. In the main test the figures are {abs(MA['contrasts']['L|sharing, tuned safety stock']['rel']):.0f}\\% and {abs(MA['contrasts']['C|sharing, tuned safety stock']['rel']):.1f}\\%.")
T=T.replace('@@NONE@@',f"{J('figdata')['tune']['none']:.3f}")
_d=J('orders')['delay_days']
for _k,_v in zip(('@@D1@@','@@DL@@','@@D3@@'),_d):T=T.replace(_k,f'{_v:.1f}')
open(W+'/paper/supplement.tex','w').write(T.replace('@@GAP@@',f'${m:.0f}\\times10^{{-{e}}}$'));open(W+'/paper/supplement_blinded.tex','w').write('\\def\\BLIND{1}\\input{supplement.tex}\n')
