"""
========================================================================
MYSG KPM: SISTEM PENGURUSAN & ANALISIS BEBAN KERJA
PAGE 1 - LANDING PAGE ELEGAN & INTEGRASI PENGGUNA BARU (PROFIL + CSV)
========================================================================
"""

import streamlit as st
import base64
import re
import time
import pandas as pd
from crypto_vault import decrypt_payload
from mysg_core import calculate_workload_df

SESI_OPTIONS = ["2026", "2026/2027", "2027", "2027/2028", "2028", "2029", "2030"]


def sanitize_dataframe_text(df):
    """Fungsi keselamatan ICT: Membersihkan sebarang tag HTML / skrip berbahaya pada data."""
    if df is not None and not df.empty:
        text_prefixes = ('Nama', 'Jawatan', 'Subjek_', 'Kelas_', 'Kod_H_', 'Detail_H_', 'Kod_P_', 'Detail_P_', 'Kod_J_', 'Detail_J_')
        for col in df.columns:
            if col in ('Nama', 'Jawatan') or str(col).startswith(text_prefixes):
                df[col] = df[col].apply(lambda x: re.sub(r'<[^>]*>', '', str(x)) if pd.notna(x) else x)
    return df


def build_standard_template_columns():
    """Membina senarai penuh lajur standard MySG KPM (Profil + Kod H + 15 PdP + 15 Kod P + 15 Kod J)."""
    cols = ['Nama', 'No_KP', 'Kumpulan', 'Gred', 'Jawatan', 'Kod_H_1', 'Detail_H_1']
    for i in range(1, 16):
        cols.extend([f'Subjek_{i}', f'Kelas_{i}', f'Waktu_{i}'])
    for i in range(1, 16):
        cols.extend([f'Kod_P_{i}', f'Detail_P_{i}'])
    for i in range(1, 16):
        cols.extend([f'Kod_J_{i}', f'Detail_J_{i}'])
    return cols


def generate_empty_106_col_df():
    """Menjana DataFrame templat kosong dengan skema lajur lengkap MySG KPM."""
    return pd.DataFrame(columns=build_standard_template_columns())


def generate_106_col_template_df():
    """Menjana DataFrame templat contoh dengan kod HR, PR, JR dan gred SSPA yang tepat."""
    cols = build_standard_template_columns()

    row1 = {c: '' for c in cols}
    row1.update({
        'Nama': 'AHMAD BIN MOHAMED',
        'No_KP': '850101-12-5543',
        'Kumpulan': 'Guru',
        'Gred': 'DG10',
        'Jawatan': 'HR12 | Guru Akademik KSSR',
        'Kod_H_1': 'HR12 | Guru Akademik KSSR',
        'Detail_H_1': 'Guru Akademik KSSR',
        'Subjek_1': 'Bahasa Melayu', 'Kelas_1': '6 Bestari', 'Waktu_1': 10,
        'Subjek_2': 'Sejarah', 'Kelas_2': '5 Cekal', 'Waktu_2': 6,
        'Subjek_3': 'Pendidikan Jasmani', 'Kelas_3': '6 Bestari', 'Waktu_3': 8,
        'Kod_P_1': 'PR01 | Guru Kelas', 'Detail_P_1': 'Guru Kelas 6 Bestari',
        'Kod_P_2': 'PR19 | Guru Penasihat Unit-Unit Kokurikulum', 'Detail_P_2': 'Pengakap',
        'Kod_J_1': 'JR12 | JK Pengurusan Kurikulum', 'Detail_J_1': 'AJK Jadual Waktu',
        'Kod_J_2': 'JR16 | JK Pengurusan Hal Ehwal Murid (HEM)', 'Detail_J_2': 'Diserap Secara Automatik'
    })

    row2 = {c: '' for c in cols}
    row2.update({
        'Nama': 'SITI AMINAH BINTI HASSAN',
        'No_KP': '900215-12-5224',
        'Kumpulan': 'Guru',
        'Gred': 'DG9',
        'Jawatan': 'HR12 | Guru Akademik KSSR',
        'Kod_H_1': 'HR12 | Guru Akademik KSSR',
        'Detail_H_1': 'Guru Matematik & Sains',
        'Subjek_1': 'Matematik', 'Kelas_1': '4 Usahawan', 'Waktu_1': 12,
        'Subjek_2': 'Sains', 'Kelas_2': '4 Usahawan', 'Waktu_2': 12,
        'Kod_P_1': 'PR08 | Ketua Panitia', 'Detail_P_1': 'Ketua Panitia Matematik',
        'Kod_P_2': 'PR15 | Penyelaras Skim Pinjaman Buku Teks', 'Detail_P_2': 'Penyelaras SPBT Sekolah',
        'Kod_J_1': 'JR13 | JK Panitia Mata Pelajaran', 'Detail_J_1': 'Pengerusi Panitia Matematik'
    })

    return pd.DataFrame([row1, row2], columns=cols)


