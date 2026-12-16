"""Completed hosted recordings published on the public leaderboard.

The manuscript's fixed cohort stays in lite_numbers.MODELS. New recordings join
this registry without changing its paper claims or counterfactual pair selection.
"""
from lite_numbers import FACTS_COLUMNS, MODELS

HOSTED_MODELS = (*MODELS,
    ("Clef", "four-family/clef", "lite-v1-clef-four-family-retry-v1"),
    ("ClefFlash", "four-family/clef-flash", "lite-v1-clef-flash-four-family-retry-v1"),
)
HOSTED_LABELS = {**FACTS_COLUMNS, "Clef": "Clef", "ClefFlash": "Clef Flash"}

# Public single-model measurements include every authorized repeat. The fixed
# manuscript and counterfactual compositions continue to use HOSTED_MODELS.
HOSTED_REPEAT_COHORT = "hosted-api-repeats-20261003"
HOSTED_SETTING_IDS = {
    "Luna": "gpt-5.6-luna-low", "LunaNone": "gpt-5.6-luna-none",
    "Terra": "gpt-5.6-terra-low", "TerraNone": "gpt-5.6-terra-none",
    "Astra": "gpt-6-astra-low", "Jev": "jev-latest",
    "Clef": "clef", "ClefFlash": "clef-flash",
}
HOSTED_PASSES = {
    name: ((report, run), *(
        (f"{HOSTED_REPEAT_COHORT}/pass{index}/{HOSTED_SETTING_IDS[name]}",
         f"{HOSTED_REPEAT_COHORT}/pass{index}/{HOSTED_SETTING_IDS[name]}")
        for index in range(2, 4)
    ))
    for name, report, run in HOSTED_MODELS
}

# Wity has one authorized complete pass per reasoning mode.
HOSTED_LABELS.update(WityAuto="Wity-1 (auto)", WityOff="Wity-1 (off)")
HOSTED_PASSES.update({
    "WityAuto": (("wity-20261003/auto", "wity-1-auto-workers16-retry-after-20261003-pass1"),),
    "WityOff": (("wity-20261003/off", "wity-1-off-workers16-retry-after-20261003-pass1"),),
})

HOSTED_LABELS["Perplexity"] = "Perplexity Decider v1 27B"
HOSTED_PASSES["Perplexity"] = tuple(
    (f"perplexity-20261003/pass{index}", f"perplexity-pass{index}")
    for index in range(1, 4)
)

HOSTED_LABELS["Glide"] = "GLiDE (Fastino)"
HOSTED_PASSES["Glide"] = (
    ("glide-20261003", "lite-v1-glide-20261003-pass1-retry-v1"),
    ("glide-20261003/pass2", "lite-v1-glide-20261003-pass2-retry-v1"),
    ("glide-20261003/pass3", "lite-v1-glide-20261003-pass3-retry-v1"),
)

HOSTED_LABELS["LunaDecisions"] = "GPT-6-Luna (Decisions API)"
HOSTED_PASSES["LunaDecisions"] = (
    ("gpt-6-luna-decisions-20261007", "lite-v1-gpt-6-luna-decisions-20261007-pass1-retry-v1"),
    ("gpt-6-luna-decisions-20261007/pass2", "lite-v1-gpt-6-luna-decisions-20261007-pass2-retry-v1"),
    ("gpt-6-luna-decisions-20261007/pass3", "lite-v1-gpt-6-luna-decisions-20261007-pass3-retry-v1"),
)

# Claude Haiku 5.5 through the Messages API: adaptive thinking at low effort, and thinking off at low effort.
HOSTED_LABELS.update(HaikuLow="Claude Haiku 5.5 low", HaikuNoThink="Claude Haiku 5.5 thinking off")
HOSTED_PASSES.update({
    variant: tuple(
        (f"claude-haiku-5-5-20261009/{folder}" + (f"/pass{index}" if index > 1 else ""),
         f"lite-v1-claude-haiku-5-5-{folder}-20261009-pass{index}-retry-v1")
        for index in range(1, 4))
    for variant, folder in (("HaikuLow", "low"), ("HaikuNoThink", "nothink"))
})

# Google Decisions API recordings. Each model has three independent passes.
for name, version, date in (("GeminiDecision", 1, "20261112"), ("GeminiDecision2", 2, "20261216")):
    folder = f"gemini-decision-{version}-{date}"
    HOSTED_LABELS[name] = f"Gemini Decision {version} (Decisions API)"
    HOSTED_PASSES[name] = tuple(
        (folder if index == 1 else f"{folder}/pass{index}", f"lite-v1-{folder}-pass{index}-retry-v1")
        for index in range(1, 4))

# SubQ Snap 1.3 through Subquadratic's Decisions API: native System One, no generation settings.
HOSTED_LABELS["SubQSnap"] = "SubQ Snap 1.3"
HOSTED_PASSES["SubQSnap"] = tuple(
    ("subq-snap-1-3-20261212" + (f"/pass{index}" if index > 1 else ""),
     f"lite-v1-subq-snap-1-3-20261212-pass{index}-retry-v1")
    for index in range(1, 4))

# Decision models from several vendors through OpenRouter's Decisions API, recorded on
# 2026-12-17 (local date). Each model has three back-to-back passes; reports share one folder.
OPENROUTER_FOLDER = "openrouter-decisions-20261217"
for name, label, slug in (
        ("LiquidD13Ultra", "Liquid d1.3 Ultra (OpenRouter)", "liquid-d1-3-ultra"),
        ("LiquidD13", "Liquid d1.3 (OpenRouter)", "liquid-d1-3"),
        ("NemotronDecision", "Nemotron 3.5 Decision 8B (OpenRouter)", "nemotron-3-5-decision-8b"),
        ("MicrosoftDecision", "Microsoft Decision 1.1 (OpenRouter)", "microsoft-decision-1-1")):
    HOSTED_LABELS[name] = label
    HOSTED_PASSES[name] = tuple(
        (f"{OPENROUTER_FOLDER}/{slug}" + (f"/pass{index}" if index > 1 else ""),
         f"lite-v1-{slug}-20261217-pass{index}-retry-v1")
        for index in range(1, 4))

# The public leaderboard includes two generations of Luna. Keep the short
# column names in the manuscript and the original per-pass reports unchanged.
LEADERBOARD_LABELS = {
    **HOSTED_LABELS,
    "Astra": "GPT-6 Astra · low",
    "Terra": "GPT-5.6 Terra · low",
    "TerraNone": "GPT-5.6 Terra · none",
    "Luna": "GPT-5.6 Luna · low",
    "LunaNone": "GPT-5.6 Luna · none",
    "LunaDecisions": "GPT-6 Luna · Decisions API",
}
