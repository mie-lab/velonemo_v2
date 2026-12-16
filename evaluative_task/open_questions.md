# Open questions on metrics-v4-clean.xlsx

Rows point to **metrics-v4-clean.xlsx** (v4 row in brackets). These cells were left as in v4.
Each question ends with **→ Fix in**: where the answer goes, in the spreadsheet, the ontology, or a TODO in the code.
After a fix, rerun `build_lts_graph.py`.

Methods: **SJ** = 10.3141/2587-06 (San José) · **CV** = Conveyal blog · **NE** = Northeastern LTS-Tables-v2.

## Rules

1. **SJ mixed-traffic table looks wrongly flattened** — rules r11–r19 (v4 12–20).
   The same speed and lane pair gives different levels: r11 and r17 are both ≤ 25 mph and 1 lane, giving LTS 4 and LTS 2.
   r14 (v4 15) lists `threshold-02-03` twice and has no lane threshold.
   Likely fix: r11–r13 use lanes `threshold-03-06`, r14–r16 use `threshold-03-02` and r17–r19 use `threshold-03-01`, with speed 02-03 / 02-04 / 02-06 within each block.
   → Fix in: `metrics-v4-clean.xlsx`, rules sheet
2. **SJ mixed-traffic pre-condition** — rules r11–r22 (v4 12–23) use `condition-05` (bike lane).
   The sketch (screenshot 091018) uses `condition-06` (mixed traffic). Should it be 06?
   → Fix in: `metrics-v4-clean.xlsx`, rules sheet
3. **NE "- revise" pre-condition** — rules r56–r160 (v4 59–163):
   `condition-02 AND (condition-01 AND condition-10) AND condition-08 - revise`.
   Is this "mixed traffic, OR bike lane with frequent blockage" (i.e. OR, not AND)? What is `condition-08` doing there?
   → Fix in: `metrics-v4-clean.xlsx`, rules sheet · TODO in `build_lts_graph.py`, `add_rule`
4. **NE OR logic** — rules r112–r139 (v4 115–142).
   `ThresholdID` lists both `threshold-03-03` and `threshold-03-02`, while `ConditionThresholdAssociation` gives the logic with OR.
   Is the association column the rule? Does the trailing `AND threshold-04-xx AND threshold-02-xx` apply to all three alternatives?
   In the graph a rule holds only when all its conditions hold, so OR cannot be written in one rule.
   Proposed fix: split each OR rule into one rule per alternative (e.g. rule-057a, b, c), each with the same
   speed and traffic thresholds and the same outcome. Until then these 28 rules are in the graph without conditions.
   → Fix in: `metrics-v4-clean.xlsx`, rules sheet · TODO in `build_lts_graph.py`, `add_rule`
5. **CV car allowance looks reversed** — rules r45–r55 (v4 47–57).
   `car-allowance = "yes"` gives LTS 1, and every other rule requires `"no"`. Conveyal's logic is the opposite (no cars → LTS 1). Swap conditions 01 and 02?
   → Fix in: `metrics-v4-clean.xlsx`, conditions sheet

## Thresholds

6. **SJ ReachFromCurb 01-03 / 01-05 look swapped** — thresholds r4 and r6.
   The sheet has 01-03 = ≤ 13.5 ft and 01-05 = ≥ 15 ft, so the LTS 1 rule uses ≤ 13.5 ft.
   The sketch (091004) has 01-03 = ≥ 15 ft → LTS 1, which fits "more reach, less stress".
   → Fix in: `metrics-v4-clean.xlsx`, thresholds sheet
7. **SJ StreetWidth vs NumberOfLanes** — thresholds r16–r24 test `StreetWidth`, with unit lanes and RefersTo "Number of Lanes".
   There is no StreetWidth metric. The SJ metric is `NumberOfLanes` (metrics r4), but with unit **feet** and the comment "refers street width".
   Which is it: a lane count (NumberOfLanes, unit lanes; the thresholds move to NumberOfLanes),
   or a street width (a separate StreetWidth metric, unit metres or feet; then the threshold values must be widths, not lane counts)?
   → Fix in: `metrics-v4-clean.xlsx`, thresholds and metrics sheets · TODO in `build_lts_graph.py`, `add_threshold`
