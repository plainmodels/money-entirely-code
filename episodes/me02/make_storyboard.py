"""Write me02/storyboard.json.

Narration is read verbatim from script_body.md (the source of truth). Each beat gets a scene here. On-screen numbers come
from data.json (outputs/results.json computed by code/compute.py, plus verified published figures), and the CHECK list
asserts that the narration's numbers match data.json, so a drift between script and data fails the build.

The synthetic voice gets its own text (`say`): hard names respelled and every number written out in words, because Kokoro
misreads digits. The subtitles keep the script's own spelling and figures. A check fails the build if any digit is left in `say`.
"""
import json, math, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent
D = json.loads((H / "data.json").read_text())
R, PUB = D["results"], D["published"]
N = 15                                       # minutes in the title; make_publish.py asserts the runtime rounds to this

# ---- narration rows from the script, with their chapter
rows, chapter = [], ""
for l in (H / "script_body.md").read_text().splitlines():
    q = l.split("|")
    if len(q) < 4 or q[1].strip() in ("Time", "---"): continue
    s = q[2].strip().replace("{N}", str(N))
    if s.startswith("**"): chapter = s.strip("*").strip(); continue
    rows.append((chapter, s))
assert len(rows) == 67, len(rows)

# ---- the numbers the narration states, checked against data.json
hs, rt, jb, hm, fd, tg, ld = R["house"], R["rates"], R["jobs"], R["homes"], R["fdic"], R["ted"], R["leverage"]
sub, bs, wl, dq, db, F, FED, TARP = R["subprime_share"], R["fed_bs"], R["wealth"], R["delinq"], R["debt"], PUB["fcic"], PUB["fed"], PUB["tarp"]
CHECK = [
    (0, f"{round(-hs['fall_pct'])}% fall"), (0, f"{jb['jobs_lost_m']} million"), (1, f"in {N} minutes"), (1, "six and a half years"), (1, "more than five"),
    (5, "1%"), (5, "since 1958"), (6, f"{rt['mortgage30_2003_low']}%"), (7, f"rose {round(hs['rise_2000_peak_pct'])}%"), (7, f"rose {round(hs['cpi_2000_peak_pct'])}%"), (7, "four times"),
    (8, f"${db['mortgage_2000q4_tn']:.1f} trillion"), (8, f"${db['mortgage_2007q4_tn']:.1f} trillion"), (9, f"{rt['hikes_2004_06']} times"), (9, f"{rt['peak_target']}%"),
    (12, f"{sub['by_year']['2003']}%"), (12, f"{sub['by_year']['2006']}%"), (12, f"${sub['under620_2006_bn']} billion"),
    (17, "5%"), (17, "15%"), (17, "80%"), (17, "4%"), (19, f"{round(R['illustration']['cases']['15']['cdo']['top (AAA)'])}%"),
    (21, f"{F['moodys_aaa_2000_07']:,}"), (21, "only six"), (22, f"{F['aaa_per_day_2006']} mortgage"), (22, f"{F['downgraded_2006_pct']}%"),
    (24, f"${ld['bear_equity_bn']} billion"), (24, f"${ld['bear_liab_bn']} billion"), (24, f"${math.floor(ld['bear_assets_over_equity'])} of assets"),
    (25, f"just {round(ld['bear_wipeout_pct'])}%"), (25, f"{F['ib_leverage_max']} to 1"), (26, f"${F['bear_overnight_bn']} billion"),
    (27, f"${F['lehman_re_bn']} billion"), (27, f"{F['gse_leverage']} to 1"),
    (29, f"{dq['banks_low']}%"), (29, f"{dq['banks_peak']}%"), (29, f"{['', '', '', '', '', '', '', '', 'eight'][int(dq['banks_mult'])]} times"),
    (31, f"hit {tg['aug2007_high']}"), (31, "under half a point"), (33, f"${FED['bear_assets_bn']} billion"), (34, f"${FED['maiden_lane_bn']} billion"),
    (38, f"${FED['aig_loan_bn']} billion"), (38, f"{FED['aig_stake_pct']}%"), (39, f"${F['aig_committed_bn']} billion"),
    (42, f"was {tg['sep12_2008']} points"), (42, f"reached {tg['max']}"), (42, "nearly ten times"), (43, f"${round(fd['largest']['assets_bn'])} billion"),
    (44, f"{fd['n_2001_2007']} banks"), (44, f"{fd['n_2008_2012']} did"), (44, f"{fd['by_year']['2010']} in 2010"),
    (45, f"${TARP['authorized_bn']} billion"), (46, f"${TARP['disbursed_bn']} billion"), (46, f"${TARP['collected_bn']} billion"), (46, f"${round(TARP['cost_bn'])} billion"),
    (47, f"ten times in fifteen months"), (47, f"{rt['peak_target']}%"), (47, "seven years"), (48, f"${FED['mbs_bn']} billion"), (48, f"${FED['gse_debt_bn']} billion"),
    (49, f"${bs['pre_lehman_tn']} trillion"), (49, f"${bs['high_2008_tn']} trillion"), (49, f"{bs['mult_2008']} times"), (49, f"${round(bs['high_to_2016_tn'], 1)} trillion"),
    (50, f"{FED['scap_banks']} largest"), (52, f"{jb['jobs_lost_m']} million"), (52, "May 2014"), (52, "more than six years"),
    (53, f"{round(jb['u_dec2007'])}% in December 2007"), (53, f"{round(jb['u_peak'])}% in October 2009"), (53, "September 2015"),
    (54, f"it was {round(hm['fc_total_0712_m'])} million"), (54, f"{hm['fc_excess_0712_m']} million"),
    (56, f"${wl['loss_tn']} trillion"), (56, f"{round(-wl['fall_pct'])}%"), (56, f"{hm['own_peak']}% in 2004"), (56, f"{hm['own_low']}% in 2016"),
    (57, "ten and a half years"), (57, "January 2017"), (57, "almost fifteen years"), (57, "until 2021"),
    (61, f"{sub['by_year']['2006']}%"), (61, f"{sub['by_year']['2012']}%"), (61, f"{sub['share_2010_19']}%"),
    (64, f"{FED['gdp_fall_2013_pct']}%"), (64, f"{-R['gdp']['fall_pct']:.1f}%"), (66, f"{jb['jobs_lost_m']} million"),
]
for i, s in CHECK:
    assert s in rows[i][1], (i, s, rows[i][1][:100])
assert hs["months_peak_trough"] > 60 and round(hs["months_to_recover"] / 12, 1) == 10.5 and 14.5 <= hs["real_years_to_recover"] < 15
assert jb["pay_months_to_regain"] > 72 and rt["zero_years"] == 7.0 and rt["cuts_2007_08"] + 1 == 10
assert hs["rise_2000_peak_pct"] / hs["cpi_2000_peak_pct"] > 4

