"""Verify WRITEUP.md numbers against results.json and robustness.json, plus word and figure/table limits."""
import json
import re
from pathlib import Path


def fmt(x, d=3, sign=False):
    s = f'{x:+.{d}f}' if sign else f'{x:.{d}f}'
    return s.replace('-', '−')


def expected(results, robust):
    g = results['groups']['All eligible plays']
    v, cmp = g['views'], g['comparison']
    rel, sen = robust['reliability'], robust['sensitivity']
    hi, lo = v['braking High']['cells'], v['braking Low']['cells']
    alt = rel['alternate_forms']
    yb, yl = rel['draft_year']['braking'], rel['draft_year']['launch']
    reg, pc = sen['regression'], sen['player_cluster']
    want = [
        f"{results['audit']['matched_plays']:,}", str(results['audit']['matched_wr']),
        fmt(abs(cmp['braking']['delta'])), fmt(abs(cmp['forty']['delta'])), fmt(cmp['contrast']['delta'], sign=True),
        fmt(hi[0]['mean']), fmt(lo[0]['mean'], sign=True), fmt(lo[0]['mean'] - hi[0]['mean']),
        f"only {hi[0]['n']} and {lo[0]['n']} plays",
        f"Only {rel['retest']['n_wr']} of {rel['retest']['wr_with_curl']} WRs",
        *(f"ρ = {fmt(alt[k]['spearman'], 2)}, n = {alt[k]['n']}" for k in alt if k != 'CURL_ROUTE_RIGHT'),
        f"ρ = {fmt(alt['CURL_ROUTE_RIGHT']['spearman'], 2)}",
        *(fmt(yb['by_year'][y]['mean'], 2) for y in yb['by_year']), f"p = {yb['anova_p']:.4f}",
        *(fmt(yl['by_year'][y]['mean'], 2) for y in yl['by_year']), f"p = {yl['anova_p']:.4f}",
        f"moved {sen['within_year_tiers']['reclassified']} of",
        f"{fmt(pc['delta'][0])} to {fmt(pc['delta'][1], sign=True)}",
        f"{fmt(pc['motion_man_gap'][0])} to {fmt(pc['motion_man_gap'][1], sign=True)}",
        fmt(reg['mixed']['motion_man_gap']),
        f"95% CI {fmt(reg['mixed']['motion_man_ci'][0])} to {fmt(reg['mixed']['motion_man_ci'][1])}",
        f"p = {reg['mixed']['motion_man_p']:.3f}", fmt(reg['ols_twoway']['motion_man_gap']),
        f"p = {reg['ols_twoway']['motion_man_p']:.3f}", f"p = {reg['mixed']['three_way_p']:.3f}",
        f"{sen['targeted']['High']['cells'][0]['n']} and {sen['targeted']['Low']['cells'][0]['n']} plays",
        f"{100 * sen['target_rate']['High'][0]:.1f}%", f"{100 * sen['target_rate']['Low'][0]:.1f}%",
    ]
    for k in ('context_adjusted', 'within_year_tiers', 'targeted'):
        c = sen[k]
        want.append(f"{fmt(c['delta'])} ({fmt(c['delta_ci'][0])} to {fmt(c['delta_ci'][1], sign=True)})")
        want.append(fmt(c['motion_man_gap']))
    return want


def check(text, results, robust):
    missing = [w for w in expected(results, robust) if w not in text]
    words = len(text.split())
    exhibits = len(re.findall(r'!\[', text)) + len(re.findall(r'^\| ---', text, re.M))
    print(f'{words} words, {exhibits} figures + tables, {len(expected(results, robust)) - len(missing)} numbers verified')
    assert not missing, f'numbers missing from WRITEUP.md: {missing}'
    assert words <= 2000 and exhibits < 10
    for img in re.findall(r'\]\((figures/[^)]+)\)', text):
        assert (Path(__file__).parent / img).exists(), img
    return True


if __name__ == '__main__':
    root = Path(__file__).parent
    check((root / 'WRITEUP.md').read_text(), json.loads((root / 'results.json').read_text()),
          json.loads((root / 'robustness.json').read_text()))
