"""
========================================================================
MYSG KPM: MODUL PENJANAAN SURAT LANTIKAN & LAPORAN INDIVIDU (A4 PORTRAIT)
========================================================================
"""

import pandas as pd
from datetime import datetime, timedelta, timezone
from letterhead_template import (
    get_official_letterhead,
    get_a4_print_css
)
from letter_footer import get_appointment_letter_footer_html
from mysg_core import (
    MYSG_PORTFOLIO_H_SM,
    MYSG_PORTFOLIO_H_SR,
    MYSG_PORTFOLIO_P,
    MYSG_JAWATANKUASA_J,
    resolve_row_absorptions
)

TZ_MALAYSIA = timezone(timedelta(hours=8))


def clean_text(val, default=""):
    """Membersihkan nilai kosong/NaN/None tanpa merosakkan perkataan seperti 'Kanan' atau 'Makanan'."""
    if val is None or pd.isna(val):
        return default
    s = str(val).strip()
    if s.lower() in ["", "nan", "none", "null", "(nan)", "-", "none | none"]:
        return default
    if s.endswith("(nan)"):
        s = s[:-5].strip()
    return s if s else default


def get_malay_official_date():
    """Menjana tarikh rasmi format JPA/KPM Bahasa Melayu mengikut Zon Masa Malaysia (UTC+8)."""
    bulan_dict = {
        1: "JANUARI", 2: "FEBRUARI", 3: "MAC", 4: "APRIL",
        5: "MEI", 6: "JUN", 7: "JULAI", 8: "OGOS",
        9: "SEPTEMBER", 10: "OKTOBER", 11: "NOVEMBER", 12: "DISEMBER"
    }
    now = datetime.now(TZ_MALAYSIA)
    return f"{now.day} {bulan_dict[now.month]} {now.year}"


def format_jawatan_hakiki(staf_row, jenis_sekolah="Sekolah Rendah"):
    """Membina label Jawatan Hakiki (Kod H) yang bersih walaupun Detail_H_1 dibiarkan kosong."""
    is_sm = "Menengah" in str(jenis_sekolah)
    mapping_h = MYSG_PORTFOLIO_H_SM if is_sm else MYSG_PORTFOLIO_H_SR

    raw_kh = clean_text(staf_row.get('Kod_H_1'))
    raw_dh = clean_text(staf_row.get('Detail_H_1'))
    raw_jaw = clean_text(staf_row.get('Jawatan'))

    if raw_kh:
        kod_only = raw_kh.split('|')[0].strip().upper()
        nama_rasmi = mapping_h.get(kod_only, ("", 0.0))[0]
        if '|' in raw_kh:
            base_label = raw_kh
        elif nama_rasmi:
            base_label = f"{kod_only} | {nama_rasmi}"
        else:
            base_label = kod_only

        if raw_dh and raw_dh.lower() not in base_label.lower():
            return f"{base_label} ({raw_dh})"
        return base_label

    if raw_jaw:
        kod_jaw = raw_jaw.split('|')[0].strip().upper()
        if kod_jaw in mapping_h and '|' not in raw_jaw:
            return f"{kod_jaw} | {mapping_h[kod_jaw][0]}"
        return raw_jaw

    return "HM24 | Guru Akademik KSSM" if is_sm else "HR12 | Guru Akademik KSSR"


def extract_pdp_from_row(staf_row):
    new_list = []
    for i in range(1, 16):
        subjek = clean_text(staf_row.get(f'Subjek_{i}'))
        if subjek and subjek != '0':
            kelas = clean_text(staf_row.get(f'Kelas_{i}'), default='-')
            waktu = staf_row.get(f'Waktu_{i}', 0)
            try:
                waktu_val = float(waktu) if pd.notna(waktu) else 0.0
            except (ValueError, TypeError):
                waktu_val = 0.0
            if waktu_val > 0:
                waktu_str = str(int(waktu_val)) if waktu_val.is_integer() else str(waktu_val)
                new_list.append({'subjek': subjek, 'kelas': kelas, 'waktu': waktu_str})
    return new_list


def extract_portfolio_from_row(staf_row):
    new_list = []
    for i in range(1, 16):
        kod = clean_text(staf_row.get(f'Kod_P_{i}'))
        if kod and kod != '0':
            perincian = clean_text(staf_row.get(f'Detail_P_{i}'), default='')
            kod_raw = kod.split('|')[0].strip().upper().replace('PR', 'P').replace('PM', 'P')
            jam_val = MYSG_PORTFOLIO_P.get(kod_raw, ('', 1.0))[1]
            new_list.append({'slot': i, 'kod': kod, 'perincian': perincian, 'jam': jam_val})
    return new_list


def extract_jk_from_row(staf_row):
    new_list = []
    for i in range(1, 16):
        kod = clean_text(staf_row.get(f'Kod_J_{i}'))
        if kod and kod != '0':
            perincian = clean_text(staf_row.get(f'Detail_J_{i}'), default='')
            kod_raw = kod.split('|')[0].strip().upper().replace('JR', 'J').replace('JM', 'J')
            jam_val = MYSG_JAWATANKUASA_J.get(kod_raw, ('', 0.5))[1]
            new_list.append({'slot': i, 'kod': kod, 'perincian': perincian, 'jam': jam_val})
    return new_list


