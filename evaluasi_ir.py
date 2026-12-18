"""
evaluasi_ir.py - Modul evaluasi Information Retrieval (IR) dan tuning parameter mu
untuk Query Likelihood Language Model dengan Dirichlet smoothing pada koleksi dokumen.

Metrik yang dihitung:
- Precision@K (P@10, P@50)
- Average Precision (AP) dan Mean Average Precision (MAP)
- NDCG@10 (Normalized Discounted Cumulative Gain)
- Skor Kesamaan Label / Relevansi (skala 0 - 10.0)
"""
import math
import os
import re

QUERY_UJI_DEFAULT = {
    "pertanian": "pertanian padi petani pupuk organik sistem irigasi panen",
    "bencana_banjir": "banjir bandang hulu sungai hujan deras posko pengungsian sensor air",
    "kecerdasan_buatan": "kecerdasan buatan pembelajaran mesin jaringan saraf tiruan data",
    "kesehatan": "kesehatan tubuh pola makan olahraga teratur dokter puskesmas imunisasi",
    "pendidikan_daring": "pembelajaran daring mahasiswa dosen video konferensi kuliah internet",
    "ekonomi_digital": "perdagangan elektronik toko daring pembayaran digital umkm konsumen",
    "pariwisata": "pariwisata wisata alam budaya desa wisata pelancong destinasi",
    "energi_terbarukan": "energi terbarukan tenaga surya panas bumi emisi karbon baterai listrik",
    "transportasi": "transportasi publik kereta angkutan umum kemacetan lalu lintas pelabuhan",
    "keamanan_siber": "keamanan siber serangan peretas enkripsi data autentikasi jaringan",
}

KANDIDAT_MU_DEFAULT = (1.0, 5.0, 10.0, 25.0, 50.0, 100.0, 250.0, 500.0)


def ekstrak_label(nama_file):
    """Mengambil label topik dari nama berkas, misalnya dok_001_pertanian.txt -> pertanian."""
    dasar = os.path.splitext(os.path.basename(nama_file))[0]
    m = re.match(r"^dok_?\d+_(.+)$", dasar, flags=re.IGNORECASE)
    if m:
        return m.group(1)
    return dasar


def hitung_precision_at_k(relevan_list, k):
    if k <= 0 or not relevan_list:
        return 0.0
    potong = relevan_list[:k]
    return sum(potong) / len(potong)


def hitung_average_precision(relevan_list, total_relevan):
    if total_relevan <= 0:
        return 0.0
    jumlah_rel = 0
    total_prec = 0.0
    for i, rel in enumerate(relevan_list, 1):
        if rel:
            jumlah_rel += 1
            total_prec += jumlah_rel / i
    return total_prec / total_relevan


def hitung_ndcg_at_k(relevan_list, total_relevan, k=10):
    k_efektif = min(k, len(relevan_list))
    if k_efektif <= 0 or total_relevan <= 0:
        return 0.0
    dcg = sum((1.0 / math.log2(i + 1)) for i, rel in enumerate(relevan_list[:k_efektif], 1) if rel)
    ideal_hits = min(total_relevan, k_efektif)
    idcg = sum(1.0 / math.log2(i + 1) for i in range(1, ideal_hits + 1))
    return dcg / idcg if idcg > 0 else 0.0


def evaluasi_satu_mu(index, mu, query_map=None):
    """Mengevaluasi performa Query Likelihood LM pada nilai mu tertentu."""
    if query_map is None:
        query_map = QUERY_UJI_DEFAULT

    mu_lama = index.mu
    index.mu = float(mu)

    label_dok = {nama: ekstrak_label(nama) for nama in index.docs}
    rincian_query = []

    for topik_target, teks_query in query_map.items():
        total_relevan = sum(1 for lbl in label_dok.values() if lbl == topik_target)
        if total_relevan == 0:
            continue
        _, hasil = index.search(teks_query)
        relevan_list = [1 if label_dok[h["dokumen"]] == topik_target else 0 for h in hasil]

        p10 = hitung_precision_at_k(relevan_list, 10)
        p50 = hitung_precision_at_k(relevan_list, min(50, total_relevan))
        ap = hitung_average_precision(relevan_list, total_relevan)
        ndcg10 = hitung_ndcg_at_k(relevan_list, total_relevan, k=10)

        rincian_query.append({
            "topik": topik_target,
            "query": teks_query,
            "total_relevan": total_relevan,
            "p10": round(p10, 4),
            "p50": round(p50, 4),
            "ap": round(ap, 4),
            "ndcg10": round(ndcg10, 4),
            "skor_10": round(ap * 10.0, 2),
        })

    index.mu = mu_lama

    if not rincian_query:
        raise ValueError("Tidak ada dokumen yang cocok dengan daftar topik query uji.")

    n_q = len(rincian_query)
    mean_p10 = sum(r["p10"] for r in rincian_query) / n_q
    mean_p50 = sum(r["p50"] for r in rincian_query) / n_q
    mean_ap = sum(r["ap"] for r in rincian_query) / n_q
    mean_ndcg10 = sum(r["ndcg10"] for r in rincian_query) / n_q

    return {
        "mu": float(mu),
        "jumlah_query": n_q,
        "mean_p10": round(mean_p10, 4),
        "mean_p50": round(mean_p50, 4),
        "map": round(mean_ap, 4),
        "mean_ndcg10": round(mean_ndcg10, 4),
        "persen": round(mean_ap * 100.0, 2),
        "skor_skala_10": round(mean_ap * 10.0, 2),
        "rincian_query": rincian_query,
    }


def tuning_dirichlet_mu(index, kandidat_mu=KANDIDAT_MU_DEFAULT, query_map=None):
    """Melakukan tuning parameter mu (Dirichlet smoothing) dan memilih nilai mu optimal."""
    if index.N < 10:
        raise ValueError("Minimal diperlukan 10 dokumen terindeks untuk evaluasi IR.")

    hasil_mu = []
    for mu in kandidat_mu:
        hasil_mu.append(evaluasi_satu_mu(index, mu, query_map=query_map))

    terbaik = max(hasil_mu, key=lambda x: (x["map"], x["mean_p10"], x["mean_ndcg10"], -abs(x["mu"] - 25.0)))
    return {
        "hasil_tuning": hasil_mu,
        "terbaik": terbaik,
        "total_dokumen": index.N,
        "total_token": index.total,
    }
