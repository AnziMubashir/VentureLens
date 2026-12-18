import math
import re
from collections import Counter
from typing import Dict, List
from pydantic import BaseModel, Field

from app.schemas import IdeaInput, RetrievedChunk


class KnowledgeDocument(BaseModel):
    """A single document in the VentureLens RAG knowledge base."""

    id: str
    title: str
    category: str = Field(..., description="Domain: investor, technical, user, or general")
    content: str


# ---------------------------------------------------------------------------
# Curated Venture & Engineering Knowledge Base
# ---------------------------------------------------------------------------

DEFAULT_KNOWLEDGE_BASE: List[KnowledgeDocument] = [
    KnowledgeDocument(
        id="kb-saas-economics",
        title="SaaS Unit Economics & Pricing Benchmarks",
        category="investor",
        content=(
            "Early-stage B2B SaaS startups should target an LTV:CAC ratio of at least 3:1 "
            "and a CAC payback period under 12 months. Freemium tiers work best when marginal "
            "serving costs are near zero and viral/referral loops exist; otherwise, a 14-day "
            "reverse trial or paid pilot ($99-$499/mo) validates real willingness-to-pay faster "
            "than free signups. Annual contracts improve cash flow and reduce logo churn."
        ),
    ),
    KnowledgeDocument(
        id="kb-marketplace-coldstart",
        title="Two-Sided Marketplace & Hyperlocal Cold-Start Playbook",
        category="investor",
        content=(
            "Hyperlocal and campus marketplaces fail when they launch too broadly. "
            "Constrain geography to a single dense node (e.g., one campus, one neighborhood) "
            "until liquidity reaches >70% order fulfillment. Subsidize or pre-seed the supply "
            "side first, use single-player utility tools to attract initial users, and track "
            "repeat weekly usage rather than gross signups."
        ),
    ),
    KnowledgeDocument(
        id="kb-devtools-gtm",
        title="Developer Tools & Engineering Workflow GTM",
        category="investor",
        content=(
            "Engineering managers and tech leads resist tools that add manual reporting overhead "
            "or require invasive repo permissions. Successful dev-tools adopt passive, read-only "
            "integrations (GitHub Apps, Slack digests) with <5 minute setup. Bottom-up adoption "
            "by one squad followed by team-wide expansion outperforms top-down enterprise sales "
            "for early-stage developer products."
        ),
    ),
    KnowledgeDocument(
        id="kb-lean-mvp",
        title="Lean MVP Architecture & Scoping Patterns",
        category="technical",
        content=(
            "For an initial MVP, prefer a modular monolith (e.g., FastAPI + React + PostgreSQL) "
            "over microservices to avoid distributed systems overhead. Offload authentication, "
            "payments, and email to managed services (Clerk/Auth0, Stripe, Resend). "
            "Use background task queues or async workers for long-running AI or I/O jobs, "
            "and stream progress to the client via SSE or WebSockets."
        ),
    ),
    KnowledgeDocument(
        id="kb-ai-guardrails",
        title="AI Product Reliability, Latency & Cost Guardrails",
        category="technical",
        content=(
            "Production LLM applications must enforce structured JSON schemas (Pydantic), "
            "implement retry-with-backoff and graceful fallbacks for rate-limit errors, "
            "and cache repeated queries. Keep prompt context concise to control token costs "
            "and p95 latency. Never block an HTTP request on multi-step LLM chains; run them "
            "asynchronously and stream status updates."
        ),
    ),
    KnowledgeDocument(
        id="kb-security-privacy",
        title="Data Privacy, Security & Compliance Essentials",
        category="technical",
        content=(
            "Collect only minimum viable PII. Encrypt sensitive tokens at rest, enforce strict "
            "CORS and rate limiting on public APIs, and isolate tenant data. For workplace "
            "analytics or student platforms, anonymize or aggregate individual metrics to prevent "
            "surveillance concerns and comply with GDPR/FERPA principles."
        ),
    ),
    KnowledgeDocument(
        id="kb-ux-adoption",
        title="UX Adoption & Onboarding Friction Checklist",
        category="user",
        content=(
            "First-time users abandon products if time-to-value exceeds 3-5 minutes. "
            "Eliminate multi-step configuration before showing a live result—provide curated "
            "sample data or one-click templates. Surface clear progress indicators during "
            "wait states, and design outputs to be immediately exportable or shareable."
        ),
    ),
    KnowledgeDocument(
        id="kb-customer-discovery",
        title="Customer Discovery & Pre-Sales Validation",
        category="user",
        content=(
            "Avoid asking users 'Would you use this?'—instead ask about their last workflow "
            "breakdown, current workarounds (spreadsheets, manual Slack messages), and budget "
            "already spent. A strong pain point is frequent, urgent, and currently solved with "
            "clumsy manual effort. Validate with 10-15 structured interviews before writing "
            "non-core features."
        ),
    ),
]


