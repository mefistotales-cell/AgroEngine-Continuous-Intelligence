"""Offline synthetic smoke tests. No external model calls or production approval."""
import json
from pathlib import Path
from importlib.metadata import version
from typing import TypedDict
from langgraph.graph import StateGraph,START,END
from litellm import completion
import plotly.graph_objects as go

class State(TypedDict):
    observations:list
    reviewed:bool
    total:int
def collect(s):return {"observations":[2,3]}
def review(s):return {"reviewed":bool(s["observations"])}
def aggregate(s):return {"total":sum(s["observations"])}
def run():
    report={"production_approved":False,"synthetic_fixture":True}
    try:
        graph=StateGraph(State)
        for name,fn in [("collect",collect),("review",review),("aggregate",aggregate)]:graph.add_node(name,fn)
        graph.add_edge(START,"collect");graph.add_edge("collect","review");graph.add_edge("review","aggregate");graph.add_edge("aggregate",END)
        state=graph.compile().invoke({"observations":[],"reviewed":False,"total":0})
        assert state["reviewed"] and state["total"]==5
        report["langgraph"]={"status":"passed","version":version("langgraph")}
        response=completion(model="openai/gpt-4o-mini",messages=[{"role":"user","content":"Synthetic fixture"}],mock_response="fixture response",api_key="not-a-real-key")
        assert response.choices[0].message.content=="fixture response"
        report["litellm"]={"status":"passed","version":version("litellm"),"real_provider":False}
        fig=go.Figure(data=[go.Bar(x=["A","B"],y=[2,3])])
        assert list(fig.data[0].y)==[2,3]
        fig.write_html("plotly-fixture.html",include_plotlyjs=True)
        report["plotly"]={"status":"passed","version":version("plotly")}
    finally:Path("intelligence-smoke.json").write_text(json.dumps(report,indent=2))
if __name__=="__main__":run()
