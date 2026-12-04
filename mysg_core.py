"""
========================================================================
SISTEM PENGURUSAN & PENGIRAAN BEBAN KERJA KAKITANGAN SEKOLAH (MYSG KPM)
MYSG CORE MODULE - ENJIN PENGIRAAN TERAS & PEMETAAN PINTAR H -> P -> J
========================================================================
"""

import pandas as pd
import numpy as np

SYSTEM_NAME = "MySG KPM: Sistem Pengurusan & Analisis Beban Kerja"
SYSTEM_VERSION = "2.0.0"
SYSTEM_RELEASE_DATE = "Disember 2026"

# GRED RASMI KPM (SOKONGAN GRED SSPA BAHARU & SSM)
GRED_RASMI_KPM = [
    "DG15", "DG14", "DG13", "DG12", "DG10", "DG9", "DG7", "DG6", "DG5",
    "DG54", "DG52", "DG48", "DG44", "DG42", "DG41", "DG38", "DG34", "DG32", "DG29",
    "N12", "N10", "N9", "N7", "N6", "N5", "N2", "N1",
    "N36", "N32", "N29", "N22", "N19", "N11",
    "FA7", "FA6", "FA5", "FA32", "FA29",
    "FT5", "FT1", "FT29", "FT19",
    "W9", "W5", "W29", "W19",
    "H5", "H1", "H19"
]

# JAWATAN RASMI KPM
JAWATAN_RASMI_KPM = [
    "PENGETUA", "GURU BESAR", "PENOLONG KANAN PENTADBIRAN", "PENOLONG KANAN HEM",
    "PENOLONG KANAN KOKURIKULUM", "PENOLONG KANAN PETANG", "PENOLONG KANAN TINGKATAN 6",
    "PENOLONG KANAN KHAS / PPKI", "GURU AKADEMIK", "GURU BIMBINGAN DAN KAUNSELING",
    "GURU MEDIA / PERPUSTAKAAN", "GURU DATA", "PEMBANTU TADBIR (P/O)",
    "PEMBANTU PENGURUSAN MURID", "JURUTEKNIK KOMPUTER", "PEMBANTU OPERASI"
]

# ========================================================================
# 1. PORTFOLIO BERJAWATAN HAKIKI (KOD H) - SEKOLAH RENDAH & MENENGAH
# AKP diselaraskan kepada 38.5 jam (38j 30m masa kerja hakiki JPA tanpa rehat)
# GKMP (HM12-HM14) diselaraskan kepada 24.0 jam supaya seimbang dengan PdP 18-22 waktu
# ========================================================================
MYSG_PORTFOLIO_H_SR = {
    "HR01": ("Guru Besar (PGB)", 37.5),
    "HR02": ("Guru Penolong Kanan Pentadbiran", 34.0),
    "HR03": ("Guru Penolong Kanan Hal Ehwal Murid", 34.0),
    "HR04": ("Guru Penolong Kanan Kokurikulum", 34.0),
    "HR05": ("Guru Penolong Kanan Petang", 34.0),
    "HR06": ("Guru Penolong Kanan Pendidikan Khas", 34.0),
    "HR07": ("Penyelaras Aktiviti Menengah (Model Khas K9)", 34.0),
    "HR08": ("Guru Penyelaras Bestari", 28.0),
    "HR09": ("Guru Perpustakaan dan Media (GPM)", 28.0),
    "HR10": ("Guru Data", 28.0),
    "HR11": ("Guru Prasekolah", 10.0),
    "HR12": ("Guru Akademik KSSR", 10.0),
    "HR13": ("Guru Akademik KSSM (K9)", 10.0),
    "HR14": ("Guru Amali (K9)", 10.0),
    "HR15": ("Guru Bahasa Cina", 10.0),
    "HR16": ("Guru Bahasa Tamil", 10.0),
    "HR17": ("Guru Pendidikan Islam", 10.0),
    "HR18": ("Guru Pemulihan / Pemulihan Khas", 10.0),
    "HR19": ("Guru Program Integrasi / Pendidikan Khas (PPKI)", 10.0),
    "HR20": ("Guru Kod Braille", 10.0),
    "HR21": ("Guru Kod Tangan", 10.0),
    "HR22": ("Guru Bimbingan (GBK)", 38.0),
    "HR23": ("Guru Kaunseling (K9)", 38.0),
    "HR24": ("Pembantu Tadbir (P/O)", 38.5),
    "HR25": ("Pembantu Tadbir (Kewangan)", 38.5),
    "HR26": ("Juruteknik Komputer", 38.5),
    "HR27": ("Pembantu Pengurusan Murid (Prasekolah)", 38.5),
    "HR28": ("Pembantu Pengurusan Murid (PPKI)", 38.5),
    "HR29": ("Pembantu Pengurusan Murid (Asrama)", 38.5),
    "HR30": ("Pembantu Operasi", 38.5),
    "HR31": ("Penyelia Asrama", 38.5),
    "HR32": ("Pemandu Kenderaan", 38.5),
    "HR33": ("Pembantu Laut", 38.5),
    "HR34": ("Pembantu Penyediaan Makanan", 38.5),
    "HR35": ("Pembantu Awam (K9)", 38.5),
    "HR36": ("Pembantu Makmal (K9)", 38.5),
    "HR37": ("Pembantu Kemahiran (SKPK)", 38.5)
}

