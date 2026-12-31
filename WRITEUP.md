# Does Combine braking change the NFL motion game?

We linked **NFL Combine sensor tracking to regular season NFL performance** for 71 wide receivers on 15,027 passing plays from 2023 through 2025. Our question was whether braking during a curl drill separated the expected value of motion against man and zone coverage more clearly than a timed 40 yard dash.

Braking separated the estimated equilibrium values by 0.165 expected points added (EPA) per play, compared with 0.129 for the 40. The difference of **+0.036 EPA/play** had a paired 95% bootstrap interval of **−0.148 to +0.220**. The data leave room for either measure to separate the groups more clearly.

Robustness checks did not change that conclusion. Curl braking varies by draft class and could not be tested for repeatability. Resampling receivers, adjusting for game situation, splitting tiers within each draft year and keeping only targeted plays all left the same equilibrium corners in place. Every equilibrium gap interval still crossed zero.

## Takeaway for Coaches & Scouts

Use the motion against man clips as a starting point for film review, especially to see how the offense used the moving receiver. The results give us too little evidence to favor braking over the 40 in scouting or to prescribe a motion rate.

## From sensor frames to game plays

* **Drill coverage.** Of 106 WRs, 102 had right curl traces, compared with 29 for the short shuttle and 24 for the three cone drill. We kept PLAYER frames from combine_tracking.csv and matched receiver ID and draft year.
* **Trace quality.** We sorted each attempt by timestamp and required uninterrupted 0.1 second frames, starting speed at most 2 yards/s, an approach reaching 5 yards/s after at least 0.4 seconds and a slowdown to 3 yards/s or less within the next two seconds. Five attempts lacked a clear slowdown, leaving 104 of 109 attempts across 102 WRs.
* **Movement traits.** Peak launch acceleration is the largest speed gain over 0.4 seconds through first reaching 5 yards/s, divided by 0.4 seconds. Peak braking is the largest speed loss over a 0.4 second window in the following two seconds, divided by 0.4 seconds. Both use **yards/s²**. We took each receiver’s median across valid attempts. As a scale check, integrating tracked speed over the official 10 to 40 split duration from the 10 yard mark yielded a median distance of 30.15 yards across 397 usable sprint traces.
* **NFL eligibility.** We joined player_play.csv to games.csv by game ID and kept only regular season games. Each play required exactly one recorded cohort WR on offense, a route, a pass result including sacks or scrambles, known motion at the snap, man or zone coverage, EPA and no nullification. Motion describes that receiver alone. EPA measures the entire play, including throws to teammates.
* **Matched comparison.** Of 19,408 eligible plays, 15,027 linked by nfl_id to WRs with both sensor traits and a recorded 40 time. We split these same 71 WRs at the player medians across all downs. High braking starts at approximately 6.846 yards/s². Faster times include 4.45 seconds or less. Ties enter the higher performance tier.

## Is the braking measure trustworthy?

![Curl braking by draft class and its agreement with peak braking in other drills.](figures/braking_reliability.png)

* **Repeatability.** Only 2 of 102 WRs had two valid curl attempts, too few for an intraclass correlation. We cannot report test-retest reliability.
* **Alternate drills.** Using the largest 0.4 second speed loss in each trace, curl braking agreed modestly with the comeback route (Spearman ρ = 0.34, n = 97) and speed out route (ρ = 0.24, n = 72). It did not agree with the short shuttle (ρ = −0.15, n = 29) or three cone drill (ρ = 0.27, n = 24). The same generic measure on the curl itself matched our gated trait at ρ = 0.98, so the gap reflects the drills, not the formula. Braking looks partly route specific.
* **Draft year.** Mean curl braking was 6.43 yards/s² for the 2023 class, 7.00 for 2024 and 6.95 for 2025 (ANOVA p = 0.0005). Launch showed the same pattern (5.09, 5.48 and 5.35; p = 0.0002). Either way, recording setup or a true class difference, a pooled median split puts more 2023 receivers in the low tier. We therefore repeated the analysis with tiers split at each class median, which moved 16 of 71 receivers.

## Who is in each group?

| Braking tier | Faster 40 | Slower 40 | Mean entry speed (yards/s) | Mean launch (yards/s²) | Eligible routes per WR | Motion rate | Targets per route |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| High | 22 | 14 | 5.312 | 5.383 | 177.2 | 6.8% | 18.9% |
| Low | 16 | 19 | 5.316 | 5.208 | 247.1 | 5.5% | 16.9% |

Entry speed is speed at the start of the strongest braking window. Trait means weight WRs equally. Rates pool eligible routes. Targets per route count targets to the selected WR, rather than his share of all team targets.

| Receiver traits | Pearson r | Spearman ρ |
| --- | ---: | ---: |
| Braking and 40 time | −0.095 | −0.164 |
| Braking and launch acceleration | +0.095 | +0.263 |
| Launch acceleration and 40 time | −0.306 | −0.317 |

