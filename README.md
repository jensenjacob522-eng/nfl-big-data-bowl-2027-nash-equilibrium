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

The largest difference appeared on motion plays against man coverage. High braking receivers averaged **−0.230 EPA** on 133 plays. Low braking receivers averaged **+0.247 EPA** on 116 plays. Both intervals include zero. These plays are a useful starting point for film review, especially to see how often the moving receiver was the intended target.

| Comparison | Difference in equilibrium EPA per play | 95% bootstrap interval |
| --- | ---: | ---: |
| High minus low braking | −0.165 | −0.331 to +0.022 |
| Faster minus slower 40 | +0.129 | −0.049 to +0.262 |
| Absolute braking gap minus absolute 40 gap | +0.036 | −0.148 to +0.220 |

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
python -m pip install "numpy>=2" matplotlib
python build.py
python figures.py
python unit_check.py
node check.js
```

[build.py](build.py) uses [traits.py](traits.py) and [template.html](template.html) to regenerate the dashboard, aggregate results, and local `wr_traits.csv`. Edit the template when changing the dashboard so future builds retain your changes.

[figures.py](figures.py) renders the [payoff matrices](figures/payoff_matrix_heatmaps.png) and [bootstrap comparisons](figures/bootstrap_contrasts.png). [unit_check.py](unit_check.py) checks the speed scale against sprint splits. [check.js](check.js) exercises the dashboard calculations across teams, situations, and tiers.