MYSG_PORTFOLIO_H_SM = {
    "HM01": ("Pengetua (PGB)", 37.5),
    "HM02": ("Guru Penolong Kanan Pentadbiran", 34.0),
    "HM03": ("Guru Penolong Kanan Hal Ehwal Murid", 34.0),
    "HM04": ("Guru Penolong Kanan Kokurikulum", 34.0),
    "HM05": ("Guru Penolong Kanan Petang", 34.0),
    "HM06": ("Guru Penolong Kanan Pendidikan Khas", 34.0),
    "HM07": ("GPK Sukan (SSM)", 34.0),
    "HM08": ("GPK Seni (SSeM)", 34.0),
    "HM09": ("GPK Rendah (Model Khas)", 34.0),
    "HM10": ("GPK Tingkatan 6", 34.0),
    "HM11": ("GPK Prauniversiti (SSM)", 34.0),
    "HM12": ("Guru Kanan Mata Pelajaran (GKMP)", 24.0),
    "HM13": ("Ketua Bidang Sukan (SSM)", 24.0),
    "HM14": ("Ketua Bidang Seni (SSeM)", 24.0),
    "HM15": ("Guru Penyelaras Bestari", 28.0),
    "HM16": ("Guru Perpustakaan dan Media (GPM)", 28.0),
    "HM17": ("Guru Data", 28.0),
    "HM18": ("Guru Tingkatan 6 Akademik", 10.0),
    "HM19": ("Guru Tingkatan 6 Amali", 10.0),
    "HM20": ("Guru Tingkatan 6 Kokurikulum", 10.0),
    "HM21": ("Guru Prauniversiti Akademik (SSM)", 10.0),
    "HM22": ("Guru Prauniversiti Amali (SSM)", 10.0),
    "HM23": ("Guru Prauniversiti Kokurikulum (SSM)", 10.0),
    "HM24": ("Guru Akademik KSSM", 10.0),
    "HM25": ("Guru Akademik KSSR (Model Khas/SSM)", 10.0),
    "HM26": ("Guru MP Am (SMT)", 10.0),
    "HM27": ("Guru KBT (SABKM/TMUA)", 10.0),
    "HM28": ("Guru KBD (SABKM)", 10.0),
    "HM29": ("Guru Pendidikan Islam SR (Model Khas)", 10.0),
    "HM30": ("Guru Pendidikan Islam (SBP/SSM/SSeM)", 10.0),
    "HM31": ("Guru Dini", 10.0),
    "HM32": ("Guru Tahfiz", 10.0),
    "HM33": ("Guru al-Quran (KKQ)", 10.0),
    "HM34": ("Guru Bahasa Antarabangsa", 10.0),
    "HM35": ("Guru Bahasa Inggeris (SBP/SSM/SSeM)", 10.0),
    "HM36": ("Guru Muzik (SBP)", 10.0),
    "HM37": ("Guru Psikologi Sukan (SSM)", 10.0),
    "HM38": ("Guru Unit Sains Sukan (SSM)", 10.0),
    "HM39": ("Guru Program Integrasi / Pendidikan Khas (PPKI)", 10.0),
    "HM40": ("Guru Kod Braille", 10.0),
    "HM41": ("Guru Kod Tangan", 10.0),
    "HM42": ("Guru Amali Bengkel (Ting. 1-3)", 10.0),
    "HM43": ("Guru Amali (Ting. 4-5)", 10.0),
    "HM44": ("Guru MP Teknikal (SMT)", 10.0),
    "HM45": ("Guru MP Vokasional ICT", 10.0),
    "HM46": ("Guru MP Vokasional Rekacipta", 10.0),
    "HM47": ("Guru MP Vokasional (MPV)", 10.0),
    "HM48": ("Jurulatih Sukan Terbuka (SSM)", 10.0),
    "HM49": ("Jurulatih Sukan Tertutup (SSM)", 10.0),
    "HM50": ("Jurulatih Sukan (SSN)", 10.0),
    "HM51": ("Jurulatih Seni Terbuka (SSeM)", 10.0),
    "HM52": ("Guru Kaunseling / Guru Bimbingan", 38.0),
    "HM53": ("Pembantu Tadbir (P/O)", 38.5),
    "HM54": ("Pembantu Tadbir (Kewangan)", 38.5),
    "HM55": ("Juruteknik Komputer", 38.5),
    "HM56": ("Pembantu Pengurusan Murid (PPKI)", 38.5),
    "HM57": ("Pembantu Pengurusan Murid (Asrama)", 38.5),
    "HM58": ("Pembantu Operasi", 38.5),
    "HM59": ("Penyelia Asrama", 38.5),
    "HM60": ("Pemandu Kenderaan", 38.5),
    "HM61": ("Pembantu Laut", 38.5),
    "HM62": ("Pembantu Penyediaan Makanan", 38.5),
    "HM63": ("Pembantu Awam", 38.5),
    "HM64": ("Pembantu Makmal", 38.5),
    "HM65": ("Pembantu Kemahiran", 38.5),
    "HM66": ("Juru Audio Visual", 38.5),
    "HM67": ("Jurupulih Perubatan", 38.5),
    "HM68": ("Operator Loji", 38.5),
    "HM69": ("Pembantu Perawatan Kesihatan", 38.5),
    "HM70": ("Penolong Pustakawan", 38.5),
    "HM71": ("Juru Fotografi", 38.5),
    "HM72": ("Jururawat Terlatih", 38.5),
    "HM73": ("Penolong Jurutera", 38.5),
    "HM74": ("Penolong Pegawai Perubatan", 38.5),
    "HM75": ("Pegawai Dietetik", 38.5)
}

# ========================================================================
# 2. PORTFOLIO TANPA JAWATAN (KOD P) & JAWATANKUASA SEKOLAH (KOD J)
# ========================================================================
MYSG_PORTFOLIO_P = {
    "P01": ("Guru Kelas", 3.5),
    "P02": ("Guru Bertugas Harian", 2.0),
    "P03": ("Penyelaras PPKI Lantikan Dalaman", 3.5),
    "P04": ("Setiausaha Latihan dalam Perkhidmatan", 2.0),
    "P05": ("Penyelaras Tahun/Tingkatan", 2.0),
    "P06": ("Setiausaha Jawatankuasa", 1.0),
    "P07": ("Guru Bimbingan Lantikan Dalaman", 3.0),
    "P08": ("Ketua Panitia", 3.0),
    "P09": ("Setiausaha Peperiksaan Dalaman", 3.5),
    "P10": ("Setiausaha Peperiksaan Awam", 5.0),
    "P11": ("Penyelaras ICT Lantikan Dalaman", 2.5),
    "P12": ("Penyelaras Pusat Sumber Sekolah Lantikan Dalaman", 2.5),
    "P13": ("Guru Resos Masalah Penglihatan", 2.5),
    "P14": ("Ketua Guru Disiplin", 4.5),
    "P15": ("Penyelaras Skim Pinjaman Buku Teks", 3.0),
    "P16": ("Warden Asrama", 8.0),
    "P17": ("Setiausaha Sukan", 3.5),
    "P18": ("Penyelaras Unit-Unit Kokurikulum", 2.0),
    "P19": ("Guru Penasihat Unit-Unit Kokurikulum", 1.5),
    "P30": ("Penyelaras Unit-Unit Lain", 1.5)
}