def force_get_h_base_hours(staf_row, jenis_sekolah="Sekolah Rendah"):
    jam_h = staf_row.get('JUMLAH_JAM_PORTFOLIO_H', None)
    if pd.notna(jam_h):
        try:
            return float(jam_h)
        except (ValueError, TypeError):
            pass
    is_sm = "Menengah" in str(jenis_sekolah)
    mapping_h = MYSG_PORTFOLIO_H_SM if is_sm else MYSG_PORTFOLIO_H_SR
    kod_h_raw = clean_text(staf_row.get('Kod_H_1')).split('|')[0].strip().upper()
    if kod_h_raw in mapping_h:
        return float(mapping_h[kod_h_raw][1])
    jaw_kod = clean_text(staf_row.get('Jawatan')).split('|')[0].strip().upper()
    return float(mapping_h.get(jaw_kod, ('', 0.0))[1])


def generate_appointment_letter_html(staf_row, school_info, *args, **kwargs):
    if not isinstance(school_info, dict):
        school_info = {}

    header_html = get_official_letterhead(school_info)
    footer_garis_html = get_appointment_letter_footer_html(school_info)
    css_theme = get_a4_print_css(orientation='portrait')
    jenis_sek = school_info.get('jenis_sekolah', 'Sekolah Rendah')
    is_sm = "Menengah" in str(jenis_sek)
    prefix_p = "PM" if is_sm else "PR"
    prefix_j = "JM" if is_sm else "JR"

    nama = clean_text(staf_row.get('Nama'), 'NAMA PEGAWAI').upper()
    ic_no = clean_text(staf_row.get('No_KP'), '-')

    tahun_sesi = clean_text(school_info.get('tahun_sesi'), '2026/2027')
    nama_gb = clean_text(school_info.get('nama_gb'), 'SAZAHLIE BIN SAPAR').upper()
    jawatan_gb = clean_text(school_info.get('jawatan_gb'), 'Pengetua / Guru Besar')
    nama_sekolah = clean_text(school_info.get('nama_sekolah'), 'SEKOLAH KEBANGSAAN BANDAR SANDAKAN').upper()
    kod_sekolah = clean_text(school_info.get('kod_sekolah'), 'XBA2004').upper()

    ruj_prefix = clean_text(school_info.get('ruj_kami'), f"KP/{kod_sekolah}/MYSG/{tahun_sesi.split('/')[0]}/")
    ruj_kami_formatted = f"<span style='white-space: nowrap;'>{ruj_prefix}( &nbsp;&nbsp;&nbsp;&nbsp; )</span>"
    tarikh_rasmi = get_malay_official_date()
    jawatan_hakiki = format_jawatan_hakiki(staf_row, jenis_sek)

    abs_info = resolve_row_absorptions(staf_row, jenis_sek)
    h_injected_j = abs_info["h_injected_j"]
    h_absorbed_j = abs_info["h_absorbed_j"]
    p_injected_j = abs_info["p_injected_j"]
    p_absorbed_j = abs_info["p_absorbed_j"]
    absorbed_p_slots = abs_info["absorbed_p_slots"]

    pdp_html_list = ""
    pdp_list = extract_pdp_from_row(staf_row)
    if len(pdp_list) > 0:
        for idx, item in enumerate(pdp_list, start=1):
            subjek = item.get('subjek', '-')
            kelas = item.get('kelas', '-')
            waktu = item.get('waktu', '2')
            kelas_str = f", {kelas}" if kelas and kelas != '-' else ""
            pdp_html_list += f"<div style='margin-bottom: 2px; padding-left: 20px;'>2.1.{idx}. Mengajar {subjek}{kelas_str} ({waktu} Waktu)</div>"
    else:
        pdp_html_list += "<div style='margin-bottom: 2px; padding-left: 20px;'>2.1.1. Tiada Rekod Pengajaran (PdP)</div>"

    p_html_list = ""
    p_list = extract_portfolio_from_row(staf_row)
    if len(p_list) > 0:
        for idx, item in enumerate(p_list, start=1):
            slot_i = item.get('slot', 0)
            kod_p = item.get('kod', 'P')
            perincian_p = clean_text(item.get('perincian', ''))
            kod_clean_p = kod_p.split('|')[0].strip().upper()
            kod_generik_p = kod_clean_p.replace('PR', 'P').replace('PM', 'P')
            nama_p = MYSG_PORTFOLIO_P.get(kod_generik_p, ("", 0))[0]
            kod_papar_p = kod_generik_p.replace('P', prefix_p) if kod_clean_p.startswith('P') and not kod_clean_p.startswith(('PR', 'PM')) else kod_clean_p

            label_p = kod_p if '|' in kod_p else (f"{kod_papar_p} | {nama_p}" if nama_p else kod_p)
            dtl_str = f": {perincian_p}" if perincian_p and perincian_p.lower() not in label_p.lower() else ""
            h_tag = " <span style='color: #0f4c81; font-style: italic; font-size: 9.5pt;'>(Dirangkum dalam Jawatan Hakiki)</span>" if slot_i in absorbed_p_slots else ""
            p_html_list += f"<div style='margin-bottom: 2px; padding-left: 20px;'>2.2.{idx}. {label_p}{dtl_str}{h_tag}</div>"
    else:
        p_html_list += "<div style='margin-bottom: 2px; padding-left: 20px;'>2.2.1. Tiada Portfolio Ditetapkan</div>"

    j_html_list = ""
    j_count = 1
    printed_j_generics = set()
    j_list = extract_jk_from_row(staf_row)

    for item in j_list:
        kod_j = item.get('kod', 'J')
        perincian_j = clean_text(item.get('perincian', ''))
        kod_clean = kod_j.split('|')[0].strip().upper()
        kod_generik = kod_clean.replace('JR', 'J').replace('JM', 'J')

        if kod_generik in printed_j_generics:
            continue
        printed_j_generics.add(kod_generik)

        name_only = MYSG_JAWATANKUASA_J.get(kod_generik, ("", 0))[0]
        kod_papar_j = kod_generik.replace('J', prefix_j) if kod_clean.startswith('J') and not kod_clean.startswith(('JR', 'JM')) else kod_clean
        label_j = f"{kod_papar_j} | {name_only}" if name_only else kod_j

        abaikan_dtl = {name_only.lower(), label_j.lower(), "diserap secara automatik"}
        dtl_str = f": {perincian_j}" if perincian_j and perincian_j.lower() not in abaikan_dtl else ""

        if kod_generik in h_absorbed_j:
            diserap_label = "" if "(tugas hakiki)" in perincian_j.lower() else " <span style='color: #0f4c81; font-style: italic; font-size: 9.5pt;'>(Tugas Hakiki)</span>"
        elif kod_generik in p_absorbed_j:
            diserap_label = " <span style='color: #c0392b; font-style: italic; font-size: 9.5pt;'>(Diserap dalam tugas utama)</span>"
        else:
            diserap_label = ""

        j_html_list += f"<div style='margin-bottom: 2px; padding-left: 20px;'>2.3.{j_count}. {label_j}{dtl_str}{diserap_label}</div>"
        j_count += 1

    # Suntikan maya jika baris belum melalui penyegerakan penuh
    for j_clean, role_lbl in h_injected_j.items():
        if j_clean not in printed_j_generics:
            printed_j_generics.add(j_clean)
            name_only = MYSG_JAWATANKUASA_J.get(j_clean, ("", 0))[0]
            label_j = f"{j_clean.replace('J', prefix_j)} | {name_only}"
            j_html_list += f"<div style='margin-bottom: 2px; padding-left: 20px;'>2.3.{j_count}. {label_j}: {role_lbl}</div>"
            j_count += 1

    for j_clean in p_injected_j:
        if j_clean not in printed_j_generics:
            printed_j_generics.add(j_clean)
            name_only = MYSG_JAWATANKUASA_J.get(j_clean, ("", 0))[0]
            label_j = f"{j_clean.replace('J', prefix_j)} | {name_only}"
            diserap_label = " <span style='color: #c0392b; font-style: italic; font-size: 9.5pt;'>(Diserap dalam tugas utama)</span>"
            j_html_list += f"<div style='margin-bottom: 2px; padding-left: 20px;'>2.3.{j_count}. {label_j}{diserap_label}</div>"
            j_count += 1

    if j_count == 1:
        j_html_list += "<div style='margin-bottom: 2px; padding-left: 20px;'>2.3.1. Tiada Jawatankuasa Ditetapkan</div>"

    html_content = f"""
    <!DOCTYPE html>
    <html lang="ms">
    <head>
        <meta charset="UTF-8">
        <title>Surat Lantikan - {nama}</title>
        <style>
            {css_theme}
            @page {{ size: A4 portrait; margin: 1.8cm 2.2cm 1.8cm 2.2cm; }}
            html, body {{ font-family: Arial, Helvetica, sans-serif; font-size: 10.5pt; color: #000000; line-height: 1.35; margin: 0; padding: 0; }}
            .ref-block-table {{ width: 100%; margin-bottom: 11pt; font-size: 10.5pt; border-collapse: collapse; }}
            .ref-block-table td {{ padding: 1px 0; vertical-align: top; }}
            .title-box {{ font-weight: bold; font-size: 10.5pt; text-transform: uppercase; margin-top: 11pt; margin-bottom: 11pt; line-height: 1.35; }}
            .content-p {{ text-align: justify; margin-bottom: 11pt; line-height: 1.35; font-size: 10.5pt; }}
            .section-group {{ margin-bottom: 11pt; page-break-inside: avoid; }}
            .section-sub-title {{ font-weight: bold; margin-top: 2px; margin-bottom: 2px; text-transform: uppercase; }}
        </style>
    </head>
    <body>
        <div>
            {header_html}
            <table class="ref-block-table">
                <tr>
                    <td style="width: 45%;"></td>
                    <td style="width: 55%;">
                        <table style="width: 100%; border-collapse: collapse; font-size: 10.5pt; text-align: left;">
                            <tr><td style="width: 28%; white-space: nowrap; text-align: left;">Ruj. Kami</td><td style="width: 4%; text-align: center;">:</td><td style="width: 68%; text-align: left; font-weight: normal; white-space: nowrap;">{ruj_kami_formatted}</td></tr>
                            <tr><td style="text-align: left; white-space: nowrap;">Tarikh</td><td style="text-align: center;">:</td><td style="text-align: left; font-weight: normal; white-space: nowrap;">{tarikh_rasmi}</td></tr>
                        </table>
                    </td>
                </tr>
            </table>

            <div style="font-weight: bold; font-size: 10.5pt; line-height: 1.25; margin-bottom: 11pt;">
                {nama}<br><span style="font-weight: normal;">No. KP: {ic_no}</span>
            </div>
            <div style="font-size: 10.5pt; margin-bottom: 11pt;">Tuan/Puan,</div>
            <div class="title-box">SURAT LANTIKAN DAN AGIHAN TUGAS BAGI SESI PERSEKOLAHAN TAHUN {tahun_sesi}</div>

            <div class="content-p">Dengan segala hormatnya perkara di atas adalah dirujuk bersama perkara-perkara berkaitan di bawah Akta Pendidikan 1996, Surat-surat Pekeliling Ikhtisas (SPI), serta arahan dan garis panduan MySG KPM yang berkuat kuasa.</div>
            <div class="content-p">2. Sukacita dimaklumkan bahawa pihak sekolah melantik tuan/puan untuk memegang jawatan dan melaksanakan amanah seperti berikut berkuat kuasa mulai tarikh surat ini dikeluarkan:</div>

            <div class="section-group" style="margin-left: 10px;">
                <div class="section-sub-title">2.1. JAWATAN BERPORTFOLIO: {jawatan_hakiki}</div>
                {pdp_html_list}
            </div>
            <div class="section-group" style="margin-left: 10px;">
                <div class="section-sub-title">2.2. PORTFOLIO TANPA JAWATAN:</div>
                {p_html_list}
            </div>
            <div class="section-group" style="margin-left: 10px;">
                <div class="section-sub-title">2.3. JAWATANKUASA:</div>
                {j_html_list}
            </div>

            <div class="content-p">3. Sehubungan dengan itu, tuan/puan dinasihatkan untuk merujuk dan memahami tugas serta tanggungjawab yang ditetapkan selaras dengan Garis Panduan Tadbir Urus Sekolah (MySG KPM).</div>
            <div class="content-p">4. Semoga tuan/puan dapat menjalankan tugas yang diamanahkan dengan komitmen dan akauntabiliti yang tinggi.</div>
            <div class="content-p">Sekian, terima kasih.</div>

            <div style="font-weight: bold; text-transform: uppercase; font-size: 10.5pt; margin-bottom: 11pt;">"MALAYSIA MADANI"<br><br>"BERKHIDMAT UNTUK NEGARA"</div>
            <div style="font-size: 10.5pt; margin-bottom: 11pt;">Saya yang menjalankan amanah,</div>
            <div style="margin-top: 33pt; font-weight: bold; text-transform: uppercase; font-size: 10.5pt; margin-bottom: 15pt;">
                ({nama_gb})<br><span style="font-weight: normal; text-transform: none;">{jawatan_gb}<br>{nama_sekolah}</span>
            </div>

            <div style="font-size: 8.5pt; margin-bottom: 5pt; line-height: 1.35; text-align: justify; color: #222;">
                <b>Nota Penyelarasan Tugas:</b> Tugas yang bertanda <span style="color: #0f4c81; font-style: italic;">(Tugas Hakiki)</span> atau <span style="color: #c0392b; font-style: italic;">(Diserap dalam tugas utama)</span> mengesahkan keahlian rasmi tuan/puan secara <i>ex-officio</i> mengikut struktur MySG KPM, di mana peruntukan jamnya telah dirangkumkan di dalam Jawatan Berportfolio Hakiki (Kod H) atau Portfolio Utama (Kod P) bagi mengelakkan pengiraan beban tugas berganda.
            </div>

            {footer_garis_html}
        </div>
        <script>window.onload = function() {{ window.print(); }};</script>
    </body>
    </html>
    """
    return html_content


