"""
========================================================================
MYSG KPM: SISTEM PENGURUSAN & ANALISIS BEBAN KERJA
MODULE: TAB 6 - PENJANA SURAT LANTIKAN TUGAS RASMI (PDF INDIVIDU & PUKAL)
========================================================================
"""

import io
import re
import streamlit as st
import pandas as pd
from pdf_generator import generate_appointment_letter_pdf

# Sokongan penuh untuk pypdf moden (PdfWriter) serta versi lama (PdfMerger / PyPDF2)
PDF_BACKEND = None
try:
    from pypdf import PdfWriter as _PdfCombiner
    PDF_BACKEND = "pypdf_writer"
except ImportError:
    try:
        from pypdf import PdfMerger as _PdfCombiner
        PDF_BACKEND = "merger"
    except ImportError:
        try:
            from PyPDF2 import PdfMerger as _PdfCombiner
            PDF_BACKEND = "merger"
        except ImportError:
            PDF_BACKEND = None


def safe_float(val, default=0.0):
    """Menukar nilai kepada float secara selamat tanpa memulangkan NaN."""
    if val is None or pd.isna(val):
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def clean_str(val, default="-"):
    """Membersihkan nilai rentetan kosong atau NaN."""
    if val is None or pd.isna(val):
        return default
    s = str(val).strip()
    if s.lower() in ["", "nan", "none", "null", "(nan)", "-", "none | none"]:
        return default
    return s


def merge_pdf_bytes_list(pdf_bytes_list):
    """Menggabungkan senarai bait PDF menjadi satu fail PDF tunggal."""
    combiner = _PdfCombiner()
    for pdf_b in pdf_bytes_list:
        combiner.append(io.BytesIO(pdf_b))
    output_stream = io.BytesIO()
    combiner.write(output_stream)
    combiner.close()
    return output_stream.getvalue()


