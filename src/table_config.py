"""
Financial Table Configuration for Multiple Companies
Specifies page numbers for Balance Sheet, Profit & Loss, and Cash Flow extraction
"""

COMPANY_TABLE_CONFIG = {
    "BBOX": {
        "balance_sheet": [37, 115, 163],
        "profit_loss": [116, 164],
        "cash_flow": [118, 119, 166, 167],
        "ignore_pages": [97, 99, 104, 117, 129, 130, 133, 135, 137, 142, 145, 154, 165, 204, 220, 221]
    },
    "LTIMindtree": {
        "balance_sheet": [154, 192],
        "profit_loss": [154, 192],
        "cash_flow": [155, 193],
        "ignore_pages": [78, 84, 93, 99, 104, 108, 123, 131, 138, 156, 162, 164, 172, 174, 182, 183, 193, 200, 203, 223, 221, 219, 215]
    },
    "PersistentSystems": {
        "balance_sheet": [170, 224],
        "profit_loss": [170, 224],
        "cash_flow": [171, 225],
        "ignore_pages": [226, 277]
    },
    "INFY": {
        "balance_sheet": [195, 196, 275, 276],
        "profit_loss": [197, 198, 277, 278],
        "cash_flow": [204, 205, 284, 285],
        "ignore_pages": [261, 262, 263, 250, 251, 256]
    },
    "TCS": {
        "balance_sheet": [181, 253],
        "profit_loss": [182, 254],
        "cash_flow": [185, 186, 257, 258],
        "ignore_pages": [59, 70, 96, 97, 208, 74, 77, 89, 90, 133, 149]
    },
    "HCL_Tech": {
        "balance_sheet": [308, 309, 382, 383],
        "profit_loss": [310, 384, 385],
        "cash_flow": [160, 165, 313, 314, 388, 389],
        "ignore_pages": [153, 156, 161, 162, 167, 203, 204, 154, 155, 157, 158, 159, 211]
    },
    "TechMahindra": {
        "balance_sheet": [468, 586],
        "profit_loss": [469, 587],
        "cash_flow": [470, 471, 588, 589, 449],
        "ignore_pages": [125, 140, 322, 323, 324, 325, 326, 327, 328, 329, 124, 137, 139, 141, 144]
    },
    "Wipro": {
        "balance_sheet": [187, 188, 285, 286],
        "profit_loss": [189, 190, 287, 288],
        "cash_flow": [193, 194, 291, 292, 399, 400],
        "ignore_pages": [400]
    },
    "Mphasis": {
        "balance_sheet": [46, 47, 182, 183],
        "profit_loss": [48, 184],
        "cash_flow": [52, 53, 188, 189],
        "ignore_pages": [234, 233, 230, 229, 227, 226, 236, 235, 232, 231]
    },
    "Coforge": {
        "balance_sheet": [162, 234, 84, 120],
        "profit_loss": [163, 235, 84, 120],
        "cash_flow": [288, 86, 122],
        "ignore_pages": [14, 29, 36, 52, 59, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 11, 12, 28, 41, 48, 67, 68, 70, 71, 72, 73]
    }
}

# Get all pages for a company that should be extracted (financial statements only)
def get_financial_pages(company_name):
    """Returns list of pages to extract for financial statements"""
    if company_name not in COMPANY_TABLE_CONFIG:
        return []
    
    config = COMPANY_TABLE_CONFIG[company_name]
    financial_pages = set()
    financial_pages.update(config.get("balance_sheet", []))
    financial_pages.update(config.get("profit_loss", []))
    financial_pages.update(config.get("cash_flow", []))
    
    return sorted(list(financial_pages))

# Get page ranges for camelot extraction
def get_pages_for_extraction(company_name):
    """Returns comma-separated page string for camelot"""
    pages = get_financial_pages(company_name)
    if not pages:
        return "all"
    return ",".join(str(p) for p in pages)
