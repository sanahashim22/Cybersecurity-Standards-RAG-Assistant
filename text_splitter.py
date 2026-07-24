
from config import CHUNK_SIZE, CHUNK_OVERLAP
def split_text(text, chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP):
    text = text.replace("\r\n", "\n")
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    raw_chunks = []
    current = ""
    for para in paragraphs:
        if len(para) > chunk_size:
            if current:
                raw_chunks.append(current)
                current = ""
            step = max(chunk_size - chunk_overlap, 1)
            for i in range(0, len(para), step):
                raw_chunks.append(para[i:i + chunk_size])
            continue
        if len(current) + len(para) + 1 <= chunk_size:
            current = f"{current}\n{para}".strip()
        else:
            if current:
                raw_chunks.append(current)
            current = para
    if current:
        raw_chunks.append(current)
    overlapped = []
    for i, chunk in enumerate(raw_chunks):
        if i == 0:
            overlapped.append(chunk)
        else:
            prev_tail = raw_chunks[i - 1][-chunk_overlap:]
            overlapped.append(f"{prev_tail}\n{chunk}".strip())
    return overlapped
