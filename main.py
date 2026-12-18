"""
main.py - Aplikasi Temu Balik Dokumen Berbahasa Indonesia (PyQt5)
Stemming : Porter Stemmer Bahasa Indonesia (Tala)
Retrieval: Query Likelihood Language Model + Dirichlet Smoothing
Referensi visual: Design.md (VS Code Light / Zotero inspired flat hierarchy)
"""
import math
import os
import sys
import time
from collections import Counter

from PyQt5.QtCore import QSize, Qt
from PyQt5.QtGui import QColor, QFont
from PyQt5.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QButtonGroup,
    QCheckBox,
    QDoubleSpinBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QProxyStyle,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QStackedWidget,
    QStatusBar,
    QStyle,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from preprocessing import preprocess
from reader import list_files, read_document
from retrieval import LMIndex
from stemmer_tala import stem as tala_stem
from evaluasi_ir import tuning_dirichlet_mu, KANDIDAT_MU_DEFAULT

APP_DIR = os.path.dirname(os.path.abspath(__file__))

FONT_SANS = '"Segoe UI", "Inter", "Ubuntu", sans-serif'
FONT_MONO = '"Consolas", "JetBrains Mono", "DejaVu Sans Mono", monospace'

STYLE = f"""
QMainWindow, QWidget {{
    background-color: #F8FAFC;
    color: #0F172A;
    font-family: {FONT_SANS};
    font-size: 10pt;
}}
QWidget#transparentWrap {{
    background-color: transparent;
}}

/* Top toolbar */
QFrame#topToolbar {{
    background-color: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
}}
QLabel#pathLabel {{
    color: #64748B;
    background-color: transparent;
    padding: 4px 6px;
}}

/* Content containers (single flat layer) */
QFrame#panelCard {{
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
}}
QLabel#sectionHeading {{
    color: #0F172A;
    background-color: transparent;
    font-size: 10.5pt;
    font-weight: bold;
}}
QLabel#mutedText {{
    color: #64748B;
    background-color: transparent;
    font-size: 9pt;
}}
QLabel#summaryStrip {{
    background-color: #F8FAFC;
    color: #0F172A;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 7px 12px;
    font-size: 9.5pt;
}}
QLabel#formulaStrip {{
    background-color: #EFF6FF;
    color: #1E3A8A;
    border: 1px solid #BFDBFE;
    border-radius: 6px;
    padding: 8px 12px;
    font-family: {FONT_MONO};
    font-size: 9pt;
}}

/* Buttons */
QPushButton {{
    background-color: #2563EB;
    color: #FFFFFF;
    border: 1px solid #2563EB;
    border-radius: 6px;
    padding: 7px 14px;
    font-weight: 600;
}}
QPushButton:hover {{
    background-color: #1D4ED8;
    border-color: #1D4ED8;
}}
QPushButton:pressed {{
    background-color: #1E40AF;
}}
QPushButton:focus {{
    border: 2px solid #1E40AF;
}}
QPushButton:disabled {{
    background-color: #E2E8F0;
    color: #64748B;
    border-color: #E2E8F0;
}}
QPushButton#secondaryBtn {{
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
}}
QPushButton#secondaryBtn:hover {{
    background-color: #F8FAFC;
    border-color: #94A3B8;
}}
QPushButton#secondaryBtn:focus {{
    border: 2px solid #2563EB;
}}
QPushButton#recBtn {{
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 8px 14px;
    font-weight: 500;
    text-align: left;
}}
QPushButton#recBtn:hover {{
    background-color: #EFF6FF;
    border-color: #2563EB;
    color: #1E3A8A;
}}
QPushButton#recBtn:focus {{
    border: 2px solid #2563EB;
}}
QPushButton#filterBtn {{
    background-color: #FFFFFF;
    color: #475569;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 9pt;
    font-weight: 600;
}}
QPushButton#filterBtn:hover {{
    background-color: #F8FAFC;
    color: #0F172A;
}}
QPushButton#filterBtn:checked {{
    background-color: #EFF6FF;
    color: #2563EB;
    border: 1px solid #2563EB;
}}
QPushButton#filterBtn:focus {{
    border: 2px solid #2563EB;
}}

/* Inputs */
QLineEdit, QDoubleSpinBox {{
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 6px 12px;
}}
QLineEdit:focus, QDoubleSpinBox:focus {{
    border: 2px solid #2563EB;
}}

/* Plain text viewers */
QPlainTextEdit {{
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 8px 12px;
    font-family: {FONT_MONO};
    font-size: 9.5pt;
}}
QPlainTextEdit:focus {{
    border: 2px solid #2563EB;
}}

/* Corpus list */
QListWidget {{
    background-color: #FFFFFF;
    color: #0F172A;
    border: none;
    outline: none;
}}
QListWidget::item {{
    border-bottom: 1px solid #F1F5F9;
    padding: 4px;
}}
QListWidget::item:selected {{
    background-color: #EFF6FF;
    color: #0F172A;
    border-left: 3px solid #2563EB;
}}
QListWidget::item:hover:!selected {{
    background-color: #F8FAFC;
}}

/* Flat underline tabs */
QTabWidget::pane {{
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 8px;
}}
QTabBar::tab {{
    background-color: transparent;
    color: #64748B;
    border: none;
    border-bottom: 2px solid transparent;
    padding: 8px 14px;
    margin-right: 4px;
}}
QTabBar::tab:hover:!selected {{
    color: #0F172A;
    background-color: #F1F5F9;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
}}
QTabBar::tab:selected {{
    color: #2563EB;
    border-bottom: 2px solid #2563EB;
}}

/* Sub-tabs inside Tab 2 */
QTabWidget#subTabs::pane {{
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 6px;
}}

/* Tables (clean horizontal rules, no busy vertical grid) */
QTableWidget {{
    background-color: #FFFFFF;
    alternate-background-color: #F8FAFC;
    color: #0F172A;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    selection-background-color: #EFF6FF;
    selection-color: #0F172A;
}}
QTableWidget::item {{
    padding: 6px 10px;
    border-bottom: 1px solid #E2E8F0;
}}
QHeaderView::section {{
    background-color: #F8FAFC;
    color: #475569;
    padding: 7px 10px;
    border: none;
    border-bottom: 1px solid #E2E8F0;
    font-weight: bold;
    text-align: left;
}}
QTableWidget:focus {{
    border: 2px solid #2563EB;
}}

/* Checkbox & Splitter & StatusBar */
QCheckBox {{
    color: #0F172A;
    background-color: transparent;
    spacing: 8px;
    padding: 4px 6px;
}}
QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border: 1px solid #94A3B8;
    border-radius: 4px;
    background-color: #FFFFFF;
}}
QCheckBox::indicator:hover {{
    border-color: #2563EB;
}}
QCheckBox::indicator:checked {{
    background-color: #2563EB;
    border-color: #2563EB;
}}
QCheckBox:focus {{
    border: 1px solid #2563EB;
    border-radius: 4px;
}}
QSplitter::handle {{
    background-color: #E2E8F0;
    width: 2px;
    height: 2px;
}}
QStatusBar {{
    background-color: #FFFFFF;
    color: #475569;
    border-top: 1px solid #E2E8F0;
    padding: 4px 12px;
    font-size: 9pt;
}}
"""


class NoDottedFocusStyle(QProxyStyle):
    """Menghilangkan garis fokus putus-putus bawaan OS agar digantikan focus border QSS."""

    def drawPrimitive(self, element, option, painter, widget=None):
        if element == QStyle.PE_FrameFocusRect:
            return
        super().drawPrimitive(element, option, painter, widget)


