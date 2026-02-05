"""
Specialized Financial Table Extractor
Extracts only Balance Sheet, Profit & Loss, and Cash Flow tables
"""
import camelot
from src.table_config import get_pages_for_extraction, COMPANY_TABLE_CONFIG

def classify_table(table_df, page_num, company_name):
    """
    Classify if a table is Balance Sheet, Profit & Loss, or Cash Flow
    Returns: table_type, is_financial_statement
    """
    table_text = str(table_df).lower()
    
    # Check for Balance Sheet keywords
    if any(keyword in table_text for keyword in ['balance sheet', 'assets', 'liabilities', 'equity', 'total assets']):
        return "balance_sheet", True
    
    # Check for Profit & Loss keywords  
    if any(keyword in table_text for keyword in ['profit and loss', 'income statement', 'revenue', 'net profit', 'earnings', 'ebitda']):
        return "profit_loss", True
    
    # Check for Cash Flow keywords
    if any(keyword in table_text for keyword in ['cash flow', 'operating activities', 'investing activities', 'financing activities']):
        return "cash_flow", True
    
    return "other", False

def extract_financial_tables(pdf_path, company_name="default", extract_all_pages=False):
    """
    Extract only financial statement tables (Balance Sheet, P&L, Cash Flow)
    from specific pages defined in table_config, or from all pages if extract_all_pages=True
    """
    financial_tables = {
        "balance_sheet": [],
        "profit_loss": [],
        "cash_flow": [],
        "metadata": []
    }
    
    try:
        # Get pages to extract for this company
        if extract_all_pages:
            pages = "all"
            print(f"   [INFO] Extracting tables from ALL pages")
        else:
            pages = get_pages_for_extraction(company_name)
            print(f"   [INFO] Extracting tables from pages: {pages}")
        
        tables = None
        
        # Try lattice flavor first (works better for structured tables)
        try:
            print(f"   [INFO] Attempting extraction with 'lattice' flavor...")
            tables = camelot.read_pdf(pdf_path, pages=pages, flavor="lattice")
            if tables and len(tables) > 0:
                print(f"   [OK] Lattice flavor found {len(tables)} tables")
        except Exception as e:
            print(f"   [WARNING] Lattice flavor failed: {str(e)[:100]}")
        
        # If lattice didn't work or found nothing, try stream flavor (more flexible)
        if not tables or len(tables) == 0:
            print(f"   [INFO] Attempting extraction with 'stream' flavor...")
            try:
                tables = camelot.read_pdf(pdf_path, pages=pages, flavor="stream")
                if tables and len(tables) > 0:
                    print(f"   [OK] Stream flavor found {len(tables)} tables")
            except Exception as e:
                print(f"   [WARNING] Stream flavor failed: {str(e)[:100]}")
        
        if not tables or len(tables) == 0:
            print(f"   [WARNING] No tables found with either flavor")
            return financial_tables
        
        print(f"   [OK] Found {len(tables)} total tables")
        
        financial_count = 0
        for i, table in enumerate(tables):
            try:
                df = table.df
                if df.empty:
                    continue
                    
                page_num = int(table.page) if isinstance(table.page, str) else table.page
                
                # Classify the table
                table_type, is_financial = classify_table(df, page_num, company_name)
                
                if is_financial:
                    financial_count += 1
                    table_data = {
                        "table_id": financial_count,
                        "type": table_type,
                        "page": page_num,
                        "data": df.to_dict('records'),
                        "shape": df.shape
                    }
                    
                    if table_type == "balance_sheet":
                        financial_tables["balance_sheet"].append(table_data)
                    elif table_type == "profit_loss":
                        financial_tables["profit_loss"].append(table_data)
                    elif table_type == "cash_flow":
                        financial_tables["cash_flow"].append(table_data)
                    
                    financial_tables["metadata"].append({
                        "table_id": financial_count,
                        "type": table_type,
                        "page": page_num,
                        "rows": df.shape[0],
                        "columns": df.shape[1]
                    })
                    print(f"   [+] Page {page_num}: Found {table_type} table ({df.shape[0]}x{df.shape[1]})")
            except Exception as e:
                print(f"   [ERROR] Processing table {i}: {str(e)[:100]}")
                continue
        
        print(f"   [OK] Extracted {financial_count} financial statement tables:")
        print(f"        - Balance Sheets: {len(financial_tables['balance_sheet'])}")
        print(f"        - P&L Statements: {len(financial_tables['profit_loss'])}")
        print(f"        - Cash Flow Statements: {len(financial_tables['cash_flow'])}")
        
    except Exception as e:
        print(f"   [ERROR] Error extracting tables: {e}")
    
    return financial_tables

def financial_tables_to_text(financial_tables):
    """
    Convert financial tables to text format for RAG pipeline
    """
    text_lines = []
    
    for bs_table in financial_tables.get("balance_sheet", []):
        page = bs_table["page"]
        text_lines.append({
            "text": f"BALANCE SHEET (Page {page})",
            "page": page,
            "type": "balance_sheet"
        })
        for row in bs_table.get("data", []):
            row_text = " | ".join(str(v) for v in row.values() if v)
            if row_text.strip():
                text_lines.append({
                    "text": row_text,
                    "page": page,
                    "type": "balance_sheet"
                })
    
    for pl_table in financial_tables.get("profit_loss", []):
        page = pl_table["page"]
        text_lines.append({
            "text": f"PROFIT & LOSS (Page {page})",
            "page": page,
            "type": "profit_loss"
        })
        for row in pl_table.get("data", []):
            row_text = " | ".join(str(v) for v in row.values() if v)
            if row_text.strip():
                text_lines.append({
                    "text": row_text,
                    "page": page,
                    "type": "profit_loss"
                })
    
    for cf_table in financial_tables.get("cash_flow", []):
        page = cf_table["page"]
        text_lines.append({
            "text": f"CASH FLOW (Page {page})",
            "page": page,
            "type": "cash_flow"
        })
        for row in cf_table.get("data", []):
            row_text = " | ".join(str(v) for v in row.values() if v)
            if row_text.strip():
                text_lines.append({
                    "text": row_text,
                    "page": page,
                    "type": "cash_flow"
                })
    
    return text_lines
