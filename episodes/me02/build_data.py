"""me02 data.json: chart series from the raw public data in data/ and the computed results in outputs/results.json
(made by code/compute.py), plus the verified published figures used on screen.

    python3 -I code/compute.py && python3 build_data.py

Nothing is downloaded here. Every number drawn on screen comes from this file or from storyboard text built from it.
"""
import csv, json, pathlib
from datetime import date
H = pathlib.Path(__file__).resolve().parent
RAW = H / "data"
R = json.loads((H / "outputs" / "results.json").read_text())


def fred(name):
    return [(r["observation_date"], float(r[name])) for r in csv.DictReader(open(RAW / f"{name}.csv")) if r[name] not in ("", ".")]
def dec_m(d): return round(int(d[:4]) + (int(d[5:7]) - 0.5) / 12, 4)              # a month, at its middle
def dec_q(d): return round(int(d[:4]) + (int(d[5:7]) - 1 + 1.5) / 12, 4)          # a quarter, at its middle
def dec_d(d):
    y, m, dd = int(d[:4]), int(d[5:7]), int(d[8:10]); return round(y + (date(y, m, dd).timetuple().tm_yday - 0.5) / 365.25, 4)
def series(pairs, nd=3): return {"x": [x for x, _ in pairs], "y": [round(y, nd) if y is not None else None for _, y in pairs]}
def window(pairs, a, b): return [(x, y) for x, y in pairs if a <= x <= b]

S = {}
hp = fred("CSUSHPINSA"); cpi = {d[:7]: v for d, v in fred("CPIAUCSL")}
S["hp"] = series([(dec_m(d), v) for d, v in hp], 2)
S["hp_real"] = series([(dec_m(d), v / cpi[d[:7]] * cpi["2000-01"]) for d, v in hp if d[:7] in cpi], 2)
S["cpi2000"] = series([(dec_m(d), v / cpi["2000-01"] * 100) for d, v in fred("CPIAUCSL") if d >= "1995"], 2)
# FOMC target as a step line: DFEDTAR to 15 Dec 2008, then the upper limit of the range (DFEDTARU)
tar = [(d, v) for d, v in fred("DFEDTAR") if d >= "1994-01-01"] + fred("DFEDTARU")
step, prev = [], None
for d, v in tar:
    if v != prev:
        if prev is not None: step.append((round(dec_d(d) - 0.001, 4), prev))
        step.append((dec_d(d), v)); prev = v
step.append((dec_d(tar[-1][0]), prev))
S["target"] = series(step, 3)
S["fedfunds"] = series([(dec_m(d), v) for d, v in fred("FEDFUNDS") if d >= "1990"], 2)
m30 = {}
for d, v in fred("MORTGAGE30US"): m30.setdefault(d[:7], []).append(v)
S["mort30"] = series([(dec_m(k + "-01"), sum(v) / len(v)) for k, v in sorted(m30.items()) if k >= "1990"], 2)
S["starts"] = series([(dec_m(d), v / 1000) for d, v in fred("HOUST") if d >= "1990"], 3)
S["mdebt"] = series([(dec_q(d), v / 1e6) for d, v in fred("HHMSDODNS") if d >= "1990"], 3)
S["delinq"] = series([(dec_q(d), v) for d, v in fred("DRSFRMACBS")], 2)
S["ted"] = series([(dec_d(d), v) for d, v in fred("TEDRATE") if "2005-06" <= d <= "2010-06"], 2)
S["walcl"] = series([(dec_d(d), v / 1e6) for d, v in fred("WALCL") if d <= "2019-12-31"], 3)
S["payems"] = series([(dec_m(d), v / 1000) for d, v in fred("PAYEMS") if d >= "2000"], 3)
S["unrate"] = series([(dec_m(d), v) for d, v in fred("UNRATE") if d >= "1995"], 1)
S["networth"] = series([(dec_q(d), v / 1e6) for d, v in fred("TNWBSHNO") if d >= "1995"], 2)
S["homeown"] = series([(dec_q(d), v) for d, v in fred("RHORUSQ156N")], 1)

# ---- check that the chart series agree with the computed results, so a drift fails loudly
hpd = dict(hp)
assert hpd[R["house"]["peak_month"] + "-01"] == R["house"]["peak"] and hpd[R["house"]["trough_month"] + "-01"] == R["house"]["trough"]
assert round(max(S["ted"]["y"]), 2) == R["ted"]["max"]
assert abs(max(y for x, y in zip(S["walcl"]["x"], S["walcl"]["y"]) if x < 2009) - R["fed_bs"]["high_2008_tn"]) < 0.01
assert abs(dict(zip(S["payems"]["x"], S["payems"]["y"]))[dec_m(R["jobs"]["pay_peak_month"] + "-01")] * 1000 - R["jobs"]["pay_peak_k"]) < 1

data = {"series": S, "results": R}
# ---- verified published figures (not computed here); each has a row in factcheck.csv with its source URL
data["published"] = {
    "fcic": {"moodys_aaa_2000_07": 45000, "aaa_companies_2010": 6, "aaa_per_day_2006": 30, "downgraded_2006_pct": 83,
             "bear_equity_bn": 11.8, "bear_liab_bn": 383.6, "bear_overnight_bn": 70, "ib_leverage_max": 40, "gse_leverage": 75,
             "lehman_re_bn": 111, "option_arm_share": "nearly 1 in 10", "families_foreclosed_m": 4, "families_behind_m": 4.5,
             "wealth_lost_tn": 11, "aig_committed_bn": 180, "aig_derivatives_bn": 79},
    "fed": {"bear_assets_bn": 400, "bear_loan_bn": 12.9, "maiden_lane_bn": 29, "aig_loan_bn": 85, "aig_stake_pct": 79.9, "aig_assets_tn": 1,
            "mbs_bn": 500, "gse_debt_bn": 100, "qe1_tn": 1.75, "scap_banks": 19, "gdp_fall_2013_pct": 4.3},
    "tarp": {"authorized_bn": 700, "disbursed_bn": 443.5, "collected_bn": 443.1, "collected_ex_aig_bn": 425.5, "cost_bn": 31.1},
    "nber": {"peak": "December 2007", "trough": "June 2009"},
}
(H / "data.json").write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False))
print("data.json", round((H / "data.json").stat().st_size / 1024), "KB;", len(S), "series")