class ElidedLabel(QLabel):
    """QLabel yang memotong teks panjang secara rapi di tengah saat jendela dipersempit."""

    def __init__(self, text=""):
        super().__init__(text)
        self._full_text = text

    def setFullText(self, text):
        self._full_text = text
        self.setToolTip(text)
        self._update_elided()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_elided()

    def _update_elided(self):
        avail = max(40, self.width() - 8)
        elided = self.fontMetrics().elidedText(self._full_text, Qt.ElideMiddle, avail)
        super().setText(elided)


def buat_item_sidebar(nama, ext, ukuran_kb, gagal=False):
    """Membuat widget baris bersih untuk daftar file di sidebar."""
    w = QWidget()
    w.setObjectName("transparentWrap")
    lay = QHBoxLayout(w)
    lay.setContentsMargins(4, 5, 6, 5)
    lay.setSpacing(8)

    ext_label = ext.lstrip(".").upper() or "FILE"
    badge = QLabel(ext_label)
    badge.setFixedWidth(44)
    badge.setAlignment(Qt.AlignCenter)
    if gagal:
        badge_style = "background: #FEE2E2; color: #991B1B; border: 1px solid #FECACA;"
    elif ext == ".pdf":
        badge_style = "background: #FEF2F2; color: #B91C1C; border: 1px solid #FECACA;"
    elif ext in (".doc", ".docx"):
        badge_style = "background: #EFF6FF; color: #1D4ED8; border: 1px solid #BFDBFE;"
    else:
        badge_style = "background: #F1F5F9; color: #334155; border: 1px solid #CBD5E1;"
    badge.setStyleSheet(
        f"{badge_style} border-radius: 4px; padding: 2px 4px; font-size: 8pt; font-weight: bold;"
    )

    info = QVBoxLayout()
    info.setSpacing(2)
    lbl_nama = ElidedLabel(nama)
    lbl_nama.setFullText(nama)
    lbl_nama.setStyleSheet("font-weight: 600; color: #0F172A; background: transparent; padding: 0px;")
    status_txt = f"{ukuran_kb} KB" if not gagal else f"{ukuran_kb} KB (Gagal dibaca)"
    lbl_meta = QLabel(status_txt)
    lbl_meta.setStyleSheet(
        f"font-size: 8.5pt; color: {'#991B1B' if gagal else '#64748B'}; background: transparent;"
    )
    info.addWidget(lbl_nama)
    info.addWidget(lbl_meta)

    lay.addWidget(badge)
    lay.addLayout(info, 1)
    return w


def isi_tabel(tabel, header, baris, stretch_cols=None, center_cols=None, right_cols=None,
              mono_cols=None, row_colors=None, wrap=False):
    """Mengisi QTableWidget dengan tata letak kolom proporsional dan tanpa edit langsung."""
    stretch_cols = set(stretch_cols or [])
    center_cols = set(center_cols or [])
    right_cols = set(right_cols or [])
    mono_cols = set(mono_cols or [])
    row_colors = row_colors or {}
    mono_font = QFont("DejaVu Sans Mono", 9)

    tabel.setUpdatesEnabled(False)
    tabel.clear()
    tabel.setColumnCount(len(header))
    tabel.setHorizontalHeaderLabels(header)
    tabel.setRowCount(len(baris))

    for r, row in enumerate(baris):
        bg = row_colors.get(r)
        for c, val in enumerate(row):
            teks = str(val)
            item = QTableWidgetItem(teks)
            item.setToolTip(teks)
            if c in center_cols:
                item.setTextAlignment(Qt.AlignCenter)
            elif c in right_cols:
                item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            else:
                item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            if c in mono_cols:
                item.setFont(mono_font)
            if bg is not None:
                item.setBackground(bg)
            tabel.setItem(r, c, item)

    hdr = tabel.horizontalHeader()
    for c in range(len(header)):
        mode = QHeaderView.Stretch if c in stretch_cols else QHeaderView.ResizeToContents
        hdr.setSectionResizeMode(c, mode)

    tabel.setShowGrid(False)
    tabel.verticalHeader().setVisible(False)
    tabel.verticalHeader().setDefaultSectionSize(32)
    tabel.setAlternatingRowColors(True)
    tabel.setEditTriggers(QAbstractItemView.NoEditTriggers)
    tabel.setSelectionBehavior(QAbstractItemView.SelectRows)
    tabel.setSelectionMode(QAbstractItemView.SingleSelection)
    tabel.setWordWrap(wrap)
    if wrap:
        tabel.resizeRowsToContents()
    tabel.setUpdatesEnabled(True)


def buat_cuplikan(teks, maks=130):
    """Mengambil satu baris cuplikan bersih dari teks dokumen."""
    ringkas = " ".join(teks.split())
    if len(ringkas) <= maks:
        return ringkas
    return ringkas[:maks].rstrip() + "..."


