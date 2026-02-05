from langchain_text_splitters import RecursiveCharacterTextSplitter

def create_chunks(lines, size, overlap):
    texts = [f"(Page {l['page']}) {l['text']}" for l in lines]

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=size,
        chunk_overlap=overlap
    )

    return splitter.create_documents(texts)