MYSG_JAWATANKUASA_J = {
    "J01": ("JK Pengurusan Sekolah", 1.0),
    "J02": ("JK Pengurusan Maklumat Sekolah", 1.0),
    "J03": ("JK Pengurusan Sumber Manusia", 1.0),
    "J04": ("JK Pengurusan Kewangan, Akaun dan Aset Sekolah", 1.0),
    "J05": ("JK Standard Kualiti Pendidikan Malaysia", 1.0),
    "J06": ("JK Pendidikan Khas Sekolah", 1.0),
    "J07": ("JK Pengurusan Prasekolah", 1.0),
    "J08": ("JK Pengurusan Bencana Sekolah", 0.5),
    "J09": ("JK Persatuan Ibu Bapa dan Guru (PIBG)", 1.0),
    "J10": ("JK Kelab Kebajikan Guru dan Kakitangan", 0.5),
    "J11": ("JK Pengurusan Murid Orang Asli", 1.0),
    "J12": ("JK Pengurusan Kurikulum", 1.0),
    "J13": ("JK Panitia Mata Pelajaran", 1.0),
    "J14": ("JK Pentaksiran", 1.0),
    "J15": ("JK Pengurusan Sumber dan Teknologi Pendidikan", 1.0),
    "J16": ("JK Pengurusan Hal Ehwal Murid (HEM)", 1.0),
    "J17": ("JK Pengurusan Disiplin Murid", 1.0),
    "J18": ("JK Pengurusan 3K (Kebersihan, Kesihatan dan Keselamatan)", 1.0),
    "J19": ("JK Bimbingan dan Kaunseling", 1.0),
    "J20": ("JK Pengurusan Asrama", 1.0),
    "J21": ("JK Pengurusan Kokurikulum", 1.0),
    "J22": ("JK Pembangunan Sukan Sekolah", 1.0),
    "J23": ("JK Sukan Tahunan Sekolah", 0.5)
}

ALL_J_CODES = list(MYSG_JAWATANKUASA_J.keys())

# ========================================================================
# 3. PEMETAAN PINTAR EX-OFFICIO & KAWALAN PERTINDIHAN (H -> P/J DAN P -> J)
# ========================================================================

# 3A. KOD H -> KOD J (AUTO-INJECT KE SURAT LANTIKAN + SERAP 0.0 JAM)
MYSG_H_TO_J_INJECT_MAP = {
    "HR08": [("J15", "Penyelaras ICT (Tugas Hakiki)"), ("J02", "AJK (Tugas Hakiki)"), ("J12", "AJK (Tugas Hakiki)")],
    "HM15": [("J15", "Penyelaras ICT (Tugas Hakiki)"), ("J02", "AJK (Tugas Hakiki)"), ("J12", "AJK (Tugas Hakiki)")],
    "HR09": [("J15", "Setiausaha PSS (Tugas Hakiki)"), ("J12", "AJK (Tugas Hakiki)"), ("J04", "AJK (Tugas Hakiki)")],
    "HM16": [("J15", "Setiausaha PSS (Tugas Hakiki)"), ("J12", "AJK (Tugas Hakiki)"), ("J04", "AJK (Tugas Hakiki)")],
    "HR10": [("J02", "Setiausaha JPMS (Tugas Hakiki)"), ("J01", "AJK (Tugas Hakiki)"), ("J05", "AJK (Tugas Hakiki)")],
    "HM17": [("J02", "Setiausaha JPMS (Tugas Hakiki)"), ("J01", "AJK (Tugas Hakiki)"), ("J05", "AJK (Tugas Hakiki)")],
    "HM12": [
        ("J01", "AJK (Tugas Hakiki)"), ("J12", "AJK Induk (Tugas Hakiki)"),
        ("J13", "Ketua Bidang (Tugas Hakiki)"), ("J14", "AJK (Tugas Hakiki)"),
        ("J05", "AJK (Tugas Hakiki)"), ("J15", "AJK (Tugas Hakiki)"), ("J04", "AJK (Tugas Hakiki)")
    ],
    "HM13": [("J01", "AJK (Tugas Hakiki)"), ("J12", "AJK (Tugas Hakiki)"), ("J21", "AJK (Tugas Hakiki)"), ("J22", "Ketua Bidang Sukan (Tugas Hakiki)")],
    "HM14": [("J01", "AJK (Tugas Hakiki)"), ("J12", "AJK (Tugas Hakiki)"), ("J21", "Ketua Bidang Seni (Tugas Hakiki)")],
    "HR22": [("J19", "Setiausaha B&K (Tugas Hakiki)"), ("J16", "AJK (Tugas Hakiki)"), ("J17", "AJK (Tugas Hakiki)"), ("J08", "AJK (Tugas Hakiki)")],
    "HR23": [("J19", "Setiausaha B&K (Tugas Hakiki)"), ("J16", "AJK (Tugas Hakiki)"), ("J17", "AJK (Tugas Hakiki)"), ("J08", "AJK (Tugas Hakiki)")],
    "HM52": [("J19", "Setiausaha B&K (Tugas Hakiki)"), ("J16", "AJK (Tugas Hakiki)"), ("J17", "AJK (Tugas Hakiki)"), ("J08", "AJK (Tugas Hakiki)")],
    "HR24": [("J03", "Urusetia Sumber Manusia (Tugas Hakiki)"), ("J04", "AJK Kewangan & Aset (Tugas Hakiki)")],
    "HM53": [("J03", "Urusetia Sumber Manusia (Tugas Hakiki)"), ("J04", "AJK Kewangan & Aset (Tugas Hakiki)")],
    "HR25": [("J04", "Pembantu Urusetia Kewangan (Tugas Hakiki)")],
    "HM54": [("J04", "Pembantu Urusetia Kewangan (Tugas Hakiki)")],
    "HR26": [("J02", "AJK Teknikal (Tugas Hakiki)"), ("J15", "AJK Teknikal ICT (Tugas Hakiki)")],
    "HM55": [("J02", "AJK Teknikal (Tugas Hakiki)"), ("J15", "AJK Teknikal ICT (Tugas Hakiki)")],
    "HR27": [("J07", "AJK Pelaksana Prasekolah (Tugas Hakiki)"), ("J18", "AJK 3K Pra (Tugas Hakiki)")],
    "HR28": [("J06", "AJK Pelaksana PPKI (Tugas Hakiki)"), ("J18", "AJK 3K PPKI (Tugas Hakiki)")],
    "HM56": [("J06", "AJK Pelaksana PPKI (Tugas Hakiki)"), ("J18", "AJK 3K PPKI (Tugas Hakiki)")],
    "HR29": [("J20", "AJK Asrama (Tugas Hakiki)"), ("J18", "AJK 3K Asrama (Tugas Hakiki)"), ("J08", "AJK (Tugas Hakiki)"), ("J04", "AJK (Tugas Hakiki)")],
    "HM57": [("J20", "AJK Asrama (Tugas Hakiki)"), ("J18", "AJK 3K Asrama (Tugas Hakiki)"), ("J08", "AJK (Tugas Hakiki)"), ("J04", "AJK (Tugas Hakiki)")],
    "HR31": [("J20", "Urusetia Pengurusan Asrama (Tugas Hakiki)"), ("J18", "AJK 3K Asrama (Tugas Hakiki)"), ("J08", "AJK (Tugas Hakiki)"), ("J04", "AJK Bekalan Makan (Tugas Hakiki)")],
    "HM59": [("J20", "Urusetia Pengurusan Asrama (Tugas Hakiki)"), ("J18", "AJK 3K Asrama (Tugas Hakiki)"), ("J08", "AJK (Tugas Hakiki)"), ("J04", "AJK Bekalan Makan (Tugas Hakiki)")],
    "HR36": [("J08", "AJK Keselamatan Makmal (Tugas Hakiki)"), ("J18", "AJK 3K Makmal (Tugas Hakiki)"), ("J04", "AJK Aset Makmal (Tugas Hakiki)")],
    "HM64": [("J08", "AJK Keselamatan Makmal (Tugas Hakiki)"), ("J18", "AJK 3K Makmal (Tugas Hakiki)"), ("J04", "AJK Aset Makmal (Tugas Hakiki)")],
    "HM70": [("J15", "AJK Perpustakaan (Tugas Hakiki)"), ("J04", "AJK Aset PSS (Tugas Hakiki)")],
    "HM67": [("J18", "AJK Kesihatan (Tugas Hakiki)"), ("J08", "AJK Kecemasan (Tugas Hakiki)"), ("J22", "AJK Sukan (Tugas Hakiki)")],
    "HM69": [("J18", "AJK Kesihatan (Tugas Hakiki)"), ("J08", "AJK Kecemasan (Tugas Hakiki)"), ("J22", "AJK Sukan (Tugas Hakiki)")],
    "HM72": [("J18", "AJK Kesihatan (Tugas Hakiki)"), ("J08", "AJK Kecemasan (Tugas Hakiki)"), ("J22", "AJK Sukan (Tugas Hakiki)")],
    "HM74": [("J18", "AJK Kesihatan (Tugas Hakiki)"), ("J08", "AJK Kecemasan (Tugas Hakiki)"), ("J22", "AJK Sukan (Tugas Hakiki)")],
    "HM75": [("J18", "AJK Pemakanan & Kesihatan (Tugas Hakiki)"), ("J08", "AJK (Tugas Hakiki)"), ("J22", "AJK Sukan (Tugas Hakiki)")],
}

