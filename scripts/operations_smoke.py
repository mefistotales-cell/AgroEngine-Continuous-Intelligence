"""Isolated operations smoke tests with synthetic data; no live infrastructure."""
import asyncio,json,tempfile,os
from pathlib import Path
from importlib.metadata import version
from datetime import timedelta
from temporalio import workflow
from temporalio.testing import WorkflowEnvironment
from temporalio.worker import Worker

@workflow.defn
class PilotWorkflow:
    @workflow.run
    async def run(self,values:list[int])->int:
        await workflow.sleep(timedelta(seconds=1))
        return sum(values)

async def temporal_test():
    async with await WorkflowEnvironment.start_time_skipping() as env:
        async with Worker(env.client,task_queue="agro-fixture",workflows=[PilotWorkflow]):
            result=await env.client.execute_workflow(PilotWorkflow.run,[2,3],id="agro-fixture-1",task_queue="agro-fixture")
            assert result==5
    return {"status":"passed","version":version("temporalio"),"environment":"test_server"}

async def lightrag_test():
    import numpy as np
    from lightrag import LightRAG,QueryParam
    from lightrag.utils import EmbeddingFunc
    from lightrag.kg.shared_storage import initialize_pipeline_status
    async def embedding(texts):
        return np.array([[1.0,float(len(t)%7+1),0.5,0.1] for t in texts],dtype=np.float32)
    async def model(prompt,system_prompt=None,history_messages=None,**kwargs):
        return "Synthetic fixture response"
    with tempfile.TemporaryDirectory() as path:
        rag=LightRAG(working_dir=path,llm_model_func=model,embedding_func=EmbeddingFunc(embedding_dim=4,max_token_size=4096,func=embedding))
        await rag.initialize_storages()
        try:
            await initialize_pipeline_status()
            await rag.ainsert("Synthetic agricultural research fixture about water efficiency.")
            result=await rag.aquery("water efficiency",param=QueryParam(mode="naive"))
            assert result
        finally:await rag.finalize_storages()
    return {"status":"passed","version":version("lightrag-hku"),"real_model":False,"synthetic_embeddings":True}

if __name__=="__main__":
    import sys
    name=sys.argv[1]
    fn={"temporal":temporal_test,"lightrag":lightrag_test}[name]
    report={"production_approved":False,"engine":name}
    try:report.update(asyncio.run(fn()))
    except Exception as e:
        report.update(status="failed",error=str(e)[:500]);raise
    finally:Path(name+"-smoke.json").write_text(json.dumps(report,indent=2))
