import re
from typing import Optional, Dict


def normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9\- ]", "", text.lower())


def detect_intent(question: str) -> Dict:
    q = question.lower()
    patterns = [
        (r"who owns (?P<thing>[a-z0-9\-]+)", "get_owner"),
        (r"what does (?P<thing>[a-z0-9\-]+) depend on", "downstream"),
        (r"what breaks if (?P<thing>[a-z0-9\-]+) goes down", "upstream"),
        (r"blast radius of (?P<thing>[a-z0-9\-]+)", "blast_radius"),
        (r"how does (?P<src>[a-z0-9\-]+) connect to (?P<dst>[a-z0-9\-]+)", "path"),
        (r"list all services", "list_services"),
        (r"list all databases|show me all databases", "list_databases"),
        (r"list all teams|what teams are there", "list_teams"),
        (r"who should i page if (?P<thing>[a-z0-9\-]+) is down", "get_owner"),
    ]
    for pattern, intent in patterns:
        m = re.search(pattern, q)
        if m:
            return {"intent": intent, **m.groupdict()}
    # fallback simple keywords
    if "owner" in q and "?" in q:
        return {"intent": "get_owner"}
    if "database" in q and "list" in q:
        return {"intent": "list_databases"}
    if "service" in q and "list" in q:
        return {"intent": "list_services"}
    if "team" in q and "list" in q:
        return {"intent": "list_teams"}
    return {"intent": "unknown"}
