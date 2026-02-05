def normalize_lines(lines):
    return [
        {"text": l["text"].strip(), "page": l["page"]}
        for l in lines if l["text"].strip()
    ]