# 3B. KOD H -> KOD J (SERAP SENYAP 0.0 JAM TANPA SUNTIK SURAT SUPAYA SURAT PENTADBIR TIDAK SESAK)
MYSG_H_TO_J_SILENT_MAP = {
    "HR01": ALL_J_CODES,
    "HM01": ALL_J_CODES,
    "HR02": ["J01", "J02", "J03", "J04", "J05", "J12", "J13", "J14", "J15"],
    "HM02": ["J01", "J02", "J03", "J04", "J05", "J12", "J13", "J14", "J15"],
    "HR03": ["J01", "J05", "J08", "J11", "J16", "J17", "J18", "J19", "J20"],
    "HM03": ["J01", "J05", "J08", "J11", "J16", "J17", "J18", "J19", "J20"],
    "HR04": ["J01", "J05", "J09", "J21", "J22", "J23"],
    "HM04": ["J01", "J05", "J09", "J21", "J22", "J23"],
    "HR05": ["J01", "J05", "J12", "J16", "J17", "J18"],
    "HM05": ["J01", "J05", "J12", "J16", "J17", "J18"],
    "HR06": ["J01", "J05", "J06", "J12", "J16", "J21"],
    "HM06": ["J01", "J05", "J06", "J12", "J16", "J21"],
    "HR07": ["J01", "J05", "J12", "J14", "J16", "J21", "J22"],
    "HM07": ["J01", "J05", "J12", "J14", "J16", "J21", "J22"],
    "HM08": ["J01", "J05", "J12", "J14", "J16", "J21", "J22"],
    "HM09": ["J01", "J05", "J12", "J14", "J16", "J21", "J22"],
    "HM10": ["J01", "J05", "J12", "J14", "J16", "J21", "J22"],
    "HM11": ["J01", "J05", "J12", "J14", "J16", "J21", "J22"],
    # AKP Operasi Am / Logistik / Teknikal (Serap J18 & J08 jika ditugaskan mengikut skop keselamatan fizikal)
    "HR30": ["J18", "J08"], "HR32": ["J18", "J08"], "HR33": ["J18", "J08"],
    "HR34": ["J18", "J08"], "HR35": ["J18", "J08"], "HR37": ["J18", "J08"],
    "HM58": ["J18", "J08"], "HM60": ["J18", "J08"], "HM61": ["J18", "J08"],
    "HM62": ["J18", "J08"], "HM63": ["J18", "J08"], "HM65": ["J18", "J08"],
    "HM66": ["J18", "J08"], "HM68": ["J18", "J08"], "HM71": ["J18", "J08"], "HM73": ["J18", "J08"],
}

# 3C. KOD H -> KOD P (SEKATAN KIRAAN BERGANDA LANTIKAN DALAMAN PADA JAWATAN HAKIKI)
MYSG_H_TO_P_DIRECT_ABSORB = {
    "HR04": ["P18"], "HM04": ["P18"],
    "HR06": ["P03"], "HM06": ["P03"],
    "HR07": ["P05"], "HM07": ["P05"], "HM08": ["P05"], "HM09": ["P05"], "HM10": ["P05"], "HM11": ["P05"],
    "HM12": ["P08"], "HM13": ["P08"], "HM14": ["P08"],
    "HR08": ["P11"], "HM15": ["P11"],
    "HR09": ["P12"], "HM16": ["P12"],
    "HR22": ["P07"], "HR23": ["P07"], "HM52": ["P07"],
    "HR26": ["P11"], "HM55": ["P11"],
    "HR28": ["P03"], "HM56": ["P03"],
    "HR29": ["P16"], "HM57": ["P16"], "HR31": ["P16"], "HM59": ["P16"],
    "HM70": ["P12"],
}

