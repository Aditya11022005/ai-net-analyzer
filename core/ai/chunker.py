import re

def split_text(text, chunk_size=300):
    """
    Split text into chunks of roughly chunk_size words.
    """
    # Clean text: remove excessive whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    words = text.split(' ')
    
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunk_words = words[i:i + chunk_size]
        chunks.append(' '.join(chunk_words))
        
    return chunks

def process_knowledge_base(knowledge_base):
    """
    Convert a list of documents into a flat list of chunks with metadata.
    """
    all_chunks = []
    for doc in knowledge_base:
        chunks = split_text(doc['content'])
        for chunk in chunks:
            if len(chunk) > 50: # Ignore very small chunks
                all_chunks.append({
                    "source": doc['title'],
                    "text": chunk
                })
    return all_chunks