def generate_individual_detailed_report_html(staf_row, school_info=None, df_all_staff=None, *args, **kwargs):
    if not isinstance(school_info, dict):
        school_info = {}

    header_html = get_official_letterhead(school_info)
    css_theme = get_a4_print_css(orientation='portrait')
    jenis_sek = school_info.get('jenis_sekolah', 'Sekolah Rendah')
    is_sm = "Menengah" in str(jenis_sek)
    prefix_p = "PM" if is_sm else "PR"
    prefix_j = "JM" if is_sm else "JR"

    nama = clean_text(staf_row.get('Nama'), '-').upper()
    gred_show = clean_text(staf_row.get('Gred'), '-')
    jawatan_hakiki = format_jawatan_hakiki(staf_row, jenis_sek)
    ic_no = clean_text(staf_row.get('No_KP'), '-')

    kump_staf = clean_text(staf_row.get('Kumpulan'), 'Guru')
    tahun_sesi = clean_text(school_info.get('tahun_sesi'), '2026/2027')
    kod_sekolah = clean_text(school_info.get('kod_sekolah'), 'XBA2004').upper()
    tarikh_hari = datetime.now(TZ_MALAYSIA).strftime("%d/%m/%Y %I:%M %p")

    val_tot = staf_row.get('JUMLAH_BEBAN_KESELURAHAN', 0.0)
    try:
        total_jam = round(float(val_tot), 1) if pd.notna(val_tot) else 0.0
    except (ValueError, TypeError):
        total_jam = 0.0

    jam_tapak_asas = force_get_h_base_hours(staf_row, jenis_sek)

    purata_kumpulan = 38.5
    if isinstance(df_all_staff, pd.DataFrame) and not df_all_staff.empty and 'JUMLAH_BEBAN_KESELURAHAN' in df_all_staff.columns:
        df_safe = df_all_staff.copy()
        df_safe['JUMLAH_BEBAN_KESELURAHAN'] = pd.to_numeric(df_safe['JUMLAH_BEBAN_KESELURAHAN'], errors='coerce')
        sub_kump = df_safe[df_safe['Kumpulan'] == kump_staf] if 'Kumpulan' in df_safe.columns else df_safe
        if not sub_kump.empty:
            mean_val = sub_kump['JUMLAH_BEBAN_KESELURAHAN'].mean(skipna=True)
            if pd.notna(mean_val):
                purata_kumpulan = round(float(mean_val), 1)

    diff_jam = round(total_jam - purata_kumpulan, 1)
    diff_text = f"+{diff_jam} jam dari purata" if diff_jam >= 0 else f"{diff_jam} jam dari purata"
    color_diff = "#d9534f" if diff_jam > 0 else "#2e7d32"

    if float(total_jam) > 45.0:
        badge_status = '<span style="background-color: #fde8e8; color: #9b1c1c; padding: 2px 6px; border-radius: 10px; font-weight: bold; font-size: 7.5pt;">🔴 TINGGI</span>'
    elif float(total_jam) >= 37.0:
        badge_status = '<span style="background-color: #def7ec; color: #03543f; padding: 2px 6px; border-radius: 10px; font-weight: bold; font-size: 7.5pt;">🟢 SEIMBANG (IDEAL)</span>'
    else:
        badge_status = '<span style="background-color: #e1effe; color: #1e429f; padding: 2px 6px; border-radius: 10px; font-weight: bold; font-size: 7.5pt;">🔵 RINGAN</span>'

    abs_info = resolve_row_absorptions(staf_row, jenis_sek)
    h_injected_j = abs_info["h_injected_j"]
    h_absorbed_j = abs_info["h_absorbed_j"]
    p_injected_j = abs_info["p_injected_j"]
    p_absorbed_j = abs_info["p_absorbed_j"]
    absorbed_p_slots = abs_info["absorbed_p_slots"]

    rows_h_html = f"""<tr style="background-color: #fafafa;"><td style="padding-left: 12px;">• &nbsp; <b>{jawatan_hakiki}</b> <span style="color: #666; font-size: 7pt;">(Masa Pengurusan Hakiki / Persediaan)</span></td><td style="text-align: right; font-weight: bold; width: 22%; color: #0f4c81;">{jam_tapak_asas:.1f} jam</td></tr>"""

    pdp_list = extract_pdp_from_row(staf_row)
    kadar_pdp_jam = 40.0 / 60.0 if is_sm else 30.0 / 60.0
    if len(pdp_list) > 0:
        for idx_p, item in enumerate(pdp_list):
            waktu_str = item.get('waktu', '2')
            try:
                jam_val = round(float(waktu_str) * kadar_pdp_jam, 1)
            except (ValueError, TypeError):
                jam_val = 0.0
            bg_color = "#ffffff" if idx_p % 2 == 0 else "#fbfcfd"
            kelas_papar = item.get('kelas', '-')
            kelas_html = f" ({kelas_papar})" if kelas_papar and kelas_papar != '-' else ""
            rows_h_html += f"""<tr style="background-color: {bg_color};"><td style="padding-left: 12px;">• &nbsp; {item.get('subjek', '-')}{kelas_html} • <i style="color: #555;">{waktu_str} Waktu</i></td><td style="text-align: right; font-weight: bold; color: #2b579a;">{jam_val:.1f} jam</td></tr>"""
    else:
        rows_h_html += """<tr style="background-color: #ffffff;"><td style="padding-left: 12px; color: #888;">• &nbsp; <i>Tiada Rekod Pengajaran (PdP) Ditetapkan</i></td><td style="text-align: right; font-weight: bold; color: #888;">0.0 jam</td></tr>"""

    rows_p_html = ""
    p_list = extract_portfolio_from_row(staf_row)
    if len(p_list) > 0:
        for idx_p, item in enumerate(p_list):
            slot_i = item.get('slot', 0)
            kod_p = item.get('kod', 'P')
            kod_clean_p = kod_p.split('|')[0].strip().upper()
            clean_p = kod_clean_p.replace('PR', 'P').replace('PM', 'P')

            jam_asal_p = round(float(item.get('jam', 1.0)), 1)
            bg_color = "#ffffff" if idx_p % 2 == 0 else "#fbfcfd"
            nama_p = MYSG_PORTFOLIO_P.get(clean_p, ("", 0))[0]
            kod_papar_p = clean_p.replace('P', prefix_p) if kod_clean_p.startswith('P') and not kod_clean_p.startswith(('PR', 'PM')) else kod_clean_p

            label_p = kod_p if '|' in kod_p else (f"{kod_papar_p} | {nama_p}" if nama_p else kod_p)
            perincian_p = clean_text(item.get('perincian', ''))
            dtl_str = f": {perincian_p}" if perincian_p and perincian_p.lower() not in label_p.lower() else ""

            if slot_i in absorbed_p_slots:
                paparan_p_html = f"<span style='text-decoration: line-through; color: #888;'>{jam_asal_p:.1f} jam</span><br><span style='color: #0f4c81; font-weight: bold; font-size: 6.8pt;'>0.0 jam (Dirangkum Kod H)</span>"
            else:
                paparan_p_html = f"<span style='font-weight: bold; color: #2b579a;'>{jam_asal_p:.1f} jam</span>"

            rows_p_html += f"""<tr style="background-color: {bg_color};"><td style="padding-left: 12px;">• &nbsp; <b>{label_p}</b>{dtl_str}</td><td style="text-align: right; width: 22%; line-height: 1.2;">{paparan_p_html}</td></tr>"""
    else:
        rows_p_html += """<tr style="background-color: #ffffff;"><td style="padding-left: 12px; color: #888;">• &nbsp; <i>Tiada Portfolio (P) Ditetapkan</i></td><td style="text-align: right; font-weight: bold; color: #888;">0.0 jam</td></tr>"""

    rows_j_html = ""
    printed_j_generics = set()
    idx_j = 0
    j_list = extract_jk_from_row(staf_row)

    for item in j_list:
        kod_j = item.get('kod', 'J')
        kod_clean = kod_j.split('|')[0].strip().upper()
        kod_generik = kod_clean.replace('JR', 'J').replace('JM', 'J')

        if kod_generik in printed_j_generics:
            continue
        printed_j_generics.add(kod_generik)

        name_only = MYSG_JAWATANKUASA_J.get(kod_generik, ("", 0.5))[0]
        kod_papar_j = kod_generik.replace('J', prefix_j) if kod_clean.startswith('J') and not kod_clean.startswith(('JR', 'JM')) else kod_clean
        label_j = f"{kod_papar_j} | {name_only}" if name_only else kod_j

        perincian_j = clean_text(item.get('perincian', ''))
        abaikan_dtl = {name_only.lower(), label_j.lower(), "diserap secara automatik"}
        dtl_str = f": {perincian_j}" if perincian_j and perincian_j.lower() not in abaikan_dtl else ""

        nilai_asal = float(MYSG_JAWATANKUASA_J.get(kod_generik, ("", 0.5))[1])
        if kod_generik in h_absorbed_j:
            paparan_jam_html = f"<span style='text-decoration: line-through; color: #888;'>{nilai_asal:.1f} jam</span><br><span style='color: #0f4c81; font-weight: bold; font-size: 6.8pt;'>0.0 jam (Dirangkum Kod H)</span>"
        elif kod_generik in p_absorbed_j:
            paparan_jam_html = f"<span style='text-decoration: line-through; color: #888;'>{nilai_asal:.1f} jam</span><br><span style='color: #c0392b; font-weight: bold; font-size: 6.8pt;'>0.0 jam (Diserap Kod P)</span>"
        else:
            jam_val = round(float(item.get('jam', 0.5)), 1)
            paparan_jam_html = f"<span style='color: #2b579a; font-weight: bold;'>{jam_val:.1f} jam</span>"

        bg_color = "#ffffff" if idx_j % 2 == 0 else "#fbfcfd"
        rows_j_html += f"""<tr style="background-color: {bg_color}; border-bottom: 1px solid #f0f0f0;"><td style="padding: 2px 4px 2px 12px;">• &nbsp; <b>{label_j}</b>{dtl_str}</td><td style="text-align: right; padding: 2px 4px; width: 22%; line-height: 1.2;">{paparan_jam_html}</td></tr>"""
        idx_j += 1

    # Suntikan maya jika terdapat JK Ex-Officio yang belum tersenarai
    for j_clean, role_lbl in h_injected_j.items():
        if j_clean not in printed_j_generics:
            printed_j_generics.add(j_clean)
            name_only = MYSG_JAWATANKUASA_J.get(j_clean, ("", 1.0))[0]
            label_j = f"{j_clean.replace('J', prefix_j)} | {name_only}"
            nilai_asal = float(MYSG_JAWATANKUASA_J.get(j_clean, ("", 1.0))[1])
            paparan_jam_html = f"<span style='text-decoration: line-through; color: #888;'>{nilai_asal:.1f} jam</span><br><span style='color: #0f4c81; font-weight: bold; font-size: 6.8pt;'>0.0 jam (Dirangkum Kod H)</span>"
            bg_color = "#ffffff" if idx_j % 2 == 0 else "#fbfcfd"
            rows_j_html += f"""<tr style="background-color: {bg_color}; border-bottom: 1px solid #f0f0f0;"><td style="padding: 2px 4px 2px 12px;">• &nbsp; <b>{label_j}</b>: {role_lbl}</td><td style="text-align: right; padding: 2px 4px; width: 22%; line-height: 1.2;">{paparan_jam_html}</td></tr>"""
            idx_j += 1

    for j_clean in p_injected_j:
        if j_clean not in printed_j_generics:
            printed_j_generics.add(j_clean)
            name_only = MYSG_JAWATANKUASA_J.get(j_clean, ("", 1.0))[0]
            label_j = f"{j_clean.replace('J', prefix_j)} | {name_only}"
            nilai_asal = float(MYSG_JAWATANKUASA_J.get(j_clean, ("", 1.0))[1])
            paparan_jam_html = f"<span style='text-decoration: line-through; color: #888;'>{nilai_asal:.1f} jam</span><br><span style='color: #c0392b; font-weight: bold; font-size: 6.8pt;'>0.0 jam (Diserap Kod P)</span>"
            bg_color = "#ffffff" if idx_j % 2 == 0 else "#fbfcfd"
            rows_j_html += f"""<tr style="background-color: {bg_color}; border-bottom: 1px solid #f0f0f0;"><td style="padding: 2px 4px 2px 12px;">• &nbsp; <b>{label_j}</b></td><td style="text-align: right; padding: 2px 4px; width: 22%; line-height: 1.2;">{paparan_jam_html}</td></tr>"""
            idx_j += 1

    if idx_j == 0:
        rows_j_html += """<tr style="background-color: #ffffff;"><td style="padding-left: 12px; color: #888;">• &nbsp; <i>Tiada Jawatankuasa (J) Ditetapkan</i></td><td style="text-align: right; font-weight: bold; color: #888;">0.0 jam</td></tr>"""

    html_content = f"""
    <!DOCTYPE html>
    <html lang="ms">
    <head>
        <meta charset="UTF-8">
        <title>Laporan Perincian Beban Tugas Individu - {nama}</title>
        <style>
            {css_theme}
            @page {{ size: A4 portrait; margin: 0.4cm 1.0cm 0.4cm 1.0cm; }}
            html, body {{ height: 100%; font-family: Arial, Helvetica, sans-serif; font-size: 8pt; color: #222; margin: 0; padding: 0; line-height: 1.25; }}
            .page-container {{ display: flex; flex-direction: column; justify-content: space-between; min-height: 98vh; box-sizing: border-box; page-break-inside: avoid; }}
            .doc-title {{ border: 1.5px solid #0f4c81; border-radius: 4px; font-weight: bold; font-size: 9pt; text-align: center; text-transform: uppercase; padding: 3px; margin-bottom: 4px; background-color: #f0f4f8; color: #0f4c81; letter-spacing: 0.5px; }}
            .header-info-table {{ width: 100%; border-collapse: collapse; font-size: 8pt; margin-bottom: 4px; }}
            .header-info-table td {{ padding: 1px 4px; vertical-align: top; }}
            .metric-container {{ display: flex; border: 1px solid #d0e1fd; background-color: #f8fbff; border-radius: 4px; margin-bottom: 6px; padding: 3px 0; }}
            .metric-box {{ flex: 1; text-align: center; border-right: 1px solid #d0e1fd; }}
            .metric-box:last-child {{ border-right: none; }}
            .metric-label {{ font-size: 7pt; color: #555; font-weight: bold; margin-bottom: 1px; text-transform: uppercase; }}
            .metric-value {{ font-size: 11pt; font-weight: bold; color: #0f4c81; }}
            .section-bar {{ background-color: #e8f1f5; color: #0f4c81; font-weight: bold; font-size: 7.5pt; padding: 2px 6px; border-top: 1px solid #b8d4e3; border-bottom: 1px solid #b8d4e3; border-radius: 2px; text-transform: uppercase; display: flex; justify-content: space-between; margin-top: 2px; }}
            .detail-table {{ width: 100%; border-collapse: collapse; font-size: 7.5pt; margin-bottom: 2px; page-break-inside: avoid; }}
            .detail-table td {{ padding: 1px 4px; border-bottom: 1px solid #f0f0f0; }}
            .print-footer-container {{ margin-top: 8px; border-top: 1px solid #ccc; padding-top: 4px; font-size: 7.5pt; color: #555; display: flex; justify-content: space-between; font-family: Arial, sans-serif; }}
        </style>
    </head>
    <body>
        <div class="page-container">
            <div>
                {header_html}
                <div class="doc-title">LAPORAN PERINCIAN BEBAN TUGAS INDIVIDU</div>
                <table class="header-info-table">
                    <tr><td style="width: 58%; text-align: left;"><b>Nama Pegawai:</b> {nama}<br><b>No. KP:</b> {ic_no}<br><b>Jawatan Hakiki:</b> {jawatan_hakiki}<br><b>Gred Perkhidmatan:</b> {gred_show}</td>
                    <td style="width: 42%; text-align: left;"><b>Kumpulan:</b> {kump_staf}<br><b>Sesi Persekolahan:</b> {tahun_sesi}<br><b>Tarikh Cetakan:</b> {tarikh_hari}</td></tr>
                </table>
                <div class="metric-container">
                    <div class="metric-box"><div class="metric-label">Beban Kerja Pegawai</div><div class="metric-value">{total_jam:.1f} Jam</div><div style="margin-top: 1px;">{badge_status}</div></div>
                    <div class="metric-box"><div class="metric-label">Purata Kumpulan ({kump_staf})</div><div class="metric-value" style="color: #2b579a;">{purata_kumpulan:.1f} Jam</div><div style="font-size: 7pt; color: #777;">Penanda Aras Ideal MySG</div></div>
                    <div class="metric-box"><div class="metric-label">Kedudukan / Perbezaan</div><div class="metric-value" style="color: {color_diff};">{diff_text}</div><div style="font-size: 7pt; color: #777;">Variasi Agihan Tugas</div></div>
                </div>
                <div style="font-weight: bold; font-size: 7.5pt; margin-bottom: 2px; color: #0f4c81; text-transform: uppercase;">📋 SENARAI PERINCIAN AGIHAN TUGAS & PEMBERAT (JAM):</div>
                <div class="section-bar"><span>1. PORTFOLIO BERJAWATAN HAKIKI (KOD H) & PENGAJARAN DAN PEMBELAJARAN (PDP)</span><span>PEMBERAT JAM</span></div>
                <table class="detail-table"><tbody>{rows_h_html}</tbody></table>
                <div class="section-bar"><span>2. PORTFOLIO TANPA JAWATAN (KOD P)</span><span>PEMBERAT JAM</span></div>
                <table class="detail-table"><tbody>{rows_p_html}</tbody></table>
                <div class="section-bar"><span>3. JAWATANKUASA SEKOLAH (KOD J)</span><span>PEMBERAT JAM</span></div>
                <table class="detail-table"><tbody>{rows_j_html}</tbody></table>
                <table style="width: 100%; font-size: 8pt; font-weight: bold; margin-top: 2px; margin-bottom: 4px; border-top: 1.5px solid #0f4c81; padding-top: 2px;">
                    <tr><td style="text-align: right; padding-right: 15px; color: #0f4c81;">JUMLAH BEBAN KERJA KESELURUHAN:</td><td style="width: 22%; text-align: right; color: #0f4c81; font-size: 9pt;">{total_jam:.1f} JAM</td></tr>
                </table>
            </div>
            <div>
                <div style="border: 1px dashed #0f4c81; background-color: #fcfdfe; border-radius: 4px; padding: 4px 8px; font-size: 7pt; line-height: 1.3; margin-top: 4px; color: #222; page-break-inside: avoid;">
                    <div style="font-weight: bold; color: #c0392b; margin-bottom: 2px; text-transform: uppercase;">📌 KETETAPAN & GARIS PANDUAN PENGIRAAN BEBAN KERJA (MYSG KPM)</div>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2px 15px; border-bottom: 1px solid #e0e0e0; padding-bottom: 2px; margin-bottom: 2px; font-weight: 500;">
                        <div>• <b>Masa Asas 45 Jam:</b> Ditetapkan JPA selaras dengan <i>International Labour Organization</i> (ILO).</div>
                        <div>• <b>Pelaksanaan Masa (PGB & AKP):</b> Berdasarkan waktu bekerja pejabat (38.5 jam kerja hakiki + 6.5 jam rehat).</div>
                        <div>• <b>Pelaksanaan Masa (Guru):</b> Gabungan Waktu Persekolahan (PdP & Persediaan) + Luar Waktu (Kokurikulum & Rencam).</div>
                        <div>• <b>Tugasan Cuti Sekolah:</b> PGB boleh mengarahkan guru bertugas cuti sekolah maks separuh dari cuti (Maks. 22 Hari/Tahun).</div>
                    </div>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2px 15px;">
                        <div>• <b>1. Pentadbir & GKMP:</b> Fokus Portfolio Hakiki (Kod H) & Kepimpinan JK (Kod J) mengikut pelepasan waktu PdP.</div>
                        <div>• <b>2. Guru Akademik:</b> Beban optimum (37.0 - 45.0 Jam/Minggu, termasuk 10.0 Jam Persediaan). Lebih 45 Jam dikira <b>TINGGI</b>.</div>
                        <div>• <b>3. Guru Khusus (GPM/Data/Bestari/GBK):</b> Peranan Setiausaha/AJK JK bidang hakiki dirangkum terus dalam Tapak Kod H.</div>
                        <div>• <b>4. AKP:</b> Masa kerja pejabat hakiki (38.5 Jam/Minggu). Beban jawatankuasa luar bidang terhad (1–2 JK).</div>
                    </div>
                    <div style="margin-top: 4px; padding-top: 3px; border-top: 1px dotted #ccc; font-style: italic; color: #334155;">
                        * <b>Kawalan Anti-Pertindihan (0.0 Jam):</b> Label <b style="color:#0f4c81;">(Dirangkum Kod H)</b> bermaksud tugas tersebut adalah sebahagian daripada skop Jawatan Hakiki pegawai, manakala <b style="color:#c0392b;">(Diserap Kod P)</b> bermaksud jam jawatankuasa telah dirangkumkan dalam pakej Portfolio Utama (cth: Guru Kelas / Ketua Panitia / SU Sukan).
                    </div>
                </div>
                <div class="print-footer-container">
                    <div><i>Dokumen Rasmi Dijana Menerusi MySG KPM: Sistem Pengurusan & Analisis Beban Kerja ({kod_sekolah}) | Tarikh Cetakan: <b>{tarikh_hari}</b></i></div>
                    <div style="white-space: nowrap; font-weight: bold;">[ Halaman 1 daripada 1 ]</div>
                </div>
            </div>
        </div>
        <script>window.onload = function() {{ window.print(); }};</script>
    </body>
    </html>
    """
    return html_content