8. **NE "sum of bike lane and parking lane width"** — thresholds r37, r38, r40 (v4 67, 68, 70) are filed under `BikeLaneWidth`.
   Their comment matches the SJ definition of `ReachFromCurb`. Move them to ReachFromCurb (and add that metric for NE)?
   → Fix in: `metrics-v4-clean.xlsx`, thresholds and metrics sheets
9. **NE threshold-02-07 = 50** — thresholds r47 (v4 77).
   The duplicate block (v4 48, dropped) says 45. With 50, the bins 02-07 (50) and 02-08 (≥ 50) overlap and 45 mph has no bin.
    → Fix in: `metrics-v4-clean.xlsx`, thresholds sheet
10. **NE threshold-02-01** — thresholds r41 (v4 71) says `≤ 20`; the dropped duplicate (v4 42) says `< 20`. Which?
    → Fix in: `metrics-v4-clean.xlsx`, thresholds sheet

## Conditions

11. **SJ conditions 04–06 are filed under `RoadSectionLTSMetric`** — conditions r5–r7.
    They test RoadSectionType, which is a metric of its own (metrics r7). Possible reading: the condition tests the
    value of RoadSectionType and selects the RoadSectionLTSMetric table it applies to. Then the condition's metric
    should be RoadSectionType; the table is already linked through the rules. Is that right?
    → Fix in: `metrics-v4-clean.xlsx`, conditions sheet · TODO in `build_lts_graph.py`, `add_condition`
12. **SJ conditions 18–20 test `PocketLaneConfiguration`** — conditions r19–r21.
    They are filed under SingleRightTurnLaneConfiguration, while the metric `PocketBikeLaneConfiguration` (metrics r19) is unused.
    Are PocketLaneConfiguration and PocketBikeLaneConfiguration the same thing? If so, should the conditions test PocketBikeLaneConfiguration?
    → Fix in: `metrics-v4-clean.xlsx`, conditions sheet · TODO in `build_lts_graph.py`, `add_condition`
13. **CV car-allowance has no metric** — conditions r22–r23. Add a metric (e.g. `CarAllowance`) to the metrics sheet?
    → Fix in: `metrics-v4-clean.xlsx`, metrics and conditions sheets, and a new class in `ontology/nemo_onto_4.rdf` · TODO in `build_lts_graph.py`, `add_condition`
14. **SJ condition-11 `BikeLaneBlockage = "na"`** — conditions r12. Does it mean "unknown" or "does not matter"?
    → Fix in: `metrics-v4-clean.xlsx`, conditions sheet

## Metrics

15. **MetricType empty**: r2 (was "?"), r4, r5, r6, r12, r15, r17–r19, all CV rows (r20–r24), and NE r25–r30, r32, r34, r35.
    → Fix in: `metrics-v4-clean.xlsx`, metrics sheet
16. **EvaluationCriterion empty**: r17–r19, all CV rows and all NE rows. Is it `LevelOfTrafficStress` everywhere?
    → Fix in: `metrics-v4-clean.xlsx`, metrics sheet
17. **Unit empty for AverageDailyTraffic**: r10 and r32. Its thresholds use vehicles per day.
    The unit is also empty for NumberOfLanes in CV and NE (r22, r27), whose thresholds use lanes.
    → Fix in: `metrics-v4-clean.xlsx`, metrics sheet
18. **CV study area** (r20): the v4 note "Washinhtion - still thinking" was removed. What is the study area?
    → Fix in: `metrics-v4-clean.xlsx`, metrics sheet

## Reuse of existing VeloNEMO classes (for Ayda)

One class can carry many names. The class is the shared concept; each paper's metric
*instance* keeps the paper's own name as its label (the v1 pattern: one instance per paper and metric).
So mapping NumberOfLanes to `CarLaneCount` loses nothing: the San José instance is still labelled
"NumberOfLanes". The sheet keeps the paper names; the mapping lives in the code.
The alternative, a second class declared `owl:equivalentClass`, would make two names for one concept.
A subclass fits where the paper's metric is narrower than the v1 one.

