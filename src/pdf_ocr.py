import camelot
import pdfplumber
import warnings
import os
import io
warnings.filterwarnings('ignore')

try:
    import pytesseract
    import fitz  # PyMuPDF
    import numpy as np
    from PIL import Image
    PYTESSERACT_AVAILABLE = True
except ImportError as e:
    PYTESSERACT_AVAILABLE = False
    print(f"⚠️  OCR dependencies not available: {e}")

def extract_text_with_pdfplumber(pdf_path):
    """Extract text from PDF using pdfplumber"""
    lines = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            total_pages = len(pdf.pages)
            print(f"   [INFO] Total pages: {total_pages}")
            
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text:
                    for line in text.split("\n"):
                        if line.strip():  # Only add non-empty lines
                            lines.append({
                                "text": line.strip(),
                                "page": i + 1
                            })
    except Exception as e:
        print(f"   [ERROR] Error extracting text with pdfplumber: {e}")
    
    return lines

def extract_text_with_ocr(pdf_path):
    """Extract text from scanned PDF using Tesseract OCR via PyMuPDF"""
    if not PYTESSERACT_AVAILABLE:
        print("   [WARNING] pytesseract or PyMuPDF not installed - skipping OCR")
        return []
    
    lines = []
    try:
        print("   [INFO] Performing OCR on scanned PDF...")
        pdf_document = fitz.open(pdf_path)
        
        for page_num in range(len(pdf_document)):
            page = pdf_document[page_num]
            
            # Render page to image
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom for better OCR
            img_data = pix.tobytes("ppm")
            img = Image.open(io.BytesIO(img_data))
            
            # Perform OCR
            text = pytesseract.image_to_string(img)
            if text.strip():
                for line in text.split("\n"):
                    if line.strip():
                        lines.append({
                            "text": line.strip(),
                            "page": page_num + 1
                        })
        
        pdf_document.close()
        print(f"   [OK] OCR processed {len(pdf_document)} pages")
    except Exception as e:
        print(f"   [ERROR] Error during OCR: {e}")
    
    return lines

def extract_tables_with_camelot(pdf_path):
    """Extract tables from PDF using Camelot"""
    table_lines = []
    try:
        tables = camelot.read_pdf(pdf_path, pages="all", flavor="lattice")
        print(f"   [INFO] Tables found: {len(tables)}")
        
        for table in tables:
            df = table.df
            page_num = int(table.page) if isinstance(table.page, str) else table.page
            for row_idx, row in enumerate(df.values):
                row_text = " | ".join(str(cell).strip() for cell in row if str(cell).strip())
                if row_text:  # Only add non-empty rows
                    table_lines.append({
                        "text": row_text,
                        "page": page_num
                    })
    except Exception as e:
        print(f"   [ERROR] Error extracting tables: {e}")

    return table_lines
