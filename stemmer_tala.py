"""
stemmer_tala.py - Porter Stemmer untuk Bahasa Indonesia (adaptasi aturan Tala, 2003).
Dibuat sendiri (tanpa library stemming) agar setiap langkah dapat dijelaskan.

Urutan langkah yang dipakai:
  1. hapus partikel            : -kah, -lah, -pun
  2. hapus kata ganti milik    : -ku, -mu, -nya
  3. hapus akhiran turunan     : -kan, -an
  4. hapus awalan orde pertama : meng-, meny-, men-, mem-, me-, peng-, peny-, pen-, pem-, di-, ter-, ke-
  5. hapus awalan orde kedua   : ber-, per-, be-, pe-
  6. hapus akhiran -i          : hanya bila pada langkah 4/5 ada awalan yang dihapus
Syarat tiap penghapusan: sisa kata harus memiliki minimal 2 huruf vokal (ukuran/measure >= 2).
"""

VOKAL = set("aiueo")
MIN_MEASURE = 2

# Kata yang tidak boleh dipotong (diawali di-/ke-/pe- dst. tetapi sudah kata dasar/serapan)
DILINDUNGI = {
    "digital", "dinas", "disiplin", "diskusi", "distribusi", "direktur", "dimensi", "divisi", "dinamis",
    "diagram", "diagnosis", "kerja", "keluarga", "keluar", "kembali", "kecil", "kepala", "kebun", "kertas",
    "teknologi", "informasi", "universitas", "pemerintah", "peran", "perang", "perlu", "pesat", "pelanggan",
}
# Pengecualian morfologi: bentuk antara -> kata dasar yang benar
KATA_KHUSUS = {"pendidikan": "didik", "pendidik": "didik", "pengembang": "kembang", "pengembangan": "kembang",
               "terendam": "rendam", "bencana": "bencana", "mengguyur": "guyur"}
PENGECUALIAN = {"belajar": "ajar", "pelajar": "ajar", "pelanggan": "langgan"}


def measure(kata):
    """Ukuran kata = jumlah huruf vokal."""
    return sum(1 for h in kata if h in VOKAL)


def _ok(sisa):
    return measure(sisa) >= MIN_MEASURE


def _hapus_akhiran(kata, daftar):
    for suf in daftar:
        if kata.endswith(suf) and _ok(kata[:-len(suf)]):
            return kata[:-len(suf)], True
    return kata, False


def _awalan_pertama(kata):
    """Awalan orde pertama beserta aturan peluluhan (meny->s, men->t, mem->p, ...)."""
    def vokal(s):
        return len(s) > 0 and s[0] in VOKAL
    aturan = [("meng", "", False), ("meny", "s", True), ("men", "t", True), ("mem", "p", True),
              ("me", "", False), ("peng", "", False), ("peny", "s", True), ("pen", "t", True),
              ("pem", "p", True), ("di", "", False), ("ter", "", False), ("ke", "", False)]
    for awalan, luluh, perlu_vokal in aturan:
        if kata.startswith(awalan):
            sisa = kata[len(awalan):]
            kandidat = (luluh + sisa) if (perlu_vokal and vokal(sisa)) else sisa
            if _ok(kandidat):
                return kandidat, True
    return kata, False


def _awalan_kedua(kata):
    for awalan in ("ber", "per", "be", "pe"):
        if kata.startswith(awalan) and _ok(kata[len(awalan):]):
            return kata[len(awalan):], True
    return kata, False


def stem(kata, rinci=False):
    """Mengembalikan kata dasar. Bila rinci=True, mengembalikan juga daftar langkah yang terjadi."""
    langkah = []
    asal = kata
    if kata in KATA_KHUSUS:
        return (KATA_KHUSUS[kata], ["kata khusus"]) if rinci else KATA_KHUSUS[kata]
    if kata in DILINDUNGI or measure(kata) < MIN_MEASURE + 1:
        return (kata, langkah) if rinci else kata
    for nama, daftar in (("partikel", ("kah", "lah", "pun")), ("kata ganti milik", ("nya", "ku", "mu"))):
        baru, ya = _hapus_akhiran(kata, daftar)
        if ya:
            langkah.append(f"{nama}: {kata} -> {baru}"); kata = baru
    baru, ya = _hapus_akhiran(kata, ("kan", "an"))
    if ya:
        langkah.append(f"akhiran: {kata} -> {baru}"); kata = baru
    ada_awalan = False
    baru, ya = _awalan_pertama(kata)
    if ya:
        langkah.append(f"awalan orde 1: {kata} -> {baru}"); kata = baru; ada_awalan = True
    if kata in PENGECUALIAN:
        langkah.append(f"pengecualian: {kata} -> {PENGECUALIAN[kata]}"); kata = PENGECUALIAN[kata]
    else:
        baru, ya = _awalan_kedua(kata)
        if ya:
            langkah.append(f"awalan orde 2: {kata} -> {baru}"); kata = baru; ada_awalan = True
            if kata in PENGECUALIAN:
                kata = PENGECUALIAN[kata]
    if ada_awalan:
        baru, ya = _hapus_akhiran(kata, ("i",))
        if ya:
            langkah.append(f"akhiran -i: {kata} -> {baru}"); kata = baru
    return (kata, langkah) if rinci else kata
