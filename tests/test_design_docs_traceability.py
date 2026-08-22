"""M2 design-doc traceability — guards the closed-library invariant.

The M2 deliverables (`docs/design/`) are markdown, but two of their
properties are mechanically checkable and both matter beyond M2:

  * every constraint-matrix row maps to a library template or to an
    explicitly recorded non-goal, and every mapped template actually exists
    (the plan's Phase 3 acceptance criterion), and
  * no library template is orphaned or speculative.

Keeping this in the test suite rather than in `implementations/` is
deliberate: the library is CLOSED (`rules/shared.md` §Product doctrine), so a
template appearing or vanishing without a corresponding matrix row is exactly
the drift that needs to fail loudly. M3 extends MAPPING as templates are
implemented.
"""

import re
from pathlib import Path

import pytest

DESIGN = Path(__file__).resolve().parents[1] / "docs" / "design"

# Constraint-matrix row -> library template id, or NONGOAL.
# Transcribed from docs/design/constraint-matrix.md.
MAPPING = {
    "H1": "T1", "H2": "T2", "H3": "T2", "H4": "T3", "H5": "T4",
    "H6": "T5", "H7": "T6", "H8": "T7", "H9": "T7", "H10": "T8",
    "H11": "T9", "H12": "T9", "H13": "T10", "H14": "T9", "H15": "T9",
    "H16": "T11", "H17": "T6", "H18": "T12", "H19": "T13", "H20": "T14",
    "H21": "T14", "H22": "T15", "H23": "T16", "H24": "T17", "H25": "T18",
    "H26": "T12",
    "S1": "T1", "S2": "T19", "S3": "T20", "S4": "T21", "S5": "T7",
    "S6": "T24", "S7": "T23", "S8": "T25", "S9": "T22",
    "S10": "NONGOAL", "S11": "NONGOAL",
}

EXPECTED_ROWS = [f"H{i}" for i in range(1, 27)] + [f"S{i}" for i in range(1, 12)]
ANCHORS = ["dispatch", "clinic", "tutoring"]


def _read(name: str) -> str:
    return (DESIGN / name).read_text()


@pytest.fixture(scope="module")
def matrix() -> str:
    return _read("constraint-matrix.md")


@pytest.fixture(scope="module")
def library() -> str:
    return _read("schema-and-library-v0.md")


def _library_templates(library: str) -> set[str]:
    return set(re.findall(r"^### (T\d+) `", library, re.M))


@pytest.mark.parametrize("row", EXPECTED_ROWS)
def test_every_matrix_row_is_present_and_mapped(row: str, matrix: str) -> None:
    assert re.search(rf"\|\s+{row}\s+\|", matrix), f"{row} missing from constraint-matrix.md"
    assert row in MAPPING, f"{row} missing from MAPPING"


def test_every_mapped_template_has_a_library_entry(library: str) -> None:
    templates = _library_templates(library)
    missing = {
        row: tmpl
        for row, tmpl in MAPPING.items()
        if tmpl != "NONGOAL" and tmpl not in templates
    }
    assert not missing, f"matrix rows map to templates with no library entry: {missing}"


def test_no_orphaned_library_templates(library: str) -> None:
    mapped = {t for t in MAPPING.values() if t != "NONGOAL"}
    orphans = sorted(_library_templates(library) - mapped, key=lambda s: int(s[1:]))
    assert not orphans, f"library templates unreferenced by any matrix row: {orphans}"


def test_library_template_count_claim_is_accurate(library: str) -> None:
    claimed = re.search(r"^(\d+) templates\.", library, re.M)
    assert claimed, "library doc does not state a template count"
    assert int(claimed.group(1)) == len(_library_templates(library))


@pytest.mark.parametrize("row", [r for r, t in MAPPING.items() if t == "NONGOAL"])
def test_nongoal_rows_are_marked_excluded_in_the_matrix(row: str, matrix: str) -> None:
    line = re.search(rf"\|\s+{row}\s+\|.*", matrix)
    assert line, f"{row} not found in matrix"
    assert "not in v0" in line.group(0) or "Not required" in line.group(0), (
        f"{row} is treated as a non-goal but the matrix does not mark it excluded"
    )


@pytest.mark.parametrize("anchor", ANCHORS)
def test_anchor_is_carried_through_every_design_doc(anchor: str) -> None:
    for doc in (
        "anchor-domains.md",
        "constraint-matrix.md",
        "schema-and-library-v0.md",
        "expressibility-check.md",
    ):
        assert anchor in _read(doc), f"anchor '{anchor}' missing from {doc}"


def test_phase4_records_a_verdict_per_anchor() -> None:
    doc = _read("anchor-domains.md")
    assert "## Phase 4" in doc or "Phase 4 —" in doc
    assert doc.count("GO") >= 3, "expected a verdict per anchor"


def test_meta_language_nongoal_is_restated_in_library_header(library: str) -> None:
    header = library.split("## 1.")[0]
    assert "meta-language" in header, (
        "the closed-library / meta-language non-goal must be restated in the "
        "library doc header (plan Phase 3 acceptance)"
    )
