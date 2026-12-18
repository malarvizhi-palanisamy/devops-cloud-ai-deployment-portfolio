from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


# Chunking configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


def split_documents(documents: List[Document]) -> List[Document]:
    """
    Split loaded documents into smaller chunks for embedding and retrieval.

    The original document metadata is preserved automatically by
    LangChain's RecursiveCharacterTextSplitter.
    """

    if not documents:
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            "",
        ],
        length_function=len,
        is_separator_regex=False,
    )

    chunks = splitter.split_documents(documents)

    # Add a sequential chunk identifier within each source document.
    source_counters = {}

    for chunk in chunks:
        source = chunk.metadata.get("source", "unknown")

        source_counters[source] = source_counters.get(source, 0) + 1

        chunk.metadata["chunk_id"] = source_counters[source]

    return chunks
