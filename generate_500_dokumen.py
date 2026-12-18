"""
generate_500_dokumen.py - Menghasilkan 500 dokumen dummy berbahasa Indonesia
dengan kombinasi format .txt, .docx, dan .pdf pada folder dokumen_500.
"""
import os
import random
import docx
from fpdf import FPDF

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dokumen_500")

TOPIK = {
    "pertanian": {
        "judul": [
            "Ketahanan Pangan dan Inovasi Pertanian Padi di Indonesia",
            "Optimalisasi Irigasi dan Pupuk Organik untuk Panen Maksimal",
            "Dampak Perubahan Iklim terhadap Produktivitas Lahan Sawah",
            "Penyuluhan Pertanian Modern bagi Petani Pedesaan",
            "Pengendalian Hama Terpadu pada Tanaman Pangan Nasional",
        ],
        "pembuka": [
            "Sektor pertanian padi di Indonesia menghadapi tantangan perubahan iklim yang semakin nyata.",
            "Para petani di berbagai daerah terus berupaya meningkatkan hasil panen melalui metode budidaya modern.",
            "Ketahanan pangan nasional sangat bergantung pada produktivitas lahan sawah dan ketersediaan air irigasi.",
            "Penggunaan pupuk organik secara berkelanjutan membantu memperbaiki kesuburan tanah pertanian.",
            "Pemerintah memberikan penyuluhan intensif kepada kelompok tani untuk mengadopsi teknologi agrikultur.",
        ],
        "isi": [
            "Pada musim hujan petani menanam varietas unggul yang tahan terhadap genangan air dan serangan hama wereng.",
            "Kemarau panjang sering menyebabkan kekeringan di area persawahan sehingga sistem irigasi teknis sangat diperlukan.",
            "Pemanfaatan sensor kelembaban tanah membantu petani mengatur jadwal penyiraman dan pemupukan secara presisi.",
            "Pengolahan lahan menggunakan traktor modern mempercepat masa tanam sekaligus menekan biaya operasional panen.",
            "Koperasi tani berperan penting dalam menyalurkan bibit unggul, pupuk bersubsidi, serta hasil panen gabah ke pasar.",
            "Rotasi tanaman antara padi, jagung, dan kedelai mampu memutus siklus hidup hama serta menjaga unsur hara tanah.",
            "Penerapan pertanian berkelanjutan mengurangi ketergantungan pada pestisida kimia yang merusak ekosistem sawah.",
        ],
        "penutup": [
            "Dengan sinergi antara petani, peneliti, dan pemerintah, swasembada beras nasional dapat terwujud secara konsisten.",
            "Langkah modernisasi agrikultur ini diharapkan meningkatkan kesejahteraan petani dan menjaga stabilitas harga pangan.",
            "Inovasi teknologi pertanian menjadi kunci utama dalam menghadapi pertumbuhan kebutuhan pangan masyarakat.",
        ],
    },
    "bencana_banjir": {
        "judul": [
            "Mitigasi Bencana Banjir Bandang di Kawasan Hulu Sungai",
            "Sistem Peringatan Dini Banjir Berbasis Sensor Ketinggian Air",
            "Penanganan Pengungsi dan Logistik saat Bencana Hidrometeorologi",
            "Normalisasi Daerah Aliran Sungai untuk Mengurangi Risiko Luapan",
            "Peran Relawan dan Posko Tanggap Darurat dalam Evakuasi Warga",
        ],
        "pembuka": [
            "Banjir bandang kembali melanda beberapa desa di kawasan hulu sungai setelah hujan deras mengguyur berjam-jam.",
            "Curah hujan ekstrem menyebabkan debit air sungai meningkat tajam hingga meluap ke permukiman warga.",
            "Ratusan warga terpaksa mengungsi ke tempat yang lebih tinggi karena rumah mereka terendam banjir.",
            "Kesiapsiagaan menghadapi bencana hidrometeorologi menjadi prioritas utama bagi daerah rawan genangan.",
            "Sistem peringatan dini banjir sangat dibutuhkan untuk meminimalkan korban jiwa dan kerugian material.",
        ],
        "isi": [
            "Petugas penanggulangan bencana segera mendirikan posko pengungsian, dapur umum, dan layanan kesehatan darurat.",
            "Para ahli menyarankan pemasangan sensor ketinggian air otomatis di sepanjang aliran sungai sebagai deteksi awal.",
            "Tim evakuasi menggunakan perahu karet untuk mengevakuasi kelompok rentan seperti lansia, ibu hamil, dan anak-anak.",
            "Penyumbatan saluran drainase oleh sampah dan sedimentasi lumpur memperparah genangan air di kawasan padat penduduk.",
            "Rehabilitasi hutan di wilayah hulu sungai berfungsi menahan laju aliran permukaan saat intensitas hujan tinggi.",
            "Bantuan logistik berupa makanan siap saji, air bersih, selimut, dan obat-obatan didistribusikan ke setiap tenda pengungsian.",
            "Simulasi evakuasi bencana secara berkala melatih masyarakat agar tanggap dan tidak panik ketika sirine peringatan berbunyi.",
        ],
        "penutup": [
            "Kolaborasi antara pemerintah daerah, relawan, dan warga sangat menentukan keberhasilan mitigasi bencana banjir.",
            "Perbaikan tata ruang kota dan pelestarian daerah resapan air harus terus dilakukan demi keselamatan bersama.",
            "Peningkatan kesadaran masyarakat dalam menjaga kebersihan sungai menjadi benteng pertama pencegahan banjir.",
        ],
    },
    "kecerdasan_buatan": {
        "judul": [
            "Perkembangan Kecerdasan Buatan dan Pembelajaran Mesin di Industri",
            "Penerapan Pemrosesan Bahasa Alami dan Pengenalan Citra Digital",
            "Etika, Privasi, dan Keamanan Data dalam Sistem Kecerdasan Buatan",
            "Otomatisasi Layanan Pelanggan Berbasis Algoritma Cerdas",
            "Peran Jaringan Saraf Tiruan dalam Analisis Prediktif Modern",
        ],
        "pembuka": [
            "Kecerdasan buatan berkembang sangat pesat dan dimanfaatkan secara luas dalam berbagai sektor industri.",
            "Teknologi pembelajaran mesin memungkinkan komputer mengenali pola kompleks dari jutaan data secara otomatis.",
            "Banyak perusahaan mengadopsi sistem kecerdasan buatan untuk meningkatkan efisiensi operasional dan layanan pelanggan.",
            "Kemajuan algoritma pemrosesan bahasa alami membuat mesin mampu memahami teks dan percakapan manusia.",
            "Transformasi digital modern tidak dapat dipisahkan dari kontribusi kecerdasan buatan dan analisis data besar.",
        ],
        "isi": [
            "Model jaringan saraf tiruan dilatih menggunakan dataset berukuran besar untuk menghasilkan prediksi yang akurat.",
            "Sistem rekomendasi cerdas membantu pengguna menemukan informasi, produk, atau konten yang sesuai dengan preferensi.",
            "Pengembang perlu memperhatikan aspek etika, transparansi algoritma, serta keamanan data pribadi pengguna.",
            "Visi komputer digunakan dalam sistem deteksi objek, pengawasan kualitas produksi, hingga diagnosis citra medis.",
            "Asisten virtual berbasis kecerdasan buatan mampu menjawab pertanyaan pelanggan secara cepat selama dua puluh empat jam.",
            "Evaluasi model pembelajaran mesin dilakukan secara berkala guna mencegah bias prediksi dan penurunan akurasi.",
            "Integrasi komputasi awan mempercepat proses pelatihan model kecerdasan buatan berskala besar.",
        ],
        "penutup": [
            "Pemanfaatan kecerdasan buatan yang bertanggung jawab akan membawa dampak positif bagi kemajuan teknologi manusia.",
            "Peningkatan kompetensi talenta digital di bidang pembelajaran mesin menjadi investasi strategis di masa depan.",
            "Regulasi yang tepat diperlukan agar inovasi kecerdasan buatan berjalan selaras dengan perlindungan hak masyarakat.",
        ],
    },
    "kesehatan": {
        "judul": [
            "Pentingnya Pola Makan Seimbang dan Olahraga Teratur bagi Tubuh",
            "Deteksi Dini Penyakit Melalui Pemeriksaan Kesehatan Berkala",
            "Peran Puskesmas dan Rumah Sakit dalam Program Imunisasi Anak",
            "Manajemen Stres dan Kualitas Tidur untuk Kesehatan Mental",
            "Pencegahan Penyakit Menular dengan Perilaku Hidup Bersih dan Sehat",
        ],
        "pembuka": [
            "Menjaga kesehatan tubuh dimulai dari penerapan pola makan bergizi seimbang dan olahraga secara teratur.",
            "Dokter menganjurkan masyarakat untuk memeriksakan kondisi kesehatan secara berkala agar penyakit dapat dicegah lebih awal.",
            "Kesehatan fisik dan kesehatan mental memiliki keterkaitan erat dalam menunjang produktivitas sehari-hari.",
            "Fasilitas kesehatan seperti rumah sakit dan puskesmas terus meningkatkan mutu pelayanan medis bagi masyarakat.",
            "Pencegahan penyakit jauh lebih efektif dan hemat biaya dibandingkan proses pengobatan jangka panjang.",
        ],
        "isi": [
            "Konsumsi sayur, buah, protein, serta air putih yang cukup membantu menjaga sistem kekebalan tubuh tetap optimal.",
            "Istirahat yang cukup selama tujuh hingga delapan jam setiap malam berperan penting dalam regenerasi sel tubuh.",
            "Puskesmas menyediakan layanan imunisasi dasar lengkap bagi balita guna mencegah penularan penyakit berbahaya.",
            "Aktivitas fisik seperti berjalan kaki, bersepeda, atau senam pagi dapat menurunkan risiko penyakit jantung dan diabetes.",
            "Mengelola stres melalui relaksasi dan kegiatan positif mencegah gangguan kecemasan maupun tekanan darah tinggi.",
            "Edukasi mengenai kebersihan tangan dan sanitasi lingkungan efektif menekan angka infeksi saluran pernapasan.",
            "Tenaga medis memberikan penyuluhan gizi kepada orang tua untuk mencegah masalah stunting pada masa pertumbuhan anak.",
        ],
        "penutup": [
            "Kesadaran individu untuk menerapkan gaya hidup sehat merupakan fondasi utama terciptanya masyarakat yang kuat.",
            "Dukungan layanan kesehatan primer yang merata memastikan seluruh warga memperoleh hak pengobatan yang layak.",
            "Kebiasaan hidup bersih dan sehat perlu ditanamkan sejak usia dini di lingkungan keluarga maupun sekolah.",
        ],
    },
    "pendidikan_daring": {
        "judul": [
            "Transformasi Pembelajaran Daring di Perguruan Tinggi Indonesia",
            "Pemanfaatan Platform Digital dan Video Konferensi dalam Kuliah",
            "Tantangan Akses Internet untuk Pendidikan Jarak Jauh di Daerah",
            "Inovasi Bahan Ajar Interaktif pada Sistem Pembelajaran Elektronik",
            "Evaluasi Efektivitas Belajar Mandiri Melalui Kelas Virtual",
        ],
        "pembuka": [
            "Pembelajaran daring telah mengubah cara siswa dan mahasiswa berinteraksi serta mengakses materi perkuliahan.",
            "Dosen memanfaatkan teknologi video konferensi dan sistem manajemen pembelajaran untuk menyampaikan materi secara efektif.",
            "Fleksibilitas pendidikan jarak jauh memungkinkan peserta didik belajar kapan saja dan dari mana saja.",
            "Digitalisasi dunia pendidikan mendorong lahirnya berbagai platform belajar interaktif berbasis web dan ponsel.",
            "Kesiapan infrastruktur teknologi menjadi faktor penentu keberhasilan penyelenggaraan kelas virtual.",
        ],
        "isi": [
            "Mahasiswa dapat mengunduh modul, rekaman kuliah, serta mengerjakan kuis evaluasi melalui portal akademik daring.",
            "Keterbatasan jaringan internet dan perangkat belajar di daerah terpencil masih menjadi hambatan utama pendidikan daring.",
            "Diskusi kelompok melalui forum daring melatih kemandirian belajar dan kemampuan komunikasi tertulis mahasiswa.",
            "Pengajar perlu merancang media pembelajaran visual agar siswa tetap fokus dan tidak mudah bosan selama kelas berlangsung.",
            "Pemerintah dan perguruan tinggi bekerja sama menyediakan subsidi kuota internet serta pelatihan literasi digital bagi guru.",
            "Ujian berbasis komputer dilengkapi sistem pengawasan untuk menjaga kejujuran dan integritas akademik peserta didik.",
            "Model pembelajaran campuran memadukan keunggulan pertemuan tatap muka di kelas dengan fleksibilitas materi daring.",
        ],
        "penutup": [
            "Pemerataan akses internet dan peningkatan kualitas konten ajar akan memperkuat ekosistem pendidikan digital nasional.",
            "Adaptasi teknologi dalam dunia pendidikan merupakan langkah penting dalam mencetak lulusan yang siap menghadapi era modern.",
            "Sinergi antara pengajar, peserta didik, dan orang tua sangat diperlukan agar tujuan pembelajaran tetap tercapai.",
        ],
    },
    "ekonomi_digital": {
        "judul": [
            "Pertumbuhan Perdagangan Elektronik dan UMKM di Era Digital",
            "Kemudahan Pembayaran Digital dalam Transaksi Ekonomi Modern",
            "Strategi Pemasaran Produk Lokal Melalui Toko Daring",
            "Perlindungan Data Konsumen pada Platform Perdagangan Elektronik",
            "Peran Ekonomi Digital dalam Mendorong Pertumbuhan Ekonomi Nasional",
        ],
        "pembuka": [
            "Perdagangan elektronik tumbuh sangat cepat seiring meningkatnya jumlah pengguna internet dan ponsel pintar.",
            "Pelaku usaha mikro, kecil, dan menengah kini memasarkan produk unggulannya melalui berbagai toko daring.",
            "Sistem pembayaran digital seperti dompet elektronik dan kode respon cepat mempermudah transaksi jual beli masyarakat.",
            "Ekonomi digital membuka peluang usaha baru sekaligus memperluas jangkauan pasar hingga ke luar daerah.",
            "Transformasi perdagangan konvensional menuju ekosistem digital menuntut adaptasi strategi bisnis yang tepat.",
        ],
        "isi": [
            "Konsumen menikmati kemudahan berbelanja kebutuhan sehari-hari tanpa harus datang langsung ke toko fisik.",
            "Pemerintah mendorong pertumbuhan ekonomi digital melalui program pelatihan pemasaran daring bagi pelaku usaha kecil.",
            "Keamanan transaksi dan perlindungan data pribadi konsumen menjadi tanggung jawab utama pengelola platform niaga.",
            "Layanan logistik dan pengiriman barang yang cepat mendukung kepercayaan pembeli terhadap belanja secara daring.",
            "Ulasan dan penilaian pembeli pada halaman produk membantu calon konsumen membandingkan kualitas sebelum membeli.",
            "Pemanfaatan media sosial sebagai sarana promosi digital mampu meningkatkan angka penjualan produk kerajinan lokal.",
            "Inklusi keuangan digital memudahkan pedagang kecil mengakses layanan perbankan dan permodalan usaha secara transparan.",
        ],
        "penutup": [
            "Ekosistem perdagangan elektronik yang aman dan inklusif akan mempercepat kebangkitan ekonomi kerakyatan.",
            "Dukungan regulasi dan literasi keuangan digital memastikan pelaku usaha lokal mampu bersaing di pasar global.",
            "Inovasi layanan finansial dan logistik menjadi motor penggerak utama ekonomi digital Indonesia.",
        ],
    },
    "pariwisata": {
        "judul": [
            "Pengembangan Wisata Alam dan Budaya Berkelanjutan di Nusantara",
            "Peran Desa Wisata dalam Meningkatkan Ekonomi Masyarakat Lokal",
            "Promosi Destinasi Pariwisata Unggulan Melalui Media Digital",
            "Pelestarian Cagar Budaya dan Ekosistem Pantai bagi Wisatawan",
            "Peningkatan Kualitas Infrastruktur dan Layanan Akomodasi Wisata",
        ],
        "pembuka": [
            "Sektor pariwisata Indonesia memiliki kekayaan alam dan keragaman budaya yang menjadi daya tarik bagi wisatawan.",
            "Pengembangan desa wisata berbasis masyarakat terbukti mampu menggerakkan perekonomian warga di sekitar destinasi.",
            "Pelestarian lingkungan dan adat istiadat lokal merupakan prinsip utama dalam konsep pariwisata berkelanjutan.",
            "Promosi destinasi wisata melalui konten video dan media sosial meningkatkan jumlah kunjungan pelancong mancanegara.",
            "Kualitas infrastruktur transportasi dan penginapan sangat memengaruhi kenyamanan wisatawan selama berlibur.",
        ],
        "isi": [
            "Wisatawan dapat menikmati keindahan pantai, pegunungan, taman nasional, serta pertunjukan seni tradisional daerah.",
            "Pengelola objek wisata menerapkan pembatasan jumlah pengunjung untuk menjaga kelestarian terumbu karang dan satwa liar.",
            "Pelatihan pemandu wisata dan kemampuan berbahasa asing meningkatkan standar pelayanan di destinasi prioritas.",
            "Produk kuliner khas daerah dan cenderamata buatan pengrajin lokal menjadi daya tarik tambahan bagi para pelancong.",
            "Sistem pemesanan tiket objek wisata secara daring mengurangi antrean panjang di pintu masuk lokasi liburan.",
            "Kebersihan kawasan wisata serta pengelolaan sampah plastik terus ditingkatkan demi menjaga keindahan alam.",
            "Festival budaya tahunan menjadi agenda penting untuk memperkenalkan warisan sejarah kepada generasi muda.",
        ],
        "penutup": [
            "Pariwisata yang dikelola secara berkelanjutan akan memberikan manfaat ekonomi tanpa merusak kelestarian alam.",
            "Kerja sama antara pengelola destinasi, pelaku usaha akomodasi, dan pemerintah daerah memperkuat daya saing wisata nasional.",
            "Citra positif pariwisata Indonesia tercipta dari keramahan masyarakat dan terjaganya keasrian lingkungan.",
        ],
    },
    "energi_terbarukan": {
        "judul": [
            "Transisi Menuju Energi Terbarukan untuk Mengurangi Emisi Karbon",
            "Pemanfaatan Pembangkit Listrik Tenaga Surya di Wilayah Tropis",
            "Potensi Energi Panas Bumi dan Tenaga Air di Indonesia",
            "Teknologi Penyimpanan Baterai untuk Jaringan Listrik Bersih",
            "Efisiensi Energi dan Pengurangan Ketergantungan Bahan Bakar Fosil",
        ],
        "pembuka": [
            "Peralihan menuju sumber energi terbarukan menjadi langkah krusial dalam mengurangi emisi gas rumah kaca global.",
            "Indonesia memiliki potensi besar energi bersih seperti tenaga surya, panas bumi, aliran air, dan angin.",
            "Pembangkit listrik tenaga surya atap semakin diminati oleh sektor rumah tangga maupun kawasan industri.",
            "Ketergantungan terhadap bahan bakar fosil seperti batu bara dan minyak bumi perlu dikurangi secara bertahap.",
            "Investasi pada teknologi energi ramah lingkungan mendukung tercapainya target netralitas karbon di masa depan.",
        ],
        "isi": [
            "Panel surya mengubah cahaya matahari menjadi energi listrik yang bersih tanpa menghasilkan polusi udara.",
            "Pembangkit listrik tenaga panas bumi memanfaatkan uap alami dari perut bumi untuk memutar turbin generator secara stabil.",
            "Sistem penyimpanan baterai berkapasitas besar mengatasi sifat fluktuatif pasokan listrik dari tenaga surya dan angin.",
            "Pembangunan mikrohidro di pedesaan memanfaatkan aliran sungai lokal untuk menerangi rumah warga di daerah terpencil.",
            "Penggunaan kendaraan listrik yang diisi dari sumber energi bersih membantu menekan polusi udara di perkotaan.",
            "Audit energi pada gedung perkantoran dan pabrik bertujuan menekan pemborosan konsumsi listrik harian.",
            "Riset material sel surya generasi baru terus dilakukan agar efisiensi konversi energi semakin tinggi dan terjangkau.",
        ],
        "penutup": [
            "Transisi energi bersih memerlukan komitmen kebijakan, dukungan pendanaan, dan kesiapan infrastruktur jaringan listrik.",
            "Pemanfaatan energi terbarukan menjamin kemandirian pasokan listrik sekaligus menjaga kelestarian bumi bagi generasi mendatang.",
            "Kolaborasi antara akademisi, industri, dan pemerintah mempercepat adopsi teknologi energi ramah lingkungan.",
        ],
    },
    "transportasi": {
        "judul": [
            "Pengembangan Transportasi Publik Terintegrasi di Wilayah Perkotaan",
            "Peran Kereta Cepat dan Moda Raya Terpadu dalam Mengurangi Kemacetan",
            "Digitalisasi Sistem Tiket Elektronik pada Angkutan Umum",
            "Peningkatan Keselamatan Lalu Lintas dan Jalur Pejalan Kaki",
            "Modernisasi Pelabuhan dan Logistik Maritim Antar Pulau",
        ],
        "pembuka": [
            "Penyediaan transportasi publik yang aman, nyaman, dan tepat waktu merupakan solusi utama mengatasi kemacetan kota.",
            "Integrasi antarmoda seperti kereta komuter, bus raya terpadu, dan angkutan pengumpan memudahkan mobilitas penumpang.",
            "Pembangunan infrastruktur jalan tol dan jalur kereta api mempercepat konektivitas ekonomi antarwilayah.",
            "Sistem pembayaran tiket elektronik nirsentuh mempercepat proses naik turun penumpang di stasiun dan halte.",
            "Penataan ulang sistem transportasi perkotaan bertujuan mendorong warga beralih dari kendaraan pribadi ke angkutan umum.",
        ],
        "isi": [
            "Jalur khusus bus kota memastikan waktu tempuh perjalanan tetap konsisten meskipun kondisi jalan raya sedang padat.",
            "Pembangunan trotoar yang lebar dan ramah penyandang disabilitas meningkatkan kenyamanan para pejalan kaki.",
            "Pusat kendali lalu lintas cerdas memanfaatkan kamera pemantau untuk mengatur durasi lampu pengatur jalan secara dinamis.",
            "Modernisasi armada bus listrik mengurangi tingkat kebisingan dan emisi asap kendaraan di pusat kota.",
            "Aplikasi informasi jadwal keberangkatan angkutan umum secara waktu nyata membantu penumpang merencanakan perjalanan.",
            "Peningkatan kapasitas pelabuhan peti kemas memperlancar distribusi barang logistik antar pulau di seluruh nusantara.",
            "Penegakan aturan keselamatan berkendara serta uji kelayakan kendaraan menekan angka kecelakaan di jalan raya.",
        ],
        "penutup": [
            "Sistem transportasi massal yang handal akan meningkatkan kualitas udara dan produktivitas masyarakat perkotaan.",
            "Perencanaan tata kota yang berorientasi pada angkutan umum menciptakan lingkungan hunian yang lebih manusiawi.",
            "Komitmen berkelanjutan dalam membangun konektivitas darat, laut, dan udara memperkuat pertumbuhan ekonomi daerah.",
        ],
    },
    "keamanan_siber": {
        "judul": [
            "Perlindungan Sistem Informasi dari Ancaman Serangan Perangkat Lunak Jahat",
            "Penerapan Enkripsi Data dan Autentikasi Ganda pada Aplikasi Web",
            "Kesadaran Keamanan Siber untuk Mencegah Penipuan Rekayasa Sosial",
            "Audit Kerentanan Jaringan Komputer dan Pengamanan Server",
            "Kebijakan Tata Kelola Keamanan Informasi pada Organisasi Modern",
        ],
        "pembuka": [
            "Ancaman serangan siber terhadap sistem informasi pemerintah dan perusahaan semakin meningkat setiap tahunnya.",
            "Pencurian data pribadi serta serangan perangkat lunak pemeras menuntut penguatan pertahanan keamanan jaringan komputer.",
            "Penerapan autentikasi ganda dan kata sandi yang kuat menjadi langkah dasar melindungi akun pengguna dari peretasan.",
            "Kesadaran pengguna terhadap modus penipuan rekayasa sosial sangat menentukan keamanan aset digital organisasi.",
            "Enkripsi data end-to-end menjaga kerahasiaan informasi penting saat dikirimkan melalui jaringan internet publik.",
        ],
        "isi": [
            "Tim keamanan siber melakukan pemantauan lalu lintas jaringan selama dua puluh empat jam untuk mendeteksi anomali akses.",
            "Pembaruan perangkat lunak sistem operasi secara rutin menutup celah kerentanan yang sering dimanfaatkan oleh peretas.",
            "Pelatihan simulasi tautan jebakan membantu karyawan mengenali surat elektronik mencurigakan sebelum mengklik lampiran.",
            "Pencadangan data secara berkala di lokasi terpisah menjamin pemulihan layanan apabila terjadi gangguan sistem.",
            "Pengujian penetrasi dilakukan oleh analis keamanan untuk menemukan kelemahan konfigurasi server sebelum dieksploitasi.",
            "Penggunaan dinding api dan sistem deteksi intrusi menyaring akses tidak sah yang mencoba masuk ke basis data internal.",
            "Undang-undang perlindungan data pribadi mewajibkan setiap penyelenggara sistem elektronik menjaga keamanan data pengguna.",
        ],
        "penutup": [
            "Ketahanan siber yang tangguh dibangun melalui kombinasi teknologi pertahanan, prosedur baku, dan edukasi manusia.",
            "Investasi pada keamanan informasi merupakan keharusan demi menjaga kepercayaan publik terhadap layanan digital.",
            "Kewaspadaan kolektif di ruang siber mampu meminimalkan risiko kebocoran data dan kerugian finansial.",
        ],
    },
}


