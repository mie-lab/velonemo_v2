# Open questions on metrics-v4-clean.xlsx

What the spreadsheet does not settle yet. Rows (r…) are rows of **metrics-v4-clean.xlsx**; the sheet is always named.
Each question ends with **→ Fix in**: where the answer goes (the spreadsheet, the ontology, or a `# TODO (qN)` in the code).
After a fix, rerun `build_lts_graph.py`.

Methods: [San José (SJ)](https://doi.org/10.3141/2587-06) · [Conveyal (CV)](http://conveyal.com/blog/2015/12/15/bike-accessibility) · [Northeastern (NE)](https://bpb-us-e1.wpmucdn.com/sites.northeastern.edu/dist/e/618/files/2014/05/LTS-Tables-v2-June-1.pdf)

# Part 1: checking the data against the papers

## Rules

1. **SJ mixed-traffic rows do not match the table** — rules sheet, r11–r19
   - Problem: the same speed and lane count give different levels. r11 and r17 are both ≤ 25 mph and 1 lane,
     but give LTS 4 and LTS 2. r14 lists `threshold-02-03` twice and has no lane threshold.
   - Question: what should these rows be?
   - Proposal: r11–r13 use lanes `threshold-03-06`, r14–r16 `threshold-03-02`, r17–r19 `threshold-03-01`;
     within each block the speeds are `02-03`, `02-04`, `02-06`.
   - → Fix in: `metrics-v4-clean.xlsx`, rules sheet

2. **SJ mixed-traffic pre-condition** — rules sheet, r11–r22
   - Problem: these rules use `condition-05` (bike lane), but the Canva sketch of the mixed-traffic table uses `condition-06` (mixed traffic).
   - Question: should it be `condition-06`?
   - → Fix in: `metrics-v4-clean.xlsx`, rules sheet

3. **NE pre-condition marked "- revise"** — rules sheet, r56–r160
   - Problem: the cell reads `condition-02 AND (condition-01 AND condition-10) AND condition-08 - revise`.
     With AND everywhere, a street would have to be mixed traffic and a bike lane at the same time.
   - Question: is it "mixed traffic, OR bike lane with frequent blockage"? And what does `condition-08` add?
   - → Fix in: `metrics-v4-clean.xlsx`, rules sheet · TODO in `build_lts_graph.py`, `add_rule`

4. **NE rules with OR** — rules sheet, r112–r139
   - Problem: `ThresholdID` lists both `threshold-03-03` and `threshold-03-02`, and the
     `ConditionThresholdAssociation` column combines them with OR. In the graph a rule holds only when all its
     conditions hold, so one rule cannot say OR. For now these 28 rules are in the graph without conditions.
   - Questions: is the `ConditionThresholdAssociation` column the actual rule?
     Does the trailing `AND threshold-04-xx AND threshold-02-xx` apply to every alternative?
   - Proposal: split each OR rule into one rule per alternative (e.g. rule-057a, b, c), each with the same
     speed and traffic thresholds and the same outcome.
   - → Fix in: `metrics-v4-clean.xlsx`, rules sheet · TODO in `build_lts_graph.py`, `add_rule`

5. **CV car allowance looks reversed** — rules sheet, r45–r55
   - Problem: `car-allowance = "yes"` gives LTS 1, and every other rule requires `"no"`. In Conveyal it is the
     other way round: no cars → LTS 1.
   - Question: should conditions 01 and 02 be swapped?
   - → Fix in: `metrics-v4-clean.xlsx`, conditions sheet

## Thresholds

6. **SJ ReachFromCurb 01-03 and 01-05 look swapped** — thresholds sheet, r4 and r6
   - Problem: the sheet has 01-03 = ≤ 13.5 ft and 01-05 = ≥ 15 ft, so the LTS 1 rule uses ≤ 13.5 ft.
     The Canva sketch of the bike-lane table has 01-03 = ≥ 15 ft → LTS 1, which fits "more reach, less stress".
   - Question: should the two values be swapped?
   - → Fix in: `metrics-v4-clean.xlsx`, thresholds sheet

7. **SJ StreetWidth or NumberOfLanes?** — thresholds sheet, r16–r24; metrics sheet, r4
   - Problem: the thresholds test `StreetWidth` with unit lanes, but there is no StreetWidth metric.
     The SJ metric is `NumberOfLanes`, with unit feet and the comment "refers street width".
   - Question: which is it?
     - a lane count: the thresholds move to `NumberOfLanes`, unit lanes; or
     - a street width: a separate `StreetWidth` metric in metres or feet, and the threshold values must be widths, not lane counts.
   - → Fix in: `metrics-v4-clean.xlsx`, thresholds and metrics sheets · TODO in `build_lts_graph.py`, `add_threshold`

8. **NE "sum of bike lane and parking lane width"** — thresholds sheet, r37, r38, r40
   - Problem: these thresholds are under `BikeLaneWidth`, but their comment matches the SJ definition of `ReachFromCurb`.
   - Question: move them to `ReachFromCurb` (and add that metric for NE)?
   - → Fix in: `metrics-v4-clean.xlsx`, thresholds and metrics sheets

9. **NE threshold-02-07 = 50** — thresholds sheet, r47
   - Problem: with 50, the ranges 02-07 (50) and 02-08 (≥ 50) overlap, and 45 mph falls in no range.
     A duplicate of this block in v4 (row 48, dropped in the clean copy) says 45.
   - Question: should it be 45?
   - → Fix in: `metrics-v4-clean.xlsx`, thresholds sheet

10. **NE threshold-02-01** — thresholds sheet, r41
    - Problem: the sheet says `≤ 20`; the dropped duplicate in v4 (row 42) says `< 20`.
    - Question: which one is right?
    - → Fix in: `metrics-v4-clean.xlsx`, thresholds sheet

## Conditions

11. **SJ conditions 04–06 have the wrong metric** — conditions sheet, r5–r7
    - Problem: they test `RoadSectionType` (a metric of its own, metrics sheet r7), but their metric column says `RoadSectionLTSMetric`.
    - Question: should the metric column say `RoadSectionType`? The condition then tests the road section type,
      and the rules already link it to the RoadSectionLTSMetric table.
    - → Fix in: `metrics-v4-clean.xlsx`, conditions sheet · TODO in `build_lts_graph.py`, `add_condition`

12. **SJ conditions 18–20 test `PocketLaneConfiguration`** — conditions sheet, r19–r21
    - Problem: their metric column says `SingleRightTurnLaneConfiguration`, and the metric `PocketBikeLaneConfiguration`
      (metrics sheet r19) is never used.
    - Question: are PocketLaneConfiguration and PocketBikeLaneConfiguration the same? If so, should these conditions test PocketBikeLaneConfiguration?
    - → Fix in: `metrics-v4-clean.xlsx`, conditions sheet · TODO in `build_lts_graph.py`, `add_condition`

13. **CV car allowance has no metric** — conditions sheet, r22–r23
    - Problem: the conditions test car allowance, but there is no such metric, so in the graph they test nothing.
    - Question: add a metric (e.g. `CarAllowance`) to the metrics sheet?
    - → Fix in: `metrics-v4-clean.xlsx`, metrics and conditions sheets, and a new class in `ontology/nemo_onto_4.rdf` · TODO in `build_lts_graph.py`, `add_condition`

14. **SJ condition-11 `BikeLaneBlockage = "na"`** — conditions sheet, r12
    - Question: does "na" mean "unknown" or "does not matter"?
    - → Fix in: `metrics-v4-clean.xlsx`, conditions sheet

## Metrics

15. **MetricType empty** — metrics sheet: r2 (was "?"), r4, r5, r6, r12, r15, r17–r19, all CV rows (r20–r24), NE r25–r30, r32, r34, r35.
    - → Fix in: `metrics-v4-clean.xlsx`, metrics sheet

16. **EvaluationCriterion empty** — metrics sheet: r17–r19, all CV rows and all NE rows.
    - Question: is it `LevelOfTrafficStress` everywhere?
    - → Fix in: `metrics-v4-clean.xlsx`, metrics sheet

17. **Unit empty** — metrics sheet
    - Problem: `AverageDailyTraffic` (r10, r32) has no unit, but its thresholds use vehicles per day.
      `NumberOfLanes` in CV and NE (r22, r27) has no unit, but its thresholds use lanes.
    - → Fix in: `metrics-v4-clean.xlsx`, metrics sheet

18. **CV study area** — metrics sheet, r20
    - Problem: the v4 note "Washinhtion - still thinking" was removed.
    - Question: what is the study area?
    - → Fix in: `metrics-v4-clean.xlsx`, metrics sheet

# Part 2: modelling decisions

19. **Rename LTS metrics to existing VeloNEMO classes?**
    - Problem: five LTS metrics are now classes under the papers' own names, but VeloNEMO may already have the same concept:

      | Sheet name | Existing VeloNEMO class | Why it might be the same |
      |---|---|---|
      | NumberOfLanes (metrics sheet: SJ r4, CV r22, NE r27) | `CarLaneCount` | defined as "number of lanes (per direction)" |
      | AverageDailyTraffic (SJ r10, NE r32) | `TrafficVolume` (as a subclass) | ADT is one specific measure of traffic volume |
      | LaneFactor (SJ r8, NE r30) | `SideParkingPresence` | both mean "on-street parking alongside" |
      | FunctionalClass (CV r20) | `RoadType` | road hierarchy (local, arterial, …) |
      | RoadSectionType (SJ r7, NE r29) | `BikeLaneType` | type of cycling infrastructure: mixed traffic, bike lane, separated |

    - Question: should they use the existing class? Nothing is lost: each paper's metric keeps its own name as its
      label, only the class is shared. Where the paper's metric is narrower, it can become a subclass instead.
    - Note: `SpeedLimit`, `BikeLaneWidth` and `BikeLanePresence` already existed and are used as they are.
      StreetWidth (q7) and CarAllowance (q13) wait on those questions.
    - → Fix in: TODO in `velonemo_lts.py`, `CLASS_MAP` (and `ontology/nemo_onto_4.rdf` if a class is merged)

20. **"no effect" and "unknown LTS": one outcome or two?**
    - Problem: the ontology has two outcomes, `NoEffect` and `UnknownLevel`:
      - `no effect` (rules sheet r27, SJ intersection): the right-turn lane adds no stress, so the level comes from the other parts.
      - `unknown LTS` (rules sheet r46, CV service road with cars allowed): the method cannot assign a level.
    - Question: keep them apart ("level decided elsewhere" vs "no level at all"), or merge them into one ("this rule assigns no level")?
    - → Fix in: TODO in `velonemo_lts.py`, `OUTCOMES` (and `ontology/nemo_onto_4.rdf` if they become one)

21. **Shared conditions across papers?**
    - Problem: each paper numbers its conditions from condition-01, so for now every condition belongs to one paper.
      But 7 conditions are word for word the same in San José and Northeastern (conditions sheet):

      | Condition | San José | Northeastern |
      |---|---|---|
      | `RoadSectionType = "mixed traffic"` | r7 (condition-06) | r32 (condition-02) |
      | `LaneFactor = "yes"` / `"no"` | r8, r9 (07, 08) | r33, r34 (03, 04) |
      | `BikeLaneBlockage = "rare"` / `"frequent"` | r10, r11 (09, 10) | r39, r40 (09, 10) |
      | `CenterlinePresence = "yes"` / `"no"` | r15, r16 (14, 15) | r35, r36 (05, 06) |

    - Question: one shared condition for both papers (so a query finds where they agree), or separate per paper
      (each paper may define e.g. "frequent" differently)?
    - → Fix in: TODO in `build_lts_graph.py`, `add_condition` (and `condition_iri` in `velonemo_lts.py`)

22. **Parts of the LTS metrics** — metrics sheet, `Parts` column
    - Problem: the column is empty, but each LTS metric is built from the metrics its rules test. From the rules:
      - SJ BikeLane: BikeLaneBlockage, LaneFactor, MedianPresence, ReachFromCurb, SpeedLimit, StreetWidth
      - SJ MixedTraffic: AverageDailyTraffic, CenterlinePresence, SpeedLimit, StreetWidth
      - SJ Intersection: SingleRightTurnLaneConfiguration, SingleRightTurnLaneLength, SpeedLimit
      - SJ Crossing: MedianPresence, SpeedLimit, StreetWidth
      - SJ RoadSection: RoadSectionType (once q11 is settled)
      - CV Road: BikeLanePresence, CarAllowance, FunctionalClass, NumberOfLanes, SpeedLimit
      - NE BikeLane: BikeLaneWidth, NumberOfLanes, SpeedLimit, StreetDirection
      - NE MixedTraffic: AverageDailyTraffic, CenterlinePresence, NumberOfLanes, SpeedLimit, StreetDirection
    - Question: fill these into the `Parts` column? The graph then links each LTS metric to its parts.
    - → Fix in: `metrics-v4-clean.xlsx`, metrics sheet, `Parts` column · TODO in `build_lts_graph.py`, `add_metric`

## Defined but never used (FYI)

IDs that exist in the conditions or thresholds sheet but that no rule uses:

- SJ: condition-06, threshold-02-01, 02-08, 03-04, 03-05, 05-05
- CV: threshold-02-02
- NE: condition-03, threshold-01-06, 03-05, 03-09, 04-07