# 3D. KOD P -> KOD J (AUTO-INJECT KE SURAT LANTIKAN + SERAP 0.0 JAM)
MYSG_P_TO_J_AUTO_MAP = {
    "P01": ["J16", "J18", "J19"],                 # Guru Kelas -> JK HEM, JK 3K, JK B&K
    "P03": ["J06", "J12", "J16"],                 # Penyelaras PPKI Dalaman -> JK PPKI, Kurikulum, HEM
    "P04": ["J03"],                               # SU LDP -> JK Sumber Manusia
    "P05": ["J12", "J14", "J16"],                 # Penyelaras Tahun/Tingkatan -> Kurikulum, Pentaksiran, HEM
    "P07": ["J19", "J16", "J17"],                 # Guru Bimbingan Dalaman -> B&K, HEM, Disiplin
    "P08": ["J12", "J13", "J14", "J04", "J15"],   # Ketua Panitia -> Kurikulum, Panitia, Pentaksiran, Kewangan, PSS
    "P09": ["J14", "J12"],                        # SU Peperiksaan Dalaman -> Pentaksiran, Kurikulum
    "P10": ["J14", "J12"],                        # SU Peperiksaan Awam -> Pentaksiran, Kurikulum
    "P11": ["J15", "J02"],                        # Penyelaras ICT Dalaman -> Sumber/ICT, JPMS
    "P12": ["J15", "J12"],                        # Penyelaras PSS Dalaman -> Sumber/PSS, Kurikulum
    "P13": ["J06", "J15"],                        # Guru Resos Penglihatan -> Pendidikan Khas, Sumber
    "P14": ["J17", "J16", "J18", "J19"],          # Ketua Guru Disiplin -> Disiplin, HEM, 3K, B&K
    "P15": ["J16", "J04"],                        # Penyelaras SPBT -> HEM, Kewangan/Aset
    "P16": ["J20", "J16", "J17", "J18"],          # Warden Asrama -> Asrama, HEM, Disiplin, 3K
    "P17": ["J22", "J23", "J21"],                 # SU Sukan -> Pembangunan Sukan, Sukan Tahunan, Koko
    "P18": ["J21"],                               # Penyelaras Unit Koko -> JK Pengurusan Koko (+ J22/J23 jika Sukan)
}

# 3E. KOD P -> KOD J (SERAP SENYAP SAHAJA TANPA SUNTIK KE SEMUA SURAT GURU BIASA)
MYSG_P_TO_J_SILENT_MAP = {
    "P19": ["J21", "J22", "J23"],                 # Guru Penasihat Kokurikulum -> Serap jam JK Koko/Sukan jika ditaip
}

# 3F. PADANAN KATA KUNCI 'DETAIL_P' BAGI KOD GENERIK P06 (SETIAUSAHA JK) & P30 (PENYELARAS LAIN)
MYSG_DETAIL_P_KEYWORD_MAP = [
    (["PIBG", "PIBKS", "SARANA"], ["J09"]),
    (["KELAB GURU", "KEBAJIKAN GURU", "KEBAJIKAN KAKITANGAN", "KKGK", "KGK"], ["J10"]),
    (["MAKLUMAT", "JPMS", "JKPMS", "APDM", "IDME", "EMIS", "DATA"], ["J02"]),
    (["SUMBER MANUSIA", "LATIHAN", "LDP", "SPLKPM", "HRMIS"], ["J03"]),
    (["KEWANGAN", "AKAUN", "ASET", "JKPKAS", "PEROLEHAN", "STOK"], ["J04"]),
    (["SKPM", "TS25", "KUALITI", "PBPPP"], ["J05"]),
    (["PENDIDIKAN KHAS", "PPKI", "INKLUSIF", "MBPK"], ["J06"]),
    (["PRASEKOLAH", "PRA SEKOLAH"], ["J07"]),
    (["BENCANA", "KEBAKARAN", "KECEMASAN"], ["J08"]),
    (["ORANG ASLI", "ORANG ASAL", "PRIBUMI", "KEDAP"], ["J11"]),
    (["PENTAKSIRAN", "PEPERIKSAAN", "PBD", "PBS", "UASA", "SPM", "STPM"], ["J14"]),
    (["PUSAT SUMBER", "PSS", "PERPUSTAKAAN", "NILAM", "MEDIA", "ICT", "DELIMA", "BESTARI"], ["J15"]),
    (["DISIPLIN", "PENGAWAS", "SSDM"], ["J17"]),
    (["3K", "KESIHATAN", "KESELAMATAN", "KEBERSIHAN", "DENGGI", "KANTIN", "TANDAS", "RAWATAN"], ["J18"]),
    (["BIMBINGAN", "KAUNSELING", "PPDA", "PSIKOMETRIK"], ["J19"]),
    (["ASRAMA", "DEWAN MAKAN"], ["J20"]),
    (["SUKAN TAHUNAN", "OLAHRAGA", "MERENTAS DESA"], ["J23"]),
    (["PEMBANGUNAN SUKAN", "1M1S", "MSSD"], ["J22"]),
    (["KOKURIKULUM", "PAJSK", "BERUNIFORM", "KELAB DAN PERSATUAN"], ["J21"]),
    (["KURIKULUM", "JADUAL WAKTU", "PENCERAPAN", "HIP", "MBMMBI", "PANITIA"], ["J12"]),
    (["HEM", "HAL EHWAL MURID", "RMT", "KWAMP", "BAP", "KEBAJIKAN MURID", "SPBT", "KEHADIRAN"], ["J16"]),
    (["PENGURUSAN SEKOLAH", "TAKWIM", "PROTOKOL", "MESYUARAT GURU"], ["J01"]),
]


def is_empty_val(val):
    if val is None or pd.isna(val):
        return True
    v = str(val).strip().lower()
    return v in ["", "nan", "none", "null", "-", "none | none"]


def extract_code(val):
    if is_empty_val(val):
        return ""
    raw = str(val).split('|')[0].strip().upper()
    if ' - ' in raw:
        raw = raw.split(' - ')[0].strip()
    return raw


def normalize_p_code(val):
    code = extract_code(val)
    if code.startswith("PR") or code.startswith("PM"):
        return "P" + code[2:]
    return code


def normalize_j_code(val):
    code = extract_code(val)
    if code.startswith("JR") or code.startswith("JM"):
        return "J" + code[2:]
    return code


