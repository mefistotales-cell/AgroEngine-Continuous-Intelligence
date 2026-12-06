import pytest
from app.benchmark_pilot import benchmark,reference,run
def test_benchmark(tmp_path):
    r=run(tmp_path)
    assert r["results"]["reference_parser"]["accuracy_pct"]==100
    assert r["results"]["web_pilot"]["accuracy_pct"]==100
    assert not r["automatic_promotion"]
def test_failure_and_limits():
    def bad(raw):raise RuntimeError("fixture")
    r=benchmark(bad,repeats=1)
    assert r["errors"]==3 and r["accuracy_pct"]==0
    with pytest.raises(ValueError):benchmark(reference,repeats=0)
