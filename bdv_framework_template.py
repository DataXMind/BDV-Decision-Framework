"""
THE B x D x V DECISION FRAMEWORK - Free, reusable template
================================================================
Breadth x Depth x Variance: a way to stress-test business decisions
against multiple future scenarios instead of picking the option with
the best single story.

HOW TO USE THIS FILE
1. Replace OPTIONS with the choices you are actually weighing.
2. Replace VARIANCE_AXES with the real-world uncertainties that affect
   ALL options equally (timing, budget, competition, regulation...).
3. Score every option 1-10 for every state of every axis in SCORE_TABLES.
4. Add 2-3 weighting schemes in WEIGHT_SCHEMES that reflect different
   priorities you genuinely care about (e.g. "fast cash" vs "durable moat").
5. Run: python3 bdv_framework_template.py
6. Read Win-Rate first, Mean/Peak second. The option that wins across
   the MOST formulas -- not the one with the single best story -- is
   your most defensible pick.

Full write-up of the method: [link to your article / LinkedIn post]
================================================================
Worked example below: "Which growth channel should an early-stage
B2B SaaS company invest in first?" -- swap this for your own problem.
"""

import itertools
import statistics as st

# ------------------------------------------------------------------
# STEP 1 - BREADTH: the options you are choosing between
# ------------------------------------------------------------------
OPTIONS = [
    "Paid Ads",
    "Content / SEO",
    "Partnerships",
    "Outbound Sales",
    "Community-Led Growth",
]

# ------------------------------------------------------------------
# STEP 2 - VARIANCE: real-world conditions that are NOT a property of
# any single option, but affect every option differently. 2-3 states
# each. If a "variable" only applies to one option, it belongs in
# Depth (i.e. baked into the scores below), not here.
# ------------------------------------------------------------------
VARIANCE_AXES = {
    "runway":       ["Short_0to6mo", "Medium_6to18mo", "Long_18to36mo"],
    "team_size":    ["Solo", "Small_team", "Funded_team"],
    "market_stage": ["Early_undefined", "Mature_established"],
    "competition":  ["Low_intensity", "High_intensity"],
}

# ------------------------------------------------------------------
# STEP 3 - SCORE_TABLES: 1-10 score per option, per axis, per state.
# This is a transparent, editable judgment call -- not "ground truth".
# ------------------------------------------------------------------
SCORE_TABLES = {
    "runway": {
        "Paid Ads":              {"Short_0to6mo": 9, "Medium_6to18mo": 6, "Long_18to36mo": 4},
        "Content / SEO":         {"Short_0to6mo": 3, "Medium_6to18mo": 6, "Long_18to36mo": 9},
        "Partnerships":          {"Short_0to6mo": 4, "Medium_6to18mo": 7, "Long_18to36mo": 8},
        "Outbound Sales":        {"Short_0to6mo": 7, "Medium_6to18mo": 7, "Long_18to36mo": 6},
        "Community-Led Growth":  {"Short_0to6mo": 2, "Medium_6to18mo": 5, "Long_18to36mo": 9},
    },
    "team_size": {
        "Paid Ads":              {"Solo": 6, "Small_team": 8, "Funded_team": 8},
        "Content / SEO":         {"Solo": 7, "Small_team": 8, "Funded_team": 6},
        "Partnerships":          {"Solo": 4, "Small_team": 7, "Funded_team": 8},
        "Outbound Sales":        {"Solo": 3, "Small_team": 6, "Funded_team": 9},
        "Community-Led Growth":  {"Solo": 6, "Small_team": 8, "Funded_team": 6},
    },
    "market_stage": {
        "Paid Ads":              {"Early_undefined": 5, "Mature_established": 7},
        "Content / SEO":         {"Early_undefined": 4, "Mature_established": 8},
        "Partnerships":          {"Early_undefined": 4, "Mature_established": 8},
        "Outbound Sales":        {"Early_undefined": 5, "Mature_established": 8},
        "Community-Led Growth":  {"Early_undefined": 9, "Mature_established": 5},
    },
    "competition": {
        "Paid Ads":              {"Low_intensity": 8, "High_intensity": 3},
        "Content / SEO":         {"Low_intensity": 8, "High_intensity": 5},
        "Partnerships":          {"Low_intensity": 7, "High_intensity": 6},
        "Outbound Sales":        {"Low_intensity": 7, "High_intensity": 5},
        "Community-Led Growth":  {"Low_intensity": 8, "High_intensity": 6},
    },
}

# ------------------------------------------------------------------
# STEP 4 - WEIGHT_SCHEMES: order of numbers MUST match AXIS_ORDER
# (runway, team_size, market_stage, competition). Add as many
# schemes as the priorities you're genuinely torn between.
# ------------------------------------------------------------------
AXIS_ORDER = list(VARIANCE_AXES.keys())  # do not edit

WEIGHT_SCHEMES = {
    "A. Balanced":            [0.25, 0.25, 0.25, 0.25],
    "B. Fast cash priority":  [0.55, 0.25, 0.10, 0.10],
    "C. Durable-moat priority": [0.10, 0.15, 0.35, 0.40],
}

# ================================================================
# ENGINE - no need to edit below this line
# ================================================================
def score_option_scenario(opt, scenario, weights):
    total = 0.0
    for w, axis in zip(weights, AXIS_ORDER):
        state = scenario[axis]
        total += w * SCORE_TABLES[axis][opt][state]
    return total


def run():
    axis_states = [VARIANCE_AXES[a] for a in AXIS_ORDER]
    scenarios = [dict(zip(AXIS_ORDER, combo)) for combo in itertools.product(*axis_states)]
    print(f"Total scenarios simulated = {len(scenarios)}\n")

    for scheme_name, w in WEIGHT_SCHEMES.items():
        assert len(w) == len(AXIS_ORDER), f"Weight scheme '{scheme_name}' needs {len(AXIS_ORDER)} values"
        assert abs(sum(w) - 1.0) < 1e-6, f"Weight scheme '{scheme_name}' should sum to 1.0"
        print("=" * 78)
        print(f"FORMULA: {scheme_name}  weights={w}")
        print("=" * 78)

        results = {opt: [score_option_scenario(opt, sc, w) for sc in scenarios] for opt in OPTIONS}

        top2 = {opt: 0 for opt in OPTIONS}
        for i in range(len(scenarios)):
            ranked = sorted(OPTIONS, key=lambda o: results[o][i], reverse=True)
            for opt in ranked[:2]:
                top2[opt] += 1

        n = len(scenarios)
        table = []
        for opt in OPTIONS:
            s = results[opt]
            table.append((opt, st.mean(s), st.pstdev(s), min(s), max(s), 100 * top2[opt] / n))
        table.sort(key=lambda row: -row[1])

        print(f"{'Option':24s} {'Mean':>6} {'StdDev':>7} {'Floor':>6} {'Peak':>6} {'WinRate(top2)':>14}")
        for row in table:
            print(f"{row[0]:24s} {row[1]:6.2f} {row[2]:7.2f} {row[3]:6.2f} {row[4]:6.2f} {row[5]:13.1f}%")
        print()


if __name__ == "__main__":
    run()
