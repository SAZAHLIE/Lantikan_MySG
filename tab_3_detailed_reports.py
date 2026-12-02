"""
========================================================================
MYSG KPM: TAB 3 - LAPORAN PERINCIAN BEBAN KERJA INDIVIDU
========================================================================
"""

import re
import streamlit as st
import pandas as pd
import importlib
import print_engine

# Paksa re-load layout print engine terkini
importlib.reload(print_engine)

from print_engine import generate_detailed_comparison_html, generate_individual_detailed_report_html


def safe_num_col(df, col_name):
    """Menukar lajur DataFrame kepada Series numerik secara selamat tanpa ralat AttributeError."""
    if col_name in df.columns:
        return pd.to_numeric(df[col_name], errors='coerce').fillna(0.0)
    return pd.Series(0.0, index=df.index, dtype=float)


def safe_mean_val(df, col_name):
    """Mengira nilai purata dengan selamat tanpa memulangkan NaN."""
    if df is None or df.empty or col_name not in df.columns:
        return 0.0
    val = pd.to_numeric(df[col_name], errors='coerce').mean(skipna=True)
    return round(float(val), 1) if pd.notna(val) else 0.0


def render_tab_3(school_info):
    """Menjana kandungan Tab 3: Laporan Perincian & Bandingan Kumpulan Kakitangan."""
    st.subheader("📋 Laporan Perincian Beban Tugas dengan Bandingan Kumpulan")
    st.caption("Perbandingan metrik purata beban tugas antara Kumpulan Guru (PPP) dengan Kumpulan AKP berserta jadual perincian penuh.")

    df_latest = st.session_state.get('staff_df', pd.DataFrame())
    data_ver = st.session_state.get('data_version', 1)

    if df_latest is not None and not df_latest.empty:
        df_display = df_latest.copy().reset_index(drop=True)

        # PASTIKAN SEMUA LAJUR DITUKAR KEPADA NOMBOR/FLOAT SECARA SELAMAT
        df_display['Waktu_PdP'] = safe_num_col(df_display, 'JUMLAH_WAKTU_PDP').astype(int)
        df_display['Jam_PdP'] = safe_num_col(df_display, 'JUMLAH_JAM_PDP').round(1)

        jam_h = safe_num_col(df_display, 'JUMLAH_JAM_PORTFOLIO_H').round(1)
        jam_p = safe_num_col(df_display, 'JUMLAH_JAM_PORTFOLIO_P').round(1)
        df_display['Jam_Hakiki_H'] = jam_h
        df_display['Jam_Portfolio_P'] = jam_p
        df_display['Jam_Portfolio'] = (jam_h + jam_p).round(1)

        df_display['Jam_Jawatankuasa'] = safe_num_col(df_display, 'JUMLAH_JAM_JAWATANKUASA').round(1)

        if 'JUMLAH_BEBAN_KESELURAHAN' in df_display.columns:
            df_display['Jumlah_Jam_Beban'] = safe_num_col(df_display, 'JUMLAH_BEBAN_KESELURAHAN').round(1)
        else:
            df_display['Jumlah_Jam_Beban'] = (
                df_display['Jam_PdP'] + df_display['Jam_Portfolio'] + df_display['Jam_Jawatankuasa']
            ).round(1)

        df_display['Status_Agihan'] = df_display['Jumlah_Jam_Beban'].apply(
            lambda x: "🟢 SEIMBANG" if 37.0 <= float(x) <= 45.0 else ("🔴 TINGGI" if float(x) > 45.0 else "🔵 RINGAN")
        )

        # 1. BINA JADUAL BANDINGAN PURATA KUMPULAN
        if 'Kumpulan' in df_display.columns:
            df_guru = df_display[df_display['Kumpulan'] == 'Guru']
            df_akp = df_display[df_display['Kumpulan'] == 'Anggota Kumpulan Pelaksana']
        else:
            df_guru = df_display
            df_akp = pd.DataFrame()

        pdp_guru = safe_mean_val(df_guru, 'Jam_PdP')
        port_guru = safe_mean_val(df_guru, 'Jam_Portfolio')
        jk_guru = safe_mean_val(df_guru, 'Jam_Jawatankuasa')
        beban_guru = safe_mean_val(df_guru, 'Jumlah_Jam_Beban')

        pdp_akp = safe_mean_val(df_akp, 'Jam_PdP')
        port_akp = safe_mean_val(df_akp, 'Jam_Portfolio')
        jk_akp = safe_mean_val(df_akp, 'Jam_Jawatankuasa')
        beban_akp = safe_mean_val(df_akp, 'Jumlah_Jam_Beban')

        summary_comp_data = [
            {
                "Kumpulan Kakitangan": "🎓 Kumpulan Guru (PPP)",
                "Jumlah Anggota": len(df_guru),
                "Purata Jam PdP": pdp_guru,
                "Purata Jam Portfolio (H+P)": port_guru,
                "Purata Jam Jawatankuasa (J)": jk_guru,
                "Jumlah Purata Beban (Jam)": beban_guru
            },
            {
                "Kumpulan Kakitangan": "🏢 Anggota Kumpulan Pelaksana (AKP)",
                "Jumlah Anggota": len(df_akp),
                "Purata Jam PdP": pdp_akp,
                "Purata Jam Portfolio (H+P)": port_akp,
                "Purata Jam Jawatankuasa (J)": jk_akp,
                "Jumlah Purata Beban (Jam)": beban_akp
            }
        ]
        df_summary_comp = pd.DataFrame(summary_comp_data)

        # BAHAGIAN 1: RINGKASAN PERBANDINGAN KUMPULAN
        col_t3_title, col_t3_print = st.columns([2.5, 1.5])
        with col_t3_title:
            st.markdown("#### 1. Ringkasan Perbandingan Purata Beban Kerja Kumpulan")
        with col_t3_print:
            html_detail_comp = generate_detailed_comparison_html(df_display, "LAPORAN PERINCIAN BANDINGAN BEBAN TUGAS", school_info, st.session_state)
            st.download_button(
                label="🖨️ Cetak Laporan Bandingan Kumpulan",
                data=html_detail_comp,
                file_name="Laporan_Perincian_Bandingan_Beban_Tugas.html",
                mime="text/html",
                type="primary",
                use_container_width=True,
                key=f"btn_print_detail_comp_{data_ver}"
            )

        st.dataframe(df_summary_comp, use_container_width=True, key=f"tbl_tab3_comp_{data_ver}")

        st.markdown("<hr style='margin: 20px 0;'>", unsafe_allow_html=True)

        # --- CETAKAN PUKAL KESELURUHAN STAF ---
        st.markdown("#### 📦 Cetakan Pukal Laporan Individu (Keseluruhan Staf)")
        st.caption("Jana dan muat turun gabungan Laporan Perincian Beban Tugas (A4 Portrait) bagi semua warga sekolah dalam satu fail tanpa halaman kosong tambahan.")

        bulk_cache_key = f"bulk_ind_html_cache_{data_ver}"
        if st.button("🔄 Jana & Sediakan Laporan Individu Pukal", type="primary", key=f"btn_prep_all_reports_bulk_{data_ver}"):
            with st.spinner("Sedang menjana fail laporan untuk semua kakitangan..."):
                try:
                    head_extracted = ""
                    pages_list = []

                    for count, (_, row) in enumerate(df_display.iterrows()):
                        html_ind = generate_individual_detailed_report_html(row, school_info, df_display)

                        if count == 0 and "<head>" in html_ind and "</head>" in html_ind:
                            head_extracted = html_ind.split("<head>")[1].split("</head>")[0]

                        if "<body>" in html_ind and "</body>" in html_ind:
                            body_content = html_ind.split("<body>")[1].split("</body>")[0]
                        else:
                            body_content = html_ind

                        # Buang skrip cetakan berulang dalam setiap halaman individu
                        body_clean = re.sub(r"<script\b[^>]*>.*?</script>", "", body_content, flags=re.DOTALL | re.IGNORECASE).strip()
                        pages_list.append(f"<div class='bulk-report-page'>{body_clean}</div>")

                    bulk_extra_css = """
                    <style>
                        .bulk-report-page { page-break-after: always; break-after: page; }
                        .bulk-report-page:last-child { page-break-after: auto; break-after: auto; }
                        .bulk-report-page .page-container { min-height: auto !important; }
                    </style>
                    """
                    combined_html = (
                        f"<!DOCTYPE html><html lang='ms'><head>{head_extracted}{bulk_extra_css}</head>"
                        f"<body>{''.join(pages_list)}"
                        f"<script>window.onload = function() {{ window.print(); }};</script></body></html>"
                    )
                    st.session_state[bulk_cache_key] = combined_html
                    st.success(f"✅ Berjaya menjana laporan pukal bagi {len(df_display)} orang kakitangan!")
                except Exception as e:
                    st.error(f"❌ Ralat semasa menjana laporan Pukal: {str(e)}")

        if bulk_cache_key in st.session_state:
            kod_sek = str(school_info.get('kod_sekolah', 'SEKOLAH') or 'SEKOLAH').strip().upper()
            st.download_button(
                label=f"📥 Muat Turun Fail Laporan Pukal ({len(df_display)} Kakitangan - HTML)",
                data=st.session_state[bulk_cache_key],
                file_name=f"Laporan_Individu_Pukal_{kod_sek}.html",
                mime="text/html",
                type="primary",
                use_container_width=True,
                key=f"btn_dl_all_reports_bulk_{data_ver}"
            )

        st.markdown("<hr style='margin: 20px 0;'>", unsafe_allow_html=True)

        # BAHAGIAN 2: CARIAN & ANALISIS INDIVIDU
        st.markdown("#### 2. Carian & Analisis Perincian Beban Kerja Individu")

        valid_names = [
            str(n).strip() for n in df_display['Nama'].dropna().tolist()
            if str(n).strip() and str(n).strip().lower() not in ['nan', 'none', 'null']
        ]

        if valid_names:
            col_search, col_ind_btn = st.columns([2.5, 1.5])

            with col_search:
                selected_staf_ind = st.selectbox(
                    "Pilih Kakitangan untuk Memanggil Data Perincian:",
                    options=valid_names,
                    key=f"select_ind_report_staf_{data_ver}"
                )

            matched_ind = df_display[df_display['Nama'].astype(str).str.strip() == str(selected_staf_ind).strip()]
            if not matched_ind.empty:
                staf_ind_row = matched_ind.iloc[0]
                kump_staf = str(staf_ind_row.get('Kumpulan', 'Guru')).strip()
                beban_ind = round(float(staf_ind_row.get('Jumlah_Jam_Beban', 0.0) or 0.0), 1)

                purata_kump = beban_guru if kump_staf == 'Guru' else beban_akp
                diff_jam = round(beban_ind - purata_kump, 1)

                with col_ind_btn:
                    st.markdown("<br>", unsafe_allow_html=True)
                    html_ind = generate_individual_detailed_report_html(
                        staf_ind_row,
                        school_info,
                        df_display
                    )
                    clean_ind_name = re.sub(r"[^A-Za-z0-9_-]+", "_", str(selected_staf_ind)).strip("_")

                    st.download_button(
                        label="🖨️ Cetak Laporan Bandingan Individu",
                        data=html_ind,
                        file_name=f"Laporan_Individu_{clean_ind_name}.html",
                        mime="text/html",
                        type="primary",
                        use_container_width=True,
                        key=f"btn_print_bandingan_indiv_{clean_ind_name}_{data_ver}"
                    )

                # Paparan Kad Bandingan Individu vs Kumpulan
                nama_pendek = str(selected_staf_ind).split()[0] if str(selected_staf_ind).split() else "-"
                status_ringkas = "Seimbang (Ideal)" if 37.0 <= beban_ind <= 45.0 else ("Tinggi (>45j)" if beban_ind > 45.0 else "Ringan (<37j)")

                m_c1, m_c2, m_c3, m_c4 = st.columns(4)
                m_c1.metric("Pegawai Dipilih", nama_pendek)
                m_c2.metric("Jumlah Beban Individu", f"{beban_ind} Jam", delta=status_ringkas, delta_color="normal" if 37.0 <= beban_ind <= 45.0 else "inverse")
                m_c3.metric(f"Purata Kumpulan ({kump_staf})", f"{purata_kump} Jam")
                m_c4.metric("Perbezaan vs Purata", f"{'+' if diff_jam >= 0 else ''}{diff_jam} Jam")

        st.markdown("<hr style='margin: 15px 0;'>", unsafe_allow_html=True)
        st.markdown(f"#### 3. Perincian Individu Agihan Beban Tugas Kakitangan ({len(df_display)} Rekod)")

        cols_detailed_show = [
            'Nama', 'Kumpulan', 'Jawatan', 'Waktu_PdP', 'Jam_PdP',
            'Jam_Hakiki_H', 'Jam_Portfolio_P', 'Jam_Jawatankuasa',
            'Jumlah_Jam_Beban', 'Status_Agihan'
        ]
        st.dataframe(df_display[[c for c in cols_detailed_show if c in df_display.columns]], use_container_width=True, key=f"tbl_tab3_detailed_{data_ver}")

    else:
        st.warning("⚠️ Tiada data kakitangan ditemui. Sila muat naik CSV di Tab 1 atau buka Vault Terenkripsi di Halaman Utama.")
