import io,zipfile,pytest
from app.memory_restore import extract_archive
from app.research_memory import store
def archive(name,data):
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w") as z:z.writestr(name,data)
    return b.getvalue()
def test_restore(tmp_path):
    original=tmp_path/"old.duckdb"
    item={"url":"https://example.org/a","title":"Test"}
    store(original,[item],"2026-12-05")
    dest=tmp_path/"research.duckdb"
    extract_archive(archive("research.duckdb",original.read_bytes()),dest)
    r=store(dest,[item],"2026-12-06")
    assert r["versions"]==1 and r["daily_sightings"]==2
def test_reject_invalid(tmp_path):
    with pytest.raises(ValueError):extract_archive(archive("../research.duckdb",b"x"),tmp_path/"research.duckdb")
def test_preserve_existing(tmp_path):
    dest=tmp_path/"research.duckdb";dest.write_bytes(b"old")
    with pytest.raises(Exception):extract_archive(archive("research.duckdb",b"invalid"),dest)
    assert dest.read_bytes()==b"old"
