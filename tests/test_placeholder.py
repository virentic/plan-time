"""Placeholder so `uv run pytest` has something to collect pre-M3.

Delete once real solver-core tests land (M3) — this only exists so the CI
gate exercises `uv sync` + `pytest` end-to-end instead of failing on "no
tests collected".
"""


def test_placeholder():
    assert True