Lower 40 times mean faster sprints. The two splits classify 30 receivers differently. At nearly equal entry speeds, stronger braking means shedding more speed over the same interval. That measure alone cannot tell us how quickly the receiver redirects or accelerates out of the cut.

## Why the equilibrium flips

Each cell averages offensive EPA per play. The offense chooses a motion probability to maximize its worst case payoff. The defense chooses a man probability to minimize the offense’s best response. We evaluated pure strategies and interior indifference points.

![Offensive EPA with play counts and 95% intervals for each braking tier. Dark outlines mark opposite equilibrium corners.](figures/payoff_matrix_heatmaps.png)

**High braking.** Against man, stationary beats motion (−0.085 versus −0.230). Against stationary, man holds the offense below zone (−0.085 versus −0.053). Those best responses meet at **0% motion and 100% man**.

**Low braking.** Against zone, motion beats stationary (+0.079 versus −0.046). Against motion, zone holds the offense below man (+0.079 versus +0.247). The equilibrium is **100% motion and 0% man**.

**Football interpretation.** The largest contrast comes from motion against man: −0.230 for high braking versus +0.247 for low braking, a gap of 0.477 EPA/play built on only 133 and 116 plays. Both cell intervals cross zero and overlap. Treat this as an **exploratory film review hypothesis**, not a confirmed effect of braking. The high braking group averaged fewer eligible routes per receiver but drew targets more often per route. Differences in how offenses deploy receivers, who gets the throw and which opponents they face could change whole play EPA even at similar entry speeds. The data cannot isolate those explanations from sampling variation. Only 53.9% of high braking draws and 75.8% of low braking draws reproduced their respective pure corners.

## How much can an opponent exploit observed tendencies?

The offensive gap measures how far the observed motion rate falls below equilibrium value against the defense’s best response. The defensive gap measures excess EPA conceded when the offense best responds to the observed man rate. Each is a separate league estimate in EPA/play.

| Group | Plays | Equilibrium EPA | Offensive gap | Defensive gap |
| --- | ---: | ---: | ---: | ---: |
| All matched | 15,027 | −0.008 | 0.0451 | 0.0291 |
| High braking | 6,378 | −0.085 | 0.0099 | 0.0236 |
| Low braking | 8,649 | +0.079 | 0.1185 | 0.0444 |
| Faster 40 | 8,104 | +0.064 | 0.1302 | 0.0257 |
| Slower 40 | 6,923 | −0.064 | 0.0127 | 0.0342 |

The interactive dashboard compares each team’s tendencies with the league matrix for the selected tier and situation. These gaps describe exposure in a simultaneous game. Defenses can react to motion, so the gaps do not estimate points a team would recover by changing calls.

## How stable is the comparison?

![Game bootstrap intervals for both signed contrasts and the paired difference in absolute equilibrium gaps. All three intervals cross zero.](figures/bootstrap_contrasts.png)

High minus low braking was −0.165 EPA/play. Faster minus slower was +0.129. To compare separation regardless of direction, we subtracted the absolute 40 gap from the absolute braking gap within each draw.

We resampled whole games with replacement 2,000 times, using the same game weights for both splits and solving each matrix again. Percentile intervals use draws with the required cells present. All 2,000 draws supported the overall paired comparison. Tier assignments stayed fixed.

## Does the pattern survive clustering and context?

![High minus low braking contrasts under each sensitivity check.](figures/robustness_sensitivity.png)

The same 71 receivers appear on many plays, so a game bootstrap can understate uncertainty. We ran five checks on all eligible plays.

* **Receiver clusters.** Resampling WRs instead of games widened the equilibrium gap interval to −0.320 to +0.046 and the motion against man gap interval to −1.028 to +0.053.
* **Regression.** A mixed model with a random intercept per receiver, controls for down, distance, field position, score differential, offense and season estimated the motion against man gap at −0.457 (95% CI −0.884 to −0.031, p = 0.036). With receiver and game clustered standard errors it was −0.442 (p = 0.083). The three way braking × motion × man interaction was not significant (p = 0.259). After this many checks, one interval that barely excludes zero is not confirmation.
* **Context adjustment.** We predicted EPA from game situation and offense using models fit on other games, then built the payoff matrix from the residuals. The equilibrium gap shrank to −0.108 (−0.251 to +0.053) and the motion against man gap to −0.385. Team deployment explains part of the raw contrast.
* **Within draft year tiers.** The equilibrium gap shrank to −0.083 (−0.247 to +0.090). The motion against man gap stayed at −0.481.
* **Targeted plays.** EPA covers the whole play, including throws to teammates. On plays where the cohort WR was targeted, the equilibrium gap was −0.094 (−0.337 to +0.198) and the motion against man gap −0.243, from only 33 and 24 plays. High braking WRs were targeted on 24.8% of motion against man routes versus 20.7% for low braking. The pattern weakens when restricted to the receiver's own targets.

All five checks keep the high tier at 0% motion and 100% man and the low tier at the opposite corner. None produces an equilibrium gap interval that excludes zero.
