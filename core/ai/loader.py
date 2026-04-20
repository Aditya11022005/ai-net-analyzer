import os
import fitz  # PyMuPDF

def load_books(books_dir):
    """
    Load .txt and .pdf files from a directory and return a list of {title, content} dicts.
    """
    knowledge_base = []
    if not os.path.exists(books_dir):
        os.makedirs(books_dir)
        return knowledge_base

    for filename in os.listdir(books_dir):
        path = os.path.join(books_dir, filename)
        content = ""
        
        if filename.endswith(".pdf"):
            try:
                doc = fitz.open(path)
                for page in doc:
                    content += page.get_text()
                doc.close()
            except Exception as e:
                print(f"Error reading PDF {filename}: {e}")
        
        elif filename.endswith(".txt"):
            try:
                with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception as e:
                print(f"Error reading TXT {filename}: {e}")
        
        if content.strip():
            knowledge_base.append({
                "title": filename,
                "content": content
            })
            
    return knowledge_base
