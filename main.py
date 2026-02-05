# import json
# import time
# import pandas as pd

# from src.config import *
# from src.s3_utils import upload_json, upload_csv
# from src.textract_ocr import start_job, fetch_results
# from src.preprocess import extract_lines
# from src.chunking import create_chunks
# from src.vector_store import build_store
# from src.rag_pipeline import build_rag
# from src.evaluate import run_evaluation

# def main():
#     job_id = start_job(S3_BUCKET, INPUT_KEY)
#     time.sleep(60)

#     blocks = fetch_results(job_id)
#     upload_json(S3_BUCKET, OUTPUT_PREFIX + "textract_output.json", blocks)

#     lines = extract_lines(blocks)
#     upload_json(S3_BUCKET, OUTPUT_PREFIX + "cleaned_text.json", lines)

#     chunks = create_chunks(lines, CHUNK_SIZE, CHUNK_OVERLAP)
#     upload_json(
#         S3_BUCKET,
#         OUTPUT_PREFIX + "chunks.json",
#         [{"content": c.page_content, "metadata": c.metadata} for c in chunks]
#     )

#     store = build_store(chunks)
#     qa_chain = build_rag(store, TOP_K)

#     with open(EVAL_QUESTIONS_PATH) as f:
#         questions = json.load(f)

#     results = run_evaluation(qa_chain, questions)
#     upload_json(S3_BUCKET, OUTPUT_PREFIX + "rag_answers.json", results)

#     df = pd.DataFrame(results)
#     upload_csv(S3_BUCKET, OUTPUT_PREFIX + "evaluation_results.csv", df)

#     print("✅ End-to-end pipeline completed. Outputs stored in S3.")

# if __name__ == "__main__":
#     main()



import json
import pandas as pd
import os

from src.config import *
from src.s3_utils import upload_json, upload_csv
from src.table_extractor import extract_financial_tables, financial_tables_to_text
from src.preprocess import normalize_lines
from src.chunking import create_chunks
from src.vector_store import build_store
from src.rag_pipeline import build_rag
from src.evaluate import run_evaluation

def main():
    # LOCAL PDF - ensure it exists
    LOCAL_PDF = r"C:\Users\surya prakash\Downloads\INFY.pdf"
    
    # Company name for table configuration lookup
    COMPANY_NAME = "INFY"  # Change this for different companies
    
    if not os.path.exists(LOCAL_PDF):
        print(f"[ERROR] PDF not found at {LOCAL_PDF}")
        print(f"   Available downloads: {os.listdir(os.path.dirname(LOCAL_PDF)) if os.path.exists(os.path.dirname(LOCAL_PDF)) else 'Directory not found'}")
        return

    print(f"[1] Extracting financial tables from {COMPANY_NAME} PDF...")
    financial_tables = extract_financial_tables(LOCAL_PDF, COMPANY_NAME)
    
    # If no tables found, try extracting from all pages
    if len(financial_tables.get("metadata", [])) == 0:
        print("[1b] No tables found on specified pages. Trying all pages...")
        financial_tables = extract_financial_tables(LOCAL_PDF, COMPANY_NAME, extract_all_pages=True)
    
    print("[2] Converting tables to text format...")
    all_lines = financial_tables_to_text(financial_tables)
    upload_json(S3_BUCKET, "cleaned_text.json", all_lines)
    print(f"   [OK] Extracted {len(all_lines)} text lines from financial statements")

    # Check if we have any content to process
    if len(all_lines) == 0:
        print("\n[WARNING] No financial tables extracted from PDF.")
        print("   Please verify the PDF contains Balance Sheet, P&L, or Cash Flow tables.")
        return

    print("[3] Chunking documents...")
    chunks = create_chunks(all_lines, CHUNK_SIZE, CHUNK_OVERLAP)
    upload_json(
        S3_BUCKET,
        "chunks.json",
        [{"content": c.page_content, "metadata": c.metadata} for c in chunks]
    )
    print(f"   [OK] Created {len(chunks)} chunks")

    if len(chunks) == 0:
        print("\n[WARNING] No chunks created. Cannot build vector store.")
        return

    print("[4] Building vector store...")
    store = build_store(chunks)
    print("   [OK] Vector store built with embeddings")
    
    print("[5] Building RAG chain...")
    qa_chain = build_rag(store)
    print("   [OK] RAG chain ready")

    print("[6] Loading evaluation questions...")
    with open(EVAL_QUESTIONS_PATH) as f:
        questions = json.load(f)
    print(f"   [OK] Loaded {len(questions)} questions")

    print("[7] Running evaluation...")
    results = run_evaluation(qa_chain, questions)

    upload_json(S3_BUCKET, "rag_answers.json", results)
    upload_csv(S3_BUCKET, "evaluation_results.csv", pd.DataFrame(results))

    print("\n[SUCCESS] Pipeline completed successfully!")
    print("[INFO] All outputs saved to ./outputs/")
    
    # Save financial tables summary
    summary = {
        "company": COMPANY_NAME,
        "balance_sheets": len(financial_tables.get("balance_sheet", [])),
        "profit_loss_statements": len(financial_tables.get("profit_loss", [])),
        "cash_flow_statements": len(financial_tables.get("cash_flow", [])),
        "total_tables": len(financial_tables.get("metadata", [])),
        "table_details": financial_tables.get("metadata", [])
    }
    upload_json(S3_BUCKET, "financial_tables_summary.json", summary)
    print(f"[INFO] Financial tables summary saved")

if __name__ == "__main__":
    main()
