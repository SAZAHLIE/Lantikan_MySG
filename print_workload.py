"""
========================================================================
MYSG KPM: MODUL PENJANAAN LAPORAN BEBAN KERJA (A4 LANDSCAPE)
========================================================================
Modul khas untuk menjana Laporan Beban Kerja terus tanpa pengelompokan kumpulan
(Sesuai untuk Cetakan Keseluruhan, Cetakan Guru, dan Cetakan AKP).
"""

import pandas as pd
from datetime import datetime, timedelta, timezone
from letterhead_template import get_official_letterhead, get_a4_print_css

TZ_MALAYSIA = timezone(timedelta(hours=8))


def clean_str(val, default="-"):
    """Membersihkan nilai kosong/NaN tanpa merosakkan perkataan seperti 'Kanan' atau 'Makanan'."""
    if val is None or pd.isna(val):
        return default
    s = str(val).strip()
    if s.lower() in ["", "nan", "none", "null", "(nan)", "-", "none | none"]:
        return default
    if s.endswith("(nan)"):
        s = s[:-5].strip()
    return s if s else default


def safe_numeric_series(df, col_name):
    """Memastikan lajur numerik ditukar kepada float secara selamat tanpa ralat AttributeError/NaN."""
    if col_name in df.columns:
        return pd.to_numeric(df[col_name], errors='coerce').fillna(0.0)
    return pd.Series(0.0, index=df.index, dtype=float)


