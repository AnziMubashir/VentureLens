from fastapi.testclient import TestClient
from app.main import app
from app.rag import KnowledgeDocument, VentureKnowledgeBase, retrieve_for_idea
from app.schemas import IdeaInput

client = TestClient(app)


def test_rag_retriever_ranks_relevant_docs():
    idea = IdeaInput(
        name="CampusBite",
        description="Mobile pre-ordering and heated locker pickup for university campus cafeterias.",
        problem="Students wait 25 minutes in dining queues between classes.",
        target_users="University students and campus dining hall operators.",
        proposed_solution="Order ahead on mobile and pick up from PIN-secured heated lockers.",
    )
    chunks = retrieve_for_idea(idea, top_k=3)
    assert len(chunks) == 3
    assert chunks[0].score > 0
    titles = [c.title for c in chunks]
    assert any("Marketplace" in t or "Campus" in t or "Onboarding" in t for t in titles)


def test_knowledge_endpoints_and_custom_doc():
    res = client.get("/api/knowledge")
    assert res.status_code == 200
    docs = res.json()
    assert len(docs) >= 8

    custom_payload = {
        "title": "FinTech Compliance Checklist",
        "category": "investor",
        "content": "PCI-DSS tokenization and KYC verification are mandatory before handling payment cards.",
    }
    post_res = client.post("/api/knowledge", json=custom_payload)
    assert post_res.status_code == 200
    created = post_res.json()
    assert created["title"] == "FinTech Compliance Checklist"

    # Verify custom doc is retrievable for a fintech idea
    kb = VentureKnowledgeBase()
    kb.add_document(KnowledgeDocument(**created))
    hits = kb.retrieve("payment cards PCI-DSS KYC tokenization", top_k=2)
    assert len(hits) >= 1
    assert hits[0].title == "FinTech Compliance Checklist"


def test_pitch_pipeline_populates_rag_context():
    idea_payload = {
        "name": "DevPulse",
        "description": "Developer workflow digest and burnout detector for engineering leads.",
        "problem": "Engineering managers spend hours manually aggregating GitHub PR velocity.",
        "target_users": "Software engineering managers and tech leads.",
        "proposed_solution": "Passive GitHub integration that sends weekly risk digests.",
    }
    res = client.post("/api/pitches", json=idea_payload)
    assert res.status_code == 200
    pitch_id = res.json()["id"]

    # TestClient runs BackgroundTasks synchronously before returning
    pitch_res = client.get(f"/api/pitches/{pitch_id}")
    assert pitch_res.status_code == 200
    data = pitch_res.json()
    assert "rag_context" in data
    assert len(data["rag_context"]) == 3
    assert data["stage1_specialists"] is not None
