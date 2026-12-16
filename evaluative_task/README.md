# VeloNEMO evaluative task: Level of Traffic Stress methods as a knowledge graph

**Status: work in progress.**

This folder turns **Level of Traffic Stress (LTS)** methods into a knowledge graph, and extends the
[VeloNEMO](https://doi.org/10.1016/j.compenvurbsys.2024.102178) ontology accordingly to accomodate the queries. 

So far implemented LTS Methods: [San José (SJ)](https://doi.org/10.3141/2587-06) · [Conveyal (CV)](http://conveyal.com/blog/2015/12/15/bike-accessibility) · [Northeastern (NE)](https://bpb-us-e1.wpmucdn.com/sites.northeastern.edu/dist/e/618/files/2014/05/LTS-Tables-v2-June-1.pdf)

## Open questions

[open_questions.md](open_questions.md) lists what the spreadsheet does not settle yet: for example the
NE OR rules (q4), the SJ StreetWidth thresholds (q7) and whether some LTS metric names should map to
existing [VeloNEMO](https://doi.org/10.1016/j.compenvurbsys.2024.102178) classes (q19). Each question ends with **→ Fix in**, which says whether the answer goes
into the spreadsheet, the ontology or the code. In the code, these places are marked
`# TODO (qN)`.

## Contents & Workflow in order of use

`metrics-v4.xlsx`: The original spreadsheet. **Never edited.**

`metrics-v4-clean.xlsx`: The cleaned copy with only the LTS rows. **This is the input**: all fixes go here. 

`velonemo_lts.py`: Reads the ontology and gives the other scripts its classes, properties, IDs and LTS lookups, so nothing is invented on the fly 

`build_lts_graph.py`: Turns the clean spreadsheet into triples and writes `lts_graph.nq` and returns remaining inconsistencies

`lts_queries.ipynb`:  The notebook loads the graph together with the ontology and runs the example SPARQL queries.

The latest ontology version itself is one folder up: `../ontology/nemo_onto_4.rdf`.

## Setup

```bash
conda env create -f environment.yml      # creates the environment "velonemo_v2"
conda activate velonemo_v2
```

## Building the graph

From inside the `evaluative_task` folder, run:

```bash
python build_lts_graph.py
```

It reads `metrics-v4-clean.xlsx`, writes `lts_graph.nq` and prints the remaining inconsistencies.

Optional:
- `python velonemo_lts.py` prints the ontology structure: class tree, individuals, properties, LTS lookups and example IDs.
- Open `lts_queries.ipynb` and run the example queries to test the graph.

> **Note:** whenever the spreadsheet, the ontology or `velonemo_lts.py` changes, rerun `build_lts_graph.py` to rebuild the graph.

## The data model (WIP)

![LTS model](lts_model.png)

## Contributors

- **Ayda Grisiute**, Institute of Cartography and Geoinformation, ETH Zurich
- **Hager Ali Mohamed Abdelwahid**, Institute for Geoinformatics, University of Münster

## Citation

TBD: the upcoming paper describing this work.

## License

MIT, see [LICENSE](../LICENSE). 
