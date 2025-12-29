import typer
from rich import print

from graph.query import GraphQueryEngine
from graph.storage import GraphStorage
from scripts.build_graph import build_graph

app = typer.Typer()


@app.command()
def ingest(store_path: str = typer.Option("./data/graph.json", help="Where to save the graph")):
    build_graph(store_path=store_path)
    print(f"Graph built at {store_path}")


@app.command()
def ask(question: str, store_path: str = "./data/graph.json"):
    storage = GraphStorage(store_path)
    engine = GraphQueryEngine(storage)
    # naive dispatch
    from chat.intent import detect_intent
    from chat.api import handle_intent

    payload = detect_intent(question)
    res = handle_intent(engine, payload)
    print(res.get("answer"))


if __name__ == "__main__":
    app()
