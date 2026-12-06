"""Isolated persistent memory tests using synthetic records."""
import json,os,tempfile
from pathlib import Path
from importlib.metadata import version
import psycopg
from qdrant_client import QdrantClient,models

def run():
    report={"production_approved":False,"synthetic_fixture":True}
    try:
        dsn=os.environ["PILOT_POSTGRES_DSN"]
        with psycopg.connect(dsn) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS pilot_memory (id text PRIMARY KEY, body text NOT NULL)")
            conn.execute("INSERT INTO pilot_memory VALUES (%s,%s) ON CONFLICT (id) DO UPDATE SET body=EXCLUDED.body",("fixture-1","Synthetic farm observation"))
        with psycopg.connect(dsn) as conn:
            row=conn.execute("SELECT body FROM pilot_memory WHERE id=%s",("fixture-1",)).fetchone()
            assert row==("Synthetic farm observation",)
            report["postgresql"]={"status":"passed","server_version":conn.info.server_version,"driver":version("psycopg")}
        with tempfile.TemporaryDirectory() as path:
            client=QdrantClient(path=path)
            try:
                client.create_collection("pilot",vectors_config=models.VectorParams(size=3,distance=models.Distance.COSINE))
                client.upsert("pilot",[models.PointStruct(id=1,vector=[1.,0.,0.],payload={"source":"fixture-a"}),models.PointStruct(id=2,vector=[0.,1.,0.],payload={"source":"fixture-b"})],wait=True)
            finally:client.close()
            client=QdrantClient(path=path)
            try:
                result=client.query_points("pilot",query=[1.,0.,0.],limit=1).points
                assert len(result)==1 and result[0].id==1 and result[0].payload["source"]=="fixture-a"
                report["qdrant"]={"status":"passed","version":version("qdrant-client"),"mode":"persistent_local","real_embeddings":False}
            finally:client.close()
    finally:Path("memory-smoke.json").write_text(json.dumps(report,indent=2))
if __name__=="__main__":run()
