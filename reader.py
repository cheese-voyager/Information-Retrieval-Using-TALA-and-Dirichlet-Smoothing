"""
reader.py - Modul pembaca dokumen (.txt, .pdf, .doc, .docx) dan pendaftar file direktori.
"""
import os
import shutil
import subprocess
import tempfile

SUPPORTED_EXT = (".txt", ".pdf", ".doc", ".docx")


def list_files(folder):
    """Mengembalikan daftar file yang didukung pada sebuah folder (tidak rekursif).
    Setiap elemen: dict(nama, ekstensi, ukuran_kb, path)."""
    hasil = []
    for nama in sorted(os.listdir(folder)):
        path = os.path.join(folder, nama)
        ext = os.path.splitext(nama)[1].lower()
        if os.path.isfile(path) and ext in SUPPORTED_EXT:
            hasil.append({
                "nama": nama,
                "ekstensi": ext,
                "ukuran_kb": round(os.path.getsize(path) / 1024, 2),
                "path": path,
            })
    return hasil


def read_txt(path):
    for enc in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            with open(path, "r", encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    return ""


def read_pdf(path):
    from pypdf import PdfReader
    reader = PdfReader(path)
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def read_docx(path):
    import docx
    d = docx.Document(path)
    teks = [p.text for p in d.paragraphs]
    for tabel in d.tables:
        for baris in tabel.rows:
            teks.extend(sel.text for sel in baris.cells)
    return "\n".join(teks)


def read_doc(path):
    """Membaca .doc (format biner lama). Urutan percobaan:
    1) antiword  2) LibreOffice (soffice --headless)  3) Microsoft Word via pywin32 (Windows)."""
    if shutil.which("antiword"):
        out = subprocess.run(["antiword", path], capture_output=True, text=True)
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        for kandidat in (r"C:\Program Files\LibreOffice\program\soffice.exe",
                         r"C:\Program Files (x86)\LibreOffice\program\soffice.exe"):
            if os.path.exists(kandidat):
                soffice = kandidat
    if soffice:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([soffice, "--headless", "--convert-to", "txt:Text",
                            "--outdir", tmp, path], capture_output=True, timeout=120)
            hasil = os.path.join(tmp, os.path.splitext(os.path.basename(path))[0] + ".txt")
            if os.path.exists(hasil):
                return read_txt(hasil)
    try:  # Windows + Microsoft Word terpasang
        import win32com.client
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        doc = word.Documents.Open(os.path.abspath(path))
        teks = doc.Content.Text
        doc.Close(False)
        word.Quit()
        return teks
    except Exception:
        pass
    raise RuntimeError("File .doc tidak dapat dibaca. Pasang antiword / LibreOffice / Microsoft Word.")


def read_document(path):
    """Membaca satu dokumen sesuai ekstensinya dan mengembalikan teks mentah."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".txt":
        return read_txt(path)
    if ext == ".pdf":
        return read_pdf(path)
    if ext == ".docx":
        return read_docx(path)
    if ext == ".doc":
        return read_doc(path)
    raise ValueError(f"Ekstensi {ext} tidak didukung")