def render_page_1():
    st.markdown(
        """
        <style>
            .main-title {
                font-size: 24px !important;
                font-weight: 800 !important;
                color: #ffffff !important;
                margin: 0 !important;
                line-height: 1.3 !important;
                letter-spacing: -0.3px !important;
            }
            .section-header {
                font-size: 20px !important;
                font-weight: 700 !important;
                color: #0f172a !important;
                margin-bottom: 12px !important;
                letter-spacing: -0.2px !important;
            }
            .card-title {
                font-size: 16px !important;
                font-weight: 700 !important;
                color: #1e293b !important;
                margin: 0 0 6px 0 !important;
            }
            .body-text {
                font-size: 13.5px !important;
                font-weight: 400 !important;
                color: #475569 !important;
                line-height: 1.6 !important;
            }
            .body-text-light {
                font-size: 13.5px !important;
                font-weight: 400 !important;
                color: #dbeafe !important;
                line-height: 1.6 !important;
            }
            .caption-text {
                font-size: 12px !important;
                font-weight: 400 !important;
                color: #64748b !important;
            }
            .badge-tag {
                background-color: rgba(255, 255, 255, 0.2);
                color: #ffffff;
                padding: 4px 12px;
                border-radius: 20px;
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 0.5px;
                text-transform: uppercase;
                display: inline-block;
                margin-bottom: 10px;
            }
        </style>
        """,
        unsafe_allow_html=True
    )

    # 1. BANNER HERO ELEGAN
    st.markdown(
        """
        <div style="
            background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 50%, #1d4ed8 100%);
            padding: 30px 36px;
            border-radius: 16px;
            color: #ffffff;
            margin-bottom: 24px;
            box-shadow: 0 10px 25px -5px rgba(30, 58, 138, 0.25);
            border: 1px solid rgba(255, 255, 255, 0.1);
        ">
            <div class="badge-tag">
                🚀 PEMACU TRANSFORMASI PENTADBIRAN SEKOLAH
            </div>
            <h1 class="main-title">
                Memudah Cara Perancangan, Memperkasa Kepimpinan Berasaskan Data
            </h1>
            <p class="body-text-light" style="margin-top: 10px; max-width: 1000px;">
                Selamat datang ke <b>MySG KPM: Sistem Pengurusan & Analisis Beban Kerja</b>. Solusi pintar yang direka khas untuk membantu Pengetua, Guru Besar, dan Barisan Pentadbir merancang agihan tugas yang seimbang, telus, dan saksama demi kesejahteraan warga sekolah.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # 2. KAD MATLAMAT TERAS
    col_k1, col_k2, col_k3 = st.columns(3)

    with col_k1:
        st.markdown(
            """
            <div style="background: #ffffff; border: 1px solid #e2e8f0; border-top: 4px solid #2563eb; border-radius: 12px; padding: 20px; height: 100%; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.03);">
                <div style="font-size: 24px; margin-bottom: 8px;">🎯</div>
                <h3 class="card-title">Keseimbangan Saksama (37–45 Jam)</h3>
                <p class="body-text">
                    Memastikan agihan Portfolio Berjawatan Hakiki (HR/HM), Jadual PdP, Portfolio Tanpa Jawatan (PR01–PR19 / PM01–PM19), dan Jawatankuasa (JR01–JR23 / JM01–JM23) dihitung secara telus tanpa pertindihan jam.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_k2:
        st.markdown(
            """
            <div style="background: #ffffff; border: 1px solid #e2e8f0; border-top: 4px solid #0284c7; border-radius: 12px; padding: 20px; height: 100%; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.03);">
                <div style="font-size: 24px; margin-bottom: 8px;">📊</div>
                <h3 class="card-title">Keputusan Berfakta</h3>
                <p class="body-text">
                    Menjana laporan bandingan kumpulan, penyata beban kerja individu, carta organisasi automatik, serta Surat Lantikan PDF berformat SPA/KPM secara pukal atau individu.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_k3:
        st.markdown(
            """
            <div style="background: #ffffff; border: 1px solid #e2e8f0; border-top: 4px solid #059669; border-radius: 12px; padding: 20px; height: 100%; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.03);">
                <div style="font-size: 24px; margin-bottom: 8px;">⚡</div>
                <h3 class="card-title">Kecekapan Operasi</h3>
                <p class="body-text">
                    Mengurangkan masa penyelarasan agihan tugas tahunan daripada beberapa minggu kepada beberapa klik sahaja, lengkap dengan simpanan Vault terenkripsi (.mysg).
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # 3. EXPANDER RUJUKAN & TEMPLAT
    with st.expander("📌 **Lihat Peraturan Ketetapan Masa & Muat Turun Templat CSV Rasmi MySG KPM**", expanded=False):
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            st.markdown("""
            **⏰ Kadar Masa Bekerja & PdP Standard (JPA / MySG KPM):**
            * **Ambang Beban Seimbang:** **37.0 – 45.0 Jam / Minggu** (`> 45.0 Jam` = Tinggi)
            * **Sekolah Rendah:** 1 Waktu PdP = 30 Minit (`0.50 Jam`) + `10.0 Jam` Persediaan
            * **Sekolah Menengah:** 1 Waktu PdP = 40 Minit (`0.67 Jam`) + `10.0 Jam` Persediaan

            **💼 Portfolio Berjawatan Hakiki (HR / HM):**
            * Setiap staf memegang **1 Jawatan Hakiki Utama** (`Kod_H_1`: `HR01–HR37` bagi SR atau `HM01–HM75` bagi SM).
            """)
        with col_r2:
            st.markdown("""
            **📂 Portfolio Tanpa Jawatan (PR01–PR19 / PM01–PM19):**
            * Menyokong sehingga 15 slot portfolio sampingan (`Kod_P_1` hingga `Kod_P_15`).

            **🏛️ Jawatankuasa Sekolah (JR01–JR23 / JM01–JM23):**
            * Menyokong sehingga 15 slot keahlian jawatankuasa (`Kod_J_1` hingga `Kod_J_15`) lengkap dengan penyerapan automatik (*anti-double counting*).
            """)

        st.markdown("<hr style='margin: 15px 0 10px 0;'>", unsafe_allow_html=True)
        st.markdown("<h4 class='card-title'>📥 Muat Turun Templat CSV Dataset MySG KPM Terkini</h4>", unsafe_allow_html=True)
        st.markdown("<p class='caption-text'>Gunakan templat ini untuk menyediakan senarai kakitangan sekolah dalam Microsoft Excel atau Google Sheets sebelum dimuat naik ke sistem.</p>", unsafe_allow_html=True)

        df_template = generate_106_col_template_df()
        csv_bytes = df_template.to_csv(index=False).encode('utf-8-sig')

        st.download_button(
            label="📄 Muat Turun Templat CSV Rasmi MySG (Skema Lengkap 15 Slot)",
            data=csv_bytes,
            file_name="Templat_Dataset_MySG_KPM.csv",
            mime="text/csv",
            type="primary",
            use_container_width=True
        )

    # 4. NOTA KESELAMATAN DATA (PDPA) & PENAFIAN LIABILITI
    with st.expander("🛡️ **Nota Keselamatan Data Peribadi (PDPA) & Penafian Liabiliti**", expanded=False):
        col_sec1, col_sec2 = st.columns(2)
        with col_sec1:
            st.markdown("""
            🔒 **Perlindungan Data Peribadi (PDPA & Zero-Server-Storage):**
            * **Tiada Pangkalan Data Pelayan:** Data sekolah dan maklumat peribadi staf (Nama, No. KP, Gred) **TIDAK DISIMPAN** pada pelayan awam cloud.
            * **Enkripsi AES-256:** Fail *Vault* (`.mysg`) dilindungi sepenuhnya dengan teknologi enkripsi secara automatik.
            * **Pembersihan Memori:** Memori sementara (*session state*) dipadamkan secara automatik apabila anda menekan butang **Keluar Sistem**.
            """)
        with col_sec2:
            st.markdown("""
            ⚖️ **Penafian Liabiliti & Inisiatif Bebas:**
            * **Alat Bantu Pengurusan:** Perisian ini dibangunkan sebagai alat pemudah cara pentadbiran sekolah untuk pengiraan beban kerja dan penjanaan surat lantikan dalaman.
            * **Bukan Aplikasi Rasmi KPM:** Perisian ini **TIDAK TERLIBAT ATAU DIWAKILI SECARA RASMI** oleh Kementerian Pendidikan Malaysia (KPM).
            * **Autonomi Sekolah:** Pihak pengurusan sekolah bertanggungjawab sepenuhnya ke atas ketepatan data yang dimasukkan.
            """)

    st.markdown("<br>", unsafe_allow_html=True)

    # 5. MODUL STORAN VAULT TERENKRIPSI & PEMILIHAN MOD
    st.markdown("<h2 class='section-header'>🔑 Modul Storan Selamat (Zero-Server-Storage)</h2>", unsafe_allow_html=True)
    st.info(
        "Sistem ini mematuhi Akta Perlindungan Data Peribadi (PDPA). "
        "Tiada data disimpan pada pelayan. Anda boleh memuat naik atau memuat turun fail vault terenkripsi (.mysg) dengan selamat."
    )

    mode = st.radio(
        "Pilih Mod Akses:",
        ["📂 Pengguna Ulangan (Buka Vault Terenkripsi .mysg)", "🆕 Pengguna Baru / Kemaskini Profil Manual"],
        horizontal=True,
        key="p1_mode_select"
    )

    st.markdown("---")

    # MOD 1: PENGGUNA ULANGAN
    if mode == "📂 Pengguna Ulangan (Buka Vault Terenkripsi .mysg)":
        st.markdown("<h3 class='card-title' style='font-size: 18px !important;'>🔓 Buka Fail Vault Terenkripsi</h3>", unsafe_allow_html=True)
        uploaded_vault = st.file_uploader("Muat naik fail Vault Sekolah (.mysg / .json):", type=["mysg", "json", "vault"], key="p1_upload_vault")

        if st.button("🔓 Dekrip & Buka Data Sekolah", type="primary", use_container_width=True, key="p1_btn_decrypt"):
            if not uploaded_vault:
                st.error("⚠️ Sila muat naik fail vault terlebih dahulu.")
            else:
                try:
                    encrypted_bytes = uploaded_vault.read()
                    payload = decrypt_payload(encrypted_bytes)

                    if 'school_info' in payload and isinstance(payload['school_info'], dict):
                        st.session_state.school_info = payload['school_info']

                    st.session_state.audit_log = payload.get('audit_log', [])

                    jenis_sekolah = st.session_state.get('school_info', {}).get('jenis_sekolah', 'Sekolah Rendah')
                    if 'staff_df_dict' in payload and payload['staff_df_dict']:
                        df_raw = pd.DataFrame.from_dict(payload['staff_df_dict'])
                        df_raw = sanitize_dataframe_text(df_raw)
                        df_processed = calculate_workload_df(df_raw, jenis_sekolah)
                        st.session_state.staff_df = df_processed
                        st.session_state.data_version = int(time.time())
                        st.success(f"✅ Vault berjaya didekrip! {len(df_processed)} rekod staf dan profil sekolah telah dimuatkan.")
                    else:
                        st.session_state.staff_df = calculate_workload_df(generate_empty_106_col_df(), jenis_sekolah)
                        st.warning("⚠️ Vault didekrip tetapi tiada rekod data staf ditemui.")

                    st.session_state.current_step = 3
                    st.rerun()

                except Exception:
                    st.error("❌ Ralat: Fail vault tidak sah, telah rosak, atau menggunakan format versi yang tidak disokong.")

    # MOD 2: PENGGUNA BARU
    else:
        st.markdown("<h3 class='card-title' style='font-size: 18px !important;'>🏛️ Pendaftaran Profil Sekolah & Muat Naik CSV Staf</h3>", unsafe_allow_html=True)
        st.caption("Lengkapkan maklumat profil sekolah di bawah. Anda boleh memuat naik fail CSV staf sekarang, atau memulakan sistem dengan pangkalan data kosong.")

        info_sec = st.session_state.get('school_info', {})

        col_s1, col_s2 = st.columns(2)

        with col_s1:
            nama_sek = st.text_input("Nama Penuh Sekolah *", value=info_sec.get('nama_sekolah', ''), placeholder="Contoh: SEKOLAH KEBANGSAAN BANDAR SANDAKAN", key="input_nama_sek")
            kod_sek = st.text_input("Kod Sekolah *", value=info_sec.get('kod_sekolah', ''), placeholder="Contoh: XBA2004", key="input_kod_sek")
            alamat_1 = st.text_input("Alamat Baris 1 (Peti Surat / Jalan) *", value=info_sec.get('alamat_1', ''), placeholder="Contoh: W.D.T. No. 297", key="input_alamat_1")
            alamat_2 = st.text_input("Alamat Baris 2 (Poskod & Daerah) *", value=info_sec.get('alamat_2', ''), placeholder="Contoh: 90009, Sandakan", key="input_alamat_2")
            negeri_negara = st.text_input("Negeri & Negara *", value=info_sec.get('negeri_negara', ''), placeholder="Contoh: SABAH, MALAYSIA", key="input_negeri")
            no_tel = st.text_input("No. Telefon *", value=info_sec.get('no_telefon', ''), placeholder="Contoh: 089-612673", key="input_no_tel")
            no_fax = st.text_input("No. Faks", value=info_sec.get('no_faks', ''), placeholder="Contoh: 089-612673", key="input_no_fax")
            emel_rasmi = st.text_input("Emel Rasmi *", value=info_sec.get('emel_rasmi', ''), placeholder="Contoh: xba2004@moe.edu.my", key="input_emel")

        with col_s2:
            jenis_sek = st.selectbox(
                "Peringkat Institusi *",
                options=["Sekolah Rendah", "Sekolah Menengah"],
                index=1 if "Menengah" in str(info_sec.get('jenis_sekolah', '')) else 0,
                key="select_jenis_sek"
            )

            curr_sesi = str(info_sec.get('tahun_sesi', '2027'))
            sesi_index = SESI_OPTIONS.index(curr_sesi) if curr_sesi in SESI_OPTIONS else 2
            tahun_sesi = st.selectbox("Sesi Persekolahan *", options=SESI_OPTIONS, index=sesi_index, key="select_tahun_sesi")

            nama_gb = st.text_input("Nama Pengetua / Guru Besar *", value=info_sec.get('nama_gb', ''), placeholder="Contoh: SAZAHLIE BIN SAPAR", key="input_nama_gb")
            jawatan_gb_default = "Pengetua" if "Menengah" in jenis_sek else "Guru Besar"
            jawatan_gb = st.text_input("Gelaran Jawatan PGB *", value=info_sec.get('jawatan_gb', jawatan_gb_default), key="input_jawatan_gb")

            no_rujukan = st.text_input(
                "No. Rujukan Surat Lantikan",
                value=info_sec.get('no_rujukan', info_sec.get('ruj_kami', '')),
                placeholder="Contoh: KP/XBA2004/MYSG/2027/",
                key="input_no_rujukan"
            )
            cogan_kata = st.text_input(
                "Cogan Kata / Moto Sekolah (Pilihan - Kaki Surat)",
                value=info_sec.get('cogan_kata', ''),
                placeholder="Contoh: BERILMU, BERAMAL, BERBAKTI",
                key="input_cogan_kata_p1"
            )
            admin_pin = st.text_input(
                "Tetapan PIN Keselamatan Pentadbir *",
                value=info_sec.get('admin_pin', '1234'),
                type="password",
                help="PIN ini diperlukan untuk mendaftar, membuang, atau merombak tugas kakitangan.",
                key="input_admin_pin_p1"
            )

            st.markdown("🖼️ **Muat Naik Lencana Sekolah (Pilihan)**")
            uploaded_logo = st.file_uploader("Pilih imej Lencana Sekolah (PNG / JPG)", type=['png', 'jpg', 'jpeg'], key="p1_upload_logo_btn")

            if uploaded_logo is not None:
                st.caption("🔍 **Pratonton Lencana Sekolah Terpilih:**")
                st.image(uploaded_logo, width=110)
            elif info_sec.get('logo_base64', ''):
                st.caption("🔍 **Pratonton Lencana Sekolah Sedia Ada:**")
                st.image(info_sec.get('logo_base64'), width=110)

        st.markdown("<hr style='margin: 20px 0;'>", unsafe_allow_html=True)
        st.markdown("<h4 class='card-title'>📊 Muat Naik Fail CSV Staf Sekolah (Pilihan / Opsional)</h4>", unsafe_allow_html=True)
        st.caption("Muat naik fail CSV kakitangan untuk memproses senarai staf secara pukal, ATAU biarkan kosong untuk memulakan sistem dengan pangkalan data kosong.")
        uploaded_csv = st.file_uploader("Pilih fail CSV Staf (Optional):", type=['csv'], key="p1_upload_csv_btn")

        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("💾 Sahkan Profil & Mula Sistem", type="primary", use_container_width=True, key="btn_confirm_process_new"):
            if not nama_sek.strip() or not kod_sek.strip() or not nama_gb.strip():
                st.error("❌ Sila lengkapkan maklumat bertanda (*) iaitu Nama Sekolah, Kod Sekolah, dan Nama Pengetua/Guru Besar.")
            else:
                try:
                    logo_b64 = info_sec.get('logo_base64', '')
                    if uploaded_logo is not None:
                        bytes_data = uploaded_logo.read()
                        encoded = base64.b64encode(bytes_data).decode('utf-8')
                        mime = "png" if uploaded_logo.name.lower().endswith('.png') else "jpeg"
                        logo_b64 = f"data:image/{mime};base64,{encoded}"

                    alamat_parts = [p.strip() for p in [alamat_1, alamat_2, negeri_negara.upper()] if p and p.strip()]
                    alamat_penuh = ", ".join(alamat_parts)
                    clean_pin = admin_pin.strip() if admin_pin.strip() else "1234"
                    clean_ruj = no_rujukan.strip()

                    st.session_state['school_info'] = {
                        **info_sec,
                        'nama_sekolah': nama_sek.upper().strip(),
                        'kod_sekolah': kod_sek.upper().strip(),
                        'jenis_sekolah': jenis_sek,
                        'alamat_1': alamat_1.strip(),
                        'alamat_2': alamat_2.strip(),
                        'negeri_negara': negeri_negara.upper().strip(),
                        'alamat_sekolah': alamat_penuh,
                        'no_telefon': no_tel.strip(),
                        'no_faks': no_fax.strip(),
                        'emel_rasmi': emel_rasmi.strip(),
                        'nama_gb': nama_gb.upper().strip(),
                        'jawatan_gb': jawatan_gb.strip() if jawatan_gb.strip() else jawatan_gb_default,
                        'no_rujukan': clean_ruj,
                        'ruj_kami': clean_ruj,
                        'cogan_kata': cogan_kata.strip(),
                        'admin_pin': clean_pin,
                        'tahun_sesi': tahun_sesi,
                        'logo_base64': logo_b64
                    }

                    if uploaded_csv is not None:
                        try:
                            df_raw = pd.read_csv(uploaded_csv, dtype=str, encoding='utf-8-sig')
                        except UnicodeDecodeError:
                            uploaded_csv.seek(0)
                            df_raw = pd.read_csv(uploaded_csv, dtype=str, encoding='latin1')
                        msg_status = f"{len(df_raw)} rekod staf berjaya diproses"
                    elif 'staff_df' in st.session_state and isinstance(st.session_state.staff_df, pd.DataFrame) and not st.session_state.staff_df.empty:
                        df_raw = st.session_state.staff_df.copy()
                        msg_status = f"{len(df_raw)} rekod staf sedia ada dikekalkan"
                    else:
                        df_raw = generate_empty_106_col_df()
                        msg_status = "Pangkalan data kosong sedia digunakan"

                    df_raw = sanitize_dataframe_text(df_raw)
                    df_processed = calculate_workload_df(df_raw, jenis_sek)
                    st.session_state.staff_df = df_processed
                    st.session_state.data_version = int(time.time())

                    st.success(f"✅ Profil sekolah disahkan & {msg_status}! Beralih ke Papan Pemuka Utama...")
                    st.session_state.current_step = 3
                    st.rerun()

                except Exception as e:
                    st.error(f"❌ Ralat memproses data: {str(e)}")
