"""
Reads the VeloNEMO ontology (ontology/nemo_onto_4.rdf) and makes its contents available in Python:
the classes and how they are nested, the individuals, the properties, and the lookups needed to turn
the LTS spreadsheet (metrics-v4-clean.xlsx) into triples.

Nothing is typed by hand: if a name is not in the ontology, nemo() stops with an error.
Run `python velonemo_lts.py` to print everything.

Authors: Ayda Grisiute, Hager Ali Mohamed Abdelwahid · License: MIT (see ../LICENSE)
"""
import re
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ONTOLOGY_PATH = Path(__file__).resolve().parents[1] / "ontology" / "nemo_onto_4.rdf"
ontology_graph = Graph().parse(ONTOLOGY_PATH)

# namespaces
_ONTOLOGY_IRI = str(next(ontology_graph.subjects(RDF.type, OWL.Ontology)))
NEMO = Namespace(_ONTOLOGY_IRI + "#")                                                  # our terms
DATA = Namespace(_ONTOLOGY_IRI + "/metrics/")                                          # our data
OM = Namespace("http://www.ontology-of-units-of-measure.org/resource/om-2/")           # units
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")                               # labels
GCI = Namespace("http://ontology.eil.utoronto.ca/GCI/Foundation/GCI-Foundation.owl#")  # count units
BIND = {"nemo": NEMO, "data": DATA, "om": OM, "skos": SKOS, "gci": GCI}

# named graphs: the LTS data goes in one, the ontology is loaded into the other
LTS_GRAPH = URIRef(_ONTOLOGY_IRI + "/lts")
ONTOLOGY_GRAPH = URIRef(_ONTOLOGY_IRI + "/ontology")


# ============================================================================
# functions
# ============================================================================
def local_name(iri) -> str:
    """Last part of an address: .../nemo#SpeedLimit -> SpeedLimit."""
    return str(iri).split("#")[-1].split("/")[-1]


def nemo(name: str) -> URIRef:
    """Full address of one of our terms; error if the ontology does not have it."""
    if name not in NEMO_TERMS:
        raise KeyError(f"nemo:{name} is not in {ONTOLOGY_PATH.name}")
    return NEMO[name]


def get_subclasses(parent: str, depth: int | None = 1) -> list[str]:
    """Classes under `parent`: one level by default, `depth` levels, or all with depth=None."""
    children = sorted({local_name(c) for c in ontology_graph.subjects(RDFS.subClassOf, CLASSES[parent])})
    if depth == 1:
        return children
    below = [c for child in children for c in get_subclasses(child, None if depth is None else depth - 1)]
    return sorted(set(children + below))


def _tree(cls: str) -> dict:
    """Classes under `cls` as nested dictionaries."""
    return {child: _tree(child) for child in get_subclasses(cls)}


def metric_class(name: str) -> URIRef:
    """Ontology class for a metric name from the spreadsheet."""
    return nemo(CLASS_MAP.get(name, name))


def method_iri(url: str) -> URIRef:
    """Address of an evaluation method: the paper's DOI or URL."""
    url = str(url).strip()
    return URIRef(url if url.startswith("http") else f"https://doi.org/{url}")


def method_key(url: str) -> str:
    """Short form of a paper's DOI or URL, e.g. '10.3141_2587-06'."""
    s = re.sub(r"^https?://(dx\.)?(doi\.org/)?", "", str(url).strip())
    return re.sub(r"[^A-Za-z0-9.-]+", "_", s).strip("_")


# Unique IDs for the spreadsheet rows when they become triples.
# The paper is part of the ID, because each paper has its own "condition-01".
def _iri(kind: str, method: str, local: str) -> URIRef:
    return DATA[f"{kind}/{method_key(method)}/{re.sub(r'[^A-Za-z0-9.-]+', '_', str(local).strip())}"]


def metric_iri(method, name):
    return _iri("metric", method, name)

def criterion_iri(method, name):
    return _iri("criterion", method, name)

def condition_iri(method, cid):
    return _iri("condition", method, cid.lower())

def threshold_iri(method, tid):
    return _iri("threshold", method, tid.lower())

def rule_iri(method, rid):
    return _iri("rule", method, rid.lower())

def adjustment_iri(method, cid):
    return _iri("adjustment", method, cid.lower())

def measure_iri(method, owner):  # a number with its unit, e.g. owner "threshold-02-03-upper"
    return _iri("measure", method, owner.lower())

def study_area_iri(name):
    return DATA[f"studyarea/{re.sub(r'[^A-Za-z0-9.-]+', '_', name.strip()).lower()}"]


# ============================================================================
# read from the ontology
# ============================================================================
# every name in our namespace: classes, properties and individuals
NEMO_TERMS = sorted({local_name(s) for s in ontology_graph.subjects() if str(s).startswith(str(NEMO))})