class MainWindow(QMainWindow):
    """Jendela utama aplikasi Temu Balik Dokumen Bahasa Indonesia."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Temu Balik Dokumen Bahasa Indonesia | Porter Stemmer (Tala) + LM Dirichlet")
        self.resize(1300, 820)

        self.folder = None
        self.files = []
        self.failed_files = {}
        self.index = LMIndex()
        self.indexed = False
        self.single_doc = None
        self.active_filter = "ALL"
        self.hasil = []
        self.q_terms = []
        self.qtf = Counter()
        self._active_doc_result = None
        self._current_doc = None

        root = QWidget()
        root_lay = QVBoxLayout(root)
        root_lay.setContentsMargins(0, 0, 0, 0)
        root_lay.setSpacing(0)

        root_lay.addWidget(self._buat_top_toolbar())

        body = QWidget()
        body_lay = QVBoxLayout(body)
        body_lay.setContentsMargins(12, 12, 12, 12)
        body_lay.setSpacing(8)

        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(self._buat_sidebar())
        splitter.addWidget(self._buat_panel_kanan())
        splitter.setSizes([310, 970])
        body_lay.addWidget(splitter, 1)

        root_lay.addWidget(body, 1)
        self.setCentralWidget(root)

        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage("Siap. Pilih folder korpus atau buka satu dokumen untuk memulai.")

    # ---------------------------------------------------------------- Top Toolbar (~56px)
    def _buat_top_toolbar(self):
        bar = QFrame()
        bar.setObjectName("topToolbar")
        bar.setFixedHeight(58)
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(12, 8, 12, 8)
        lay.setSpacing(8)

        self.btn_folder = QPushButton("Pilih Folder")
        self.btn_folder.setObjectName("secondaryBtn")
        self.btn_folder.setCursor(Qt.PointingHandCursor)
        self.btn_folder.setAccessibleName("Pilih Folder Korpus")
        self.btn_folder.clicked.connect(self.pilih_folder)
        lay.addWidget(self.btn_folder)

        self.btn_single = QPushButton("Pilih File")
        self.btn_single.setObjectName("secondaryBtn")
        self.btn_single.setCursor(Qt.PointingHandCursor)
        self.btn_single.setAccessibleName("Buka Satu File Dokumen")
        self.btn_single.clicked.connect(self.buka_satu_file)
        lay.addWidget(self.btn_single)

        self.lbl_path = ElidedLabel("Belum ada folder korpus")
        self.lbl_path.setObjectName("pathLabel")
        self.lbl_path.setMinimumWidth(110)
        self.lbl_path.setMaximumWidth(165)
        lay.addWidget(self.lbl_path)

        self.ed_query = QLineEdit()
        self.ed_query.setMinimumWidth(260)
        self.ed_query.setPlaceholderText("Masukkan kata kunci pencarian Bahasa Indonesia...")
        self.ed_query.setAccessibleName("Kata kunci pencarian")
        self.ed_query.returnPressed.connect(self.cari)
        lay.addWidget(self.ed_query, 1)

        lbl_mu = QLabel("μ:")
        lbl_mu.setObjectName("mutedText")
        self.sp_mu = QDoubleSpinBox()
        self.sp_mu.setRange(0.1, 5000.0)
        self.sp_mu.setSingleStep(5.0)
        self.sp_mu.setValue(25.0)
        self.sp_mu.setToolTip("Parameter Dirichlet smoothing (mu)")
        self.sp_mu.setAccessibleName("Parameter mu Dirichlet smoothing")
        lay.addWidget(lbl_mu)
        lay.addWidget(self.sp_mu)

        self.btn_cari = QPushButton("Cari")
        self.btn_cari.setCursor(Qt.PointingHandCursor)
        self.btn_cari.setAccessibleName("Cari dan hitung kemiripan dokumen")
        self.btn_cari.clicked.connect(self.cari)
        lay.addWidget(self.btn_cari)

        self.btn_clear = QPushButton("Clear")
        self.btn_clear.setObjectName("secondaryBtn")
        self.btn_clear.setCursor(Qt.PointingHandCursor)
        self.btn_clear.setToolTip("Bersihkan query dan kembali ke halaman rekomendasi pencarian")
        self.btn_clear.setAccessibleName("Clear query dan kembali ke halaman rekomendasi")
        self.btn_clear.clicked.connect(self.bersihkan_pencarian)
        lay.addWidget(self.btn_clear)

        return bar

    # ---------------------------------------------------------------- Sidebar Korpus (~280px)
    def _buat_sidebar(self):
        panel = QFrame()
        panel.setObjectName("panelCard")
        panel.setMinimumWidth(250)
        lay = QVBoxLayout(panel)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(8)

        hdr = QHBoxLayout()
        title = QLabel("Korpus Dokumen")
        title.setObjectName("sectionHeading")
        self.lbl_jml_file = QLabel("0 file")
        self.lbl_jml_file.setObjectName("mutedText")
        hdr.addWidget(title)
        hdr.addStretch(1)
        hdr.addWidget(self.lbl_jml_file)
        lay.addLayout(hdr)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(4)
        self.filter_group = QButtonGroup(self)
        self.filter_group.setExclusive(True)
        for label, key in (("Semua", "ALL"), ("PDF", "PDF"), ("DOC", "DOC"), ("TXT", "TXT")):
            btn = QPushButton(label)
            btn.setObjectName("filterBtn")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            if key == "ALL":
                btn.setChecked(True)
            btn.clicked.connect(lambda _, k=key: self._atur_filter_tipe(k))
            self.filter_group.addButton(btn)
            filter_row.addWidget(btn)
        lay.addLayout(filter_row)

        self.sidebar_stack = QStackedWidget()

        # State 0: Empty / no folder
        empty_w = QWidget()
        empty_w.setObjectName("transparentWrap")
        empty_lay = QVBoxLayout(empty_w)
        empty_lay.setContentsMargins(12, 16, 12, 16)
        empty_lay.setSpacing(12)
        empty_lay.addStretch(1)
        self.lbl_sidebar_empty = QLabel(
            "Belum ada folder yang dipilih.\nPilih folder berisi file .pdf, .doc, .docx, atau .txt."
        )
        self.lbl_sidebar_empty.setObjectName("mutedText")
        self.lbl_sidebar_empty.setAlignment(Qt.AlignCenter)
        self.lbl_sidebar_empty.setWordWrap(True)
        self.lbl_sidebar_empty.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        empty_lay.addWidget(self.lbl_sidebar_empty)

        contoh_dir = self._cari_folder_contoh()
        if contoh_dir:
            btn_contoh = QPushButton("Muat dokumen default")
            btn_contoh.setObjectName("secondaryBtn")
            btn_contoh.setCursor(Qt.PointingHandCursor)
            btn_contoh.clicked.connect(lambda: self.muat_folder(contoh_dir))
            empty_lay.addWidget(btn_contoh, 0, Qt.AlignCenter)
        empty_lay.addStretch(1)

        self.sidebar_stack.addWidget(empty_w)

        # State 1: File list
        self.lst_files = QListWidget()
        self.lst_files.setAccessibleName("Daftar dokumen korpus")
        self.lst_files.currentRowChanged.connect(self._on_sidebar_row_changed)
        self.sidebar_stack.addWidget(self.lst_files)

        lay.addWidget(self.sidebar_stack, 1)
        return panel

    def _cari_folder_contoh(self):
        for base in (os.getcwd(), APP_DIR):
            kandidat = os.path.join(base, "dokumen_contoh")
            if os.path.isdir(kandidat):
                return kandidat
        return None

    # ---------------------------------------------------------------- Right Panel (QTabWidget)
    def _buat_panel_kanan(self):
        self.tabs = QTabWidget()
        self.tabs.setElideMode(Qt.ElideNone)
        self.tabs.setUsesScrollButtons(False)
        tab_font = QFont(self.tabs.font())
        tab_font.setWeight(QFont.DemiBold)
        self.tabs.tabBar().setFont(tab_font)
        self.tabs.tabBar().setCursor(Qt.PointingHandCursor)
        self.tabs.addTab(self._tab_hasil(), "Hasil Pencarian")
        self.tabs.addTab(self._tab_inspeksi(), "Preprocessing")
        self.tabs.addTab(self._tab_matriks(), "Perhitungan")
        self.tabs.addTab(self._tab_evaluasi_ir(), "Evaluasi IR & Tuning mu")
        return self.tabs

    # ---------------------------------------------------------------- Tab 1: Peringkat & Hasil
    def _tab_hasil(self):
        w = QWidget()
        w.setObjectName("transparentWrap")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(8)

        self.tab1_stack = QStackedWidget()

        # Page 0: Empty state (no corpus)
        p_empty = QWidget()
        p_empty.setObjectName("transparentWrap")
        le = QVBoxLayout(p_empty)
        le.setAlignment(Qt.AlignCenter)
        le.setSpacing(10)
        lbl_e = QLabel(
            "Belum ada dokumen yang dimuat.\n"
            "Klik 'Pilih Folder' di toolbar atas untuk membaca daftar file .pdf, .doc, .docx, dan .txt."
        )
        lbl_e.setObjectName("mutedText")
        lbl_e.setAlignment(Qt.AlignCenter)
        btn_e = QPushButton("Pilih Folder")
        btn_e.setCursor(Qt.PointingHandCursor)
        btn_e.clicked.connect(self.pilih_folder)
        le.addWidget(lbl_e)
        le.addWidget(btn_e, 0, Qt.AlignCenter)
        self.tab1_stack.addWidget(p_empty)

        # Page 1: Corpus ready, awaiting query
        p_ready = QWidget()
        p_ready.setObjectName("transparentWrap")
        lr = QVBoxLayout(p_ready)
        lr.setAlignment(Qt.AlignCenter)
        lr.setContentsMargins(24, 16, 24, 16)
        lr.setSpacing(14)
        self.lbl_ready_info = QLabel("")
        self.lbl_ready_info.setObjectName("mutedText")
        self.lbl_ready_info.setAlignment(Qt.AlignCenter)
        self.lbl_ready_info.setWordWrap(True)
        lr.addWidget(self.lbl_ready_info)

        rec_wrap = QWidget()
        rec_wrap.setObjectName("transparentWrap")
        rec_wrap.setMaximumWidth(760)
        rec_grid = QGridLayout(rec_wrap)
        rec_grid.setContentsMargins(0, 0, 0, 0)
        rec_grid.setHorizontalSpacing(10)
        rec_grid.setVerticalSpacing(8)
        rekomendasi = (
            "teknologi kecerdasan buatan untuk pembelajaran daring",
            "petani menanam padi saat musim hujan",
            "banjir pengungsian sistem peringatan dini",
            "menjaga kesehatan tubuh imunisasi anak",
            "ekonomi digital toko daring konsumen",
            "robot untuk pertanian modern",
        )
        for idx, q in enumerate(rekomendasi):
            b = QPushButton(q)
            b.setObjectName("recBtn")
            b.setCursor(Qt.PointingHandCursor)
            b.setToolTip(f"Cari: {q}")
            b.clicked.connect(lambda _, txt=q: self._jalankan_query_langsung(txt))
            rec_grid.addWidget(b, idx // 2, idx % 2)
        lr.addWidget(rec_wrap, 0, Qt.AlignCenter)
        self.tab1_stack.addWidget(p_ready)

        # Page 2: Search results table
        p_res = QWidget()
        p_res.setObjectName("transparentWrap")
        lres = QVBoxLayout(p_res)
        lres.setContentsMargins(0, 0, 0, 0)
        lres.setSpacing(8)

        self.tbl_hasil = QTableWidget()
        self.tbl_hasil.setAccessibleName("Tabel peringkat hasil temu balik")
        self.tbl_hasil.cellClicked.connect(self._on_hasil_clicked)
        lres.addWidget(self.tbl_hasil, 1)

        self.lbl_hasil_ringkas = QLabel("")
        self.lbl_hasil_ringkas.setObjectName("summaryStrip")
        self.lbl_hasil_ringkas.setWordWrap(True)
        lres.addWidget(self.lbl_hasil_ringkas)

        self.tab1_stack.addWidget(p_res)
        lay.addWidget(self.tab1_stack, 1)
        return w

    # ---------------------------------------------------------------- Tab 2: Inspeksi & Preprocessing
    def _tab_inspeksi(self):
        w = QWidget()
        w.setObjectName("transparentWrap")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(8)

        self.tab2_stack = QStackedWidget()

        p_empty = QWidget()
        p_empty.setObjectName("transparentWrap")
        le = QVBoxLayout(p_empty)
        le.setAlignment(Qt.AlignCenter)
        lbl_e = QLabel(
            "Pilih satu dokumen dari panel Korpus di kiri atau gunakan tombol 'Pilih File' "
            "untuk menginspeksi teks asli, tahapan preprocessing, dan hasil stemming."
        )
        lbl_e.setObjectName("mutedText")
        lbl_e.setWordWrap(True)
        lbl_e.setAlignment(Qt.AlignCenter)
        le.addWidget(lbl_e)
        self.tab2_stack.addWidget(p_empty)

        p_main = QWidget()
        p_main.setObjectName("transparentWrap")
        lm = QVBoxLayout(p_main)
        lm.setContentsMargins(0, 0, 0, 0)
        lm.setSpacing(8)

        self.lbl_inspeksi_meta = QLabel("")
        self.lbl_inspeksi_meta.setObjectName("summaryStrip")
        self.lbl_inspeksi_meta.setWordWrap(True)
        lm.addWidget(self.lbl_inspeksi_meta)

        sp = QSplitter(Qt.Horizontal)

        kiri = QWidget()
        kiri.setObjectName("transparentWrap")
        lk = QVBoxLayout(kiri)
        lk.setContentsMargins(0, 0, 4, 0)
        lk.setSpacing(6)
        lbl_asli = QLabel("Teks Asli Dokumen")
        lbl_asli.setObjectName("sectionHeading")
        lk.addWidget(lbl_asli)
        self.txt_dok_asli = QPlainTextEdit()
        self.txt_dok_asli.setReadOnly(True)
        self.txt_dok_asli.setAccessibleName("Teks asli dokumen terpilih")
        lk.addWidget(self.txt_dok_asli, 1)

        kanan = QWidget()
        kanan.setObjectName("transparentWrap")
        lkanan = QVBoxLayout(kanan)
        lkanan.setContentsMargins(4, 0, 0, 0)
        lkanan.setSpacing(6)

        self.sub_tabs = QTabWidget()
        self.sub_tabs.setObjectName("subTabs")
        self.sub_tabs.setElideMode(Qt.ElideNone)
        self.sub_tabs.setUsesScrollButtons(False)
        sub_font = QFont(self.sub_tabs.font())
        sub_font.setWeight(QFont.DemiBold)
        self.sub_tabs.tabBar().setFont(sub_font)
        self.sub_tabs.tabBar().setCursor(Qt.PointingHandCursor)

        # Sub-tab 1: Case Folding
        self.txt_case = QPlainTextEdit()
        self.txt_case.setReadOnly(True)
        self.lbl_case_count = QLabel("")
        self.lbl_case_count.setObjectName("mutedText")
        self.sub_tabs.addTab(
            self._bungkus_subtab(self.txt_case, self.lbl_case_count), "Case Folding"
        )

        # Sub-tab 2: Tokenizing
        self.txt_token = QPlainTextEdit()
        self.txt_token.setReadOnly(True)
        self.lbl_token_count = QLabel("")
        self.lbl_token_count.setObjectName("mutedText")
        self.sub_tabs.addTab(
            self._bungkus_subtab(self.txt_token, self.lbl_token_count), "Tokenizing"
        )

        # Sub-tab 3: Filtering
        w_filt = QWidget()
        w_filt.setObjectName("transparentWrap")
        lf = QVBoxLayout(w_filt)
        lf.setContentsMargins(4, 4, 4, 4)
        lf.setSpacing(6)
        self.lbl_filt_kept = QLabel("Token lolos filtering:")
        self.lbl_filt_kept.setObjectName("mutedText")
        self.txt_filt = QPlainTextEdit()
        self.txt_filt.setReadOnly(True)
        self.lbl_filt_drop = QLabel("Stopword / token dibuang:")
        self.lbl_filt_drop.setObjectName("mutedText")
        self.txt_drop = QPlainTextEdit()
        self.txt_drop.setReadOnly(True)
        self.txt_drop.setMaximumHeight(95)
        lf.addWidget(self.lbl_filt_kept)
        lf.addWidget(self.txt_filt, 1)
        lf.addWidget(self.lbl_filt_drop)
        lf.addWidget(self.txt_drop)
        self.sub_tabs.addTab(w_filt, "Filtering")

        # Sub-tab 4: Hasil Stemming (Kata Asli -> Kata Dasar -> Jumlah Kemunculan)
        w_stem = QWidget()
        w_stem.setObjectName("transparentWrap")
        ls = QVBoxLayout(w_stem)
        ls.setContentsMargins(4, 4, 4, 4)
        ls.setSpacing(6)

        bar_s = QHBoxLayout()
        self.ed_cari_stem = QLineEdit()
        self.ed_cari_stem.setPlaceholderText("Filter kata asli / kata dasar...")
        self.ed_cari_stem.textChanged.connect(self._render_tabel_stem)
        self.chk_hanya_berubah = QCheckBox("Hanya kata berubah")
        self.chk_hanya_berubah.setCursor(Qt.PointingHandCursor)
        self.chk_hanya_berubah.stateChanged.connect(self._render_tabel_stem)
        bar_s.addWidget(self.ed_cari_stem, 1)
        bar_s.addWidget(self.chk_hanya_berubah)
        ls.addLayout(bar_s)

        self.tbl_stem = QTableWidget()
        self.tbl_stem.setAccessibleName("Tabel hasil stemming dan jumlah kata dasar")
        ls.addWidget(self.tbl_stem, 1)

        self.lbl_stem_total = QLabel("")
        self.lbl_stem_total.setObjectName("summaryStrip")
        ls.addWidget(self.lbl_stem_total)
        self.sub_tabs.addTab(w_stem, "Stemming")

        lkanan.addWidget(self.sub_tabs, 1)

        sp.addWidget(kiri)
        sp.addWidget(kanan)
        sp.setSizes([330, 650])
        lm.addWidget(sp, 1)

        self.tab2_stack.addWidget(p_main)
        lay.addWidget(self.tab2_stack, 1)
        return w

    def _bungkus_subtab(self, editor, footer_lbl):
        w = QWidget()
        w.setObjectName("transparentWrap")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(6)
        lay.addWidget(editor, 1)
        lay.addWidget(footer_lbl)
        return w

    # ---------------------------------------------------------------- Tab 3: Detail Perhitungan Matriks
    def _tab_matriks(self):
        w = QWidget()
        w.setObjectName("transparentWrap")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(8)

        self.tab3_stack = QStackedWidget()

        p_empty = QWidget()
        p_empty.setObjectName("transparentWrap")
        le = QVBoxLayout(p_empty)
        le.setAlignment(Qt.AlignCenter)
        lbl_e = QLabel(
            "Jalankan pencarian pada toolbar atas untuk melihat matriks bobot term "
            "Query-Dokumen dan rincian langkah perhitungan Language Model Dirichlet."
        )
        lbl_e.setObjectName("mutedText")
        lbl_e.setWordWrap(True)
        lbl_e.setAlignment(Qt.AlignCenter)
        le.addWidget(lbl_e)
        self.tab3_stack.addWidget(p_empty)

        p_mat = QWidget()
        p_mat.setObjectName("transparentWrap")
        lm = QVBoxLayout(p_mat)
        lm.setContentsMargins(0, 0, 0, 0)
        lm.setSpacing(8)

        # lbl_rumus = QLabel(
        #     "P(t|C) = cf(t) / |C|   |   "
        #     "P(t|D) = (f(t,D) + mu * P(t|C)) / (|D| + mu)   |   "
        #     "Skor(Q,D) = log P(Q|D) = sum qtf(t) * log P(t|D)"
        # )
        # lbl_rumus.setObjectName("formulaStrip")
        # lbl_rumus.setWordWrap(True)
        # lm.addWidget(lbl_rumus)

        sp = QSplitter(Qt.Vertical)

        atas = QWidget()
        atas.setObjectName("transparentWrap")
        la = QVBoxLayout(atas)
        la.setContentsMargins(0, 0, 0, 4)
        la.setSpacing(4)
        lbl_m1 = QLabel("Matriks Kemunculan & Probabilitas Term Query pada Tiap Dokumen")
        lbl_m1.setObjectName("sectionHeading")
        la.addWidget(lbl_m1)
        self.tbl_matriks = QTableWidget()
        self.tbl_matriks.setAccessibleName("Tabel matriks bobot term antara query dan dokumen")
        self.tbl_matriks.cellClicked.connect(self._on_matriks_doc_clicked)
        la.addWidget(self.tbl_matriks, 1)

        bawah = QWidget()
        bawah.setObjectName("transparentWrap")
        lb = QVBoxLayout(bawah)
        lb.setContentsMargins(0, 4, 0, 0)
        lb.setSpacing(6)
        self.lbl_rinci_doc = QLabel("Pilih salah satu baris dokumen pada matriks di atas.")
        self.lbl_rinci_doc.setObjectName("sectionHeading")
        lb.addWidget(self.lbl_rinci_doc)

        self.tbl_rinci = QTableWidget()
        self.tbl_rinci.setAccessibleName("Tabel rincian perhitungan skor per term")
        self.tbl_rinci.cellClicked.connect(self._on_rinci_term_clicked)
        lb.addWidget(self.tbl_rinci, 1)

        self.lbl_substitusi = QLabel("")
        self.lbl_substitusi.setObjectName("formulaStrip")
        self.lbl_substitusi.setWordWrap(True)
        lb.addWidget(self.lbl_substitusi)

        sp.addWidget(atas)
        sp.addWidget(bawah)
        sp.setSizes([250, 320])
        lm.addWidget(sp, 1)

        self.tab3_stack.addWidget(p_mat)
        lay.addWidget(self.tab3_stack, 1)
        return w

    # ---------------------------------------------------------------- Actions: Load Folder & Single File
    def pilih_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Pilih Folder Dokumen")
        if folder:
            self.muat_folder(folder)

    def muat_folder(self, folder):
        t0 = time.perf_counter()
        self.folder = folder
        self.lbl_path.setFullText(folder)
        self.files = list_files(folder)
        self.failed_files = {}
        self.index = LMIndex()

        self.statusBar().showMessage(f"Memproses {len(self.files)} dokumen...")
        QApplication.setOverrideCursor(Qt.WaitCursor)
        QApplication.processEvents()
        try:
            total_files = len(self.files)
            for idx_f, f in enumerate(self.files, 1):
                try:
                    self.index.add_document(f["path"])
                except Exception as e:
                    self.failed_files[f["nama"]] = str(e)
                if idx_f % 25 == 0 or idx_f == total_files:
                    self.statusBar().showMessage(f"Memproses {idx_f}/{total_files} dokumen...")
                    QApplication.processEvents()
            self.index.build()
        finally:
            QApplication.restoreOverrideCursor()

        self.indexed = self.index.N > 0
        elapsed = time.perf_counter() - t0
        self._perbarui_sidebar()

        if self.indexed:
            self.lbl_ready_info.setText(
                f"Korpus siap: {self.index.N} dokumen terindeks, {self.index.total} token total, "
                f"{len(self.index.cf)} kata dasar unik.\n"
                "Ketik kata kunci pencarian di toolbar atas atau klik salah satu contoh query berikut:"
            )
            self.tab1_stack.setCurrentIndex(1)
        else:
            self.tab1_stack.setCurrentIndex(0)

        self.tab3_stack.setCurrentIndex(0)
        self.hasil = []
        self.q_terms = []

        if self.lst_files.count() > 0:
            self.lst_files.setCurrentRow(0)

        msg = (
            f"Selesai dalam {elapsed:.2f} detik: {self.index.N} dokumen terindeks "
            f"(total {self.index.total} kata dasar)."
        )
        self.statusBar().showMessage(msg)
        if self.failed_files:
            detail = "\n".join(f"{k}: {v}" for k, v in self.failed_files.items())
            QMessageBox.warning(self, "Sebagian dokumen gagal dibaca", detail)

    def buka_satu_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Buka Satu Dokumen", "", "Dokumen (*.txt *.pdf *.doc *.docx)"
        )
        if not path:
            return
        t0 = time.perf_counter()
        self.statusBar().showMessage(f"Membaca {os.path.basename(path)}...")
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            teks = read_document(path)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            self.statusBar().showMessage(f"Gagal membaca {os.path.basename(path)}")
            QMessageBox.critical(self, "Gagal membaca file", str(e))
            return
        finally:
            if QApplication.overrideCursor() is not None:
                QApplication.restoreOverrideCursor()

        nama = os.path.basename(path)
        ext = os.path.splitext(nama)[1].lower()
        ukuran = round(os.path.getsize(path) / 1024, 2)
        pre = preprocess(teks)
        elapsed = time.perf_counter() - t0

        self.single_doc = {
            "nama": nama,
            "ext": ext,
            "ukuran_kb": ukuran,
            "teks": teks,
            "pre": pre,
            "sumber": "File Tunggal",
        }
        self._muat_inspeksi(self.single_doc)
        self.tabs.setCurrentIndex(1)
        self.statusBar().showMessage(f"Selesai membaca '{nama}' dalam {elapsed:.2f} detik.")

    # ---------------------------------------------------------------- Sidebar Filtering & Selection
    def _atur_filter_tipe(self, key):
        self.active_filter = key
        self._perbarui_sidebar()

    def _cocok_filter(self, ext):
        if self.active_filter == "ALL":
            return True
        if self.active_filter == "DOC":
            return ext in (".doc", ".docx")
        return ext == f".{self.active_filter.lower()}"

    def _perbarui_sidebar(self):
        self.lst_files.blockSignals(True)
        self.lst_files.clear()
        tampil = [f for f in self.files if self._cocok_filter(f["ekstensi"])]
        self._visible_files = tampil

        if not self.files:
            self.lbl_jml_file.setText("0 file")
            self.lbl_sidebar_empty.setText(
                "Belum ada folder yang dipilih.\nPilih folder berisi file .pdf, .doc, .docx, atau .txt."
            )
            self.sidebar_stack.setCurrentIndex(0)
            self.lst_files.blockSignals(False)
            return

        self.lbl_jml_file.setText(f"{len(tampil)}/{len(self.files)} file")
        if not tampil:
            self.lbl_sidebar_empty.setText(
                f"Tidak ada file bertipe {self.active_filter} di folder ini."
            )
            self.sidebar_stack.setCurrentIndex(0)
            self.lst_files.blockSignals(False)
            return

        for f in tampil:
            item = QListWidgetItem(self.lst_files)
            item.setSizeHint(QSize(0, 54))
            gagal = f["nama"] in self.failed_files
            item.setData(Qt.UserRole, f["nama"])
            self.lst_files.addItem(item)
            self.lst_files.setItemWidget(
                item, buat_item_sidebar(f["nama"], f["ekstensi"], f["ukuran_kb"], gagal=gagal)
            )

        self.sidebar_stack.setCurrentIndex(1)
        self.lst_files.blockSignals(False)

    def _on_sidebar_row_changed(self, row):
        if row < 0 or row >= len(getattr(self, "_visible_files", [])):
            return
        f = self._visible_files[row]
        nama = f["nama"]
        if nama in self.index.docs:
            d = self.index.docs[nama]
            self._muat_inspeksi({
                "nama": nama,
                "ext": f["ekstensi"],
                "ukuran_kb": f["ukuran_kb"],
                "teks": d["teks"],
                "pre": d["pre"],
                "sumber": "Korpus Folder",
            })
        elif nama in self.failed_files:
            self.tab2_stack.setCurrentIndex(1)
            self.lbl_inspeksi_meta.setText(f"Dokumen: {nama}  |  Status: Gagal dibaca")
            self.txt_dok_asli.setPlainText(f"Error saat membaca dokumen:\n{self.failed_files[nama]}")
            self.txt_case.clear()
            self.txt_token.clear()
            self.txt_filt.clear()
            self.txt_drop.clear()
            isi_tabel(self.tbl_stem, ["Kata Asli", "Kata Dasar", "Jumlah Kemunculan", "Langkah Stemming"], [])

    def _pilih_dokumen_di_sidebar(self, nama):
        for r in range(self.lst_files.count()):
            it = self.lst_files.item(r)
            if it and it.data(Qt.UserRole) == nama:
                self.lst_files.setCurrentRow(r)
                return

    # ---------------------------------------------------------------- Tab 2 Rendering
    def _muat_inspeksi(self, doc):
        self._current_doc = doc
        p = doc["pre"]
        self.tab2_stack.setCurrentIndex(1)

        self.lbl_inspeksi_meta.setText(
            f"Dokumen: {doc['nama']}   |   Tipe: {doc['ext']}   |   Ukuran: {doc['ukuran_kb']} KB   |   "
            f"Sumber: {doc['sumber']}"
        )
        self.txt_dok_asli.setPlainText(doc["teks"])

        folded = p["case_folding"]
        tokens = p["tokenizing"]
        filtered = p["filtering"]
        stemmed = p["stemming"]
        kept_set = set(filtered)
        dibuang = [t for t in tokens if t not in kept_set]

        self.txt_case.setPlainText(folded)
        self.lbl_case_count.setText(f"Total karakter setelah case folding: {len(folded)}")

        self.txt_token.setPlainText(" | ".join(tokens))
        self.lbl_token_count.setText(f"Total token (a-z): {len(tokens)}")

        self.txt_filt.setPlainText(" | ".join(filtered))
        self.lbl_filt_kept.setText(f"Token lolos filtering ({len(filtered)} token):")
        self.txt_drop.setPlainText(" | ".join(dibuang) if dibuang else "(tidak ada token dibuang)")
        self.lbl_filt_drop.setText(f"Stopword / token dibuang ({len(dibuang)} token):")

        self.sub_tabs.setTabText(3, f"Stemming ({len(p['frekuensi'])})")
        self._render_tabel_stem()

    def _render_tabel_stem(self):
        if not self._current_doc:
            return
        p = self._current_doc["pre"]
        frek = p["frekuensi"]
        pasangan = p["pasangan_stem"]
        kata_filter = self.ed_cari_stem.text().strip().lower()
        hanya_berubah = self.chk_hanya_berubah.isChecked()

        baris = []
        row_colors = {}
        idx = 0
        jumlah_berubah = sum(1 for a, b in pasangan if a != b)

        for a, b in pasangan:
            berubah = a != b
            if hanya_berubah and not berubah:
                continue
            if kata_filter and kata_filter not in a.lower() and kata_filter not in b.lower():
                continue
            _, langkah = tala_stem(a, rinci=True)
            ket = "; ".join(langkah) if langkah else "(tidak berubah)"
            if berubah:
                row_colors[idx] = QColor("#EFF6FF")
            baris.append((a, b, frek[b], ket))
            idx += 1

        isi_tabel(
            self.tbl_stem,
            ["Kata Asli", "Kata Dasar", "Jumlah", "Langkah Stemming"],
            baris,
            stretch_cols={3},
            center_cols={2},
            mono_cols={0, 1},
            row_colors=row_colors,
            wrap=True,
        )
        self.lbl_stem_total.setText(
            f"Total kata dasar unik: {len(frek)}   |   Total kata dasar dokumen: {len(p['stemming'])}   |   "
            f"Kata unik berubah: {jumlah_berubah}/{len(pasangan)}"
        )

    # ---------------------------------------------------------------- Search & Matrix Calculation
    def _jalankan_query_langsung(self, teks):
        self.ed_query.setText(teks)
        self.cari()

    def bersihkan_pencarian(self):
        self.ed_query.clear()
        self.hasil = []
        self.q_terms = []
        self.qtf = Counter()
        self._active_doc_result = None
        self.tbl_hasil.clearContents()
        self.tbl_hasil.setRowCount(0)
        self.tbl_matriks.clearContents()
        self.tbl_matriks.setRowCount(0)
        self.tbl_rinci.clearContents()
        self.tbl_rinci.setRowCount(0)
        self.lbl_hasil_ringkas.clear()
        self.lbl_substitusi.clear()
        self.tab1_stack.setCurrentIndex(1 if self.indexed else 0)
        self.tab3_stack.setCurrentIndex(0)
        self.tabs.setCurrentIndex(0)
        self.ed_query.setFocus()
        self.statusBar().showMessage(
            "Pencarian dibersihkan. Pilih rekomendasi kata kunci atau masukkan query baru."
            if self.indexed
            else "Siap. Pilih folder atau buka satu dokumen untuk memulai."
        )

    def cari(self):
        if not self.indexed:
            QMessageBox.information(
                self, "Belum ada korpus", "Pilih folder dokumen terlebih dahulu."
            )
            return
        query = self.ed_query.text().strip()
        if not query:
            QMessageBox.information(
                self, "Query kosong", "Masukkan kata kunci pencarian Bahasa Indonesia terlebih dahulu."
            )
            self.ed_query.setFocus()
            return

        t0 = time.perf_counter()
        self.index.mu = self.sp_mu.value()
        self.qtf = Counter(preprocess(query)["stemming"])
        self.q_terms, self.hasil = self.index.search(query)
        elapsed = time.perf_counter() - t0

        abaikan = (
            f"   |   Diabaikan (cf = 0): {', '.join(self.index.diabaikan)}"
            if self.index.diabaikan
            else ""
        )
        term_str = ", ".join(f"{t} ({self.qtf[t]})" for t in self.q_terms) if self.q_terms else "(tidak ada)"
        self.lbl_hasil_ringkas.setText(
            f"Term query aktif: {term_str}   |   Korpus: {self.index.N} dokumen, "
            f"|C| = {self.index.total} token, mu = {self.index.mu:.1f}{abaikan}"
        )

        ext_map = {f["nama"]: f["ekstensi"] for f in self.files}
        baris = []
        row_colors = {}
        for idx, h in enumerate(self.hasil):
            nama = h["dokumen"]
            teks = self.index.docs[nama]["teks"]
            if idx == 0 and self.q_terms:
                row_colors[idx] = QColor("#EFF6FF")
            baris.append((
                h["peringkat"],
                nama,
                ext_map.get(nama, ""),
                f"{h['skor']:.4f}",
                buat_cuplikan(teks),
            ))

        isi_tabel(
            self.tbl_hasil,
            ["Peringkat", "Nama Dokumen", "Tipe", "Skor Kemiripan", "Cuplikan Teks"],
            baris,
            stretch_cols={4},
            center_cols={0, 2},
            right_cols={3},
            mono_cols={3},
            row_colors=row_colors,
        )
        self.tab1_stack.setCurrentIndex(2)
        self._render_matriks()

        if self.hasil:
            self.tbl_hasil.selectRow(0)
            self.tbl_matriks.selectRow(0)
            self._tampilkan_rincian_dokumen(0)

        self.statusBar().showMessage(
            f"Selesai dalam {elapsed:.4f} detik: {len(self.hasil)} dokumen diperingkat."
        )

    def _on_hasil_clicked(self, row, _col):
        if row < 0 or row >= len(self.hasil):
            return
        nama = self.hasil[row]["dokumen"]
        self._pilih_dokumen_di_sidebar(nama)
        self.tbl_matriks.selectRow(row)
        self._tampilkan_rincian_dokumen(row)

    def _render_matriks(self):
        if not self.hasil:
            self.tab3_stack.setCurrentIndex(0)
            return
        self.tab3_stack.setCurrentIndex(1)

        header = ["Peringkat", "Dokumen", "|D|"] + [f"t: {t}" for t in self.q_terms] + ["log P(Q|D)", "P(Q|D)"]
        baris = []
        row_colors = {}
        right_cols = set(range(2, len(header)))
        mono_cols = set(range(2, len(header)))

        for idx, h in enumerate(self.hasil):
            if idx == 0 and self.q_terms:
                row_colors[idx] = QColor("#EFF6FF")
            term_cells = [
                f"f={h['rinci'][t]['f']} | P={h['rinci'][t]['pd']:.4f}" for t in self.q_terms
            ]
            baris.append(
                [h["peringkat"], h["dokumen"], h["panjang"]]
                + term_cells
                + [f"{h['skor']:.4f}", f"{h['prob']:.3e}"]
            )

        isi_tabel(
            self.tbl_matriks,
            header,
            baris,
            stretch_cols=None,
            center_cols={0},
            right_cols=right_cols,
            mono_cols=mono_cols,
            row_colors=row_colors,
        )
        self.tbl_matriks.setHorizontalScrollMode(QAbstractItemView.ScrollPerPixel)

    def _on_matriks_doc_clicked(self, row, _col):
        if row < 0 or row >= len(self.hasil):
            return
        self.tbl_hasil.selectRow(row)
        self._pilih_dokumen_di_sidebar(self.hasil[row]["dokumen"])
        self._tampilkan_rincian_dokumen(row)

    def _tampilkan_rincian_dokumen(self, row):
        if row < 0 or row >= len(self.hasil):
            return
        h = self.hasil[row]
        self._active_doc_result = h
        idx = self.index

        self.lbl_rinci_doc.setText(
            f"Rincian Perhitungan #{h['peringkat']}: {h['dokumen']}   "
            f"(|D| = {h['panjang']}, |C| = {idx.total}, mu = {idx.mu:.1f}, "
            f"Total log P(Q|D) = {h['skor']:.4f}, P(Q|D) = {h['prob']:.3e})"
        )

        if not self.q_terms:
            isi_tabel(
                self.tbl_rinci,
                ["Term (t)", "qtf", "cf(t)", "P(t|C)", "f(t,D)", "P(t|D)", "log P(t|D)", "qtf * log P(t|D)"],
                [],
                stretch_cols={0},
            )
            self.lbl_substitusi.setText(
                "Tidak ada term query yang ditemukan di koleksi dokumen (seluruh term memiliki cf = 0)."
            )
            return

        baris = []
        row_colors = {}
        for r_idx, t in enumerate(self.q_terms):
            r = h["rinci"][t]
            qt = self.qtf[t]
            log_single = math.log(r["pd"])
            if r["f"] > 0:
                row_colors[r_idx] = QColor("#EFF6FF")
            baris.append((
                t,
                qt,
                idx.cf[t],
                f"{r['pc']:.4f}",
                r["f"],
                f"{r['pd']:.4f}",
                f"{log_single:.4f}",
                f"{r['log']:.4f}",
            ))

        isi_tabel(
            self.tbl_rinci,
            ["Term (t)", "qtf", "cf(t)", "P(t|C)", "f(t,D)", "P(t|D)", "log P(t|D)", "qtf * log P(t|D)"],
            baris,
            stretch_cols={0},
            center_cols={1, 2, 4},
            right_cols={3, 5, 6, 7},
            mono_cols={0, 1, 2, 3, 4, 5, 6, 7},
            row_colors=row_colors,
        )
        self.tbl_rinci.selectRow(0)
        self._on_rinci_term_clicked(0, 0)

    def _on_rinci_term_clicked(self, row, _col):
        h = self._active_doc_result
        if not h or row < 0 or row >= len(self.q_terms):
            return
        t = self.q_terms[row]
        r = h["rinci"][t]
        qt = self.qtf[t]
        cf_t = self.index.cf[t]
        total_c = self.index.total
        d_len = h["panjang"]
        mu = self.index.mu
        log_single = math.log(r["pd"])
        self.lbl_substitusi.setText(
            f"Term '{t}':  P(t|C) = {cf_t}/{total_c} = {r['pc']:.4f}   |   "
            f"P(t|D) = ({r['f']} + {mu:.1f} * {r['pc']:.4f}) / ({d_len} + {mu:.1f}) = {r['pd']:.4f}   |   "
            f"Kontribusi = {qt} * log({r['pd']:.4f}) = {qt} * ({log_single:.4f}) = {r['log']:.4f}"
        )

    # ---------------------------------------------------------------- Tab 4: Evaluasi IR & Tuning mu
    def _tab_evaluasi_ir(self):
        w = QWidget()
        w.setObjectName("transparentWrap")
        lay = QVBoxLayout(w)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(8)

        ctrl_card = QFrame()
        ctrl_card.setObjectName("panelCard")
        ctrl_lay = QHBoxLayout(ctrl_card)
        ctrl_lay.setContentsMargins(12, 10, 12, 10)
        ctrl_lay.setSpacing(10)

        lbl_kand = QLabel("Kandidat mu (Dirichlet): " + ", ".join(str(int(m)) for m in KANDIDAT_MU_DEFAULT))
        lbl_kand.setObjectName("mutedText")
        ctrl_lay.addWidget(lbl_kand)
        ctrl_lay.addStretch(1)

        btn_eval = QPushButton("Evaluasi & Tuning mu")
        btn_eval.setCursor(Qt.PointingHandCursor)
        btn_eval.clicked.connect(self.jalankan_evaluasi_ir)
        ctrl_lay.addWidget(btn_eval)

        btn_pakai = QPushButton("Terapkan mu Optimal")
        btn_pakai.setObjectName("secondaryBtn")
        btn_pakai.setCursor(Qt.PointingHandCursor)
        btn_pakai.clicked.connect(self.terapkan_mu_optimal)
        ctrl_lay.addWidget(btn_pakai)
        lay.addWidget(ctrl_card)

        self.mu_optimal = None
        self.hasil_ir = None

        self.lbl_ir_ringkas = QLabel("Muat folder dokumen (mis. dokumen_500), lalu klik 'Evaluasi & Tuning mu'.")
        self.lbl_ir_ringkas.setObjectName("summaryStrip")
        self.lbl_ir_ringkas.setWordWrap(True)
        lay.addWidget(self.lbl_ir_ringkas)

        sp = QSplitter(Qt.Horizontal)
        sp.setHandleWidth(6)

        c1 = QFrame()
        c1.setObjectName("panelCard")
        l1 = QVBoxLayout(c1)
        l1.setContentsMargins(10, 10, 10, 10)
        l1.setSpacing(6)
        h1 = QLabel("Tuning Parameter mu (Dirichlet Smoothing)")
        h1.setObjectName("sectionHeading")
        l1.addWidget(h1)
        self.tbl_ir_mu = QTableWidget()
        self.tbl_ir_mu.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tbl_ir_mu.cellClicked.connect(self._on_ir_mu_clicked)
        l1.addWidget(self.tbl_ir_mu, 1)

        c2 = QFrame()
        c2.setObjectName("panelCard")
        l2 = QVBoxLayout(c2)
        l2.setContentsMargins(10, 10, 10, 10)
        l2.setSpacing(6)
        h2 = QLabel("Evaluasi Relevansi per Query Uji (P@10, P@50, AP, NDCG@10)")
        h2.setObjectName("sectionHeading")
        l2.addWidget(h2)
        self.tbl_ir_query = QTableWidget()
        l2.addWidget(self.tbl_ir_query, 1)

        sp.addWidget(c1)
        sp.addWidget(c2)
        sp.setSizes([460, 620])
        lay.addWidget(sp, 1)
        return w

    def jalankan_evaluasi_ir(self):
        if not self.indexed or self.index.N < 10:
            QMessageBox.information(self, "Data belum cukup", "Muat folder dokumen terlebih dahulu (minimal 10 dokumen).")
            return
        try:
            self.statusBar().showMessage("Menjalankan evaluasi Information Retrieval dan tuning parameter mu...")
            QApplication.setOverrideCursor(Qt.WaitCursor)
            QApplication.processEvents()
            try:
                self.hasil_ir = tuning_dirichlet_mu(self.index)
            finally:
                QApplication.restoreOverrideCursor()

            terbaik = self.hasil_ir["terbaik"]
            self.mu_optimal = terbaik["mu"]
            status_target = "TERCAPAI (>= 9.5)" if terbaik["skor_skala_10"] >= 9.5 else "BELUM TERCAPAI (< 9.5)"

            self.lbl_ir_ringkas.setText(
                f"Koleksi: {self.hasil_ir['total_dokumen']} dokumen ({self.hasil_ir['total_token']} kata dasar)  |  "
                f"mu Optimal: {terbaik['mu']}  |  MAP: {terbaik['map']:.4f} ({terbaik['persen']}%)  |  "
                f"Skor Kesamaan Label/Relevansi: {terbaik['skor_skala_10']} / 10.0  |  "
                f"P@10: {terbaik['mean_p10']:.4f}  |  NDCG@10: {terbaik['mean_ndcg10']:.4f}  |  Target: {status_target}"
            )
            isi_tabel(
                self.tbl_ir_mu,
                ["mu", "MAP", "P@10", "P@50", "NDCG@10", "Skor (/10)"],
                [(r["mu"], r["map"], r["mean_p10"], r["mean_p50"], r["mean_ndcg10"], r["skor_skala_10"])
                 for r in self.hasil_ir["hasil_tuning"]],
                center_cols={0, 1, 2, 3, 4, 5},
            )
            self._isi_tabel_query_ir(terbaik["rincian_query"])
            self.statusBar().showMessage(
                f"Evaluasi IR selesai: mu optimal = {terbaik['mu']}, MAP = {terbaik['map']:.4f} (Skor {terbaik['skor_skala_10']}/10.0)."
            )
        except Exception as e:
            QMessageBox.critical(self, "Gagal evaluasi IR", str(e))

    def _isi_tabel_query_ir(self, rincian_query):
        isi_tabel(
            self.tbl_ir_query,
            ["Topik Relevan", "Rel", "P@10", "P@50", "AP", "NDCG@10", "Skor (/10)"],
            [(r["topik"], r["total_relevan"], r["p10"], r["p50"], r["ap"], r["ndcg10"], r["skor_10"])
             for r in rincian_query],
            stretch_cols={0},
            center_cols={1, 2, 3, 4, 5, 6},
        )

    def _on_ir_mu_clicked(self, row, _col):
        if not self.hasil_ir or row < 0 or row >= len(self.hasil_ir["hasil_tuning"]):
            return
        pilihan = self.hasil_ir["hasil_tuning"][row]
        self._isi_tabel_query_ir(pilihan["rincian_query"])

    def terapkan_mu_optimal(self):
        if self.mu_optimal is None:
            QMessageBox.information(self, "Belum dievaluasi", "Jalankan Evaluasi & Tuning mu terlebih dahulu.")
            return
        self.sp_mu.setValue(self.mu_optimal)
        self.statusBar().showMessage(f"Nilai mu = {self.mu_optimal} diterapkan ke parameter mu Dirichlet di toolbar.")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle(NoDottedFocusStyle(app.style()))
    app.setStyleSheet(STYLE)
    win = MainWindow()
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        win.muat_folder(sys.argv[1])
    win.show()
    sys.exit(app.exec_())