def get_effective_kod_h(row):
    """Mendapatkan kod H (contoh: HR10 / HM17) daripada Kod_H_1 atau fallback ke lajur Jawatan."""
    kh = extract_code(row.get('Kod_H_1', ''))
    if kh.startswith(('HR', 'HM')):
        return kh
    jaw = extract_code(row.get('Jawatan', ''))
    if jaw.startswith(('HR', 'HM')):
        return jaw
    return kh


def match_detail_p_to_j_codes(p_code, detail_text):
    """Memadankan kata kunci Detail_P untuk kod generik P06/P30 serta syarat khas P08 & P18."""
    dtl_up = "" if is_empty_val(detail_text) else str(detail_text).upper()
    matched = []

    if p_code == "P08":
        # Ketua Panitia Sains / Fizik / Kimia / Biologi / RBT / Bengkel diserap ke JK Bencana (J08)
        high_risk_subj = ["SAINS", "FIZIK", "KIMIA", "BIOLOGI", "RBT", "REKA BENTUK", "TEKNOLOGI", "BENGKEL", "AMALI", "VOKASIONAL", "TEKNIKAL"]
        if any(k in dtl_up for k in high_risk_subj):
            matched.append("J08")

    elif p_code == "P18":
        # Penyelaras Sukan & Permainan / 1M1S diserap ke J22 & J23
        if any(k in dtl_up for k in ["SUKAN", "PERMAINAN", "1M1S", "OLAHRAGA", "RUMAH SUKAN"]):
            matched.extend(["J22", "J23"])

    elif p_code in ("P06", "P30") and dtl_up:
        for keywords, j_targets in MYSG_DETAIL_P_KEYWORD_MAP:
            if any(k in dtl_up for k in keywords):
                for jc in j_targets:
                    if jc not in matched:
                        matched.append(jc)

    return matched


def resolve_row_absorptions(row, jenis_sekolah="Sekolah Rendah"):
    """
    Menganalisis satu baris kakitangan dan memulangkan maklumat lengkap penyerapan:
    - h_code: Kod H berkesan (cth: 'HR10')
    - h_injected_j: dict { 'J02': 'Setiausaha JPMS (Tugas Hakiki)', ... }
    - h_absorbed_j: set semua Kod J generik yang diserap oleh Kod H (0.0 jam)
    - p_injected_j: list Kod J generik yang perlu disuntik oleh Kod P aktif
    - p_absorbed_j: set semua Kod J generik yang diserap oleh Kod P aktif (0.0 jam)
    - absorbed_p_slots: set indeks slot i (1..15) di mana Kod_P_i bertindan dengan Kod H (0.0 jam)
    """
    kod_h = get_effective_kod_h(row)

    # 1. Kumpul serapan J daripada Kod H
    h_inject_pairs = MYSG_H_TO_J_INJECT_MAP.get(kod_h, [])
    h_injected_j = {jc: role for jc, role in h_inject_pairs}
    h_silent_j = set(MYSG_H_TO_J_SILENT_MAP.get(kod_h, []))
    h_absorbed_j = set(h_injected_j.keys()) | h_silent_j

    # 2. Semak setiap slot Kod_P_1..15 untuk sekatan H <-> P dan rantaian P -> J
    direct_blocked_p = set(MYSG_H_TO_P_DIRECT_ABSORB.get(kod_h, []))
    absorbed_p_slots = set()
    p_injected_j = []
    p_absorbed_j = set()

    for i in range(1, 16):
        raw_p = row.get(f'Kod_P_{i}', '')
        if is_empty_val(raw_p):
            continue
        p_gen = normalize_p_code(raw_p)
        dtl_p = row.get(f'Detail_P_{i}', '')
        kw_j_list = match_detail_p_to_j_codes(p_gen, dtl_p)

        # Semak sama ada Kod_P_i bertindan dengan skop hakiki Kod H
        is_p_absorbed_by_h = False
        if p_gen in direct_blocked_p:
            is_p_absorbed_by_h = True
        elif p_gen in ("P06", "P30") and h_absorbed_j:
            # Jika P06 tiada butiran pada pentadbir/pegawai khas, atau butirannya merujuk JK hakiki pegawai
            if is_empty_val(dtl_p) and kod_h in (
                {"HR01", "HM01", "HR08", "HM15", "HR09", "HM16", "HR10", "HM17", "HR22", "HR23", "HM52", "HR24", "HM53", "HR25", "HM54"}
                | {f"HR{n:02d}" for n in range(2, 8)}
                | {f"HM{n:02d}" for n in range(2, 15)}
            ):
                is_p_absorbed_by_h = True
            elif kw_j_list and all(jc in h_absorbed_j for jc in kw_j_list):
                is_p_absorbed_by_h = True

        if is_p_absorbed_by_h:
            absorbed_p_slots.add(i)

        # Kumpul Kod J yang diikat oleh Kod P ini
        for jc in MYSG_P_TO_J_AUTO_MAP.get(p_gen, []):
            if jc not in p_injected_j:
                p_injected_j.append(jc)
            p_absorbed_j.add(jc)

        for jc in kw_j_list:
            if jc not in p_injected_j:
                p_injected_j.append(jc)
            p_absorbed_j.add(jc)

        for jc in MYSG_P_TO_J_SILENT_MAP.get(p_gen, []):
            p_absorbed_j.add(jc)

    return {
        "kod_h": kod_h,
        "h_injected_j": h_injected_j,
        "h_absorbed_j": h_absorbed_j,
        "p_injected_j": p_injected_j,
        "p_absorbed_j": p_absorbed_j,
        "absorbed_p_slots": absorbed_p_slots,
    }


def inject_auto_jawatankuasa(p_codes_list, current_j_codes_list, kod_h="", p_details_list=None):
    """
    Menyemak Kod H dan senarai Kod P semasa serta memulangkan senarai Kod J generik (maksimum 15)
    termasuk keahlian ex-officio. Kekal serasi dengan panggilan 2 argumen mahupun 4 argumen.
    """
    updated_j_codes = []
    for j_raw in current_j_codes_list:
        jc = normalize_j_code(j_raw)
        if jc and jc not in updated_j_codes:
            updated_j_codes.append(jc)

    clean_h = extract_code(kod_h)
    for jc, _ in MYSG_H_TO_J_INJECT_MAP.get(clean_h, []):
        if jc not in updated_j_codes:
            updated_j_codes.append(jc)

    p_details_safe = p_details_list if isinstance(p_details_list, list) else [""] * len(p_codes_list)
    for idx, p_code in enumerate(p_codes_list):
        clean_p = normalize_p_code(p_code)
        dtl_p = p_details_safe[idx] if idx < len(p_details_safe) else ""

        for jc in MYSG_P_TO_J_AUTO_MAP.get(clean_p, []):
            if jc not in updated_j_codes:
                updated_j_codes.append(jc)

        for jc in match_detail_p_to_j_codes(clean_p, dtl_p):
            if jc not in updated_j_codes:
                updated_j_codes.append(jc)

    return [j for j in updated_j_codes if j][:15]