# ---- the synthetic voice's text: respellings, then every number in words
SAY = [("Lehman", "Leeman"), ("Stearns", "Sturns"), ("AIG", "A.I.G."), ("CDO", "C.D.O."), ("FDIC", "F.D.I.C."), ("TED spread", "Ted spread"),
       ("Case-Shiller", "Case Shiller"), ("JPMorgan", "J.P. Morgan"), ("Fannie Mae", "Fanny May"), ("Dodd-Frank", "Dodd Frank"), ("Volcker", "Volker"),
       ("GDP", "G.D.P."), ("US ", "U.S. "), ("triple-A", "triple A"), ("triple-B", "triple B"), ("option ARM", "option arm"), ("interest-only", "interest only"),
       ("hardest-to-sell", "hardest to sell"), ("dot-com", "dot com")]
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
ORD = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}
def words(n):
    n = int(n)
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")
    if n < 1000: return ONES[n // 100] + " hundred" + (" and " + words(n % 100) if n % 100 else "")
    for div, name in ((10**9, "billion"), (10**6, "million"), (1000, "thousand")):
        if n >= div: r = n % div; return words(n // div) + " " + name + ((" and " if r < 100 else " ") + words(r) if r else "")
def year(y):
    y = int(y)
    if 2000 <= y <= 2009: return "two thousand" + (" and " + ONES[y - 2000] if y > 2000 else "")
    return words(y // 100) + " " + (words(y % 100) if y % 100 >= 10 else "oh " + ONES[y % 100] if y % 100 else "hundred")
def ordinal(n):
    w = words(n); last = re.split(r"[ -]", w)[-1]
    o = ORD.get(last, last[:-1] + "ieth" if last.endswith("y") else last + "th"); return w[: len(w) - len(last)] + o
def num(s):                                    # "4.8" -> "four point eight", "45,000" -> "forty-five thousand"
    s = s.replace(",", "")
    if "." in s: a, b = s.split("."); return words(a) + " point " + " ".join(ONES[int(c)] for c in b)
    return words(s)
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
def speak(t):
    t = re.sub(rf"\b({MONTHS}) (\d{{1,2}})\b(?!,? \d{{4}}\b(?! ))", lambda m: f"{m[1]} {ordinal(m[2])}", t)   # "September 7" (a day, not a year)
    t = re.sub(rf"\b({MONTHS}) (\d{{1,2}}), (\d{{4}})", lambda m: f"{m[1]} {ordinal(m[2])}, {year(m[3])}", t)
    t = re.sub(r"\$([\d.,]+) (trillion|billion|million)", lambda m: f"{num(m[1])} {m[2]} dollars", t)
    t = re.sub(r"\$([\d.,]+)", lambda m: f"{num(m[1])} " + ("dollar" if m[1] == "1" else "dollars"), t)
    t = re.sub(r"([\d.,]+)%", lambda m: f"{num(m[1])} percent", t)
    t = re.sub(r"\b(19\d\d|20[0-2]\d)\b", lambda m: year(m[1]), t)
    t = re.sub(r"(\d+)-year", lambda m: f"{words(m[1])}-year", t)
    t = re.sub(r"\d+(?:,\d{3})*(?:\.\d+)?", lambda m: num(m[0]), t)
    return re.sub(r"(^|[.?!] )([a-z])", lambda m: m[1] + m[2].upper(), t)
for a, b in [("1958", "nineteen fifty-eight"), ("2003", "two thousand and three"), ("2015", "twenty fifteen"), ("$4.8 trillion", "four point eight trillion dollars"),
             ("45,000", "forty-five thousand"), ("13.6%", "thirteen point six percent"), ("March 13, 2008", "March thirteenth, two thousand and eight"),
             ("September 7", "September seventh"), ("$1 for every $1", "one dollar for every one dollar"), ("40 to 1", "forty to one"), ("30-year", "thirty-year"),
             ("$376 billion", "three hundred and seventy-six billion dollars"), ("1965", "nineteen sixty-five"), ("in 2010", "in twenty ten"), ("September 15:", "September fifteenth:"), ("620, the", "six hundred and twenty, the"), ("1934, it", "nineteen thirty-four, it"), ("75 to 1, c", "seventy-five to one, c")]:
    assert speak(a).lower() == b.lower(), (a, speak(a))

# ---- palette shortcuts (paper inks, see engine.js)
G, RD, BL, GD, GY = "#1f6a48", "#b8392c", "#285c8c", "#9a6e12", "#8d927f"
def dm(ym): y, m = ym.split("-")[:2]; return round(int(y) + (int(m) - 0.5) / 12, 3)
def dq_(lbl): y, q = lbl.split(" Q"); return round(int(y) + (int(q) * 3 - 1.5) / 12, 3)
REC = {"x0": 2007.92, "x1": 2009.5, "label": "recession", "col": "rgba(29,43,36,0.08)", "at": 0.05}
HP = {"series": [{"k": "hp", "col": G, "w": 6}], "xr": [1999.5, 2017.6], "yr": [90, 200], "yt": [100, 125, 150, 175, 200],
      "xt": [2000, 2003, 2006, 2009, 2012, 2015], "unit": "US house prices, January 2000 = 100", "head": "S&P Cotality Case-Shiller US National index · FRED"}
HOOK = dict(HP, bands=[dict(REC)],
            dots=[{"x": dm(hs["peak_month"]), "label": "July 2006 peak", "at": 0.25, "dx": 18, "dy": -22, "col": G},
                  {"x": dm(hs["trough_month"]), "label": "Feb 2012", "at": 0.45, "dx": 0, "dy": 50, "align": "center"}],
            tags=[{"text": f"−{round(-hs['fall_pct'])}%", "ax": 330, "ay": 290, "at": 0.42, "fill": RD, "px": 64},
                  {"text": f"{jb['jobs_lost_m']} million jobs lost", "ax": 330, "ay": 395, "at": 0.62, "px": 34}])
FAIL = fd["by_year"]
CH = [["Cheap money", "and the boom"], "Subprime loans", ["Packaged", "and rated"], "Leverage", "The turn", ["Bear, Lehman", "and AIG"], "The panic", ["TARP and", "the Fed"], ["The cost: jobs", "and homes"], "What changed"]
POOL = [{"name": "Top: triple-A", "a": 20, "b": 100, "col": "#2f7a55"}, {"name": "Middle: triple-B", "a": 5, "b": 20, "col": "#b8742e"}, {"name": "Bottom: first loss", "a": 0, "b": 5, "col": "#a83a2c"}]
CDO = [{"name": "CDO top: triple-A", "a": 25, "b": 100, "col": "#2f7a55"}, {"name": "CDO middle", "a": 10, "b": 25, "col": "#b8742e"}, {"name": "CDO bottom", "a": 0, "b": 10, "col": "#a83a2c"}]
mid15 = R["illustration"]["cases"]["15"]["pool"]["middle (BBB)"]
SEPT = [{"date": "Sun, Sep 7", "text": ["Government takes over Fannie Mae and Freddie Mac", "FHFA conservatorship"]},
        {"date": "Sep 13–14", "text": ["Lehman weekend at the New York Fed: no private rescue", "Bank of America agrees to buy Merrill Lynch"]},
        {"date": "Mon, Sep 15", "text": ["Lehman Brothers files for bankruptcy", "the largest in American history"], "hot": True},
        {"date": "Tue, Sep 16", "text": ["AIG: the Fed lends up to $85 billion", "for a 79.9% government stake"]}]
DF = ["Tougher capital and leverage rules for big firms", "Regular stress tests", "Lenders must check a borrower can repay", "Securitizers keep part of the risk",
      "A Consumer Financial Protection Bureau", "The Volcker Rule: limits on banks' own trading", "Fed emergency loans: broad programs only", "Living wills: plans to fail without a rescue"]
def pipe5(labels, subs, glyphs, arrows, foot=None, y=400):
    xs = [90 + i * 370 for i in range(5)]
    return {"nodes": [{"x": xs[i], "y": y, "w": 260, "label": labels[i], "sub": subs[i], "glyph": glyphs[i], "at": 0.04 + i * 0.13} for i in range(5)],
            "arrows": [[i, i + 1, arrows[i], 0.1 + i * 0.13] for i in range(4)], "foot": foot}
SC = [
 ("line", dict(HOOK, draw=[0.02, 0.55]), "US house prices 2000 to 2017 drawing; the peak and trough marked; tags -27% and 8.7 million jobs lost"),
 ("title", {"title": ["The entire 2008", "financial crisis"], "sub": "cheap money, subprime, Lehman, the panic, the rescue, the cost", "kicker": "Money, Entirely", "chart": HOOK, "hold": 4.6}, "title card over the house-price line"),
 ("statement", {"lines": ["Falling house prices hurt", "homeowners and builders.", "In 2008 they took the financial", "system to the brink."], "accent": [2, 3], "lh": 100}, "statement"),
 ("chain", {"head": "The whole chain, link by link", "links": [""] * 10, "blank": True}, "ten blank chain links"),
 ("chain", {"head": "In this video", "links": CH, "at": [0.1, 0.22, 0.32, 0.43, 0.48, 0.56, 0.68, 0.75, 0.82, 0.9]}, "chain links fill with the chapter names"),
 # 1 cheap money
 ("line", {"series": [{"k": "fedfunds", "col": BL, "w": 3.5}, {"k": "target", "col": RD, "w": 4.5}], "legend": [{"col": RD, "txt": "Fed's target rate"}, {"col": BL, "txt": "effective rate, monthly average"}],
           "xr": [1995, 2008.5], "yr": [0, 7], "yt": [0, 1, 2, 3, 4, 5, 6, 7], "yf": "pct", "xt": [1995, 1997, 1999, 2001, 2003, 2005, 2007], "unit": "percent", "draw": [0.02, 0.5],
           "bands": [{"x0": 2001.17, "x1": 2001.88, "label": "2001 recession", "at": 0.1, "ly": 600, "col": "rgba(29,43,36,0.08)"}, {"x0": 2003.48, "x1": 2004.49, "label": "1% for a year", "at": 0.45, "ly": 300}],
           "dots": [{"x": 2003.96, "k": "fedfunds", "label": "lowest since 1958", "at": 0.8, "dx": 0, "dy": 52, "align": "center", "col": BL}],
           "head": "Cheap money · FRED (DFEDTAR, FEDFUNDS)"}, "Fed target and effective rate 1995 to 2008; 1% band"),
 ("line", {"series": [{"k": "mort30", "col": G, "w": 5}], "xr": [1995, 2008.5], "yr": [4, 10], "yt": [4, 5, 6, 7, 8, 9, 10], "yf": "pct", "xt": [1995, 1997, 1999, 2001, 2003, 2005, 2007],
           "unit": "30-year fixed mortgage rate, monthly average of weekly survey", "draw": [0.02, 0.5],
           "dots": [{"x": 2003.45, "y": rt["mortgage30_2003_low"], "label": [f"June 2003: {rt['mortgage30_2003_low']}%", "weekly low"], "at": 0.45, "dx": 0, "dy": 52, "align": "center"}],
           "head": "Cheap mortgages · Freddie Mac survey via FRED (MORTGAGE30US)"}, "30-year mortgage rate, 2003 low"),
 ("line", {"series": [{"k": "hp", "col": G, "w": 6, "label": f"house prices +{round(hs['rise_2000_peak_pct'])}%", "labelAt": 0.55, "ldx": -10, "ldy": -26, "lalign": "right"},
                      {"k": "cpi2000", "col": BL, "w": 5, "label": f"consumer prices +{round(hs['cpi_2000_peak_pct'])}%", "labelAt": 0.6, "ldx": -10, "ldy": 60, "lalign": "right"}],
           "xr": [2000, 2006.6], "yr": [90, 200], "yt": [100, 125, 150, 175, 200], "xt": [2000, 2001, 2002, 2003, 2004, 2005, 2006], "unit": "January 2000 = 100", "draw": [0.02, 0.5],
           "tags": [{"text": "about 4 times as fast", "ax": 330, "ay": 300, "at": 0.8, "fill": RD}],
           "head": "January 2000 to the July 2006 peak · Case-Shiller and CPI-U via FRED"}, "house prices vs consumer prices, Jan 2000 = 100"),
 ("lines", {"charts": [
     {"series": [{"k": "starts", "col": GD, "w": 4}], "xr": [1995, 2012], "yr": [0, 2.5], "yt": [0, 1, 2], "xt": [1995, 2000, 2005, 2010], "unit": "housing starts, millions a year (annual rate)",
      "draw": [0.02, 0.35], "box": [110, 115, 1700, 440], "dots": [{"x": 2006.04, "label": f"Jan 2006: {R['starts']['peak_k'] / 1000:.2f} million", "at": 0.3, "dx": 18, "dy": -6, "col": GD}],
      "head": "Building · Census via FRED (HOUST)"},
     {"series": [{"k": "mdebt", "col": RD, "w": 5}], "xr": [1995, 2012], "yr": [0, 12], "yt": [0, 4, 8, 12], "xt": [1995, 2000, 2005, 2010], "unit": "home mortgage debt, $ trillion",
      "draw": [0.3, 0.75], "box": [110, 610, 1700, 440],
      "dots": [{"x": 2000.875, "label": f"end 2000: ${db['mortgage_2000q4_tn']:.1f}tn", "at": 0.6, "dx": 0, "dy": -26, "align": "center"},
               {"x": 2007.875, "label": f"end 2007: ${db['mortgage_2007q4_tn']:.1f}tn", "at": 0.8, "dx": -18, "dy": -22, "align": "right"}],
      "head": "Borrowing · Federal Reserve Z.1 via FRED (HHMSDODNS)"}]}, "housing starts; mortgage debt doubling"),
 ("lines", {"charts": [
     {"series": [{"k": "target", "col": RD, "w": 5}], "xr": [2002, 2008.5], "yr": [0, 6], "yt": [0, 2, 4, 6], "yf": "pct", "xt": [2002, 2003, 2004, 2005, 2006, 2007, 2008], "unit": "Fed's target rate",
      "draw": [0.02, 0.45], "box": [110, 115, 1700, 440], "tags": [{"text": f"{rt['hikes_2004_06']} hikes in a row", "ax": 330, "ay": 300, "at": 0.4, "fill": RD, "px": 36}],
      "vl": [{"x": 2006.49, "label": ["June 2006", "5.25%"], "at": 0.6, "align": "right", "ly": 90}], "head": "The Fed raises rates · FRED (DFEDTAR)"},
     {"series": [{"k": "hp", "col": G, "w": 5}], "xr": [2002, 2008.5], "yr": [100, 200], "yt": [100, 150, 200], "xt": [2002, 2003, 2004, 2005, 2006, 2007, 2008], "unit": "house prices, Jan 2000 = 100",
      "draw": [0.3, 0.8], "box": [110, 610, 1700, 440], "vl": [{"x": dm(hs["peak_month"]), "label": ["July 2006", "peak"], "at": 0.75, "ly": 150}], "head": "House prices · Case-Shiller via FRED"}]},
  "the target rate rising 17 times; house prices peaking a month after the last hike"),
 ("statement", {"lines": ["Nationwide falls in house prices", "had been rare."], "accent": [1], "sub": "So a great deal was built as if they could not happen."}, "statement"),
 # 2 subprime
 ("statement", {"lines": ["Subprime mortgage:", "a loan to a borrower", "with a weak credit record"], "accent": [0], "sub": "Historically, often turned down unless the government insured the loan"}, "definition"),
 ("vbars", {"head": "Mortgages to borrowers with credit scores under 620, share of all mortgage dollars · our sums of NY Fed data", "max": 16, "yt": [0, 4, 8, 12, 16], "yf": "pct", "lpx": 30, "vpx": 34, "step": 0.05,
            "bars": [{"label": y, "value": v, "txt": f"{v}%", "col": RD if y in ("2004", "2005", "2006", "2007") else G} for y, v in sub["by_year"].items() if "2003" <= y <= "2012"],
            "foot": "New York Fed Consumer Credit Panel/Equifax, origination dollars by credit score · 2006: $376 billion under 620"}, "bars: under-620 share by year, 2003 to 2012"),
 ("card", {"label": "Riskier loans · Federal Reserve History; FCIC Report", "big": ["Riskier loans"], "lines": ["Some borrowers did not have to show they could repay", "Many loans: interest-only or adjustable",
           "2005–06: nearly 1 borrower in 10 took a loan", "whose balance could grow every month (option ARM)"], "hot": 2, "step": 1.6, "ly": 290}, "loan features card"),
 ("statement", {"lines": ["The lender did not", "keep the loan.", "It sold it on."], "accent": [2]}, "statement"),
 # 3 packaged and rated
 ("pipeline", dict(pipe5(["Borrowers", "Lender", "Pool", "Bonds", "Investors"], ["thousands of mortgages", "makes the loans", "loans bundled", "cut into slices", "around the world"],
                         ["houses", "bank", "pool", "slices", "globe"], ["loans", "sold on", "", "sold"], ["Monthly payments flow along the chain to the bondholders", "securitization"]), head="Securitization"),
  "borrowers to lender to pool to sliced bonds to investors"),
 ("tranches", {"head": "One pool, three slices · a worked example, round numbers", "stacks": [{"title": "A pool of mortgages", "x": 640, "slices": POOL, "lossLabels": True}],
               "foot": "Losses fill from the bottom. The top slice is paid first and loses last."}, "a pool cut into three slices"),
 ("tranches", {"head": "Losses hit the bottom slice first · a worked example", "stacks": [{"title": "A pool of mortgages", "x": 640, "slices": POOL, "loss": [[0.42, 4], [0.78, 15]], "lossName": "pool losses", "lossLabels": True}],
               "foot": "Illustration, not data: our own round numbers"}, "losses rising to 4% then 15%"),
 ("pipeline", {"head": "A CDO: middle slices from many pools, sliced again", "nh": 200,
               "nodes": [{"x": 170, "y": 230, "w": 420, "label": "Pool A: middle slice", "sub": "triple-B", "glyph": "slices", "gs": 0.7, "at": 0.05},
                         {"x": 170, "y": 480, "w": 420, "label": "Pool B: middle slice", "sub": "triple-B", "glyph": "slices", "gs": 0.7, "at": 0.15},
                         {"x": 170, "y": 730, "w": 420, "label": "Pool C: middle slice", "sub": "triple-B", "glyph": "slices", "gs": 0.7, "at": 0.25},
                         {"x": 1150, "y": 480, "w": 560, "label": "A CDO, sliced again", "sub": "its top slice: triple-A", "glyph": "slices", "at": 0.55, "hot": True, "col": RD}],
               "arrows": [[0, 3, "", 0.35], [1, 3, "", 0.4], [2, 3, "", 0.45]]}, "middle slices from many pools gathered into a CDO"),
 ("tranches", {"head": "Every pool loses 15% · a worked example", "stacks": [
     {"title": "Each pool", "x": 300, "slices": POOL, "loss": [[0.25, 15]], "lossName": "losses", "lossLabels": True, "sub": "the pool's own triple-A: untouched"},
     {"title": "The CDO, made of middle slices", "x": 1100, "slices": CDO, "loss": [[0.6, mid15]], "lossName": "underlying losses", "lossLabels": True, "at": 0.45, "sub": f"each middle slice lost {round(mid15)}%"}],
     "foot": "Illustration, not data: our own round numbers"}, "pool vs CDO at 15% losses; CDO triple-A loses 56%"),
 ("statement", {"lines": ["A triple-A label", "on top of risky slices"], "accent": [0], "sub": "only as safe as the bet that they would not all go bad at once"}, "statement"),
 ("counter", {"head": "Moody's, 2000 to 2007 · FCIC Report", "tiles": [{"big": f"≈{F['moodys_aaa_2000_07']:,}", "small": "mortgage-related securities", "label": "rated triple-A"},
              {"big": str(F["aaa_companies_2010"]), "small": "US companies rated triple-A", "label": "early 2010", "col": RD}],
              "foot": "The rating agencies were paid by the firms whose securities they rated", "footPx": 40}, "45,000 vs six"),
 ("counter", {"head": "Moody's in 2006 · FCIC Report", "tiles": [{"big": f"{F['aaa_per_day_2006']} a day", "small": "mortgage securities rated triple-A", "label": "every working day"},
              {"big": f"{F['downgraded_2006_pct']}%", "small": "of that year's triple-A", "label": "later downgraded", "col": RD}]}, "30 a day; 83% downgraded"),
 # 4 leverage
 ("statement", {"lines": ["Leverage:", "borrowed money multiplies", "gains, and losses"], "accent": [0]}, "definition"),
 ("balance", {"head": "Bear Stearns, end of 2007 · FCIC Report; our arithmetic", "assets": ld["bear_assets_bn"], "debt": ld["bear_liab_bn"], "equity": ld["bear_equity_bn"],
              "aTxt": f"${ld['bear_assets_bn']}bn", "dTxt": f"${ld['bear_liab_bn']}bn", "eTxt": f"${ld['bear_equity_bn']}bn of its own", "aLabel": "what it owned", "dLabel": "what it owed",
              "big": f"{math.floor(ld['bear_assets_over_equity'])} : 1", "bigSub": "assets for each $1 of its own", "bigAt": 0.7, "bigY": 640}, "balance sheet: assets vs debts and a thin slice of equity"),
 ("balance", {"head": "Bear Stearns, end of 2007 · FCIC Report; our arithmetic", "assets": ld["bear_assets_bn"], "debt": ld["bear_liab_bn"], "equity": ld["bear_equity_bn"],
              "aTxt": f"${ld['bear_assets_bn']}bn", "dTxt": f"${ld['bear_liab_bn']}bn", "eTxt": f"${ld['bear_equity_bn']}bn of its own", "aLabel": "what it owned", "dLabel": "what it owed",
              "drop": 3, "dropAt": 0.12, "dropTxt": "a 3% fall erases it", "big": f"{F['ib_leverage_max']} : 1", "bigSub": "five investment banks, at most (FCIC)", "bigAt": 0.6, "bigY": 640}, "assets fall 3%; the equity disappears"),
 ("statement", {"lines": [f"Up to ${F['bear_overnight_bn']} billion", "borrowed overnight"], "accent": [0], "sub": "Bear Stearns, end of 2007: borrowed again every day (FCIC)"}, "statement"),
 ("hbars", {"head": "Leverage: assets for each $1 of own capital · FCIC Report; Bear: our arithmetic", "max": 80, "x0": 760, "lh": 140,
            "rows": [{"label": "Bear Stearns", "sub": "end of 2007", "value": ld["bear_assets_over_equity"], "txt": f"{math.floor(ld['bear_assets_over_equity'])} to 1"},
                     {"label": "Five investment banks", "sub": "as high as", "value": F["ib_leverage_max"], "txt": f"{F['ib_leverage_max']} to 1"},
                     {"label": "Fannie Mae + Freddie Mac", "sub": "counting loans guaranteed", "value": F["gse_leverage"], "txt": f"{F['gse_leverage']} to 1", "col": RD}],
            "foot": f"Lehman, end of 2007: ${F['lehman_re_bn']} billion of real estate holdings and securities, over 4 times its equity"}, "leverage ratios"),
 # 5 the turn
 ("line", dict(HP, xr=[2000, 2013], xt=[2000, 2002, 2004, 2006, 2008, 2010, 2012], draw=[0.02, 0.8], bands=[dict(REC)],
               vl=[{"x": dm(hs["peak_month"]), "label": ["July 2006", "the peak"], "at": 0.4, "align": "right", "ly": 0}]), "house prices turning in 2006"),
 ("line", {"series": [{"k": "delinq", "col": RD, "w": 5}], "xr": [1991, 2026.5], "yr": [0, 12], "yt": [0, 2, 4, 6, 8, 10, 12], "yf": "pct", "xt": [1995, 2000, 2005, 2010, 2015, 2020, 2025],
           "unit": "single-family mortgages delinquent, all commercial banks", "draw": [0.02, 0.6], "bands": [dict(REC, label="")],
           "dots": [{"x": dq_(dq["banks_low_q"]), "label": f"late 2004: {dq['banks_low']}%", "at": 0.3, "dx": 0, "dy": 50, "align": "center"},
                    {"x": dq_(dq["banks_peak_q"]), "label": f"early 2010: {dq['banks_peak']}%", "at": 0.55, "dx": 18, "dy": -16}],
           "head": "Late payments · FRED (DRSFRMACBS)"}, "bank mortgage delinquency rate"),
 ("statement", {"lines": ["April 2007:", "New Century Financial", "goes bankrupt"], "accent": [0], "sub": ["Subprime-backed securities downgraded in large numbers;", "the bond market funding those loans shuts (Federal Reserve History)"]}, "statement"),
 ("line", {"series": [{"k": "ted", "col": RD, "w": 3}], "xr": [2006, 2008], "yr": [0, 3], "yt": [0, 1, 2, 3], "xt": [2006, 2006.5, 2007, 2007.5, 2008], "unit": "TED spread, percentage points (daily)", "draw": [0.02, 0.7],
           "hl": [{"y": tg["avg_2006"], "col": GY, "at": 0.3}], "tags": [{"text": f"2006 average: {tg['avg_2006']}", "ax": 330, "ay": 330, "at": 0.45, "fill": GY, "px": 34}],
           "dots": [{"x": 2007.636, "y": tg["aug2007_high"], "label": f"Aug 2007: {tg['aug2007_high']}", "at": 0.82, "dx": -18, "dy": -10, "align": "right"}],
           "head": "Banks wary of lending to each other · FRED (TEDRATE: 3-month LIBOR minus T-bill)"}, "TED spread 2006 to 2007"),
 ("statement", {"lines": ["Losses inside firms", "leveraged 30 or 40 to 1"], "accent": [1], "sub": "and it was hard to tell which ones"}, "statement"),
 # 6 Bear, Lehman, AIG
 ("timeline", {"head": "Bear Stearns · about $400 billion in assets", "y0": 360, "lh": 200, "events": [
     {"date": "Mar 13, 2008", "text": ["Bear tells the Fed it will not have", "enough cash for the next day"]}, {"date": "Mar 16", "text": ["Bear agrees to merge with JPMorgan Chase", "New York Fed lends about $29 billion against hard-to-sell assets"]}],
     "at": [0.3, 2], "foot": "Federal Reserve History, 'Support for Specific Institutions'"}, "timeline: March 13"),
 ("timeline", {"head": "Bear Stearns · about $400 billion in assets", "y0": 360, "lh": 200, "shown": 1, "events": [
     {"date": "Mar 13, 2008", "text": ["Bear tells the Fed it will not have", "enough cash for the next day"]}, {"date": "Mar 16", "text": ["Bear agrees to merge with JPMorgan Chase", "New York Fed lends about $29 billion against hard-to-sell assets"]}],
     "at": [0.1], "foot": "Federal Reserve History, 'Support for Specific Institutions'"}, "timeline: March 16"),
 ("timeline", {"head": "One week in September 2008 · FCIC Report, Federal Reserve", "events": SEPT, "at": [0.6, 2, 2, 2], "lh": 150}, "September timeline: Sep 7"),
 ("timeline", {"head": "One week in September 2008 · FCIC Report, Federal Reserve", "events": SEPT, "shown": 1, "at": [0.1, 2, 2], "lh": 150}, "September timeline: Lehman weekend"),
 ("timeline", {"head": "One week in September 2008 · FCIC Report, Federal Reserve", "events": SEPT, "shown": 2, "at": [0.05, 2], "lh": 150}, "September timeline: Lehman files"),
 ("timeline", {"head": "One week in September 2008 · FCIC Report, Federal Reserve", "events": SEPT, "shown": 3, "at": [0.05], "lh": 150}, "September timeline: AIG"),
 ("statement", {"lines": ["Bear: saved. Lehman: not.", "AIG: saved."], "accent": [1], "sub": [f"US commitment to AIG: over ${F['aig_committed_bn']} billion (FCIC)", "The inquiry: inconsistent handling added to the uncertainty"]}, "statement"),
 # 7 panic
 ("statement", {"lines": ["Tuesday, September 16:", "a money market fund", "'breaks the buck'"], "accent": [2], "sub": "Reserve Primary Fund: less than $1 back for each $1, after losses on Lehman debt"}, "statement"),
 ("pipeline", {"head": "The run on money market funds · Federal Reserve History",
               "nodes": [{"x": 100, "y": 380, "w": 380, "label": "Investors", "sub": "pull money out", "glyph": "globe", "at": 0.02},
                         {"x": 620, "y": 380, "w": 380, "label": "Money market funds", "sub": "must sell", "glyph": "fund", "at": 0.08, "hot": True, "col": RD},
                         {"x": 1140, "y": 380, "w": 380, "label": "Commercial paper", "sub": "companies' short-term loans", "glyph": "paper", "at": 0.3}],
               "arrows": [[1, 0, "withdrawals", 0.12], [1, 2, "forced sales", 0.35]],
               "foot": ["Response: a Treasury guarantee for money market funds,", "and a Fed facility to finance purchases of their commercial paper"], "footAt": 0.65, "footY": 820}, "investors pull out of funds; funds sell commercial paper"),
 ("line", {"series": [{"k": "ted", "col": RD, "w": 3}], "xr": [2006, 2010], "yr": [0, 5], "yt": [0, 1, 2, 3, 4, 5], "xt": [2006, 2007, 2008, 2009, 2010], "unit": "TED spread, percentage points (daily)", "draw": [0.02, 0.6],
           "hl": [{"y": tg["avg_2006"], "col": GY, "at": 0.2}], "vl": [{"x": 2008.706, "label": ["Lehman", "Sep 15"], "at": 0.3, "align": "right", "ly": 0}],
           "dots": [{"x": 2008.775, "y": tg["max"], "label": f"Oct 10, 2008: {tg['max']}", "at": 0.7, "dx": 18, "dy": -6}],
           "tags": [{"text": f"Sep 12: {tg['sep12_2008']}", "ax": 330, "ay": 330, "at": 0.4, "fill": GY, "px": 34}, {"text": f"≈{round(tg['mult_vs_2006'])}× the 2006 average", "ax": 330, "ay": 430, "at": 0.85, "fill": RD, "px": 34}],
           "head": "Fear, measured · FRED (TEDRATE)"}, "TED spread 2006 to 2009 with Lehman marked"),
 ("counter", {"head": "Washington Mutual, September 25, 2008 · FDIC", "tiles": [{"big": f"${round(fd['largest']['assets_bn'])}bn", "small": "in assets", "label": "failed"},
              {"big": "the largest", "small": "US bank failure in FDIC records since 1934", "label": "still", "col": RD}]}, "WaMu"),
 ("vbars", {"head": "US bank failures per year · our count of the FDIC failures list", "max": 160, "yt": [0, 40, 80, 120, 160], "lpx": 26, "vpx": 30, "step": 0.04,
            "bars": [{"label": str(y), "value": FAIL[str(y)], "txt": str(FAIL[str(y)]), "col": RD if 2008 <= y <= 2012 else G} for y in range(2000, 2016)],
            "big": f"{fd['n_2008_2012']}", "bigSub": "failures, 2008 to 2012", "bigPos": [560, 330], "bigAlign": "center", "bigAt": 0.6,
            "foot": f"2001 to 2007: {fd['n_2001_2007']} failures · FDIC BankFind, failures only (not assistance)"}, "failures per year 2000 to 2015"),
 # 8 TARP and the Fed
 ("statement", {"lines": ["October 3, 2008:", "TARP, up to $700 billion"], "accent": [1], "sub": "the Emergency Economic Stabilization Act becomes law"}, "statement"),
 ("hbars", {"head": "TARP, $ billion · US Treasury, all programs closed", "max": 720, "x0": 640, "lh": 120,
            "rows": [{"label": "Authorized", "value": TARP["authorized_bn"], "txt": f"${TARP['authorized_bn']}bn", "col": GY},
                     {"label": "Paid out", "value": TARP["disbursed_bn"], "txt": f"${TARP['disbursed_bn']}bn", "col": BL},
                     {"label": "Collected", "sub": "incl. extra AIG shares", "value": TARP["collected_bn"], "txt": f"${TARP['collected_bn']}bn", "col": G},
                     {"label": "Lifetime cost", "sub": "mostly housing programs", "value": TARP["cost_bn"], "txt": f"about ${round(TARP['cost_bn'])}bn", "col": RD}],
            "foot": "Banks, carmakers, credit markets, AIG and homeowners · collected $425.5bn before the extra AIG shares"}, "TARP authorized, paid, collected, cost"),
 ("line", {"series": [{"k": "target", "col": RD, "w": 5}], "xr": [2006, 2017], "yr": [0, 6], "yt": [0, 1, 2, 3, 4, 5, 6], "yf": "pct", "xt": [2006, 2008, 2010, 2012, 2014, 2016], "unit": "Fed's target rate (upper limit from Dec 2008)", "draw": [0.02, 0.6],
           "bands": [{"x0": 2008.96, "x1": 2015.96, "label": "seven years at 0–0.25%", "at": 0.7, "ly": 330}],
           "dots": [{"x": 2007.6, "y": 5.25, "label": "Sep 2007: 5.25%", "at": 0.2, "dx": 18, "dy": -14}],
           "tags": [{"text": "10 cuts in 15 months", "ax": 1780, "ay": 300, "at": 0.45, "align": "right", "fill": RD, "px": 36}],
           "head": "The Fed cuts to zero · FRED (DFEDTAR, DFEDTARU)"}, "target rate 2006 to 2016"),
 ("statement", {"lines": ["November 2008: the Fed buys", "mortgage-backed securities"], "accent": [1], "sub": ["up to $500 billion, plus up to $100 billion of debt from Fannie, Freddie and the home loan banks", "it also lent to firms that were not banks"]}, "statement"),
 ("line", {"series": [{"k": "walcl", "col": G, "w": 5}], "xr": [2007, 2017], "yr": [0, 5], "yt": [0, 1, 2, 3, 4, 5], "xt": [2007, 2009, 2011, 2013, 2015, 2017], "unit": "Federal Reserve total assets, $ trillion (weekly)", "draw": [0.02, 0.7],
           "vl": [{"x": 2008.706, "label": "Lehman", "at": 0.1, "align": "right", "ly": 0}],
           "dots": [{"x": 2008.692, "y": bs["pre_lehman_tn"], "label": f"Sep 10, 2008: ${bs['pre_lehman_tn']}tn", "at": 0.2, "dx": 18, "dy": 44},
                    {"x": 2008.961, "y": bs["high_2008_tn"], "label": f"Dec 17: ${bs['high_2008_tn']}tn", "at": 0.45, "dx": 18, "dy": -44},
                    {"x": 2015.04, "y": bs["high_to_2016_tn"], "label": f"Jan 2015: ${round(bs['high_to_2016_tn'], 1)}tn", "at": 0.8, "dx": 0, "dy": 50, "align": "center"}],
           "head": "The Fed's balance sheet · FRED (WALCL)"}, "Fed total assets 2007 to 2017"),
 ("statement", {"lines": ["May 2009: stress tests", "of the 19 largest", "bank holding companies"], "accent": [0], "sub": "how much capital each would need if the downturn got worse"}, "statement"),
 # 9 cost
 ("statement", {"lines": ["The recession:", "December 2007 to June 2009"], "accent": [1], "sub": "the longest since the Second World War (NBER dates; Federal Reserve History)"}, "statement"),
 ("line", {"series": [{"k": "payems", "col": BL, "w": 5}], "xr": [2005, 2016], "yr": [125, 145], "yt": [125, 130, 135, 140, 145], "xt": [2005, 2007, 2009, 2011, 2013, 2015], "unit": "payroll jobs, millions", "draw": [0.02, 0.75],
           "bands": [dict(REC)], "hl": [{"y": jb["pay_peak_k"] / 1000, "col": GY, "at": 0.3}],
           "dots": [{"x": dm(jb["pay_peak_month"]), "label": "Dec 2007 peak", "at": 0.15, "dx": 0, "dy": -22, "align": "center", "col": BL},
                    {"x": dm(jb["pay_trough_month"]), "label": [f"Feb 2010: −{jb['jobs_lost_m']} million", ""], "at": 0.45, "dx": 18, "dy": 40},
                    {"x": dm(jb["pay_regained_month"]), "label": "May 2014: back", "at": 0.8, "dx": -18, "dy": -22, "align": "right", "col": G}],
           "head": "Jobs · BLS via FRED (PAYEMS)"}, "payroll jobs with peak, trough, recovery"),
 ("line", {"series": [{"k": "unrate", "col": GD, "w": 5}], "xr": [2005, 2017], "yr": [0, 11], "yt": [0, 2, 4, 6, 8, 10], "yf": "pct", "xt": [2005, 2007, 2009, 2011, 2013, 2015, 2017], "unit": "unemployment rate", "draw": [0.02, 0.75],
           "bands": [dict(REC)], "hl": [{"y": 5.0, "col": GY, "at": 0.2}],
           "dots": [{"x": dm("2007-12"), "y": 5.0, "label": "Dec 2007: 5%", "at": 0.15, "dx": 0, "dy": 50, "align": "center", "col": GD},
                    {"x": dm(jb["u_peak_month"]), "label": "Oct 2009: 10%", "at": 0.4, "dx": 18, "dy": -14},
                    {"x": dm(jb["u_back_month"]), "y": 5.0, "label": "Sep 2015: 5%", "at": 0.75, "dx": 0, "dy": 50, "align": "center", "col": GD}],
           "head": "Unemployment · BLS via FRED (UNRATE)"}, "unemployment 2005 to 2017"),
 ("vbars", {"head": "Americans with a new foreclosure on their credit record, millions a year · our sums of NY Fed data", "max": 2.2, "yt": [0, 0.5, 1, 1.5, 2], "lpx": 26, "vpx": 30, "step": 0.04,
            "bars": [{"label": y, "value": v / 1000, "txt": f"{v / 1000:.1f}", "col": RD if "2007" <= y <= "2012" else G} for y, v in hm["fc_by_year_k"].items()],
            "big": f"{round(hm['fc_total_0712_m'])} million", "bigSub": "2007 to 2012", "bigPos": [1700, 300], "bigAt": 0.5,
            "foot": "NY Fed Consumer Credit Panel/Equifax · people, not homes: a joint mortgage can count more than once"}, "foreclosure notations by year"),
 ("counter", {"head": "By early 2011 · FCIC Report", "tiles": [{"big": "≈4 million", "small": "families", "label": "lost homes to foreclosure", "col": RD},
              {"big": "4.5 million", "small": "in the process, or seriously behind", "label": "and another"}]}, "FCIC families"),
 ("lines", {"charts": [
     {"series": [{"k": "networth", "col": G, "w": 5}], "xr": [2003, 2015], "yr": [40, 90], "yt": [40, 60, 80], "xt": [2003, 2006, 2009, 2012, 2015], "unit": "household net worth, $ trillion",
      "draw": [0.02, 0.35], "box": [110, 115, 1700, 440], "tags": [{"text": f"−${wl['loss_tn']} trillion (−{round(-wl['fall_pct'])}%)", "ax": 1780, "ay": 280, "at": 0.3, "align": "right", "fill": RD, "px": 36}],
      "dots": [{"x": dq_(wl["peak_q"]), "label": "2007", "at": 0.2, "dx": 0, "dy": -20, "align": "center"}, {"x": dq_(wl["trough_q"]), "label": "early 2009", "at": 0.3, "dx": 0, "dy": 48, "align": "center"}],
      "head": "Wealth · Federal Reserve Z.1 via FRED (TNWBSHNO)"},
     {"series": [{"k": "homeown", "col": BL, "w": 5}], "xr": [1965, 2026.5], "yr": [60, 70], "yt": [60, 62, 64, 66, 68, 70], "yf": "pct", "xt": [1965, 1975, 1985, 1995, 2005, 2015, 2025], "unit": "homeownership rate",
      "draw": [0.45, 0.85], "box": [110, 610, 1700, 440],
      "dots": [{"x": dq_(hm["own_peak_q"]), "label": f"2004: {hm['own_peak']}%", "at": 0.7, "dx": -18, "dy": -10, "align": "right", "col": BL},
               {"x": dq_(hm["own_low_q"]), "label": f"2016: {hm['own_low']}%", "at": 0.85, "dx": 0, "dy": 48, "align": "center"}],
      "head": "Homeownership · Census via FRED (RHORUSQ156N)"}]}, "net worth fall; homeownership back to its 1965 level"),
 ("line", {"series": [{"k": "hp", "col": G, "w": 5}, {"k": "hp_real", "col": RD, "w": 5}], "legend": [{"col": G, "txt": "house prices"}, {"col": RD, "txt": "after inflation (CPI-U)"}], "legendX": 330, "legendY": 250,
           "xr": [2000, 2026.7], "yr": [80, 350], "yt": [100, 150, 200, 250, 300, 350], "xt": [2000, 2005, 2010, 2015, 2020, 2025], "unit": "January 2000 = 100", "draw": [0.02, 0.8],
           "dots": [{"x": dm(hs["recovered_month"]), "label": [f"Jan 2017: back, {hs['years_to_recover']} years on"], "at": 0.45, "dx": -18, "dy": -30, "align": "right", "col": G},
                    {"x": dm(hs["real_recovered_month"]), "k": "hp_real", "label": ["2021: back after inflation,", "almost 15 years on"], "at": 0.85, "dx": 18, "dy": 40}],
           "head": "How long to come back · Case-Shiller and CPI-U via FRED"}, "house prices nominal and real; recovery dates"),
 # 10 what changed
 ("bullets", {"head": "Dodd-Frank Act, July 21, 2010", "items": DF, "reveal": [0.45, 0.7, 9, 9, 9, 9, 9, 9], "px": 40}, "Dodd-Frank, items 1-2"),
 ("bullets", {"head": "Dodd-Frank Act, July 21, 2010", "items": DF, "reveal": [0, 0, 0.05, 0.3, 0.55, 0.75, 9, 9], "px": 40}, "Dodd-Frank, items 3-6"),
 ("bullets", {"head": "Dodd-Frank Act, July 21, 2010", "items": DF, "reveal": [0, 0, 0, 0, 0, 0, 0.1, 0.6], "px": 40}, "Dodd-Frank, items 7-8"),
 ("vbars", {"head": "Mortgages to borrowers with credit scores under 620, share of mortgage dollars · our sums of NY Fed data", "max": 16, "yt": [0, 4, 8, 12, 16], "yf": "pct", "lpx": 24, "vpx": 28, "step": 0.03,
            "bars": [{"label": "’" + y[2:], "value": v, "txt": f"{v}%" if y in ("2003", "2006", "2012", "2019") else "", "col": RD if y <= "2007" else G} for y, v in sub["by_year"].items() if "2003" <= y <= "2019"],
            "big": f"{sub['share_2010_19']}%", "bigSub": "average, 2010 to 2019", "bigPos": [1700, 300], "bigAt": 0.7}, "under-620 share 2003 to 2019"),
 ("statement", {"lines": ["Too far, or not far enough?", "Still argued."], "accent": [1], "sub": "Four members of the inquiry wrote dissents with different accounts of the causes"}, "statement"),
 # limits, three things, end
 ("bullets", {"head": "Limits", "px": 40, "items": ["Case-Shiller is a national average, not any one city", "Prices are not inflation-adjusted unless we say so", "Credit score under 620: our stand-in for subprime"]}, "limits"),
 ("bullets", {"head": "Limits", "px": 40, "items": [f"Data get revised: real GDP fall {FED['gdp_fall_2013_pct']}% (2013 data), {-R['gdp']['fall_pct']:.1f}% today", "The New York Fed counts people, not homes", "The causes are still debated"]}, "limits continued"),
 ("bullets", {"head": "Three things", "px": 42, "items": ["Cheap money and rising prices made risky loans look safe", "Ratings spread them; leverage let small losses break big firms", "When trust went, it went all at once"]}, "three things"),
 ("endcard", {"lines": [f"{jb['jobs_lost_m']} million jobs. About 4 million family homes.", f"{hs['years_to_recover']} years for house prices to come back."]}, "end card"),
]
assert len(SC) == len(rows), (len(SC), len(rows))
OUT = []
for i, ((ch, txt), (scene, p, vis)) in enumerate(zip(rows, SC)):
    b = {"id": f"b{i + 1:02d}", "chapter": ch, "scene": scene, "p": p, "text": txt, "visual": vis}
    say = txt
    for k, v in SAY: say = say.replace(k, v)
    say = speak(say)
    assert not re.search(r"\d", say), (b["id"], say)
    if say != txt: b["say"] = say
    OUT.append(b)
OUT[-1]["chapter"] = ""
sb = {"episode": "me02", "title": f"The ENTIRE 2008 Financial Crisis in {N} Minutes", "voice": "bm_george", "lang": "en-gb", "speed": 1.27, "gap": 0.32, "tail": 10.0, "beats": OUT}
(H / "storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False))
print(len(OUT), "beats", sum(len(b["text"].split()) for b in OUT), "words; respelled beats:", sum(1 for b in OUT if "say" in b))
if "-v" in sys.argv:
    for b in OUT: print(b["id"], "|", b.get("say", b["text"]))