# classes only, including the ones reused from other ontologies (e.g. Unit from OM)
CLASSES = {local_name(c): c for c in sorted(ontology_graph.subjects(RDF.type, OWL.Class), key=local_name)}

# class nesting: {"EvaluationMetric": {"CompositeMetric": {...}}}
TOP_LEVEL_CLASSES = [c for c, iri in CLASSES.items()
                     if not any(p in CLASSES.values() for p in ontology_graph.objects(iri, RDFS.subClassOf))]
CLASS_TREE = {c: _tree(c) for c in TOP_LEVEL_CLASSES}

# individuals per class: {"MeasurementScale": ["interval", "nominal", "ordinal", "ratio"]}
INSTANCES = {}
for _ind in ontology_graph.subjects(RDF.type, OWL.NamedIndividual):
    for _cls in ontology_graph.objects(_ind, RDF.type):
        if local_name(_cls) in CLASSES:
            INSTANCES.setdefault(local_name(_cls), []).append(local_name(_ind))
INSTANCES = {c: sorted(i) for c, i in sorted(INSTANCES.items())}

# properties that link two things, and properties that hold a value
OBJECT_PROPERTIES = {local_name(p): p for p in sorted(ontology_graph.subjects(RDF.type, OWL.ObjectProperty), key=local_name)}
DATA_PROPERTIES = {local_name(p): p for p in sorted(ontology_graph.subjects(RDF.type, OWL.DatatypeProperty), key=local_name)}

# ============================================================================
# LTS
# ============================================================================
LTS_METRICS = [m for m in get_subclasses("CompositeMetric") if m.endswith("LTSMetric")]

# LTS outcome when a rule is applied
# TODO (q20): decide if "no effect" and "unknown LTS" stay two outcomes or become one
OUTCOMES = {
    "lts 1": nemo("LTS1"), "lts 2": nemo("LTS2"), "lts 3": nemo("LTS3"), "lts 4": nemo("LTS4"),
    "no effect": nemo("NoEffect"),
    "unknown lts": nemo("UnknownLevel"),
}

# LTS units mapped to OM (OM has no lane or vehicles per day, so those two are our own)
UNITS = {
    "feet": OM["foot-International"],
    "mph": OM["mile-StatutePerHour"],
    "lanes": nemo("lane"),
    "vehicles per day": nemo("vehiclePerDay"),
}

# Spreadsheet names that should use an existing class with another name.
# TODO (q19): fill in if the five LTS names are renamed or merged, e.g. "NumberOfLanes": "CarLaneCount"
CLASS_MAP: dict[str, str] = {}


if __name__ == "__main__":
    print(f"ONTOLOGY: {ONTOLOGY_PATH.name}  ({len(ontology_graph)} triples, {len(CLASSES)} classes)")
    print(f"NAMESPACE: {NEMO}\n")

    def show(tree, depth=0):
        for cls, below in tree.items():
            print("    " * depth + cls + (f"  ({len(get_subclasses(cls, None))} below)" if below else ""))
            show(below, depth + 1)

    print("CLASS_TREE:")
    show(CLASS_TREE)

    print("\nINSTANCES:")
    for c, inds in INSTANCES.items():
        print(f"    {c}: {', '.join(inds)}")

    for name, props in (("OBJECT_PROPERTIES", OBJECT_PROPERTIES), ("DATA_PROPERTIES", DATA_PROPERTIES)):
        print(f"\n{name} ({len(props)}):  property: domain -> range")
        for p, iri in props.items():
            d = "|".join(local_name(x) for x in ontology_graph.objects(iri, RDFS.domain)) or "?"
            r = "|".join(local_name(x) for x in ontology_graph.objects(iri, RDFS.range)) or "?"
            print(f"    {p:24} {d} -> {r}")

    # exmaple of printing LTS metrics and their outcomes
    print(f"\nLTS_METRICS ({len(LTS_METRICS)}):", LTS_METRICS)
    print("OUTCOMES:", {k: local_name(v) for k, v in OUTCOMES.items()})
    print("UNITS:", {k: local_name(v) for k, v in UNITS.items()})
    print("CLASS_MAP:", CLASS_MAP or "(empty, open question 19)")
    sj = "https://doi.org/10.3141/2587-06"
    print("\nEXAMPLE IDS:")
    for label, iri in (("method", method_iri(sj)),
                       ("metric", metric_iri(sj, "SpeedLimit")),
                       ("criterion", criterion_iri(sj, "LevelOfTrafficStress")),
                       ("condition", condition_iri(sj, "condition-01")),
                       ("threshold", threshold_iri(sj, "threshold-02-01")),
                       ("rule", rule_iri(sj, "rule-001")),
                       ("study area", study_area_iri("San Jose"))):
        print(f"    {label:11} {iri}")
