"""
Turns the LTS spreadsheet (metrics-v4-clean.xlsx) into triples and writes them to lts_graph.nq,
in the named graph .../nemo/lts. Load it together with ontology/nemo_onto_4.rdf to query it.

All names and IDs come from velonemo_lts.py, so nothing is invented. Inconsistencies in the sheet
are printed at the end, with the open question they belong to.
Run `python build_lts_graph.py`.

Authors: Ayda Grisiute, Hager Ali Mohamed Abdelwahid · License: MIT (see ../LICENSE)
"""
import re
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import openpyxl
from rdflib import Dataset, Literal, RDF, RDFS

import velonemo_lts as V
from velonemo_lts import nemo

HERE = Path(__file__).resolve().parent
SPREADSHEET = HERE / "metrics-v4-clean.xlsx"
OUTPUT = HERE / "lts_graph.nq"

# the kinds of inconsistency we report, with the open question they belong to
ISSUES = {
    "condition_without_metric": "condition has no metric (q13)",
    "condition_other_metric": "condition text names another metric than its metric column (q11, q12)",
    "threshold_unknown_metric": "threshold tests a metric that is not in the metrics sheet (q7)",
    "threshold_any": "threshold 'any': no limit, so no bounds added",
    "threshold_word": "threshold value is a word, added as required value",
    "revise": "pre-condition marked '- revise' in the sheet, added as written for now (q3)",
    "or_rule": "rule combines alternatives with OR, its conditions are left out (q4), to think how to model it",
    "undefined_id": "rule uses an ID that is not defined",
    "unused_id": "ID is defined but no rule uses it",
    "conflicting_rules": "rules with the same conditions but different outcomes (q1)",
    "duplicate_rules": "duplicate rules (q1)",
}

dataset = Dataset()
graph = dataset.graph(V.LTS_GRAPH)
issues = defaultdict(list)  # kind -> where it occurs


# ============================================================================
# functions
# ============================================================================
def log_issue(kind: str, where: str):
    """Remember an inconsistency, to print at the end."""
    issues[kind].append(where)


def read_sheet(workbook, name: str) -> list[dict]:
    """Rows of a sheet as {column: value}, with the row number under "row"."""
    rows = list(workbook[name].iter_rows(values_only=True))
    header = rows[0]
    return [{"row": n, **{h: (str(v).strip() if v is not None else None) for h, v in zip(header, values)}}
            for n, values in enumerate(rows[1:], start=2) if any(values)]


def extract_ids(text) -> list[str]:
    """Condition and threshold IDs in a cell: "condition-02 AND (condition-01 ...) - revise" -> [...]."""
    return re.findall(r"(?:condition|threshold)-\d+(?:-\d+)*", (text or "").lower())


def parse_threshold(value: str):
    """'≤ 25' -> ('≤', None, 25) · '4–5' -> ('between', 4, 5) · '3+' -> ('≥', 3, None) · '2' -> ('=', 2, 2).
    None when the value is not a number (e.g. 'unlaned'). Second and third values denote the range."""
    n = r"(\d+(?:\.\d+)?)"
    if m := re.match(rf"([<≤>≥])\s*{n}", value):
        op, x = m.group(1), Decimal(m.group(2))
        return (op, None, x) if op in "<≤" else (op, x, None)
    if m := re.match(rf"{n}\s*[–-]\s*{n}", value):
        return "between", Decimal(m.group(1)), Decimal(m.group(2))
    if m := re.match(rf"{n}\+", value):
        return "≥", Decimal(m.group(1)), None
    if m := re.match(n, value):
        return "=", Decimal(m.group(1)), Decimal(m.group(1))
    return None


def add_measure(measure, unit_text, number=None):
    """An OM Measure: a number (optional) with its unit."""
    graph.add((measure, RDF.type, V.OM.Measure))
    if number is not None:
        graph.add((measure, V.OM.hasNumericalValue, Literal(number)))
    if unit_text:
        graph.add((measure, V.OM.hasUnit, V.UNITS[unit_text]))
    return measure


def add_method(url: str, study_area: str | None):
    """A paper, with its study area if the sheet gives one."""
    method = V.method_iri(url)
    graph.add((method, RDF.type, nemo("EvaluationMethod")))
    if study_area:
        area = V.study_area_iri(study_area)
        graph.add((area, RDF.type, nemo("StudyArea")))
        graph.add((area, nemo("studyAreaName"), Literal(study_area)))
        graph.add((method, nemo("hasStudyArea"), area))


