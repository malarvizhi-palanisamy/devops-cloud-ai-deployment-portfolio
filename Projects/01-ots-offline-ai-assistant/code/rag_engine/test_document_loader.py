from pathlib import Path

from rag_engine.document_loader import load_document


TEST_DIR = Path("test_documents")


def test_file(filename: str):
    file_path = TEST_DIR / filename

    print("\n" + "=" * 70)
    print(f"Testing: {file_path}")
    print("=" * 70)

    try:
        documents = load_document(str(file_path))

        print(f"Documents loaded: {len(documents)}")

        for index, document in enumerate(documents, start=1):
            print(f"\n--- Document {index} ---")
            print("Metadata:")
            print(document.metadata)

            print("\nContent preview:")
            print(document.page_content[:500])

    except Exception as exc:
        print(f"ERROR: {exc}")


if __name__ == "__main__":

    test_files = [
        "sample.pdf",
        "sample.docx",
        "sample.xlsx",
        "sample.xls",
        "sample.pptx",
        "sample.csv",
        "sample.txt",
    ]

    for filename in test_files:
        file_path = TEST_DIR / filename

        if file_path.exists():
            test_file(filename)
        else:
            print(f"\nSkipping missing file: {filename}")
