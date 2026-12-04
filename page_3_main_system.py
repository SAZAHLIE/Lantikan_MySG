"""
========================================================================
MYSG KPM: SISTEM PENGURUSAN & ANALISIS BEBAN KERJA
MODULE: PAGE 3 - MAIN SYSTEM CONTROLLER (DENGAN SIDEBAR PROFIL)
========================================================================
"""

import time
import base64
import streamlit as st
import pandas as pd
from mysg_core import calculate_workload_df

# IMPORT MODULE TAB UTAMA (1 HINGGA 7)
import tab_1_dashboard
import tab_2_staff_management
import tab_3_detailed_reports
import tab_4_staff_registration
import tab_5_reassign_workload
import tab_6_appointment_letters
import tab_7_org_chart

SESI_OPTIONS = ["2026", "2026/2027", "2027", "2027/2028", "2028", "2029", "2030"]


def render_page_3():
    """Membina navigasi Halaman 3 (Tab Utama 1–7 berserta Sidebar Profil Sekolah)."""

    if 'staff_df' not in st.session_state:
        st.session_state['staff_df'] = pd.DataFrame()
    if 'school_info' not in st.session_state:
        st.session_state['school_info'] = {
            'nama_sekolah': 'SEKOLAH KEBANGSAAN BANDAR SANDAKAN',
            'kod_sekolah': 'XBA2004',
            'jenis_sekolah': 'Sekolah Rendah',
            'tahun_sesi': '2027',
            'alamat_1': 'W.D.T. NO. 297',
            'alamat_2': '90009 SANDAKAN',
            'negeri_negara': 'SABAH',
            'alamat_sekolah': 'W.D.T. NO. 297, 90009 SANDAKAN, SABAH',
            'no_telefon': '089-612673',
            'no_faks': '',
            'emel_rasmi': 'xba2004@moe.edu.my',
            'nama_gb': 'SAZAHLIE BIN SAPAR',
            'jawatan_gb': 'Guru Besar',
            'cogan_kata': '',
            'admin_pin': '1234'
        }

    school_info = st.session_state['school_info']

    # -------------------------------------------------------------------
    # SIDEBAR: PENGURUSAN & TETAPAN PROFIL SEKOLAH
    # -------------------------------------------------------------------
    with st.sidebar:
        st.markdown("### 🏢 Navigasi & Tetapan")

        with st.expander("⚙️ Kemas Kini Profil Sekolah", expanded=False):
            st.caption("Ubah maklumat sekolah anda di sini. Perubahan akan terus dikemas kini pada surat lantikan dan pengiraan sistem.")

            with st.form(key="sidebar_school_profile_form"):
                n_sek = st.text_input("Nama Sekolah:", value=school_info.get('nama_sekolah', ''))
                k_sek = st.text_input("Kod Sekolah:", value=school_info.get('kod_sekolah', ''))
                j_sek = st.selectbox(
                    "Peringkat Institusi:",
                    options=["Sekolah Rendah", "Sekolah Menengah"],
                    index=1 if "Menengah" in str(school_info.get('jenis_sekolah', '')) else 0
                )

                curr_sesi = str(school_info.get('tahun_sesi', '2027'))
                sesi_idx = SESI_OPTIONS.index(curr_sesi) if curr_sesi in SESI_OPTIONS else 2
                t_sesi = st.selectbox("Sesi Persekolahan:", options=SESI_OPTIONS, index=sesi_idx)

                gb_nama = st.text_input("Nama Pengetua / Guru Besar:", value=school_info.get('nama_gb', ''))
                default_jaw_gb = "Pengetua" if "Menengah" in str(school_info.get('jenis_sekolah', '')) else "Guru Besar"
                gb_jawatan = st.text_input("Gelaran Jawatan PGB:", value=school_info.get('jawatan_gb', default_jaw_gb))

                a1 = st.text_input("Alamat Baris 1:", value=school_info.get('alamat_1', ''))
                a2 = st.text_input("Alamat Baris 2:", value=school_info.get('alamat_2', ''))
                neg = st.text_input("Negeri:", value=school_info.get('negeri_negara', ''))

                tel = st.text_input("No. Telefon:", value=school_info.get('no_telefon', ''))
                faks = st.text_input("No. Faks:", value=school_info.get('no_faks', ''))
                emel = st.text_input("Emel:", value=school_info.get('emel_rasmi', ''))

                ruj = st.text_input("No. Rujukan Lantikan:", value=school_info.get('no_rujukan', school_info.get('ruj_kami', '')))
                cogan = st.text_input("Cogan Kata Sekolah:", value=school_info.get('cogan_kata', ''))
                pin_adm = st.text_input("PIN Keselamatan Pentadbir:", value=school_info.get('admin_pin', '1234'), type="password")

                new_logo = st.file_uploader("Kemas Kini Lencana (PNG/JPG)", type=['png', 'jpg', 'jpeg'])

                btn_save_profile = st.form_submit_button("💾 Simpan Perubahan Profil", type="primary", use_container_width=True)

                if btn_save_profile:
                    if not n_sek.strip() or not k_sek.strip() or not gb_nama.strip():
                        st.error("Sila isi Nama, Kod Sekolah & Nama PGB.")
                    else:
                        logo_b64 = school_info.get('logo_base64', '')
                        if new_logo is not None:
                            bytes_data = new_logo.read()
                            encoded = base64.b64encode(bytes_data).decode('utf-8')
                            mime = "png" if new_logo.name.lower().endswith('.png') else "jpeg"
                            logo_b64 = f"data:image/{mime};base64,{encoded}"

                        alamat_parts = [p.strip() for p in [a1, a2, neg.upper()] if p and p.strip()]
                        alamat_penuh = ", ".join(alamat_parts)
                        clean_pin = pin_adm.strip() if pin_adm.strip() else str(school_info.get('admin_pin', '1234'))
                        clean_ruj = ruj.strip()
                        fallback_jaw = "Pengetua" if "Menengah" in j_sek else "Guru Besar"

                        st.session_state['school_info'] = {
                            **school_info,
                            'nama_sekolah': n_sek.upper().strip(),
                            'kod_sekolah': k_sek.upper().strip(),
                            'jenis_sekolah': j_sek,
                            'tahun_sesi': t_sesi,
                            'alamat_1': a1.strip(),
                            'alamat_2': a2.strip(),
                            'negeri_negara': neg.upper().strip(),
                            'alamat_sekolah': alamat_penuh,
                            'no_telefon': tel.strip(),
                            'no_faks': faks.strip(),
                            'emel_rasmi': emel.strip(),
                            'nama_gb': gb_nama.upper().strip(),
                            'jawatan_gb': gb_jawatan.strip() if gb_jawatan.strip() else fallback_jaw,
                            'no_rujukan': clean_ruj,
                            'ruj_kami': clean_ruj,
                            'cogan_kata': cogan.strip(),
                            'admin_pin': clean_pin,
                            'logo_base64': logo_b64
                        }

                        # Kira semula jadual kakitangan sekiranya peringkat institusi bertukar
                        df_cur = st.session_state.get('staff_df')
                        if isinstance(df_cur, pd.DataFrame) and not df_cur.empty:
                            st.session_state['staff_df'] = calculate_workload_df(df_cur, j_sek)
                            st.session_state['data_version'] = int(time.time())

                        st.toast("✅ Profil sekolah berjaya dikemas kini!", icon="✅")
                        st.rerun()

        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("<div style='text-align: center; font-size: 11px; color: #888;'>Sistem Pengurusan Beban Kerja MySG KPM</div>", unsafe_allow_html=True)

    # Segarkan semula maklumat terkini selepas sebarang perubahan Sidebar
    info_sekolah = st.session_state.get('school_info', {})
    nama_sekolah_dinamik = info_sekolah.get('nama_sekolah', 'NAMA SEKOLAH BELUM DITETAPKAN')
    kod_sekolah_dinamik = info_sekolah.get('kod_sekolah', '')
    peringkat_dinamik = info_sekolah.get('jenis_sekolah', 'Sekolah Rendah')
    sesi_dinamik = info_sekolah.get('tahun_sesi', '-')

    # -------------------------------------------------------------------
    # BANNER HEADER RASMI SEKOLAH (DINAMIK)
    # -------------------------------------------------------------------
    logo_data = None
    for key in ['logo_base64', 'logo_sekolah_url', 'logo_sekolah', 'logo', 'jata_sekolah', 'jata', 'school_logo', 'gambar']:
        if key in info_sekolah and info_sekolah[key]:
            logo_data = info_sekolah[key]
            break

    if not logo_data:
        for key, val in st.session_state.items():
            if isinstance(key, str) and ('logo' in key.lower() or 'jata' in key.lower()) and val:
                logo_data = val
                break

    logo_html = '<span style="font-size: 38px; vertical-align: middle; margin-right: 15px;">🏫</span>'
    if logo_data:
        try:
            if hasattr(logo_data, 'getvalue'):
                encoded = base64.b64encode(logo_data.getvalue()).decode()
                logo_html = f'<img src="data:image/png;base64,{encoded}" height="76" style="vertical-align: middle; object-fit: contain; margin-right: 18px; background: white; padding: 4px; border-radius: 8px;">'
            elif isinstance(logo_data, bytes):
                encoded = base64.b64encode(logo_data).decode()
                logo_html = f'<img src="data:image/png;base64,{encoded}" height="76" style="vertical-align: middle; object-fit: contain; margin-right: 18px; background: white; padding: 4px; border-radius: 8px;">'
            elif isinstance(logo_data, str):
                if logo_data.startswith('http') or logo_data.startswith('data:'):
                    logo_html = f'<img src="{logo_data}" height="76" style="vertical-align: middle; object-fit: contain; margin-right: 18px; background: white; padding: 4px; border-radius: 8px;">'
                else:
                    logo_html = f'<img src="data:image/png;base64,{logo_data}" height="76" style="vertical-align: middle; object-fit: contain; margin-right: 18px; background: white; padding: 4px; border-radius: 8px;">'
        except Exception:
            pass

    label_institusi = f"{nama_sekolah_dinamik} ({kod_sekolah_dinamik})" if kod_sekolah_dinamik else nama_sekolah_dinamik

    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%);
        color: white;
        padding: 18px 22px;
        border-radius: 12px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.12);
    ">
        <p style="font-size: 12.5px; font-weight: 700; text-transform: uppercase; margin-bottom: 4px; color: #dbeafe;">
            {label_institusi} &nbsp;•&nbsp; {peringkat_dinamik} &nbsp;•&nbsp; Sesi {sesi_dinamik}
        </p>
        <h2 style="color: white; margin-top: 4px; margin-bottom: 4px; display: flex; align-items: center;">
            {logo_html}
            <span style="line-height: 1.2;">MySG KPM: Sistem Pengurusan & Analisis Beban Kerja</span>
        </h2>
        <p style="font-size: 12.5px; margin-bottom: 0px; color: #eff6ff;">
            Standard Panduan Tadbir Urus Sekolah & Agihan Beban Tugas Saksama (Ambang Ideal JPA/MySG: 37.0 – 45.0 Jam)
        </p>
    </div>
    """, unsafe_allow_html=True)

    # -------------------------------------------------------------------
    # PAPARAN 7 TAB UTAMA SISTEM
    # -------------------------------------------------------------------
    t1, t2, t3, t4, t5, t6, t7 = st.tabs([
        "📊 Dashboard & Analisis",
        "👥 Jadual Agihan & Pemberatan Tugas",
        "📋 Laporan Perincian & Bandingan",
        "🔄 Pendaftaran Masuk / Keluar",
        "⚙️ Penetapan Semula Tugas",
        "📑 Penjana Surat Lantikan Tugas",
        "🏢 Carta Organisasi"
    ])

    with t1:
        tab_1_dashboard.render_tab_1(info_sekolah)

    with t2:
        tab_2_staff_management.render_tab_2(info_sekolah)

    with t3:
        tab_3_detailed_reports.render_tab_3(info_sekolah)

    with t4:
        tab_4_staff_registration.render_tab_4(info_sekolah)

    with t5:
        tab_5_reassign_workload.render_tab_5(info_sekolah)

    with t6:
        tab_6_appointment_letters.render_tab_6(info_sekolah)

    with t7:
        tab_7_org_chart.render_tab_7(info_sekolah)