def add_metric(row: dict):
    """Metric row -> the metric with its class, paper, criteria, feature, scale and unit."""
    name, method = row["EvaluationMetric"], V.method_iri(row["EvaluationMethod"])
    metric = V.metric_iri(method, name)
    graph.add((metric, RDF.type, V.metric_class(name)))
    graph.add((metric, RDFS.label, Literal(name)))
    graph.add((metric, nemo("usedIn"), method))

    for column in ("EvaluationCriterion", "IndirectEvaluationCriterion"):
        if criterion_name := row[column]:
            criterion = V.criterion_iri(method, criterion_name)
            graph.add((criterion, RDF.type, nemo(criterion_name)))
            graph.add((criterion, nemo("assessedIn"), method))
            graph.add((metric, nemo("measures"), criterion))
    if row["RepresentationFeature"]:
        graph.add((metric, nemo("mapsToFeature"), nemo(row["RepresentationFeature"])))
    if row["MeasurementScale"]:
        graph.add((metric, nemo("hasMeasurementScale"), nemo(row["MeasurementScale"])))
    if row["Unit"]:
        graph.add((metric, V.OM.hasValue, add_measure(V.measure_iri(method, name), row["Unit"])))
    if row["Comment"]:
        graph.add((metric, RDFS.comment, Literal(row["Comment"])))
    # TODO (q22): once the Parts column is filled, add each part with nemo:composedOf


def add_condition(row: dict):
    """Condition row -> a test on one metric: e.g. RoadSectionType must be "bike lane"."""
    method, cid = row["EvaluationMethod"], row["ConditionID"]
    condition = V.condition_iri(method, cid)
    graph.add((condition, RDF.type, nemo("Condition")))
    graph.add((condition, RDFS.label, Literal(f"{cid}: {row['Condition']}")))
    # TODO (q11, q12): test the metric named in the condition text, if it differs from the metric column
    # TODO (q13): CarAllowance conditions have no metric yet
    # TODO (q21): decide if identical conditions in different papers become one shared condition
    if row["EvaluationMetric"]:
        graph.add((condition, nemo("testsMetric"), V.metric_iri(method, row["EvaluationMetric"])))
    for value in re.findall(r'"([^"]*)"', row["Condition"]):  # the value(s) in quotes
        graph.add((condition, nemo("requiredValue"), Literal(value)))
    if row["Comment"]:
        graph.add((condition, RDFS.comment, Literal(row["Comment"])))

    # When this condition holds, another metric is multiplied first.
    # e.g. one-way street: "1.5*AverageDailyTraffic" -> traffic counts 1.5 times
    if row["MultiplicationFunction"]:
        factor, metric_name = row["MultiplicationFunction"].split("*")
        adjustment = V.adjustment_iri(method, cid)
        graph.add((condition, nemo("hasAdjustment"), adjustment))
        graph.add((adjustment, RDF.type, nemo("ValueAdjustment")))
        graph.add((adjustment, nemo("factor"), Literal(Decimal(factor))))
        graph.add((adjustment, nemo("adjustsMetric"), V.metric_iri(method, metric_name)))


def add_threshold(row: dict):
    """Threshold row -> a numeric test on one metric: comparator and bounds with their unit."""
    method, tid, value = row["EvaluationMethod"], row["ThresholdID"], row["ThresholdValue"]
    where = f"thresholds r{row['row']}: {tid} {value}"
    threshold = V.threshold_iri(method, tid)
    graph.add((threshold, RDF.type, nemo("Threshold")))
    graph.add((threshold, RDFS.label, Literal(f"{tid}: {value}")))
    # TODO (q7): San José thresholds 03-xx test StreetWidth, which is not a metric (lane count or street width?)
    graph.add((threshold, nemo("testsMetric"), V.metric_iri(method, row["EvaluationMetric"])))
    if row["Comment"]:
        graph.add((threshold, RDFS.comment, Literal(row["Comment"])))

    if parsed := parse_threshold(value):
        comparator, lower, upper = parsed
        graph.add((threshold, nemo("comparator"), Literal(comparator)))
        for bound, number in (("lower", lower), ("upper", upper)):
            if number is not None:
                measure = add_measure(V.measure_iri(method, f"{tid}-{bound}"), row["Unit"], number)
                graph.add((threshold, nemo(f"{bound}Bound"), measure))
    elif value == "any":
        log_issue("threshold_any", where)
    else:
        graph.add((threshold, nemo("requiredValue"), Literal(value)))
        log_issue("threshold_word", where)