# ---------------------------------------------------------------------------
# Lightweight Pure-Python TF-IDF Retriever (Zero heavy ML dependencies)
# ---------------------------------------------------------------------------

_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "he",
    "in", "is", "it", "its", "of", "on", "or", "that", "the", "to", "was", "will",
    "with", "this", "these", "those", "their", "they", "them", "can", "into", "over",
    "more", "than", "when", "where", "which", "who", "what", "how", "all", "any",
}


def _tokenize(text: str) -> List[str]:
    tokens = re.findall(r"[a-z0-9]{2,}", text.lower())
    return [t for t in tokens if t not in _STOPWORDS]


class VentureKnowledgeBase:
    """In-memory TF-IDF vector store for venture domain knowledge."""

    def __init__(self, initial_docs: List[KnowledgeDocument] | None = None):
        self._docs: List[KnowledgeDocument] = list(initial_docs or DEFAULT_KNOWLEDGE_BASE)

    def list_documents(self) -> List[KnowledgeDocument]:
        return list(self._docs)

    def add_document(self, doc: KnowledgeDocument) -> KnowledgeDocument:
        # Replace if same id exists, otherwise append
        self._docs = [d for d in self._docs if d.id != doc.id]
        self._docs.append(doc)
        return doc

    def retrieve(self, query: str, top_k: int = 3) -> List[RetrievedChunk]:
        if not self._docs or not query.strip():
            return []

        query_tokens = _tokenize(query)
        if not query_tokens:
            return []

        doc_tokens_list = [_tokenize(f"{d.title} {d.category} {d.content}") for d in self._docs]
        num_docs = len(self._docs)

        # Compute document frequency (DF) across corpus + query
        df: Dict[str, int] = Counter()
        for tokens in doc_tokens_list:
            for term in set(tokens):
                df[term] += 1

        def tfidf_vector(tokens: List[str]) -> Dict[str, float]:
            tf = Counter(tokens)
            total = len(tokens) or 1
            vec: Dict[str, float] = {}
            for term, count in tf.items():
                # Smooth IDF
                idf = math.log((num_docs + 1) / (df.get(term, 0) + 1)) + 1.0
                vec[term] = (count / total) * idf
            return vec

        q_vec = tfidf_vector(query_tokens)
        q_norm = math.sqrt(sum(v * v for v in q_vec.values())) or 1.0

        scored: List[tuple[float, KnowledgeDocument]] = []
        for doc, tokens in zip(self._docs, doc_tokens_list):
            d_vec = tfidf_vector(tokens)
            d_norm = math.sqrt(sum(v * v for v in d_vec.values())) or 1.0
            dot = sum(q_vec.get(t, 0.0) * d_vec.get(t, 0.0) for t in q_vec)
            score = dot / (q_norm * d_norm)
            scored.append((score, doc))

        scored.sort(key=lambda x: x[0], reverse=True)

        results: List[RetrievedChunk] = []
        for score, doc in scored[:top_k]:
            if score <= 0.0 and results:
                continue
            results.append(
                RetrievedChunk(
                    doc_id=doc.id,
                    title=doc.title,
                    category=doc.category,
                    snippet=doc.content,
                    score=round(float(score), 4),
                )
            )

        return results


# Singleton knowledge base instance
knowledge_base = VentureKnowledgeBase()


def retrieve_for_idea(idea: IdeaInput, top_k: int = 3) -> List[RetrievedChunk]:
    """Retrieve the top-K most relevant knowledge chunks for a submitted venture idea."""
    query = (
        f"{idea.name} {idea.description} {idea.problem} "
        f"{idea.target_users} {idea.proposed_solution}"
    )
    return knowledge_base.retrieve(query, top_k=top_k)
