"""Restore a bounded DuckDB archive from successful same-branch CI runs."""
import json,os,io,zipfile,urllib.request,urllib.parse
from pathlib import Path
from contextlib import closing
import duckdb

MAX_BYTES=50_000_000
def extract_archive(raw,destination):
    if len(raw)>MAX_BYTES:raise ValueError("Archive exceeds limit")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries=[i for i in z.infolist() if i.filename=="research.duckdb"]
        if len(entries)!=1 or entries[0].file_size>MAX_BYTES:raise ValueError("Missing or oversized database")
        data=z.read(entries[0])
    dest=Path(destination);tmp=dest.with_suffix(".restore.tmp")
    tmp.write_bytes(data)
    try:
        with closing(duckdb.connect(str(tmp),read_only=True)) as db:
            tables={r[0] for r in db.execute("SHOW TABLES").fetchall()}
            if not {"intake_versions","intake_sightings"}<=tables:raise ValueError("Invalid archive schema")
        tmp.replace(dest)
    finally:
        if tmp.exists():tmp.unlink()

def restore(output,repository,branch,token,current_run):
    p=Path(output);p.mkdir(parents=True,exist_ok=True)
    dest=p/"research.duckdb"
    if dest.exists():return {"status":"existing_local_archive"}
    if not token:raise RuntimeError("Missing read-only GitHub token")
    if repository!="mefistotales-cell/AgroEngine-Continuous-Intelligence":raise ValueError("Unexpected repository")
    base="https://api.github.com/repos/"+repository
    def request(url):
        return urllib.request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"AgroEngine-memory"})
    def api(path):
        with urllib.request.urlopen(request(base+path),timeout=20) as r:return json.loads(r.read(2_000_000))
    query=urllib.parse.urlencode({"branch":branch,"status":"success","per_page":20})
    runs=api("/actions/workflows/source-intake.yml/runs?"+query)["workflow_runs"]
    for run in runs:
        if str(run["id"])==str(current_run) or run["head_branch"]!=branch or run["conclusion"]!="success" or run["event"] not in ("push","schedule","workflow_dispatch"):continue
        artifacts=api("/actions/runs/"+str(run["id"])+"/artifacts")["artifacts"]
        for a in artifacts:
            if a["name"]!="research-memory" or a["expired"] or a["size_in_bytes"]>MAX_BYTES:continue
            # Request the signed URL without forwarding the repository token.
            class NoRedirect(urllib.request.HTTPRedirectHandler):
                def redirect_request(self,*args,**kwargs):return None
            try:
                urllib.request.build_opener(NoRedirect()).open(request(base+"/actions/artifacts/"+str(a["id"])+"/zip"),timeout=20)
                raise RuntimeError("Expected artifact redirect")
            except urllib.error.HTTPError as e:
                if e.code!=302:raise
                location=e.headers["Location"]
            if urllib.parse.urlsplit(location).scheme!="https":raise ValueError("Insecure artifact redirect")
            with urllib.request.urlopen(location,timeout=30) as r:raw=r.read(MAX_BYTES+1)
            extract_archive(raw,dest)
            return {"status":"restored","source_run_id":run["id"],"artifact_id":a["id"]}
    return {"status":"no_previous_memory_artifact","note":"New archive; retention and branch scope apply"}
if __name__=="__main__":
    import sys
    p=Path(sys.argv[1] if len(sys.argv)>1 else "pilot-output")
    result=restore(p,os.environ["GITHUB_REPOSITORY"],os.environ["GITHUB_REF_NAME"],os.environ.get("GH_TOKEN"),os.environ["GITHUB_RUN_ID"])
    (p/"memory-restore.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result))