19. These five are now classes in the ontology under the papers' own names (NumberOfLanes, AverageDailyTraffic,
    LaneFactor, FunctionalClass, RoadSectionType). Should they be renamed to, or merged with, the existing v1 class?

    | Sheet name | Existing v1 class | Why it might be the same |
    |---|---|---|
    | NumberOfLanes (SJ r4, CV r22, NE r27) | `CarLaneCount` | v1 defines it as "number of lanes (per direction)" |
    | AverageDailyTraffic (SJ r10, NE r32) | `TrafficVolume` (as a subclass) | ADT is one specific measure of traffic volume; v1 TrafficVolume rows use other units (pcu/h/m²) |
    | LaneFactor (SJ r8, NE r30) | `SideParkingPresence` | both mean "on-street parking alongside" |
    | FunctionalClass (CV r20) | `RoadType` | v1 uses RoadType for road hierarchy (local, arterial, …) |
    | RoadSectionType (SJ r7, NE r29) | `BikeLaneType` | v1 BikeLaneType = "type of cycling infrastructure", incl. mixed traffic, bike lane, separated |

    `SpeedLimit`, `BikeLaneWidth` and `BikeLanePresence` already exist in the ontology and are used as they are.
    StreetWidth (question 7) and CarAllowance (question 13) wait on those answers.
    → Fix in: TODO in `velonemo_lts.py`, `CLASS_MAP` (and `ontology/nemo_onto_4.rdf` if a class is merged)

20. **"no effect" vs "unknown LTS"** — the ontology currently has two separate outcomes, `NoEffect` and `UnknownLevel`.
    - `no effect`: rules r27 (SJ intersection: right-turn lane without pocket bike lane, ≤ 75 ft, ≤ 25 mph).
      Read as: the right-turn lane adds no stress, so the approach keeps the level from its other components.
    - `unknown LTS`: rules r46 (CV: cars allowed, service road). Read as: the method cannot assign a level.

    These look different: one is "level decided elsewhere", the other "no level at all". Should they stay two outcomes?
    Or are they essentially the same ("this rule assigns no level") and should become one?
    → Fix in: TODO in `velonemo_lts.py`, `OUTCOMES` (and `ontology/nemo_onto_4.rdf` if they become one)

21. **Are conditions shared across papers?** Each paper numbers its conditions from condition-01, so
    for now every condition belongs to one paper (its ID includes the paper). But 7 conditions are
    word-for-word the same in San José and Northeastern:

    | Condition | San José | Northeastern |
    |---|---|---|
    | `RoadSectionType = "mixed traffic"` | r7 (condition-06) | r32 (condition-02) |
    | `LaneFactor = "yes"` / `"no"` | r8, r9 (07, 08) | r33, r34 (03, 04) |
    | `BikeLaneBlockage = "rare"` / `"frequent"` | r10, r11 (09, 10) | r39, r40 (09, 10) |
    | `CenterlinePresence = "yes"` / `"no"` | r15, r16 (14, 15) | r35, r36 (05, 06) |

    Should these be one shared condition used by both papers (so a query finds where papers agree),
    or stay separate per paper (each paper may define e.g. "frequent" differently)?
    → Fix in: TODO in `build_lts_graph.py`, `add_condition` (and `condition_iri` in `velonemo_lts.py`)

22. **Parts of the LTS table metrics** — the `Parts` column is empty, but each table metric is built from the
    metrics its rules test. Derived from the rules:
    - SJ BikeLane: BikeLaneBlockage, LaneFactor, MedianPresence, ReachFromCurb, SpeedLimit, StreetWidth
    - SJ MixedTraffic: AverageDailyTraffic, CenterlinePresence, SpeedLimit, StreetWidth
    - SJ Intersection: SingleRightTurnLaneConfiguration, SingleRightTurnLaneLength, SpeedLimit
    - SJ Crossing: MedianPresence, SpeedLimit, StreetWidth
    - SJ RoadSection: RoadSectionType (once question 11 is settled)
    - CV Road: BikeLanePresence, CarAllowance, FunctionalClass, NumberOfLanes, SpeedLimit
    - NE BikeLane: BikeLaneWidth, NumberOfLanes, SpeedLimit, StreetDirection
    - NE MixedTraffic: AverageDailyTraffic, CenterlinePresence, NumberOfLanes, SpeedLimit, StreetDirection
    Should these be filled into the `Parts` column (the graph then says `composedOf`)?
    → Fix in: `metrics-v4-clean.xlsx`, metrics sheet, `Parts` column · TODO in `build_lts_graph.py`, `add_metric`

## Defined but never used (FYI)

- SJ: condition-06, threshold-02-01, 02-08, 03-04, 03-05, 05-05
- CV: threshold-02-02
- NE: condition-03, threshold-01-06, 03-05, 03-09, 04-07
