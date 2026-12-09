
def extract_text(uploaded_file):
    name = getattr(uploaded_file, "name", "").lower()
    raw = uploaded_file.getvalue() if hasattr(uploaded_file,"getvalue") else uploaded_file.read()
    if name.endswith(".txt"):
        for enc in ("utf-8-sig","utf-8","latin-1"):
            try: return raw.decode(enc)
            except UnicodeDecodeError: pass
        raise ValueError("Could not decode TXT file.")
    if name.endswith(".pdf"):
        try:
            import io
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw))
            return "\n\n".join(page.extract_text() or "" for page in reader.pages).strip()
        except ImportError as exc: raise RuntimeError("Install pypdf to read PDF files.") from exc
        except Exception as exc: raise ValueError(f"PDF extraction failed: {exc}") from exc
    raise ValueError("Only TXT and PDF files are supported.")
