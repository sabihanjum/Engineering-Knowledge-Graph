# Engineering Knowledge Graph (EKG)

Prototype EKG that ingests docker-compose, team, and optional Kubernetes configs into a graph, exposes query APIs, and answers natural-language prompts via a web UI.

## Quick Start

### Local (Python 3.11+)

```bash
pip install -r requirements.txt
python scripts/cli.py ingest  # Build graph from config files
python main.py                # Start API on localhost:8000
```

### Docker (Recommended for Local)

```bash
docker-compose up -d --build  # Start everything
# API available at http://localhost:8000
```

### Deploy to Render.com (Free, Live Demo)

```bash
# 1. Push to GitHub
git init
git add .
git commit -m "Initial commit"
git push origin main

# 2. Connect to Render
# - Go to https://dashboard.render.com
# - New Blueprint → Connect your repo
# - Render auto-detects render.yaml and deploys

# See DEPLOY_RENDER.md for detailed instructions
```

Open http://localhost:8000 in your browser to use the web interface.

### Environment Variables

- `GEMINI_API_KEY` (optional): Enable Gemini LLM fallback for ambiguous queries
- `GRAPH_STORE_PATH` (optional): Path to store graph JSON (default `./data/graph.json`)
- `HOST` (optional): Server host (default `0.0.0.0`)
- `PORT` (optional): Server port (default `8000`)

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  Config Files (docker-compose.yml, teams.yaml, k8s)        │
└────────────────┬────────────────────────────────────────────┘
                 │
                 ▼
         ┌───────────────┐
         │  Connectors   │ (pluggable parsers)
         └────┬──────────┘
              │
              ▼
    ┌──────────────────────┐
    │  GraphStorage        │ (NetworkX + JSON)
    │  (nodes, edges)      │
    └────┬─────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │  QueryEngine         │ (traversals, paths)
    └────┬─────────────────┘
         │
         ▼
    ┌──────────────────────┐
    │  FastAPI + Web UI    │ (intent mapping, LLM)
    └──────────────────────┘
```

**Key Components:**

- `connectors/`: Pluggable parsers (docker-compose, teams, k8s) that emit normalized nodes/edges
- `graph/storage.py`: Lightweight NetworkX-backed store with JSON persistence
- `graph/query.py`: Traversal utilities (downstream/upstream/path/blast_radius/get_owner)
- `chat/api.py`: FastAPI server with intent detection and optional Gemini summarization
- `chat/static/index.html`: Modern web UI with example queries
- `scripts/build_graph.py`: Orchestrates all connectors and populates store

## Supported Queries

### Ownership
- "Who owns payment-service?"
- "What does the orders team own?"

### Dependencies
- "What does order-service depend on?"
- "What breaks if redis-main goes down?"
- "Blast radius of users-db"

### Paths
- "How does api-gateway connect to payments-db?"

### Exploration
- "List all services"
- "List all databases"
- "List all teams"

## REST API

### POST /query
Request:
```json
{
  "question": "Who owns payment-service?"
}
```

Response:
```json
{
  "answer": "Owner of payment-service: team:payments-team",
  "intent": "get_owner",
  "raw_result": "team:payments-team"
}
```

### GET /health
Returns `{"status": "ok"}`

## Design Answers

### 1. Connector Pluggability
Each connector subclasses `Connector` and implements `load() -> (List[Node], List[Edge])`. Adding a new connector (e.g., Terraform) requires:
- Creating a new class in `connectors/terraform.py`
- Registering it in `scripts/build_graph.load_all_connectors()`
- No changes to core code

This separation ensures connectors are independent and testable.

### 2. Graph Updates
Graph is rebuilt on-demand via `build_graph()` which:
- Runs all connectors in sequence
- Merges nodes/edges (upsert behavior handles duplicates)
- Persists to JSON

For production: watch source files, trigger rebuild on change, then hot-load JSON store.

### 3. Cycle Handling
Traversals (`downstream()`, `upstream()`) use BFS with a `visited` set to prevent infinite loops. This handles cycles gracefully without complexity.

### 4. Query Mapping
Intent detection in `chat/intent.py` uses regex patterns + keyword fallbacks:
- Structured questions (e.g., "Who owns X?") → regex capture
- Ambiguous questions → keyword hints or LLM fallback

This balances simplicity with extensibility; function-calling tools could replace regex for richer parsing.

### 5. Failure Handling
When chat can't map a question:
- Returns "I could not map that question. Try specifying a service or team."
- If Gemini is available, attempts to summarize based on graph context
- Never fabricates data

### 6. Scale Considerations
Current design breaks around ~10K nodes due to:
- NetworkX is in-memory; no indexing
- JSON serialization becomes slow
- No query optimization

For scale, migrate to Neo4j:
```python
# Neo4j-backed storage with same interface
class Neo4jStorage(GraphStorage):
    def __init__(self, uri, auth):
        self.session = neo4j.driver(uri, auth=auth).session()
    def upsert_node(self, node):
        self.session.run(
            "MERGE (n:Node {id: $id}) SET n += $props",
            id=node.id, props=node.properties
        )