def add_rule(row: dict):
    """Rule row -> the rule with its table metric, pre-conditions, conditions, thresholds and outcome."""
    method, rid = row["EvaluationMethod"], row["RuleID"]
    where = f"rules r{row['row']}: {rid}"
    rule = V.rule_iri(method, rid)
    graph.add((rule, RDF.type, nemo("ClassificationRule")))
    graph.add((rule, RDFS.label, Literal(rid)))
    graph.add((V.metric_iri(method, row["EvaluationMetric"]), nemo("hasRule"), rule))
    graph.add((rule, nemo("resultsIn"), V.OUTCOMES[row["ResultsIn"].lower()]))

    # TODO (q3): Northeastern pre-conditions are marked "- revise" in the sheet
    for cid in extract_ids(row["Pre-condition"]):
        graph.add((rule, nemo("hasPreCondition"), V.condition_iri(method, cid)))
    if "revise" in (row["Pre-condition"] or ""):
        log_issue("revise", where)

    # A rule holds when all its conditions hold. OR rules list alternatives (3+ lanes, or 2 lanes and ...),
    # so adding them all would demand every alternative at once. Left out until q4 is settled.
    # TODO (q4): split each OR rule into one rule per alternative
    if row["ConditionThresholdAssociation"]:
        log_issue("or_rule", where)
        return
    for tid in extract_ids(row["ThresholdID"]):
        graph.add((rule, nemo("hasCondition"), V.threshold_iri(method, tid)))
    for cid in extract_ids(row["ClassificationConditionID"]):
        graph.add((rule, nemo("hasCondition"), V.condition_iri(method, cid)))


def check_sheet_consistency(metrics: list, conditions: list, thresholds: list, rules: list):
    """Conditions and thresholds without a known metric, rule IDs that do not match, and conflicting rules."""
    metric_names = {(r["EvaluationMethod"], r["EvaluationMetric"]) for r in metrics}
    for r in conditions:
        where = f"conditions r{r['row']}: {r['ConditionID']} {r['Condition']}"
        if not r["EvaluationMetric"]:
            log_issue("condition_without_metric", where)
        elif r["Condition"].split()[0] != r["EvaluationMetric"]:
            log_issue("condition_other_metric", f"{where} | metric column: {r['EvaluationMetric']}")
    for r in thresholds:
        if (r["EvaluationMethod"], r["EvaluationMetric"]) not in metric_names:
            log_issue("threshold_unknown_metric", f"thresholds r{r['row']}: {r['ThresholdID']} {r['EvaluationMetric']}")

    defined = {(r["EvaluationMethod"], r["ConditionID"].lower()): f"conditions r{r['row']}" for r in conditions} | \
              {(r["EvaluationMethod"], r["ThresholdID"].lower()): f"thresholds r{r['row']}" for r in thresholds}
    used, outcomes = set(), defaultdict(list)
    for r in rules:
        method, pre = r["EvaluationMethod"], extract_ids(r["Pre-condition"])
        tests = extract_ids(r["ThresholdID"]) + extract_ids(r["ClassificationConditionID"]) + \
                extract_ids(r["ConditionThresholdAssociation"])
        for i in pre + tests:
            used.add((method, i))
            if (method, i) not in defined:
                log_issue("undefined_id", f"rules r{r['row']}: {i}")
        outcomes[(method, r["EvaluationMetric"], frozenset(pre), frozenset(tests))].append(
            f"r{r['row']} {r['RuleID']} -> {r['ResultsIn']}")
    for key, where in defined.items():
        if key not in used:
            log_issue("unused_id", f"{where}: {key[1]}")
    for (_, metric, _, _), hits in outcomes.items():
        if len(hits) > 1:
            same_outcome = len({h.split("-> ")[1] for h in hits}) == 1
            log_issue("duplicate_rules" if same_outcome else "conflicting_rules", f"{metric}: " + ", ".join(hits))


# ============================================================================
# run
# ============================================================================
if __name__ == "__main__":
    workbook = openpyxl.load_workbook(SPREADSHEET, read_only=True)
    metrics, conditions, thresholds, rules = (read_sheet(workbook, s) for s in ("metrics", "conditions", "thresholds", "rules"))

    study_areas = {}  # one entry per paper
    for r in metrics:
        study_areas[r["EvaluationMethod"]] = study_areas.get(r["EvaluationMethod"]) or r["StudyArea"]
    for url, area in study_areas.items():
        add_method(url, area)
    for row in metrics:
        add_metric(row)
    for row in conditions:
        add_condition(row)
    for row in thresholds:
        add_threshold(row)
    for row in rules:
        add_rule(row)
    check_sheet_consistency(metrics, conditions, thresholds, rules)

    for prefix, namespace in V.BIND.items():
        dataset.bind(prefix, namespace)
    dataset.serialize(OUTPUT, format="nquads")

    print(f"read: {len(metrics)} metrics, {len(conditions)} conditions, {len(thresholds)} thresholds, {len(rules)} rules")
    print(f"wrote: {len(graph)} triples to {OUTPUT.name}, graph {V.LTS_GRAPH}\n")
    for kind, text in ISSUES.items():
        if where := issues.get(kind):
            print(f"{text} ({len(where)}):")
            for w in where[:5]:
                print(f"    {w}")
            if len(where) > 5:
                print(f"    ... {len(where) - 5} more")
