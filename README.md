# Motion Lab | NFL Big Data Bowl 2027

**Does a receiver’s ability to brake during a Combine curl drill tell us more than his 40 yard dash time about when motion works against man or zone coverage?**

We linked Combine sensor traces to **15,027 regular season passing plays by 71 wide receivers** from 2023 through 2025. Braking produced a slightly larger difference in equilibrium value between receiver groups. The uncertainty was wide enough that either measure could have the advantage.

[Read the research writeup](WRITEUP.md) · [Get the offline dashboard](dashboard.html) · [Explore the aggregate results](results.json)

## Try the dashboard

Download [dashboard.html](dashboard.html) using GitHub’s **Download raw file** button, then open the saved file in a browser. The data and controls are embedded in the file. No server, installation, or NFL data download is needed.

1. Select **Sensor · High braking** and keep **All eligible plays** selected. Compare motion and stationary EPA against man coverage.
2. Switch to **Sensor · Low braking**. The outlined equilibrium moves to the opposite corner.
3. Choose a team and situation. Move the motion and man coverage sliders to see how the estimated cost of predictability changes. **Reset to observed** restores the recorded rates.

The team selector changes the observed tendencies. The payoff matrix pools league plays for the selected tier and situation. Missing matchups prevent an equilibrium estimate.

## What changed between the groups?

![Side by side EPA matrices showing stationary against man for high braking and motion against zone for low braking](figures/payoff_matrix_heatmaps.png)

The largest difference appeared on motion plays against man coverage. High braking receivers averaged **−0.230 EPA** on 133 plays. Low braking receivers averaged **+0.247 EPA** on 116 plays. Both intervals include zero. Treat this 0.477 EPA gap as an exploratory film review hypothesis, not a confirmed effect.

| Comparison | Difference in equilibrium EPA per play | 95% bootstrap interval |
| --- | ---: | ---: |
| High minus low braking | −0.165 | −0.331 to +0.022 |
| Faster minus slower 40 | +0.129 | −0.049 to +0.262 |
| Absolute braking gap minus absolute 40 gap | +0.036 | −0.148 to +0.220 |

## Robustness checks

Details are in the [writeup](WRITEUP.md) and every number comes from [robustness.json](robustness.json).

* **Reliability.** Only 2 WRs had two valid curl attempts, so test-retest reliability could not be measured. Curl braking agreed modestly with comeback (ρ = 0.34) and speed out (ρ = 0.24) braking, but not with the shuttle or three cone.
* **Draft year.** The 2023 class braked less on average (6.43 vs 7.00 and 6.95 yards/s², p = 0.0005). Tiers split within each class shrank the equilibrium gap to −0.083 (−0.247 to +0.090).
* **Clustering and context.** A receiver cluster bootstrap, a mixed model with a receiver random intercept, two-way clustered OLS and an out-of-fold adjustment for down, distance, field position, score, offense and season all kept the same equilibrium corners. No equilibrium gap interval excluded zero.
* **Targets.** Restricted to plays where the cohort WR was targeted, the motion against man gap fell to −0.243 on 33 and 24 plays.

![Sensitivity checks](figures/robustness_sensitivity.png)

## How the model works

* **Combine measurements.** We calculate the largest speed loss over 0.4 seconds during the curl break and divide by 0.4 seconds to measure braking in yards/s². We also measure launch acceleration. Each receiver contributes the median of his valid attempts.
* **NFL performance.** We match receivers by NFL ID and restrict the sample to regular season plays with one recorded cohort WR running a route. Motion describes that receiver at the snap. Expected points added (EPA) measures the whole play, including passes to teammates.
* **Equilibrium.** The offense chooses how often to use motion and the defense chooses how often to play man. The solver checks pure and mixed strategies to find the EPA each side can guarantee against a best response.
* **Exploitability.** Each gap estimates how much a best responding opponent could gain against an observed tendency relative to equilibrium. The model treats choices as simultaneous. Real defenses can react to motion, so the gaps do not establish what a change in play calling would earn.
* **Uncertainty.** Each of 2,000 bootstrap draws resamples whole games. Both tier comparisons use the same game weights to preserve their relationship.

## Reproduce the analysis

The repository includes aggregate results and figures. Raw NFL files and individual receiver measurements stay local.

Obtain the 2027 Big Data Bowl files through Kaggle. Place the following CSVs in `~/Downloads/nfl-big-data-bowl-2027/nfl-big-data-bowl-2027/`, or change `DATA` in [build.py](build.py).

```text
combine_results.csv
combine_tracking.csv
games.csv
player_play.csv
players.csv
```

From the repository root on macOS or Linux, use Python 3.11 or newer. Node.js is needed only for the dashboard checks.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install "numpy>=2" pandas scipy statsmodels matplotlib
python build.py
python figures.py
python unit_check.py
node check.js
python writeup_check.py
```

The same pipeline runs end to end on Kaggle in [notebooks/motion-lab-bdb-2027.ipynb](notebooks/motion-lab-bdb-2027.ipynb). It reads `/kaggle/input/nfl-big-data-bowl-2027/` and falls back to the local folder above.

[build.py](build.py) uses [traits.py](traits.py) and [template.html](template.html) to regenerate the dashboard, aggregate results, and local `wr_traits.csv`. It also calls [reliability.py](reliability.py) and [sensitivity.py](sensitivity.py) to write `robustness.json`. Edit the template when changing the dashboard so future builds retain your changes.

[figures.py](figures.py) renders the [payoff matrices](figures/payoff_matrix_heatmaps.png) [bootstrap comparisons](figures/bootstrap_contrasts.png), [braking reliability](figures/braking_reliability.png) and [sensitivity checks](figures/robustness_sensitivity.png). [writeup_check.py](writeup_check.py) confirms every number in the writeup matches the JSON outputs and the word and figure limits. [unit_check.py](unit_check.py) checks the speed scale against sprint splits. [check.js](check.js) exercises the dashboard calculations across teams, situations, and tiers.