def buat_teks_dokumen(rng, topik_nama, data_topik):
    judul = rng.choice(data_topik["judul"])
    pembuka = rng.sample(data_topik["pembuka"], k=2)
    isi = rng.sample(data_topik["isi"], k=4)
    penutup = rng.choice(data_topik["penutup"])
    paragraf = [
        judul,
        " ".join(pembuka),
        " ".join(isi[:2]),
        " ".join(isi[2:]) + " " + penutup,
    ]
    return "\n\n".join(paragraf)


def simpan_txt(path, teks):
    with open(path, "w", encoding="utf-8") as f:
        f.write(teks)


def simpan_docx(path, teks):
    d = docx.Document()
    for p in teks.split("\n\n"):
        d.add_paragraph(p)
    d.save(path)


def simpan_pdf(path, teks):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    for idx, p in enumerate(teks.split("\n\n")):
        if idx == 0:
            pdf.set_font("Helvetica", style="B", size=13)
            pdf.multi_cell(0, 7, p)
            pdf.ln(3)
            pdf.set_font("Helvetica", size=11)
        else:
            pdf.multi_cell(0, 6, p)
            pdf.ln(3)
    pdf.output(path)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    # Bersihkan file lama di dokumen_500 jika ada
    for f in os.listdir(OUT_DIR):
        fp = os.path.join(OUT_DIR, f)
        if os.path.isfile(fp):
            os.remove(fp)

    rng = random.Random(42)
    ekstensi_siklus = [".txt", ".docx", ".pdf"]
    hitung_ext = {".txt": 0, ".docx": 0, ".pdf": 0}
    idx_global = 0

    for topik_nama, data_topik in TOPIK.items():
        for i in range(1, 51):  # 10 topik x 50 = 500 dokumen
            ext = ekstensi_siklus[idx_global % 3]
            idx_global += 1
            hitung_ext[ext] += 1
            nama_file = f"dok_{idx_global:03d}_{topik_nama}{ext}"
            path = os.path.join(OUT_DIR, nama_file)
            teks = buat_teks_dokumen(rng, topik_nama, data_topik)
            if ext == ".txt":
                simpan_txt(path, teks)
            elif ext == ".docx":
                simpan_docx(path, teks)
            else:
                simpan_pdf(path, teks)

    print(f"Total dokumen dibuat: {idx_global} di {OUT_DIR}")
    print("Rincian format:", hitung_ext)


if __name__ == "__main__":
    main()