```

Advantages: indexes, Cypher for complex queries, ACID transactions, horizontal scale.

### 7. GraphDB Choice: Why NetworkX/JSON Instead of Neo4j?
The prototype defaults to NetworkX/JSON for **zero external dependencies**. You can run the entire system in a container with just Python.

Neo4j would be preferred for production because:
- **Indexed lookups**: O(1) instead of O(n)
- **Cypher queries**: Rich graph query language
- **Transactional**: ACID guarantees
- **Scale**: Handles millions of nodes efficiently

To swap in Neo4j: implement the same `GraphStorage` interface backed by neo4j Python driver, then plug it in. The query engine is adapter-agnostic.

## Tradeoffs & Limitations

| Aspect | Current | Ideal |
|--------|---------|-------|
| Intent Parsing | Regex + keywords | LLM with tool-calling |
| Concurrency | Single-threaded | Async/multi-worker |
| Large Graphs | Struggles >10K nodes | Neo4j with indexes |
| Auth | None | OAuth2 + RBAC |
| Visualization | None | Interactive graph viz |
| File Sync | Manual `build_graph` | File watchers + live updates |

### Weaknesses
- Intent regex is brittle; misspellings or synonyms fail
- JSON store isn't concurrent-safe
- No tests beyond smoke level
- UI is minimal (no graph visualization, no history)

### With 20 More Hours
1. Neo4j backend with Cypher query translation
2. LLM intent mapping via function-calling (Claude/GPT)
3. File watchers that trigger graph rebuilds
4. Interactive graph visualization (vis.js/D3)
5. Comprehensive test suite
6. Terraform + AWS CloudFormation connectors
7. Query result caching
8. Multi-tenant support with RBAC

## AI Usage Reflection

### What AI Helped With
- **Scaffolding**: Folder structure, boilerplate imports, class stubs
- **Parsing logic**: YAML/URL parsing patterns, error handling
- **API design**: FastAPI patterns, response models
- **Graph analogies**: Traversal abstractions

### Where I Corrected AI
- **Node/Edge IDs**: Enforced consistent `type:name` format for reliability
- **Cycle detection**: Refined from naive to BFS with visited sets
- **Connector validation**: Tightened error handling vs. overly lenient suggestions
- **Intent mapping**: Fine-tuned regex patterns for real-world queries

### Key Lessons
1. **Small interfaces win**: Simple `Node`/`Edge` made connectors easy
2. **Explicit > clever**: Regex patterns more debuggable than LLM parsing
3. **Adapter pattern pays off**: Swappable storage (NetworkX → Neo4j) justified abstraction
4. **Tests catch assumptions**: Smoke tests revealed JSON persistence edge cases

## Development

### Adding a Connector (Example: Terraform)
```python
# connectors/terraform.py
from .base import Connector

class TerraformConnector(Connector):
    def load(self):
        nodes = []
        edges = []
        # Parse .tf files, extract resources and dependencies
        return nodes, edges
```

Register in `scripts/build_graph.py`:
```python
def load_all_connectors():
    return [
        DockerComposeConnector(),
        TeamsConnector(),
        KubernetesConnector(),
        TerraformConnector(),  # Add here
    ]
```

### Testing Locally
```bash
python scripts/cli.py ingest
python -m scripts.cli ask "Who owns payment-service?"
```

### Debugging Graph
```python
from graph.storage import GraphStorage
from graph.query import GraphQueryEngine

storage = GraphStorage("./data/graph.json")
engine = GraphQueryEngine(storage)
print(engine.get_nodes(node_type="service"))
print(engine.downstream("service:order-service"))
```

## Deployment

### Docker
```bash
docker-compose up -d --build
```

### Kubernetes (sketch)
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ekg
spec:
  replicas: 2
  template:
    spec:
      containers:
      - name: ekg
        image: ekg:latest
        ports:
        - containerPort: 8000
        env:
        - name: GEMINI_API_KEY
          valueFrom:
            secretKeyRef:
              name: ekg-secrets
              key: gemini-api-key
        volumeMounts:
        - name: graph-store
          mountPath: /app/data
      volumes:
      - name: graph-store
        persistentVolumeClaim:
          claimName: graph-pvc
```

## License

MIT
