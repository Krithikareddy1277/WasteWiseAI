"""
LangChain retrieval pipeline for the WasteWise AI reference dataset.

The CSV is loaded into LangChain Documents, split for retrieval, embedded locally
with TF-IDF, and indexed in an in-memory FAISS vector store.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Iterable, List

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.prompts import PromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import CSVLoader
from langchain_community.vectorstores import FAISS
from sklearn.feature_extraction.text import TfidfVectorizer


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_PATH = PROJECT_ROOT / "data" / "waste_management_dataset_.csv"


class TfidfEmbeddings(Embeddings):
    """Local embeddings compatible with LangChain vector stores."""

    def __init__(self, documents: List[Document]) -> None:
        corpus = [document.page_content for document in documents]
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),
        )
        self.matrix = self.vectorizer.fit(corpus)

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return self.vectorizer.transform(texts).toarray().tolist()

    def embed_query(self, text: str) -> List[float]:
        return self.vectorizer.transform([text]).toarray()[0].tolist()


def _parse_csv_document(document: Document) -> Dict[str, str]:
    """Convert LangChain CSVLoader key-value text into structured metadata."""
    parsed: Dict[str, str] = dict(document.metadata)
    for line in document.page_content.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        parsed[key.strip()] = value.strip()
    return parsed


@lru_cache(maxsize=1)
def _build_vector_store() -> tuple[FAISS | None, List[Document]]:
    if not DATASET_PATH.exists():
        return None, []

    loader = CSVLoader(
        file_path=str(DATASET_PATH),
        encoding="utf-8-sig",
        csv_args={"delimiter": ",", "quotechar": '"'},
    )
    documents = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=80,
        length_function=len,
        separators=["\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(documents)

    for chunk in chunks:
        chunk.metadata.update(_parse_csv_document(chunk))

    if not chunks:
        return None, []

    embeddings = TfidfEmbeddings(chunks)
    vector_store = FAISS.from_documents(chunks, embeddings)
    return vector_store, chunks


def retrieve_waste_references(query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    """Retrieve the most relevant waste records through a LangChain FAISS retriever."""
    vector_store, chunks = _build_vector_store()
    if vector_store is None:
        return []

    results = vector_store.similarity_search_with_score(query, k=max(top_k, 0))
    references = []
    for document, distance in results:
        metadata = dict(document.metadata)
        metadata["retrieval_score"] = round(1.0 / (1.0 + float(distance)), 4)
        references.append(metadata)
    return references


RETRIEVAL_PROMPT = PromptTemplate(
    input_variables=["context", "question"],
    template="""You are WasteWise AI.

Use only the retrieved reference records below to ground your answer.
Do not contradict the waste category or authorized-handling requirements.
If the records do not support a fact, say that it is not specified.

Retrieved reference records:
{context}

Question:
{question}
""",
)


def format_retrieved_context(references: Iterable[Dict[str, Any]]) -> str:
    """Convert LangChain-retrieved records into prompt-safe context."""
    lines = []
    for index, record in enumerate(references, start=1):
        lines.append(
            f"{index}. Record: {record.get('record_id', 'Unknown')}\n"
            f"   Item/issue: {record.get('item_or_issue', '')}\n"
            f"   Description: {record.get('description', '')}\n"
            f"   Category: {record.get('waste_category', '')}\n"
            f"   Issue: {record.get('issue_type', '')}\n"
            f"   Priority: {record.get('priority', '')}\n"
            f"   Recommended team: {record.get('recommended_team', '')}\n"
            f"   Disposal guidance: {record.get('disposal_guidance', '')}"
        )
    return "\n".join(lines)


def build_retrieval_prompt(query: str, top_k: int = 3) -> str:
    """Build a LangChain PromptTemplate prompt from retrieved CSV records."""
    references = retrieve_waste_references(query, top_k=top_k)
    context = format_retrieved_context(references)
    return RETRIEVAL_PROMPT.format(context=context, question=query)