def generate_simple_workload_report_html(df_staff, title="LAPORAN BEBAN KERJA WARGA SEKOLAH", school_info=None, session_state=None, *args, **kwargs):
    """Menjana Laporan Beban Kerja Jadual Terus (A4 Landscape) Tanpa Pengelompokan Kumpulan."""
    if isinstance(title, dict):
        school_info = title
        title = "LAPORAN BEBAN KERJA WARGA SEKOLAH"
    elif isinstance(school_info, str):
        title = school_info
        school_info = session_state if isinstance(session_state, dict) else {}

    if not isinstance(school_info, dict):
        school_info = {}

    header_html = get_official_letterhead(school_info)
    css_theme = get_a4_print_css(orientation='landscape')

    nama_sekolah = clean_str(school_info.get('nama_sekolah'), 'SEKOLAH KEBANGSAAN BANDAR SANDAKAN').upper()
    kod_sekolah = clean_str(school_info.get('kod_sekolah'), 'XBA2004').upper()
    tahun_sesi = clean_str(school_info.get('tahun_sesi'), '2026/2027')
    tarikh_cetak = datetime.now(TZ_MALAYSIA).strftime("%d/%m/%Y %I:%M %p")

    jumlah_rekod = 0
    table_rows_html = ""

    if isinstance(df_staff, pd.DataFrame) and not df_staff.empty:
        jumlah_rekod = len(df_staff)
        df_calc = df_staff.copy()

        df_calc['Jam_PdP'] = safe_numeric_series(df_calc, 'JUMLAH_JAM_PDP')
        df_calc['Jam_Port_H'] = safe_numeric_series(df_calc, 'JUMLAH_JAM_PORTFOLIO_H')
        df_calc['Jam_Port_P'] = safe_numeric_series(df_calc, 'JUMLAH_JAM_PORTFOLIO_P')
        df_calc['Jam_JK'] = safe_numeric_series(df_calc, 'JUMLAH_JAM_JAWATANKUASA')

        if 'JUMLAH_BEBAN_KESELURAHAN' in df_calc.columns:
            df_calc['Jam_Total'] = safe_numeric_series(df_calc, 'JUMLAH_BEBAN_KESELURAHAN')
        else:
            df_calc['Jam_Total'] = df_calc['Jam_PdP'] + df_calc['Jam_Port_H'] + df_calc['Jam_Port_P'] + df_calc['Jam_JK']

        for idx, (_, row) in enumerate(df_calc.iterrows(), start=1):
            nama = clean_str(row.get('Nama'), '-').upper()
            jawatan_raw = clean_str(row.get('Kod_H_1'), default="")
            if not jawatan_raw:
                jawatan_raw = clean_str(row.get('Jawatan'), '-')
            gred = clean_str(row.get('Gred'), '-')

            if gred != '-' and f"({gred})" not in jawatan_raw:
                jawatan_gred = f"{jawatan_raw} ({gred})"
            else:
                jawatan_gred = jawatan_raw

            jam_pdp = round(float(row['Jam_PdP']), 1)
            jam_port_h = round(float(row['Jam_Port_H']), 1)
            jam_port_p = round(float(row['Jam_Port_P']), 1)
            jam_jk = round(float(row['Jam_JK']), 1)
            total = round(float(row['Jam_Total']), 1)

            # AMBANG STATUS SELARAS JPA & MYSG (37.0 - 45.0 JAM)
            if total > 45.0:
                status_agihan = "<span style='color: #8b0000; font-weight: bold;'>🔴 TINGGI</span>"
            elif total >= 37.0:
                status_agihan = "<span style='color: #2e7d32; font-weight: bold;'>🟢 SEIMBANG</span>"
            else:
                status_agihan = "<span style='color: #1e429f; font-weight: bold;'>🔵 RINGAN</span>"

            table_rows_html += f"""
            <tr>
                <td style="text-align: center; font-size: 8.5pt;">{idx}</td>
                <td style="font-size: 8.5pt; white-space: nowrap; font-weight: bold;">{nama}</td>
                <td style="font-size: 8.5pt; white-space: nowrap;">{jawatan_gred}</td>
                <td style="text-align: center; font-size: 8.5pt;">{jam_pdp}</td>
                <td style="text-align: center; font-size: 8.5pt; font-weight: bold; color: #0f4c81;">{jam_port_h}</td>
                <td style="text-align: center; font-size: 8.5pt;">{jam_port_p}</td>
                <td style="text-align: center; font-size: 8.5pt;">{jam_jk}</td>
                <td style="text-align: center; font-weight: bold; font-size: 8.5pt; background-color: #f9f9f9;">{total}</td>
                <td style="text-align: center; font-size: 8.5pt; white-space: nowrap;">{status_agihan}</td>
            </tr>
            """
    else:
        table_rows_html = "<tr><td colspan='9' style='text-align:center; padding:10px;'>Tiada rekod data kakitangan.</td></tr>"

    return f"""
    <!DOCTYPE html>
    <html lang="ms">
    <head>
        <meta charset="UTF-8">
        <title>{title} - {nama_sekolah}</title>
        <style>
            {css_theme}
            
            @page {{
                @bottom-right {{
                    content: "[ Halaman " counter(page) " daripada " counter(pages) " ]";
                    font-size: 8pt;
                    font-weight: bold;
                    font-family: Arial, sans-serif;
                }}
                @bottom-left {{
                    content: "Dokumen Rasmi Dijana Menerusi MySG KPM: Sistem Pengurusan & Analisis Beban Kerja ({kod_sekolah}) | Tarikh Cetakan: {tarikh_cetak}";
                    font-size: 8pt;
                    font-style: italic;
                    color: #555;
                    font-family: Arial, sans-serif;
                }}
            }}

            .title-box {{ 
                font-weight: bold; 
                font-size: 11pt; 
                text-align: center; 
                text-transform: uppercase; 
                margin: 6px 0 10px 0; 
                line-height: 1.3;
            }}
            
            .landscape-table {{
                width: 100% !important;
                border-collapse: collapse;
                margin-top: 6px;
                margin-bottom: 12px;
                table-layout: auto;
            }}
            
            .landscape-table th {{
                border: 1px solid #000;
                padding: 5px 6px;
                font-size: 8.5pt !important;
                background-color: #f2f2f2;
                font-weight: bold;
                text-align: center;
            }}
            
            .landscape-table td {{
                border: 1px solid #000;
                padding: 4px 5px;
                font-size: 8.5pt !important;
            }}

            .print-footer-container {{
                margin-top: 12px;
                border-top: 1px solid #ccc;
                padding-top: 4px;
                font-size: 8pt;
                color: #555;
                display: flex;
                justify-content: space-between;
                font-family: Arial, sans-serif;
            }}
        </style>
    </head>
    <body>
        {header_html}

        <div class="title-box">
            {title}<br>
            SESI AKADEMIK {tahun_sesi} <br>
            <span style="font-size: 9.5pt; font-weight: normal; text-transform: none;">(Jumlah Rekod: <b>{jumlah_rekod}</b>)</span>
        </div>

        <table class="landscape-table">
            <thead>
                <tr>
                    <th style="width: 3%;">BIL</th>
                    <th style="width: 25%; text-align: left;">NAMA PEGAWAI</th>
                    <th style="width: 22%; text-align: left;">JAWATAN & GRED</th>
                    <th style="width: 8%;">PDP (JAM)</th>
                    <th style="width: 9%;">PORTFOLIO H / PERSEDIAAN (JAM)</th>
                    <th style="width: 9%;">PORTFOLIO P (JAM)</th>
                    <th style="width: 10%;">JAWATANKUASA J (JAM)</th>
                    <th style="width: 8%;">JUMLAH BEBAN</th>
                    <th style="width: 6%;">STATUS AGIHAN</th>
                </tr>
            </thead>
            <tbody>
                {table_rows_html}
            </tbody>
        </table>

        <div style="border: 1px dashed #0f4c81; background-color: #fcfdfe; border-radius: 4px; padding: 6px 10px; font-size: 7.5pt; line-height: 1.35; margin-top: 8px; color: #222; page-break-inside: avoid;">
            <div style="font-weight: bold; color: #c0392b; margin-bottom: 4px; text-transform: uppercase;">
                📌 KETETAPAN & GARIS PANDUAN PENGIRAAN BEBAN KERJA (MYSG KPM)
            </div>
            
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2px 15px; border-bottom: 1px solid #e0e0e0; padding-bottom: 4px; margin-bottom: 4px; font-weight: 500;">
                <div>• <b>Masa Asas 45 Jam:</b> Ditetapkan JPA selaras dengan <i>International Labour Organization</i> (ILO).</div>
                <div>• <b>Pelaksanaan Masa 45 Jam (PGB & AKP):</b> Berdasarkan waktu bekerja pejabat (38.5 jam masa bekerja hakiki + 6.5 jam waktu rehat).</div>
                <div>• <b>Pelaksanaan Masa 45 Jam (Guru):</b> Gabungan Waktu Persekolahan (PdP & Persediaan) + Luar Waktu Persekolahan (Kokurikulum & Rencam).</div>
                <div>• <b>Tugasan Cuti Sekolah:</b> PGB boleh mengarahkan guru bertugas cuti sekolah maksimum separuh daripada jumlah hari cuti (Maks. 22 Hari/Tahun).</div>
            </div>

            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2px 15px;">
                <div>• <b>1. Pentadbir & GKMP:</b> Fokus Portfolio Hakiki (Kod H) & Kepimpinan JK (Kod J) mengikut pelepasan waktu PdP rasmi.</div>
                <div>• <b>2. Guru Akademik:</b> Beban optimum (37.0 - 45.0 Jam/Minggu, termasuk 10.0 Jam Persediaan). Lebih 45 Jam dikira <b>TINGGI</b>.</div>
                <div>• <b>3. Guru Khusus (GPM/Data/Bestari/GBK):</b> Peranan Setiausaha/AJK JK bidang hakiki dirangkum terus dalam Tapak Kod H.</div>
                <div>• <b>4. AKP:</b> Masa kerja pejabat hakiki (38.5 Jam/Minggu daripada 45 Jam Waktu Pejabat JPA). Beban JK luar skop terhad (1–2 JK).</div>
            </div>

            <div style="margin-top: 4px; padding-top: 3px; border-top: 1px dotted #ccc; font-style: italic; color: #334155;">
                * <b>Kawalan Anti-Pertindihan Ex-Officio:</b> Peruntukan jam bagi jawatankuasa hakiki (Kod H &rarr; P/J) dan pakej portfolio utama (Kod P &rarr; J) diserap secara automatik (0.0 jam) bagi mengelakkan pengiraan beban tugas berganda.
            </div>
        </div>

        <div class="print-footer-container">
            <div><i>Dokumen Rasmi Dijana Menerusi MySG KPM: Sistem Pengurusan & Analisis Beban Kerja ({kod_sekolah}) | Tarikh Cetakan: <b>{tarikh_cetak}</b></i></div>
            <div style="white-space: nowrap; font-weight: bold;">[ Cetakan Rasmi Pentadbiran ]</div>
        </div>

        <script>
            window.onload = function() {{ window.print(); }};
        </script>
    </body>
    </html>
    """
