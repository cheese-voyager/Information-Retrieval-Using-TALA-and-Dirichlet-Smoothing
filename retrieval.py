"""
retrieval.py - Mesin temu balik: Query Likelihood Language Model dengan Dirichlet smoothing.

  P(t|C)    = cf(t) / total_token_koleksi
  P(t|D)    = ( f(t,D) + mu * P(t|C) ) / ( |D| + mu )
  skor(Q,D) = log P(Q|D) = sum_{t in Q} qtf(t) * log P(t|D)      (makin mendekati 0 = makin mirip)
"""
import math
import os
from collections import Counter

from reader import read_document
from preprocessing import preprocess

MU_DEFAULT = 25.0


class LMIndex:
    def __init__(self, mu=MU_DEFAULT):
        self.mu = mu
        self.docs = {}
        self.cf = Counter()
        self.total = 0

    def add_document(self, path):
        teks = read_document(path)
        hasil = preprocess(teks)
        nama = os.path.basename(path)
        self.docs[nama] = {"path": path, "teks": teks, "pre": hasil,
                           "tf": hasil["frekuensi"], "panjang": len(hasil["stemming"])}
        return nama

    def build(self):
        """Menghitung cf (frekuensi term pada seluruh koleksi) dan total token koleksi."""
        self.cf = Counter()
        for d in self.docs.values():
            self.cf.update(d["tf"])
        self.total = sum(d["panjang"] for d in self.docs.values())

    @property
    def N(self):
        return len(self.docs)

    def p_koleksi(self, term):
        return self.cf.get(term, 0) / self.total if self.total else 0.0

    def p_dokumen(self, term, d):
        f = d["tf"].get(term, 0)
        return (f + self.mu * self.p_koleksi(term)) / (d["panjang"] + self.mu)

    def search(self, query):
        """Mengembalikan (term query yang dipakai, hasil terurut). Term yang tidak ada di seluruh
        koleksi (cf = 0) diabaikan karena P(t|C) = 0 membuat log tidak terdefinisi."""
        qtf = Counter(preprocess(query)["stemming"])
        q_terms = [t for t in qtf if self.cf.get(t, 0) > 0]
        diabaikan = [t for t in qtf if self.cf.get(t, 0) == 0]
        hasil = []
        for nama, d in self.docs.items():
            rinci = {}
            for t in q_terms:
                p = self.p_dokumen(t, d)
                rinci[t] = {"f": d["tf"].get(t, 0), "pc": self.p_koleksi(t), "pd": p,
                            "log": qtf[t] * math.log(p)}
            skor = sum(v["log"] for v in rinci.values())
            hasil.append({"dokumen": nama, "skor": skor, "prob": math.exp(skor), "rinci": rinci,
                          "panjang": d["panjang"]})
        hasil.sort(key=lambda x: (-x["skor"], x["dokumen"]))
        for i, h in enumerate(hasil, 1):
            h["peringkat"] = i
        self.diabaikan = diabaikan
        return q_terms, hasil