def render_tab_6(school_info):
    """Menjana kandungan Tab 6: Penjana Surat Lantikan Tugas Rasmi PDF (Individu & Keseluruhan)."""
    st.subheader("📄 Penjanaan Surat Lantikan Tugas Rasmi (Format PDF KPM)")
    st.caption("Jana dan muat turun Surat Lantikan Rasmi berformat PDF standard JPA/KPM mengikut individu atau secara pukal untuk keseluruhan warga sekolah.")

    df_staff = st.session_state.get('staff_df', pd.DataFrame())
    data_ver = st.session_state.get('data_version', 1)

    if df_staff is not None and not df_staff.empty and 'Nama' in df_staff.columns:
        df_clean = df_staff.copy().reset_index(drop=True)
        valid_names = [
            str(n).strip() for n in df_clean['Nama'].dropna().tolist()
            if str(n).strip() and str(n).strip().lower() not in ['nan', 'none', 'null']
        ]

        if not valid_names:
            st.warning("⚠️ Tiada nama kakitangan yang sah ditemui dalam pangkalan data.")
            return

        df_valid = df_clean[df_clean['Nama'].astype(str).str.strip().isin(valid_names)].reset_index(drop=True)

        # BAHAGIAN 1: MUAT TURUN PUKAL (KESELURUHAN WARGA SEKOLAH)
        with st.expander("📦 **Muat Turun Surat Lantikan Pukal (Keseluruhan Warga Sekolah)**", expanded=True):
            st.markdown("Muat turun fail PDF gabungan yang mengandungi Surat Lantikan bagi **semua kakitangan** untuk memudahkan urusan pencetakan sekali gus.")

            bulk_pdf_key = f"bulk_letter_pdf_cache_{data_ver}"

            if st.button("🔄 Jana & Sediakan PDF Keseluruhan Staf", type="primary", key=f"btn_prep_all_pdf_{data_ver}"):
                if PDF_BACKEND is None:
                    st.warning("⚠️ Pustaka `pypdf` / `PyPDF2` tidak ditemui di dalam pelayan. Sila pastikan `pypdf` ditambah ke dalam `requirements.txt` untuk fungsi gabungan pukal.")
                else:
                    with st.spinner("Sedang menjana fail PDF Surat Lantikan untuk semua kakitangan... Sila tunggu sebentar."):
                        try:
                            pdf_chunks = []
                            for _, row in df_valid.iterrows():
                                pdf_bytes = generate_appointment_letter_pdf(row, school_info)
                                if pdf_bytes:
                                    pdf_chunks.append(pdf_bytes)

                            merged_bytes = merge_pdf_bytes_list(pdf_chunks)
                            st.session_state[bulk_pdf_key] = merged_bytes
                            st.success(f"✅ Berjaya menjana PDF pukal bagi {len(pdf_chunks)} orang kakitangan!")
                        except Exception as e:
                            st.error(f"❌ Ralat semasa menjana PDF Pukal: {str(e)}")

            if bulk_pdf_key in st.session_state:
                kod_sek = clean_str(school_info.get('kod_sekolah'), 'SEKOLAH').upper()
                file_name_all = f"Surat_Lantikan_Keseluruhan_{kod_sek}.pdf"
                st.download_button(
                    label=f"📥 Muat Turun Fail PDF Keseluruhan ({file_name_all})",
                    data=st.session_state[bulk_pdf_key],
                    file_name=file_name_all,
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True,
                    key=f"btn_dl_all_pdf_{data_ver}"
                )

        st.markdown("<hr style='margin: 20px 0;'>", unsafe_allow_html=True)

        # BAHAGIAN 2: MUAT TURUN INDIVIDU
        st.markdown("#### 👤 Penjanaan & Pratonton Surat Lantikan Individu")
        col_sel, col_btn = st.columns([2.5, 1.5])

        with col_sel:
            staf_selected_name = st.selectbox(
                "Pilih Kakitangan / Pegawai:",
                options=valid_names,
                key=f"select_staf_letter_pdf_{data_ver}"
            )

        matched_rows = df_valid[df_valid['Nama'].astype(str).str.strip() == str(staf_selected_name).strip()]
        if matched_rows.empty:
            st.error("❌ Rekod kakitangan tidak ditemui. Sila pilih semula.")
            return

        staf_row = matched_rows.iloc[0]

        with col_btn:
            st.markdown("<br>", unsafe_allow_html=True)
            try:
                pdf_bytes_ind = generate_appointment_letter_pdf(staf_row, school_info)
                clean_name = re.sub(r"[^A-Za-z0-9_-]+", "_", str(staf_selected_name)).strip("_")
                file_name_ind = f"Surat_Lantikan_{clean_name}.pdf"

                st.download_button(
                    label="📥 Muat Turun Surat Lantikan (PDF)",
                    data=pdf_bytes_ind,
                    file_name=file_name_ind,
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True,
                    key=f"btn_dl_ind_pdf_{clean_name}_{data_ver}"
                )
            except Exception as e:
                st.error(f"❌ Ralat PDF: {str(e)}")

        st.markdown("<hr style='margin: 15px 0;'>", unsafe_allow_html=True)

        # PRATONTON MAKLUMAT STAF
        st.markdown(f"#### 🔍 Perincian Tugas Dalam Surat: **{staf_selected_name}**")
        col_p1, col_p2 = st.columns(2)

        jawatan_papar = clean_str(staf_row.get('Kod_H_1'), default="")
        if not jawatan_papar or jawatan_papar == "-":
            jawatan_papar = clean_str(staf_row.get('Jawatan'), default="-")

        with col_p1:
            st.markdown(f"""
            * **Nama Pegawai:** {clean_str(staf_row.get('Nama'))}
            * **Jawatan Hakiki:** {jawatan_papar}
            * **Gred Perkhidmatan:** {clean_str(staf_row.get('Gred'))}
            * **Kumpulan:** {clean_str(staf_row.get('Kumpulan'))}
            """)

        with col_p2:
            jam_pdp = round(safe_float(staf_row.get('JUMLAH_JAM_PDP')), 1)
            jam_h = safe_float(staf_row.get('JUMLAH_JAM_PORTFOLIO_H'))
            jam_p = safe_float(staf_row.get('JUMLAH_JAM_PORTFOLIO_P'))
            jam_port = round(jam_h + jam_p, 1)
            jam_jk = round(safe_float(staf_row.get('JUMLAH_JAM_JAWATANKUASA')), 1)
            total_jam = round(
                safe_float(staf_row.get('JUMLAH_BEBAN_KESELURAHAN'), default=(jam_pdp + jam_port + jam_jk)),
                1
            )
            status_tag = "🟢 SEIMBANG" if 37.0 <= total_jam <= 45.0 else ("🔴 TINGGI" if total_jam > 45.0 else "🔵 RINGAN")

            st.markdown(f"""
            * **Jam PdP:** {jam_pdp} jam
            * **Jam Portfolio (H + P):** {jam_port} jam
            * **Jam Jawatankuasa (J):** {jam_jk} jam
            * **Jumlah Beban Keseluruhan:** **{total_jam} jam** ({status_tag})
            """)

        st.info("💡 **Makluman:** Dokumen PDF yang dimuat turun mematuhi format rasmi SPA/KPM berserta penomboran halaman sambungan automatik dan Kaki Surat rasmi sekolah.")

    else:
        st.warning("⚠️ Tiada data kakitangan ditemui. Sila muat naik CSV di Tab 1 atau buka Vault Terenkripsi di Halaman Utama.")
