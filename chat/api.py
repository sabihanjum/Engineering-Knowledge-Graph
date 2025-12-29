import os
from typing import Dict, Any, Optional
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from graph.query import GraphQueryEngine
from graph.storage import GraphStorage
from scripts.build_graph import build_graph
from .intent import detect_intent, normalize
from .llm import LLMClient


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    answer: str
    intent: str
    raw_result: Optional[Any] = None


def _format_list(ids):
    if not ids:
        return "None"
    return ", ".join(ids)


def handle_intent(engine: GraphQueryEngine, intent_payload: Dict[str, Any]) -> Dict[str, Any]:
    intent = intent_payload.get("intent")
    if intent == "get_owner":
        thing = intent_payload.get("thing")
        node_id = resolve_node_id(engine, thing)
        owner = engine.get_owner(node_id) if node_id else None
        return {
            "answer": f"Owner of {thing or node_id}: {owner or 'unknown'}",
            "raw": owner,
        }
    if intent == "downstream":
        thing = intent_payload.get("thing")
        node_id = resolve_node_id(engine, thing)
        res = engine.downstream(node_id) if node_id else []
        return {"answer": f"Downstream of {thing}: {_format_list(res)}", "raw": res}
    if intent == "upstream":
        thing = intent_payload.get("thing")
        node_id = resolve_node_id(engine, thing)
        res = engine.upstream(node_id) if node_id else []
        return {"answer": f"Upstream of {thing}: {_format_list(res)}", "raw": res}
    if intent == "blast_radius":
        thing = intent_payload.get("thing")
        node_id = resolve_node_id(engine, thing)
        res = engine.blast_radius(node_id) if node_id else {}
        return {"answer": f"Blast radius for {thing}: {res}", "raw": res}
    if intent == "path":
        src = resolve_node_id(engine, intent_payload.get("src"))
        dst = resolve_node_id(engine, intent_payload.get("dst"))
        res = engine.path(src, dst) if src and dst else None
        return {"answer": f"Path: {res}", "raw": res}
    if intent == "list_services":
        res = [n["id"] for n in engine.get_nodes(node_type="service")]
        return {"answer": _format_list(res), "raw": res}
    if intent == "list_databases":
        res = [n["id"] for n in engine.get_nodes(node_type="database")]
        return {"answer": _format_list(res), "raw": res}
    if intent == "list_teams":
        res = [n["id"] for n in engine.get_nodes(node_type="team")]
        return {"answer": _format_list(res), "raw": res}
    return {"answer": "I could not map that question. Try specifying a service or team.", "raw": None}


def resolve_node_id(engine: GraphQueryEngine, name: Optional[str]) -> Optional[str]:
    if not name:
        return None
    normalized = normalize(name)
    for node in engine.get_nodes():
        if normalize(node.get("name", "")) == normalized:
            return node["id"]
        if normalized == node["id"].split(":")[-1]:
            return node["id"]
    return None


def create_app() -> FastAPI:
    store_path = os.getenv("GRAPH_STORE_PATH", "./data/graph.json")
    # load existing graph, or rebuild if missing
    if not os.path.exists(store_path):
        build_graph(store_path=store_path)
    storage = GraphStorage(store_path)
    engine = GraphQueryEngine(storage)
    llm = LLMClient()

    app = FastAPI(title="Engineering Knowledge Graph")

    # Serve static files
    static_dir = os.path.join(os.path.dirname(__file__), "static")
    if os.path.exists(static_dir):
        app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/")
    def root() -> FileResponse:
        html_file = os.path.join(static_dir, "index.html")
        return FileResponse(html_file)

    @app.get("/health")
    def health() -> Dict[str, str]:
        return {"status": "ok"}

    @app.post("/query", response_model=QueryResponse)
    def query(payload: QueryRequest) -> QueryResponse:
        intent_payload = detect_intent(payload.question)
        result = handle_intent(engine, intent_payload)
        answer = result.get("answer")
        # if ambiguous and LLM available, try to summarize
        if intent_payload.get("intent") == "unknown" and llm.enabled:
            summary = llm.summarize(f"User question: {payload.question}. Graph nodes: {engine.get_nodes()[:10]}")
            if summary:
                answer = summary
        return QueryResponse(answer=answer, intent=intent_payload.get("intent"), raw_result=result.get("raw"))

    return app


app = create_app()
