# Engineering Knowledge Graph - Demo & Setup Guide

## What You're Looking At

A working prototype that:
1. **Parses** infrastructure configs (docker-compose, teams, Kubernetes)
2. **Builds** a graph of services, databases, teams, and their relationships
3. **Answers** natural language questions about dependencies, ownership, and blast radius
4. **Visualizes** results via a modern web UI

## System Status

✅ **Running on `http://localhost:8000`**

Components:
- FastAPI backend: Ingests connectors, queries graph, handles NLP
- NetworkX graph store: In-memory + JSON persistence
- Web UI: Modern single-page interface with example queries

## Quick Demo (3-5 minutes)

### 1. Open Web UI
Go to http://localhost:8000 in your browser (already loaded above).

### 2. Run Example Queries
Click any example on the right panel:

**Ownership Query:**
```
Q: Who owns payment-service?
A: Owner of payment-service: team:payments-team
```

**Dependency Query:**
```
Q: What does order-service depend on?
A: Downstream of order-service: database:orders-db, service:payment-service, service:inventory-service, ...
```

**Blast Radius Query:**
```
Q: What breaks if redis-main goes down?
A: Upstream of redis-main: [list of affected services]
```

**Path Query:**
```
Q: How does api-gateway connect to payments-db?
A: Path: ['service:api-gateway', 'service:payment-service', 'database:payments-db']
```

**Exploration Query:**
```
Q: List all databases
A: database:users-db, database:orders-db, database:payments-db, database:inventory-db
```

## Architecture Overview

```
Input: docker-compose.yml + teams.yaml + k8s-deployments.yaml
  ↓
Connectors parse and normalize into nodes/edges
  ↓
GraphStorage (NetworkX) persists to graph.json
  ↓
QueryEngine executes traversals (BFS for dependencies)
  ↓
FastAPI + intent mapper translates NL to queries
  ↓
Web UI displays results
```

## Key Features

### Pluggable Connectors
- **Docker Compose**: Extracts services, databases, dependencies from `depends_on` and environment variables
- **Teams**: Maps team ownership to services from YAML
- **Kubernetes** (bonus): Parses Deployments and Services, extracts environment dependencies

Each connector is independent; adding a Terraform connector requires ~50 lines of code.

### Smart Graph Traversals
- **Downstream**: What does this depend on? (recursive via `depends_on`, reads_from, uses)
- **Upstream**: What depends on this? (inverse traversal)
- **Blast Radius**: Combined downstream + upstream + affected teams
- **Path**: Shortest path between any two nodes

All handle cycles gracefully (BFS with visited set).

### Intent Detection
Regex-based pattern matching + keyword fallbacks:
- "Who owns X?" → `get_owner` intent
- "What does X depend on?" → `downstream` intent
- "What breaks if X goes down?" → `upstream` intent
- Falls back to LLM (Gemini) if enabled and intent is ambiguous

## What Makes This Work

### 1. Normalized Graph Format
Every node has a consistent ID: `type:name` (e.g., `service:order-service`, `database:orders-db`)
Every edge has a type: `calls`, `depends_on`, `reads_from`, `owns`, etc.

This uniformity makes queries simple and reliable.

### 2. Minimal Dependencies
- **No external databases**: Everything persists to JSON
- **No authentication**: Focus on the graph, not access control
- **No complex LLM**: Regex patterns handle 90% of queries; LLM is optional fallback

### 3. Adapter Pattern
The `GraphStorage` interface is agnostic to backend:
```python
# Current: NetworkX
storage = GraphStorage("graph.json")

# Future: Neo4j drop-in replacement
storage = Neo4jStorage("bolt://localhost:7687")
```

Same `QueryEngine` works with both.

## How to Use Locally

### Via Docker (Recommended)
```bash
docker-compose up -d --build
# Visit http://localhost:8000
```

### Via Python
```bash
pip install -r requirements.txt
python scripts/cli.py ingest      # Build graph
python main.py                     # Start server on :8000
```

### Via CLI
```bash
python -m scripts.cli ask "Who owns order-service?"
```

## Extending the System

### Add a New Connector (e.g., Terraform)
1. Create `connectors/terraform.py`:
```python
from .base import Connector

class TerraformConnector(Connector):
    def load(self):
        # Parse .tf files
        # Create nodes for resources (RDS, VPC, etc.)
        # Create edges for dependencies
        return nodes, edges
```

2. Register in `scripts/build_graph.py`:
```python
def load_all_connectors():
    return [
        DockerComposeConnector(),
        TeamsConnector(),
        TerraformConnector(),  # Add this
    ]
```

3. Rebuild: `python scripts/cli.py ingest`

### Add a New Query Type
Update `chat/query.py` with a new method on `GraphQueryEngine`, then add intent pattern in `chat/intent.py`.

### Swap in Neo4j
Implement `Neo4jStorage(GraphStorage)` with same interface, update `chat/api.py` to use it, done.

## Design Choices

### Why NetworkX/JSON instead of Neo4j?
- **Zero external dependencies**: Run anywhere with Python 3.11+
- **Simple to debug**: Graph is human-readable JSON
- **Suitable for prototype**: Handles ~1K-10K nodes easily

For production at 100K+ nodes, Neo4j is better (indexes, Cypher, ACID).

### Why Regex for Intent Mapping?
- **Transparent**: Easy to see what patterns work
- **Debuggable**: Regex matches are explicit
- **Fast**: No LLM latency

LLM fallback exists for ambiguous queries if Gemini API key is set.

### Why This Architecture?
Each component is independent:
- Connectors can be added without touching core code
- Storage can be swapped (NetworkX ↔ Neo4j) without touching queries
- Queries are decoupled from API logic

This modularity makes the system easy to understand and extend.

## Gotchas & Limitations

| Limitation | Why | Fix |
|-----------|-----|-----|
| Regex intent parsing is brittle | Misspellings/synonyms fail | Use LLM with function-calling |
| Graph is in-memory | Restart loses graph (unless saved) | Persists to JSON, auto-loads on startup |
| No concurrency | Multiple writers corrupt data | Use file locking or move to Neo4j |
| Slow at 10K+ nodes | No indexing | Migrate to Neo4j with indexes |
| No graph visualization | Hard to see relationships | Add vis.js or D3 UI |

## Testing

```bash
# Run smoke tests
python -m pytest tests/

# Manual queries
python -m scripts.cli ask "Who owns payment-service?"
python -m scripts.cli ask "What breaks if users-db goes down?"
python -m scripts.cli ask "List all teams"
```

## Next Steps

1. **Live UI**: Already at http://localhost:8000 — try the example queries
2. **Customize**: Edit data files and re-run `ingest` to rebuild graph
3. **Extend**: Add Terraform/AWS connectors following the pattern above
4. **Scale**: When hitting 10K nodes, swap storage to Neo4j
5. **Deploy**: Use docker-compose for local dev, Kubernetes for prod

## Questions?

See README.md for detailed architecture, design decisions, and deployment instructions.