def synchronize_row_jawatankuasa(row_dict, jenis_sekolah="Sekolah Rendah"):
    """
    Menyegerakkan lajur Kod_J_1..15 dan Detail_J_1..15 secara automatik bagi satu rekod staf:
    - Membuang JK automatik lama jika Kod H / Kod P induknya telah ditukar/dibuang.
    - Menyuntik JK ex-officio baharu daripada Kod H (dengan label '(Tugas Hakiki)') dan Kod P
      supaya Surat Lantikan PDF (Tab 6) dan HTML mempunyai senarai lantikan yang lengkap.
    """
    is_sm = "Menengah" in str(jenis_sekolah)
    prefix_j = "JM" if is_sm else "JR"

    info = resolve_row_absorptions(row_dict, jenis_sekolah)
    h_injected_j = info["h_injected_j"]
    p_injected_j = info["p_injected_j"]
    valid_auto_j = set(h_injected_j.keys()) | set(p_injected_j)

    kept_entries = []
    seen_j = set()

    for i in range(1, 16):
        raw_kj = row_dict.get(f'Kod_J_{i}', None)
        raw_dj = row_dict.get(f'Detail_J_{i}', None)
        if is_empty_val(raw_kj):
            continue

        j_gen = normalize_j_code(raw_kj)
        if not j_gen or j_gen in seen_j:
            continue

        dj_str = "" if is_empty_val(raw_dj) else str(raw_dj).strip()
        is_system_auto = (
            dj_str in ("Diserap Secara Automatik", "Diserap dalam tugas utama")
            or dj_str.endswith("(Tugas Hakiki)")
        )

        # Gugurkan JK automatik lama jika jawatan H atau P asalnya sudah tiada
        if is_system_auto and j_gen not in valid_auto_j:
            continue

        # Kemas kini label peranan jika kini terikat di bawah Kod H
        if j_gen in h_injected_j and (not dj_str or is_system_auto):
            dj_str = h_injected_j[j_gen]
        elif j_gen in p_injected_j and not dj_str:
            dj_str = "Diserap Secara Automatik"

        j_title = MYSG_JAWATANKUASA_J.get(j_gen, ("", 1.0))[0]
        formatted_kj = f"{j_gen.replace('J', prefix_j)} | {j_title}" if j_title else str(raw_kj).strip()

        seen_j.add(j_gen)
        kept_entries.append((formatted_kj, dj_str if dj_str else None))

    # Suntik JK Ex-Officio daripada Kod H dahulu
    for j_gen, role_label in h_injected_j.items():
        if j_gen not in seen_j and len(kept_entries) < 15:
            j_title = MYSG_JAWATANKUASA_J.get(j_gen, ("", 1.0))[0]
            formatted_kj = f"{j_gen.replace('J', prefix_j)} | {j_title}"
            seen_j.add(j_gen)
            kept_entries.append((formatted_kj, role_label))

    # Suntik JK Ex-Officio daripada Kod P seterusnya
    for j_gen in p_injected_j:
        if j_gen not in seen_j and len(kept_entries) < 15:
            j_title = MYSG_JAWATANKUASA_J.get(j_gen, ("", 1.0))[0]
            formatted_kj = f"{j_gen.replace('J', prefix_j)} | {j_title}"
            seen_j.add(j_gen)
            kept_entries.append((formatted_kj, "Diserap Secara Automatik"))

    for i in range(1, 16):
        if i <= len(kept_entries):
            row_dict[f'Kod_J_{i}'] = kept_entries[i - 1][0]
            row_dict[f'Detail_J_{i}'] = kept_entries[i - 1][1]
        else:
            row_dict[f'Kod_J_{i}'] = None
            row_dict[f'Detail_J_{i}'] = None

    return row_dict


def determine_kategori_staf(row):
    """Mengenal pasti sama ada staf ialah 'Guru' atau 'Anggota Kumpulan Pelaksana'."""
    kumpulan_input = str(row.get('Kumpulan', '')).strip()
    if kumpulan_input in ['Guru', 'Anggota Kumpulan Pelaksana']:
        return kumpulan_input

    gred = str(row.get('Gred', '')).upper().strip()
    jawatan = str(row.get('Jawatan', '')).upper().strip()
    kod_h = get_effective_kod_h(row)
    detail_h = str(row.get('Detail_H_1', '')).upper().strip()

    if any(gred.startswith(prefix) for prefix in ['DG', 'DC', 'UD']):
        return 'Guru'

    kata_kunci_guru = ['GURU', 'PENGETUA', 'GURU BESAR', 'PENOLONG KANAN', 'PK ', 'GDM', 'GAB', 'GBK', 'GPM', 'GKMP', 'JURULATIH']
    if any(k in jawatan or k in detail_h for k in kata_kunci_guru):
        return 'Guru'

    if kod_h.startswith('HR'):
        try:
            if int(kod_h.replace('HR', '').strip()) <= 23:
                return 'Guru'
        except ValueError:
            pass

    if kod_h.startswith('HM'):
        try:
            if int(kod_h.replace('HM', '').strip()) <= 52:
                return 'Guru'
        except ValueError:
            pass

    return 'Anggota Kumpulan Pelaksana'


