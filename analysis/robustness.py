"""Exploratory calendar-alignment checks that preserve the order of time series.

The reference distributions are all circular shifts (including the observed
alignment). Fractions are exact conditional on a uniform random relative phase;
that null is illustrative, not literally randomized in observational time data.
Nonstationarity and the end-to-start seam limit inferential interpretation.
"""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

def shift_correlation(x, y):
    x, y = np.asarray(x), np.asarray(y)
    assert len(x) == len(y) and len(x) > 2
    shifts = np.array([spearmanr(x, np.roll(y, k)).statistic for k in range(len(y))])
    n_extreme = int(np.sum(np.abs(shifts) >= abs(shifts[0]) - 1e-12))
    return float(shifts[0]), n_extreme, len(shifts)

def shift_window_contrast(values, start, early_len=13, late_offset=28, late_len=13):
    """Compare the later vs earlier window of equal length, at every cyclic placement."""
    vals = np.asarray(values, dtype=float)
    assert np.isfinite(vals).all()
    assert start + late_offset + late_len <= len(vals)
    def contrast(a):
        return float(a[start+late_offset:start+late_offset+late_len].mean()
                     - a[start:start+early_len].mean())
    refs = np.array([contrast(np.roll(vals, k)) for k in range(len(vals))])
    count = int(np.sum(np.abs(refs) >= abs(refs[0]) - 1e-12))
    return float(refs[0]), count, len(refs)

def checks(daily, monthly, prices):
    national = monthly[monthly.region == 'Türkiye'].merge(
        prices[(prices.country == 'TUR') & (prices.metric == 'Headline')], on='month'
    ).sort_values('month')
    rows = []
    for measure in ['economic_pct','strict_pct','economic_top10_pct','economic_distinct_pct','economic_no_currency_pct']:
        stat, count, n = shift_correlation(national[measure], national.mom_pct)
        rows.append(dict(check='Monthly CPI alignment', measure=measure, statistic=stat,
                         unit='Spearman rho', extreme=count, shifts=n, reference_fraction=count/n))
    d = daily[daily.region == 'Türkiye'].sort_values('date').reset_index(drop=True)
    start = int(d.index[d.date == '2023-05-01'][0])
    assert len(d) == 365 and d.coverage_ok.all()
    for measure in ['economic_pct','strict_pct','economic_distinct_pct','economic_no_currency_pct','Election_pct']:
        stat, count, n = shift_window_contrast(d[measure], start)
        rows.append(dict(check='Post- vs pre-election window', measure=measure, statistic=stat,
                         unit='percentage points', extreme=count, shifts=n, reference_fraction=count/n))
    return pd.DataFrame(rows)
