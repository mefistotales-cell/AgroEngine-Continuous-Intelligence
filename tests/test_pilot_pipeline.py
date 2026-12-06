from app.pilot_pipeline import execute
def test_dependencies(tmp_path):
    called=[]
    def runner(name,timeout):
        called.append(name)
        if name=="a":raise RuntimeError("fixture")
    states=execute(tmp_path,runner,[("a",(),1),("b",("a",),1),("c",(),1)])
    assert called==["a","c"]
    assert states["a"]["status"]=="failed"
    assert states["b"]["status"]=="blocked"
    assert states["c"]["status"]=="completed"
    assert (tmp_path/"pipeline-report.json").exists()
