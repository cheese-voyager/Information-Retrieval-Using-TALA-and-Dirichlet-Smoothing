"""
preprocessing.py - Tahap preprocessing teks bahasa Indonesia:
case folding -> tokenizing -> filtering (stopword removal) -> stemming (Porter Stemmer Bahasa Indonesia / Tala).
"""
import re
from collections import Counter
from stemmer_tala import stem as tala_stem
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

STOPWORDS = set(StopWordRemoverFactory().get_stop_words())
_cache = {}


def case_folding(teks):
    """Mengubah seluruh huruf menjadi huruf kecil."""
    return teks.lower()


def tokenizing(teks):
    """Memecah teks menjadi token; hanya huruf a-z yang dipertahankan (angka, tanda baca dibuang)."""
    return re.findall(r"[a-z]+", teks)


def filtering(tokens, min_len=2):
    """Membuang stopword dan token yang terlalu pendek."""
    return [t for t in tokens if t not in STOPWORDS and len(t) >= min_len]


def stem_kata(kata):
    if kata not in _cache:
        _cache[kata] = tala_stem(kata)
    return _cache[kata]


def stemming(tokens):
    """Mengubah tiap token menjadi kata dasar. Mengembalikan (daftar_kata_dasar, pasangan_unik)."""
    stemmed = [stem_kata(t) for t in tokens]
    pasangan = sorted({(t, stem_kata(t)) for t in tokens})
    return stemmed, pasangan


def preprocess(teks):
    """Menjalankan seluruh tahap dan mengembalikan hasil tiap tahap."""
    folded = case_folding(teks)
    tokens = tokenizing(folded)
    filtered = filtering(tokens)
    stemmed, pasangan = stemming(filtered)
    return {
        "case_folding": folded,
        "tokenizing": tokens,
        "filtering": filtered,
        "stemming": stemmed,
        "pasangan_stem": pasangan,           # (kata asal, kata dasar) unik
        "frekuensi": Counter(stemmed),       # kata dasar -> jumlah
    }
