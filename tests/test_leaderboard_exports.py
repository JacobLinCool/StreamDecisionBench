"""Public exports keep completed recordings and the manuscript cohort consistent."""
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper/analysis"))
from leaderboard_models import HOSTED_LABELS, HOSTED_MODELS, HOSTED_PASSES
from lite_hosted import load_summary as load_hosted_summary
from lite_numbers import MODELS
from lite_openweight import write_tex


def load_script(name, path):
    spec = spec_from_file_location(name, ROOT / path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


figure_data = load_script("sdb_figure_data", "docs/figures/prepare.py")
site_build = load_script("sdb_site_build", "site/build.py")


@pytest.mark.parametrize("missing", ["Clef", "ClefFlash"])
def test_omitting_completed_cloudflare_recording_cannot_publish(missing, tmp_path, monkeypatch):
    summary = json.loads(figure_data.SUMMARY.read_text())
    del summary["hosted"][missing]
    path = tmp_path / "analysis.json"
    path.write_text(json.dumps(summary))
    monkeypatch.setattr(figure_data, "SUMMARY", path)
    with pytest.raises(ValueError, match="every registered"):
        figure_data.build()


def test_site_preserves_every_setting_and_exact_cloudflare_measurements(tmp_path):
    data = site_build.build(tmp_path)
    rows = {row["id"]: row for row in data["settings"]}
    policy = json.loads((ROOT / "paper/analysis/openweight_policy.json").read_text())
    hosted = set(HOSTED_PASSES)
    local = {spec["name"] for spec in policy["settings"]}
    assert len(rows) == len(data["settings"])
    assert {row["id"] for row in rows.values() if row["deployment"] == "hosted"} == hosted
    assert {row["id"] for row in rows.values() if row["deployment"] == "self-hosted"} == local
    for name, report in load_hosted_summary()["hosted"].items():
        row = rows[name]
        assert row["passes"] == len(report["passes"]) == len(HOSTED_PASSES[name])
        assert row["log_auc_pct"] == 100 * report["accuracy"]
        assert row["untimed_pct"] == 100 * report["untimed"]
        assert row["p50_s"] == report["latency_s"]["p50"]
        assert row["p95_s"] == report["latency_s"]["p95"]
        assert len(row["curve_pct"]) == len(data["intervals_s"])
    assert json.loads((tmp_path / "data.json").read_text()) == data


def test_openai_leaderboard_labels_match_every_recorded_pass(tmp_path):
    settings = {s["id"]: s for s in site_build.build(tmp_path)["settings"]}
    hosted = load_hosted_summary()["hosted"]
    openai = {k: v for k, v in hosted.items() if v["model"].startswith("gpt-")}
    assert set(openai) == {"Astra", "Luna", "LunaNone", "LunaDecisions", "Terra", "TerraNone"}
    for name, result in openai.items():
        label = settings[name]["label"]
        assert label == result["label"]
        for record in result["passes"]:
            run = ROOT / record["provenance"]["run"] / "run.json"
            config = json.loads(run.read_text())["config"]
            model = config["model"]
            assert record["served_models"] == [model]
            prefix, version, family = model.split("-")
            setting = "Decisions API" if config["provider"] == "openai-decisions" else config["reasoning_effort"]
            assert label == f"{prefix.upper()}-{version} {family.title()} · {setting}"


def test_public_extension_keeps_manuscript_setting_count(tmp_path, monkeypatch):
    summary = json.loads(figure_data.SUMMARY.read_text())
    paper_names = {name for name, _, _ in MODELS}
    assert {"Clef", "ClefFlash"} <= summary["hosted"].keys() - paper_names
    output = tmp_path / "paper/generated"
    output.mkdir(parents=True)
    monkeypatch.setattr(sys.modules[write_tex.__module__], "ROOT", tmp_path)
    write_tex(summary)
    numbers = (output / "openweight_numbers.tex").read_text()
    assert r"\newcommand{\OwTotalSettingsWord}{fifteen}" in numbers


def test_self_hosted_exports_use_all_three_passes(tmp_path):
    summary = json.loads(figure_data.SUMMARY.read_text())
    site = site_build.build(tmp_path)
    exported = {row["id"]: row for row in site["settings"]}
    for name, result in summary["standalone"].items():
        passes = result["passes"]
        assert len(passes) == exported[name]["passes"] == 3
        assert len({p["provenance"]["run"] for p in passes}) == 3
        assert exported[name]["log_auc_pct"] == pytest.approx(
            100 * sum(p["integrated"]["overall"]["accuracy"] for p in passes) / 3)
        assert exported[name]["untimed_pct"] == pytest.approx(100 * sum(p["untimed"] for p in passes) / 3)
        for q in ("p50", "p95"):
            assert exported[name][q + "_s"] == pytest.approx(sum(p["latency_s"][q] for p in passes) / 3)
        for system in summary["systems"][name].values():
            areas = [p["integrated"]["overall"]["accuracy"] for p in system["passes"]]
            assert system["integrated"]["overall"]["accuracy"] == pytest.approx(sum(areas) / 3)
            assert system["auc_range"] == pytest.approx(max(areas) - min(areas))
            curves = [p["integrated"]["curve"]["accuracy"] for p in system["passes"]]
            assert system["integrated"]["curve"]["accuracy"] == pytest.approx(
                [sum(values) / 3 for values in zip(*curves, strict=True)])


@pytest.mark.parametrize("name", ["Winnow12B", "WinnowE4B"])
def test_winnow_exports_match_independently_verified_three_pass_report(name, tmp_path):
    data = site_build.build(tmp_path)
    row = next(row for row in data["settings"] if row["id"] == name)
    report = json.loads((ROOT / "docs/lite/results/winnow-pro6000-20261003/results.json").read_text())
    expected = next(value for value in report["aggregate"] if value["model"] == "EldanRing/" + row["label"])
    assert row["passes"] == expected["passes"] == 3
    # The leaderboard uses analytic integration; run reports use converged
    # trapezoidal quadrature. Apply the benchmark's existing integration tolerance.
    policy = json.loads((ROOT / "paper/analysis/evaluation_policy.json").read_text())
    assert row["log_auc_pct"] == pytest.approx(
        expected["log_auc_pct_mean"], abs=100 * policy["integration"]["tolerance"], rel=0)
    assert row["untimed_pct"] == pytest.approx(expected["untimed_accuracy_pct_mean"], abs=1e-9)
    source = json.loads(figure_data.OUT.read_text())
    assert len(source["provenance"][name]) == 3


@pytest.mark.parametrize("missing", ["Winnow12B", "WinnowE4B", "DecisionKai", "DecisionEos", "DecisionSol", "DecisionNox", "DecisionLux", "DecisionVega"])
def test_omitting_completed_self_hosted_recording_cannot_publish(missing, tmp_path, monkeypatch):
    summary = json.loads(figure_data.SUMMARY.read_text())
    del summary["standalone"][missing]
    path = tmp_path / "analysis.json"
    path.write_text(json.dumps(summary))
    monkeypatch.setattr(figure_data, "SUMMARY", path)
    with pytest.raises(ValueError, match="every registered"):
        figure_data.build()


@pytest.mark.parametrize('name', ['DecisionKai', 'DecisionEos', 'DecisionSol', 'DecisionNox', 'DecisionLux', 'DecisionVega'])
def test_decision20_exports_match_verified_native_three_pass_reports(name, tmp_path):
    row = next(r for r in site_build.build(tmp_path)['settings'] if r['id'] == name)
    report = json.loads((ROOT / 'docs/lite/results/decision20-pro6000-20261003/results.json').read_text())
    expected = next(r for r in report['aggregate'] if r['model'] == 'vllm-sr/Decision-2.0-' + row['label'].removeprefix('Decision 2.0 '))
    tolerance = json.loads((ROOT / 'paper/analysis/evaluation_policy.json').read_text())['integration']['tolerance']
    assert row['passes'] == expected['passes'] == 3
    assert row['log_auc_pct'] == pytest.approx(expected['log_auc_pct'], abs=100*tolerance, rel=0)
    assert row['untimed_pct'] == pytest.approx(expected['untimed_pct'], abs=1e-9)
    for q in ('p50', 'p95'):
        assert row[q+'_s'] == pytest.approx(expected[q+'_s'], abs=1e-9)
    assert len(json.loads(figure_data.OUT.read_text())['provenance'][name]) == 3


def test_generated_markdown_tables_have_consistent_columns():
    from lite_openweight import render_report, render_results
    summary = json.loads(figure_data.SUMMARY.read_text())
    for text in (render_results(summary, hosted=load_hosted_summary()["hosted"]), render_report(summary)):
        columns = None
        for line in text.splitlines():
            if not line.startswith("|"):
                columns = None
                continue
            count = len(line.split("|"))
            if columns is None:
                columns = count
            assert count == columns


def test_hosted_exports_average_independent_pass_scores_and_latencies(tmp_path):
    summary = load_hosted_summary()
    site = site_build.build(tmp_path)
    rows = {r["id"]: r for r in site["settings"]}
    for name, result in summary["hosted"].items():
        records = result["passes"]
        count = len(HOSTED_PASSES[name])
        assert rows[name]["passes"] == len(records) == count
        assert len({r["provenance"]["run"] for r in records}) == count
        assert rows[name]["log_auc_pct"] == pytest.approx(
            100 * sum(r["primary"]["overall"]["accuracy"] for r in records) / count)
        if result["auc_sample_sd"] is None:
            assert rows[name]["log_auc_sd_pct"] is None and count == 1
        else:
            assert rows[name]["log_auc_sd_pct"] == pytest.approx(100 * result["auc_sample_sd"])
        for q in ("p50", "p95"):
            assert rows[name][q + "_s"] == pytest.approx(sum(r["latency_s"][q] for r in records) / count)
        assert site["passes_per_setting"][name] == count


def test_hosted_summary_rejects_a_missing_repeat(tmp_path, monkeypatch):
    import lite_hosted
    data = json.loads((lite_hosted.OUT / "analysis.json").read_text())
    data["hosted"]["Astra"]["passes"].pop()
    (tmp_path / "analysis.json").write_text(json.dumps(data))
    monkeypatch.setattr(lite_hosted, "OUT", tmp_path)
    with pytest.raises(ValueError, match="incorrect repeat count"):
        lite_hosted.load_summary()


@pytest.mark.parametrize("metric", ["accuracy", "latency_s"])
def test_hosted_summary_rejects_an_aggregate_that_disagrees_with_passes(metric, tmp_path, monkeypatch):
    import lite_hosted
    data = json.loads((lite_hosted.OUT / "analysis.json").read_text())
    if metric == "accuracy":
        data["hosted"]["Astra"][metric] += .01
    else:
        data["hosted"]["Astra"][metric]["p50"] += .1
    (tmp_path / "analysis.json").write_text(json.dumps(data))
    monkeypatch.setattr(lite_hosted, "OUT", tmp_path)
    with pytest.raises(ValueError, match="aggregate differs"):
        lite_hosted.load_summary()


@pytest.mark.parametrize('name,mode', [('WityAuto', 'auto'), ('WityOff', 'off')])
def test_wity_single_pass_exports_preserve_configuration_and_no_invented_sd(name, mode, tmp_path):
    row = load_hosted_summary()['hosted'][name]
    assert len(row['passes']) == 1 and row['auc_sample_sd'] is None
    record = row['passes'][0]
    run = json.loads((ROOT / record['provenance']['run'] / 'run.json').read_text())
    assert run['status'] == 'complete'
    assert run['config']['reasoning'] == mode and run['config']['workers'] == 16
    assert run['config']['rate_limit_policy'] == 'http429_retry_after_shared_cooldown_v1'
    exported = next(r for r in site_build.build(tmp_path)['settings'] if r['id'] == name)
    assert exported['label'] == f'Wity-1 ({mode})'
    assert exported['passes'] == 1 and exported['workers'] == 16
    assert exported['log_auc_sd_pct'] is None
    assert exported['log_auc_pct'] == pytest.approx(100 * record['primary']['overall']['accuracy'])
    assert record['retry_reliability']['successful_logical_requests'] == 480


def test_astra_exports_include_exactly_three_distinct_passes(tmp_path):
    result = load_hosted_summary()["hosted"]["Astra"]
    assert len(HOSTED_PASSES["Astra"]) == len(result["passes"]) == 3
    assert [r["pass"] for r in result["passes"]] == [1, 2, 3]
    assert len({r["provenance"]["run"] for r in result["passes"]}) == 3
    exported = next(r for r in site_build.build(tmp_path)["settings"] if r["id"] == "Astra")
    assert exported["passes"] == 3
    assert exported["log_auc_pct"] == pytest.approx(
        100 * sum(r["primary"]["overall"]["accuracy"] for r in result["passes"]) / 3)


def test_perplexity_exports_preserve_three_complete_native_passes(tmp_path):
    result = load_hosted_summary()["hosted"]["Perplexity"]
    assert len(result["passes"]) == len(HOSTED_PASSES["Perplexity"]) == 3
    assert result["model"] == "pplx-decider-v1-27b"
    assert result["untimed"] == pytest.approx(.7)
    assert 100 * result["accuracy"] == pytest.approx(63.37162388299664)
    for record in result["passes"]:
        frozen = json.loads((ROOT / record["provenance"]["run"] / "run.json").read_text())
        assert frozen["status"] == "complete"
        assert frozen["config"]["provider"] == "perplexity"
        assert frozen["config"]["workers"] == 32
        assert frozen["config"]["request_timeout_s"] == 30
        assert record["retry_reliability"]["successful_logical_requests"] == 480
    site = site_build.build(tmp_path)
    row = next(r for r in site["settings"] if r["id"] == "Perplexity")
    assert row["passes"] == 3
    assert row["log_auc_pct"] == pytest.approx(100 * result["accuracy"])
    assert row["log_auc_sd_pct"] == pytest.approx(100 * result["auc_sample_sd"])


def test_omitting_perplexity_from_hosted_summary_cannot_publish(monkeypatch):
    summary = load_hosted_summary()
    del summary["hosted"]["Perplexity"]
    monkeypatch.setattr(figure_data, "load_summary", lambda: summary)
    with pytest.raises(ValueError, match="every registered"):
        figure_data.build()


@pytest.mark.parametrize("broken", [None, {"light": "#0e7490"},
    {"light": "invalid", "dark": "#5ec0d4", "dash": "solid"}])
def test_site_rejects_missing_or_invalid_visual_identity_before_publishing(tmp_path, monkeypatch, broken):
    identities = json.loads(site_build.VISUAL_IDENTITY.read_text())
    if broken is None:
        del identities["Perplexity"]
    else:
        identities["Perplexity"] = broken
    source = tmp_path / "identities.json"
    source.write_text(json.dumps(identities))
    monkeypatch.setattr(site_build, "VISUAL_IDENTITY", source)
    output = tmp_path / "site"
    with pytest.raises(ValueError, match="visual identity: Perplexity"):
        site_build.build(output)
    assert not output.exists()


def test_site_ships_valid_visual_identity_for_every_published_setting(tmp_path):
    identities = json.loads(site_build.VISUAL_IDENTITY.read_text())
    data = site_build.build(tmp_path)
    for row in data["settings"]:
        assert row["visual"] == identities[row["id"]]
    assert next(row for row in data["settings"] if row["id"] == "Perplexity")["visual"] == {
        "light": "#0e7490", "dark": "#5ec0d4", "dash": "solid"}


def test_glide_exports_match_all_three_native_passes(tmp_path):
    result = load_hosted_summary()["hosted"]["Glide"]
    assert len(result["passes"]) == len(HOSTED_PASSES["Glide"]) == 3
    assert result["model"] == "fastino/GLiDE"
    repeat = json.loads((ROOT / "docs/lite/results/glide-20261003/repeats.json").read_text())
    assert 100 * result["accuracy"] == pytest.approx(repeat["primary"]["mean_log_auc_pct"])
    assert 100 * result["auc_sample_sd"] == pytest.approx(repeat["primary"]["sample_sd_log_auc_points"])
    assert 100 * result["untimed"] == pytest.approx(repeat["untimed"]["mean_accuracy_pct"])
    for record in result["passes"]:
        frozen = json.loads((ROOT / record["provenance"]["run"] / "run.json").read_text())
        assert frozen["status"] == "complete"
        assert frozen["config"]["provider"] == "fastino"
        assert frozen["config"]["score_mapping"] == "expected_level_to_score_v1"
        assert record["retry_reliability"]["successful_logical_requests"] == 480
        assert record["retry_reliability"]["failed_attempts"] == 0
    site = site_build.build(tmp_path)
    row = next(row for row in site["settings"] if row["id"] == "Glide")
    assert row["passes"] == 3
    assert row["log_auc_pct"] == pytest.approx(39.42690905472751)
    assert row["untimed_pct"] == pytest.approx(80.48611111111111)
    assert row["visual"]["light"] == "#059669"
    assert sorted(site["settings"], key=lambda row: -row["log_auc_pct"])[15]["id"] == "Glide"
    assert sorted(site["settings"], key=lambda row: -row["untimed_pct"])[8]["id"] == "Glide"


def test_luna_decisions_exports_match_all_three_native_passes(tmp_path):
    result = load_hosted_summary()["hosted"]["LunaDecisions"]
    assert len(result["passes"]) == len(HOSTED_PASSES["LunaDecisions"]) == 3
    assert result["model"] == "gpt-6-luna"
    repeat = json.loads((ROOT / "docs/lite/results/gpt-6-luna-decisions-20261007/repeats.json").read_text())
    assert 100 * result["accuracy"] == pytest.approx(repeat["primary"]["mean_log_auc_pct"])
    assert 100 * result["auc_sample_sd"] == pytest.approx(repeat["primary"]["sample_sd_log_auc_points"])
    assert 100 * result["untimed"] == pytest.approx(repeat["untimed"]["mean_accuracy_pct"])
    assert repeat["refusals"]["responses_with_refusals"] == 6
    assert repeat["refusals"]["decisions_using_refused_question"] == 0
    for record in result["passes"]:
        frozen = json.loads((ROOT / record["provenance"]["run"] / "run.json").read_text())
        assert frozen["status"] == "complete"
        assert frozen["config"]["provider"] == "openai-decisions"
        assert frozen["config"]["rate_limit_policy"] == "http429_5xx_retry_after_shared_cooldown_v1"
        assert record["retry_reliability"]["successful_logical_requests"] == 480
        assert record["retry_reliability"]["failed_attempts"] == 0
    site = site_build.build(tmp_path)
    row = next(row for row in site["settings"] if row["id"] == "LunaDecisions")
    assert row["passes"] == 3
    assert row["log_auc_pct"] == pytest.approx(32.391318225827305)
    assert row["untimed_pct"] == pytest.approx(36.041666666666664)
    assert row["visual"]["light"] == "#c026d3"
    assert sorted(site["settings"], key=lambda row: -row["log_auc_pct"])[17]["id"] == "LunaDecisions"


@pytest.mark.parametrize("name,folder,thinking,failed,log_auc,untimed,rank", [
    ("HaikuLow", "low", "adaptive", 1, 36.562856360372784, 95.34722222222221, 16),
    ("HaikuNoThink", "nothink", "disabled", 0, 19.380184408911482, 25.555555555555554, 25),
])
def test_claude_haiku_exports_match_all_three_passes(name, folder, thinking, failed, log_auc, untimed, rank, tmp_path):
    result = load_hosted_summary()["hosted"][name]
    assert len(result["passes"]) == len(HOSTED_PASSES[name]) == 3
    assert result["model"] == "claude-haiku-5-5"
    repeat = json.loads((ROOT / f"docs/lite/results/claude-haiku-5-5-20261009/{folder}/repeats.json").read_text())
    assert 100 * result["accuracy"] == pytest.approx(repeat["primary"]["mean_log_auc_pct"])
    assert 100 * result["auc_sample_sd"] == pytest.approx(repeat["primary"]["sample_sd_log_auc_points"])
    assert 100 * result["untimed"] == pytest.approx(repeat["untimed"]["mean_accuracy_pct"])
    assert repeat["refusals"]["responses_with_refusals"] == 0
    for record in result["passes"]:
        frozen = json.loads((ROOT / record["provenance"]["run"] / "run.json").read_text())
        assert frozen["status"] == "complete"
        assert frozen["config"]["provider"] == "anthropic"
        assert (frozen["config"]["reasoning_effort"], frozen["config"]["thinking"]) == ("low", thinking)
        assert record["served_models"] == ["claude-haiku-5-5"]
        assert record["retry_reliability"]["successful_logical_requests"] == 480
    assert sum(r["retry_reliability"]["failed_attempts"] for r in result["passes"]) == failed
    site = site_build.build(tmp_path)
    row = next(row for row in site["settings"] if row["id"] == name)
    assert row["passes"] == 3
    assert row["log_auc_pct"] == pytest.approx(log_auc)
    assert row["untimed_pct"] == pytest.approx(untimed)
    assert sorted(site["settings"], key=lambda row: -row["log_auc_pct"])[rank]["id"] == name


@pytest.mark.parametrize("name,version,date,budgets,failed,log_auc,untimed,color,rank", [
    ("GeminiDecision", 1, "20261112", (5, 10, 5), 886, 63.7348217036371, 72.70833333333331, "#1e3a8a", 3),
    ("GeminiDecision2", 2, "20261216", (10, 10, 10), 622, 80.71036909474269, 97.08333333333333, "#0369a1", 1),
])
def test_gemini_decision_exports_match_all_three_native_passes(
    name, version, date, budgets, failed, log_auc, untimed, color, rank, tmp_path,
):
    model = f"gemini-decision-{version}"
    result = load_hosted_summary()["hosted"][name]
    repeat = json.loads((ROOT / f"docs/lite/results/{model}-{date}/repeats.json").read_text())
    assert len(result["passes"]) == len(HOSTED_PASSES[name]) == 3
    assert result["model"] == repeat["model"] == model
    assert 100 * result["accuracy"] == pytest.approx(repeat["primary"]["mean_log_auc_pct"])
    assert 100 * result["auc_sample_sd"] == pytest.approx(repeat["primary"]["sample_sd_log_auc_points"])
    assert 100 * result["untimed"] == pytest.approx(repeat["untimed"]["mean_accuracy_pct"])
    assert repeat["refusals"]["responses_with_refusals"] == 0
    for record, measured, budget in zip(result["passes"], repeat["passes"], budgets, strict=True):
        assert record["provenance"]["run"] == measured["run"]
        assert record["provenance"]["sha256"]["events.jsonl"] == measured["events_sha256"]
        frozen = json.loads((ROOT / record["provenance"]["run"] / "run.json").read_text())
        assert frozen["status"] == "complete"
        assert frozen["config"]["provider"] == "gemini-decisions"
        assert frozen["config"]["model"] == model
        assert frozen["config"]["max_attempts"] == budget
        assert frozen["config"]["rate_limit_policy"] == "http429_5xx_retry_after_shared_cooldown_v1"
        assert record["served_models"] == [model]
        assert record["retry_reliability"] == measured["retry_reliability"]
        assert record["retry_reliability"]["successful_logical_requests"] == 480
        assert set(record["retry_reliability"]["attempt_errors_by_type"]) <= {"RetryableHTTPError"}
    assert sum(r["retry_reliability"]["failed_attempts"] for r in result["passes"]) == failed
    site = site_build.build(tmp_path)
    row = sorted(site["settings"], key=lambda row: -row["log_auc_pct"])[rank]
    assert row["id"] == name
    assert row["label"] == f"Gemini Decision {version} (Decisions API)"
    assert row["passes"] == 3
    assert row["log_auc_pct"] == pytest.approx(log_auc)
    assert row["untimed_pct"] == pytest.approx(untimed)
    assert row["visual"]["light"] == color


def test_subq_snap_exports_match_all_three_native_passes(tmp_path):
    result = load_hosted_summary()["hosted"]["SubQSnap"]
    assert len(result["passes"]) == len(HOSTED_PASSES["SubQSnap"]) == 3
    assert result["model"] == "subq-snap-1.3"
    repeat = json.loads((ROOT / "docs/lite/results/subq-snap-1-3-20261212/repeats.json").read_text())
    assert 100 * result["accuracy"] == pytest.approx(repeat["primary"]["mean_log_auc_pct"])
    assert 100 * result["auc_sample_sd"] == pytest.approx(repeat["primary"]["sample_sd_log_auc_points"])
    assert 100 * result["untimed"] == pytest.approx(repeat["untimed"]["mean_accuracy_pct"])
    assert repeat["refusals"]["responses_with_refusals"] == 0
    for record in result["passes"]:
        frozen = json.loads((ROOT / record["provenance"]["run"] / "run.json").read_text())
        assert frozen["status"] == "complete"
        assert frozen["config"]["provider"] == "subq"
        assert frozen["config"]["rate_limit_policy"] == "http429_5xx_retry_after_shared_cooldown_v1"
        assert frozen["config"]["max_attempts"] == 5
        assert record["served_models"] == ["subq-snap-1.3"]
        assert record["retry_reliability"]["successful_logical_requests"] == 480
        assert record["retry_reliability"]["failed_attempts"] == 0
    site = site_build.build(tmp_path)
    row = next(row for row in site["settings"] if row["id"] == "SubQSnap")
    assert row["passes"] == 3
    assert row["log_auc_pct"] == pytest.approx(46.1626352362175)
    assert row["untimed_pct"] == pytest.approx(71.66666666666667)
    assert row["visual"]["light"] == "#e11d48"


@pytest.mark.parametrize("name,slug,model,served,upstream,budget,failed,log_auc,untimed,color,rank", [
    ("LiquidD13Ultra", "liquid-d1-3-ultra", "liquid/d1.3-ultra", "liquid/d1.3-ultra-20261130", "Liquid", 5, 15,
     81.66311923508715, 92.5, "#4f46e5", 0),
    ("LiquidD13", "liquid-d1-3", "liquid/d1.3", "liquid/d1.3-20261210", "Liquid", 5, 0,
     77.90472960803261, 89.79166666666667, "#818cf8", 2),
    ("NemotronDecision", "nemotron-3-5-decision-8b", "nvidia/nemotron-3.5-decision-8b",
     "nvidia/nemotron-3.5-decision-8b-20261208", "DeepInfra", 10, 0, 53.524752093990976, 60.416666666666664, "#7f1d1d", 8),
    ("MicrosoftDecision", "microsoft-decision-1-1", "microsoft/microsoft-decision-1.1",
     "microsoft/microsoft-decision-1.1-20261117", "Azure", 5, 0, 48.18688710327268, 52.916666666666664, "#57534e", 11),
])
def test_openrouter_decisions_exports_match_all_three_passes(
    name, slug, model, served, upstream, budget, failed, log_auc, untimed, color, rank, tmp_path,
):
    result = load_hosted_summary()["hosted"][name]
    repeat = json.loads((ROOT / f"docs/lite/results/openrouter-decisions-20261217/{slug}/repeats.json").read_text())
    assert len(result["passes"]) == len(HOSTED_PASSES[name]) == 3
    assert result["model"] == repeat["model"] == model
    assert 100 * result["accuracy"] == pytest.approx(repeat["primary"]["mean_log_auc_pct"])
    assert 100 * result["auc_sample_sd"] == pytest.approx(repeat["primary"]["sample_sd_log_auc_points"])
    assert 100 * result["untimed"] == pytest.approx(repeat["untimed"]["mean_accuracy_pct"])
    assert repeat["refusals"]["responses_with_refusals"] == 0
    assert repeat["served_models"] == [served] and repeat["upstream_providers"] == [upstream]
    for record, measured in zip(result["passes"], repeat["passes"], strict=True):
        assert record["provenance"]["run"] == measured["run"]
        assert record["provenance"]["sha256"]["events.jsonl"] == measured["events_sha256"]
        frozen = json.loads((ROOT / record["provenance"]["run"] / "run.json").read_text())
        assert frozen["status"] == "complete"
        assert frozen["config"]["provider"] == "openrouter-decisions"
        assert frozen["config"]["model"] == model
        assert frozen["config"]["max_attempts"] == budget
        assert frozen["config"]["rate_limit_policy"] == "http429_5xx_retry_after_shared_cooldown_v1"
        assert record["served_models"] == [served]
        assert record["retry_reliability"] == measured["retry_reliability"]
        assert record["retry_reliability"]["successful_logical_requests"] == 480
        assert set(record["retry_reliability"]["attempt_errors_by_type"]) <= {"RetryableHTTPError"}
    assert sum(r["retry_reliability"]["failed_attempts"] for r in result["passes"]) == failed
    site = site_build.build(tmp_path)
    row = sorted(site["settings"], key=lambda row: -row["log_auc_pct"])[rank]
    assert row["id"] == name
    assert row["label"] == HOSTED_LABELS[name]
    assert row["passes"] == 3
    assert row["log_auc_pct"] == pytest.approx(log_auc)
    assert row["untimed_pct"] == pytest.approx(untimed)
    assert row["visual"]["light"] == color