def calculate_workload_df(df, jenis_sekolah="Sekolah Rendah"):
    if df is None or df.empty:
        return df

    df_out = df.copy().reset_index(drop=True)
    is_sm = "Menengah" in str(jenis_sekolah)
    kadar_pdp_jam = 40.0 / 60.0 if is_sm else 30.0 / 60.0
    mapping_h = MYSG_PORTFOLIO_H_SM if is_sm else MYSG_PORTFOLIO_H_SR

    # Pastikan kesemua 15 slot Kod_J dan Detail_J wujud & disegerakkan secara automatik
    for i in range(1, 16):
        if f'Kod_J_{i}' not in df_out.columns:
            df_out[f'Kod_J_{i}'] = None
        if f'Detail_J_{i}' not in df_out.columns:
            df_out[f'Detail_J_{i}'] = None

    records_synced = [synchronize_row_jawatankuasa(rec, jenis_sekolah) for rec in df_out.to_dict(orient='records')]
    df_out = pd.DataFrame(records_synced)

    # 1. Setkan lajur Kumpulan
    df_out['Kumpulan'] = df_out.apply(determine_kategori_staf, axis=1)
    if 'Kategori_Staf' in df_out.columns:
        df_out.drop(columns=['Kategori_Staf'], inplace=True)

    # 2. Hitung Jam PdP
    pdp_cols = [c for c in df_out.columns if c.startswith('Waktu_')]
    if pdp_cols:
        for col in pdp_cols:
            df_out[col] = pd.to_numeric(df_out[col], errors='coerce').fillna(0)
        df_out['JUMLAH_WAKTU_PDP'] = df_out[pdp_cols].sum(axis=1)
        df_out['JUMLAH_JAM_PDP'] = df_out['JUMLAH_WAKTU_PDP'] * kadar_pdp_jam
    else:
        df_out['JUMLAH_WAKTU_PDP'] = 0
        df_out['JUMLAH_JAM_PDP'] = 0.0

    # 3. Hitung Jam Portfolio H (Menggunakan Tapak Asas Terlaras)
    def get_jam_h(row):
        kod_raw = get_effective_kod_h(row)
        if kod_raw in mapping_h:
            return mapping_h[kod_raw][1]
        return 0.0

    df_out['JUMLAH_JAM_PORTFOLIO_H'] = df_out.apply(get_jam_h, axis=1)

    # 4. Hitung Jam Portfolio P & Jawatankuasa J (Dengan Kawalan Pertindihan H -> P/J & P -> J)
    def compute_p_and_j_hours(row):
        info = resolve_row_absorptions(row, jenis_sekolah)
        absorbed_p_slots = info["absorbed_p_slots"]
        all_absorbed_j = info["h_absorbed_j"] | info["p_absorbed_j"]

        total_p = 0.0
        for i in range(1, 16):
            kod_raw = row.get(f'Kod_P_{i}', '')
            if is_empty_val(kod_raw):
                continue
            # Sifarkan jam jika Kod_P_i bertindan dengan Jawatan Hakiki (Kod H)
            if i in absorbed_p_slots:
                continue
            mapped_p = normalize_p_code(kod_raw)
            if mapped_p in MYSG_PORTFOLIO_P:
                total_p += MYSG_PORTFOLIO_P[mapped_p][1]
            elif mapped_p:
                total_p += 1.0

        total_j = 0.0
        seen_j_codes = set()
        for i in range(1, 16):
            kod_raw = row.get(f'Kod_J_{i}', '')
            if is_empty_val(kod_raw):
                continue
            mapped_j = normalize_j_code(kod_raw)
            if not mapped_j or mapped_j in seen_j_codes:
                continue
            seen_j_codes.add(mapped_j)

            # Sifarkan jam jika Kod J telah dirangkum oleh Kod H atau diserap oleh Kod P
            if mapped_j in all_absorbed_j:
                continue

            if mapped_j in MYSG_JAWATANKUASA_J:
                total_j += MYSG_JAWATANKUASA_J[mapped_j][1]
            else:
                total_j += 0.5

        return pd.Series([total_p, total_j])

    df_out[['JUMLAH_JAM_PORTFOLIO_P', 'JUMLAH_JAM_JAWATANKUASA']] = df_out.apply(compute_p_and_j_hours, axis=1)

    # 5. Hitung Jumlah Beban Keseluruhan
    df_out['JUMLAH_BEBAN_KESELURAHAN'] = (
        df_out['JUMLAH_JAM_PDP'] +
        df_out['JUMLAH_JAM_PORTFOLIO_H'] +
        df_out['JUMLAH_JAM_PORTFOLIO_P'] +
        df_out['JUMLAH_JAM_JAWATANKUASA']
    )

    # 6. Susun Semula Lajur
    cols = list(df_out.columns)
    if 'Kumpulan' in cols:
        cols.remove('Kumpulan')

    if 'No_KP' in cols:
        idx = cols.index('No_KP') + 1
        cols.insert(idx, 'Kumpulan')
    else:
        cols.insert(1, 'Kumpulan')

    return df_out[cols]


def calculate_summary_metrics(df):
    if df is None or df.empty:
        return {
            'total_staf': 0, 'total_guru': 0, 'total_akp': 0,
            'avg_beban_staf': 0.0, 'avg_pdp_guru': 0.0,
            'avg_port_guru': 0.0, 'avg_beban_guru': 0.0,
            'avg_port_akp': 0.0, 'avg_jawat_akp': 0.0, 'avg_beban_akp': 0.0
        }

    total_staf = len(df)
    kategori_col = 'Kumpulan' if 'Kumpulan' in df.columns else 'Kategori_Staf'

    df_guru = df[df[kategori_col] == 'Guru']
    df_akp = df[df[kategori_col] == 'Anggota Kumpulan Pelaksana']

    total_guru = len(df_guru)
    total_akp = len(df_akp)

    avg_beban_staf = df['JUMLAH_BEBAN_KESELURAHAN'].mean() if total_staf > 0 else 0.0

    avg_pdp_guru = df_guru['JUMLAH_JAM_PDP'].mean() if total_guru > 0 else 0.0
    avg_port_guru = (df_guru['JUMLAH_JAM_PORTFOLIO_H'] + df_guru['JUMLAH_JAM_PORTFOLIO_P']).mean() if total_guru > 0 else 0.0
    avg_beban_guru = df_guru['JUMLAH_BEBAN_KESELURAHAN'].mean() if total_guru > 0 else 0.0

    avg_port_akp = (df_akp['JUMLAH_JAM_PORTFOLIO_H'] + df_akp['JUMLAH_JAM_PORTFOLIO_P']).mean() if total_akp > 0 else 0.0
    avg_jawat_akp = df_akp['JUMLAH_JAM_JAWATANKUASA'].mean() if total_akp > 0 else 0.0
    avg_beban_akp = df_akp['JUMLAH_BEBAN_KESELURAHAN'].mean() if total_akp > 0 else 0.0

    return {
        'total_staf': total_staf,
        'total_guru': total_guru,
        'total_akp': total_akp,
        'avg_beban_staf': float(avg_beban_staf),
        'avg_pdp_guru': float(avg_pdp_guru),
        'avg_port_guru': float(avg_port_guru),
        'avg_beban_guru': float(avg_beban_guru),
        'avg_port_akp': float(avg_port_akp),
        'avg_jawat_akp': float(avg_jawat_akp),
        'avg_beban_akp': float(avg_beban_akp)
    }
