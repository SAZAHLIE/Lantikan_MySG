"""
========================================================================
MYSG KPM: SISTEM PENGURUSAN & ANALISIS BEBAN KERJA
MODULE: TAB 4 - PENDAFTARAN KAKITANGAN MASUK / KELUAR / PERTUKARAN
========================================================================
"""

import streamlit as st
import pandas as pd
import time
from datetime import datetime, timedelta, timezone
from mysg_core import (
    calculate_workload_df,
    MYSG_PORTFOLIO_H_SR,
    MYSG_PORTFOLIO_H_SM,
    MYSG_PORTFOLIO_P,
    MYSG_JAWATANKUASA_J
)

try:
    from mysg_core import inject_auto_jawatankuasa
except ImportError:
    inject_auto_jawatankuasa = None

TZ_MALAYSIA = timezone(timedelta(hours=8))

# SENARAI SUBJEK RASMI KPM MENGIKUT PERINGKAT
SUBJEK_KPM_SR = [
    "", "Bahasa Melayu", "Bahasa Inggeris", "Matematik", "Sains",
    "Pendidikan Islam", "Pend. Agama Islam", "Pendidikan Moral",
    "Bahasa Arab", "Bahasa Cina", "Bahasa Tamil",
    "Pend. Jasmani Pend. Kesihatan", "Pendidikan Jasmani", "Pendidikan Kesihatan",
    "Pend. Seni Visual", "Pendidikan Seni Visual", "Pend. Muzik", "Pendidikan Muzik",
    "Sejarah", "Reka Bentuk Teknologi", "Reka Bentuk & Teknologi (RBT)",
    "TASMIK", "Al-Quran", "PRA Sekolah", "Lain-Lain Subjek"
]

SUBJEK_KPM_SM = [
    "", "Bahasa Melayu", "Bahasa Inggeris", "Matematik", "Matematik Tambahan",
    "Sains", "Fizik", "Kimia", "Biologi",
    "Pendidikan Islam", "Pendidikan Moral", "Sejarah", "Geografi",
    "Reka Bentuk & Teknologi (RBT)", "Asas Sains Komputer (ASK)", "Sains Komputer",
    "Prinsip Perakaunan", "Ekonomi", "Perniagaan",
    "Pend. Jasmani Pend. Kesihatan", "Pendidikan Seni Visual", "Pendidikan Muzik",
    "Bahasa Arab", "Bahasa Cina", "Bahasa Tamil",
    "Tasawwur Islam", "Pend. Al-Quran & Al-Sunnah", "Pend. Syariah Islamiah",
    "Lain-Lain Subjek"
]


def split_jawatan_h_by_kumpulan(mapping_h, is_sm):
    """Memisahkan senarai Kod H secara tepat kepada Guru (PPP) dan AKP berdasarkan mysg_core."""
    guru_opts = []
    akp_opts = []
    batas_guru = 52 if is_sm else 23

    for k, v in mapping_h.items():
        label = f"{k} | {v[0]}"
        num_str = k.replace("HM", "").replace("HR", "").strip()
        if num_str.isdigit() and int(num_str) <= batas_guru:
            guru_opts.append(label)
        else:
            akp_opts.append(label)

    return guru_opts, akp_opts


def render_tab_4(school_info):
    """Menjana kandungan Tab 4: Pendaftaran Kakitangan Masuk / Keluar mengikut Dropdown Subjek KPM & Notifikasi Serta-Merta."""
    st.subheader("🔄 Pendaftaran Kakitangan Masuk / Keluar / Pertukaran")
    st.caption("Urus pergerakan kakitangan sekolah secara langsung mengikut format skema dataset terlaras. PIN Pengesahan diperlukan.")

    df_staff = st.session_state.get('staff_df', pd.DataFrame())
    jenis_sek = school_info.get('jenis_sekolah', 'Sekolah Rendah')
    is_sm = "Menengah" in str(jenis_sek)

    list_subjek_kpm = SUBJEK_KPM_SM if is_sm else SUBJEK_KPM_SR
    mapping_h = MYSG_PORTFOLIO_H_SM if is_sm else MYSG_PORTFOLIO_H_SR
    guru_h_opts, akp_h_opts = split_jawatan_h_by_kumpulan(mapping_h, is_sm)

    # PEMBINAAN KOD P DAN J DINAMIK (MENGIKUT JENIS SEKOLAH)
    prefix_p = "PM" if is_sm else "PR"
    prefix_j = "JM" if is_sm else "JR"

    opts_p = [""] + [f"{k.replace('P', prefix_p)} | {v[0]}" for k, v in MYSG_PORTFOLIO_P.items()]
    opts_j = [""] + [f"{k.replace('J', prefix_j)} | {v[0]}" for k, v in MYSG_JAWATANKUASA_J.items()]

    if 'pdp_batch_count' not in st.session_state:
        st.session_state['pdp_batch_count'] = 5
    if 'p_batch_count' not in st.session_state:
        st.session_state['p_batch_count'] = 5
    if 'j_batch_count' not in st.session_state:
        st.session_state['j_batch_count'] = 5

    sub1, sub2 = st.tabs([
        "➕ Pendaftaran Kakitangan Baharu / Bertukar Masuk",
        "➖ Pendaftaran Kakitangan Keluar / Bersara"
    ])

    # -------------------------------------------------------------------
    # SUB-TAB 1: DAFTAR KAKITANGAN BAHARU
    # -------------------------------------------------------------------
    with sub1:
        st.markdown("##### 📝 Borang Pendaftaran Kakitangan Baharu")
        st.info("Pilih kategori perkhidmatan terlebih dahulu, kemudian lengkapkan maklumat profil dan agihan tugas di bawah.")

        # DILETAKKAN DI LUAR ST.FORM SUPAYA PENUKARAN KATEGORI MENGEMASKINI BORANG SERTA-MERTA
        kumpulan_baharu = st.radio(
            "Pilih Kategori Perkhidmatan Kakitangan Baharu:",
            options=["Guru", "Anggota Kumpulan Pelaksana"],
            horizontal=True,
            key="radio_kumpulan_staf_baharu"
        )

        default_gred = "DG9" if kumpulan_baharu == "Guru" else "N1"
        options_jawatan = guru_h_opts if kumpulan_baharu == "Guru" else akp_h_opts
        default_jaw_idx = 0
        if kumpulan_baharu == "Guru":
            target_default_kod = "HM24" if is_sm else "HR12"
            for idx_opt, opt_str in enumerate(options_jawatan):
                if opt_str.startswith(target_default_kod):
                    default_jaw_idx = idx_opt
                    break

        with st.form(key=f"form_add_staff_dynamic_{kumpulan_baharu}", clear_on_submit=True):

            # SEKSYEN 1: PROFIL PEGAWAI & JAWATAN HAKIKI
            st.markdown("#### 1. Maklumat Peribadi & Portfolio Hakiki (Kod H)")
            col_p1, col_p2, col_p3 = st.columns(3)
            with col_p1:
                nama_baharu = st.text_input("Nama Penuh Kakitangan:", placeholder="cth: AHMAD BIN ABDULLAH")
                no_kp_baharu = st.text_input("No. Kad Pengenalan (Pilihan):", placeholder="cth: 850101-12-5555")
            with col_p2:
                gred_baharu = st.text_input("Gred Perkhidmatan (SSPA / SSM):", value=default_gred)
                detail_h_baharu = st.text_input("Catatan / Perincian Jawatan Hakiki (Pilihan):", placeholder="cth: Guru Matematik / Pembantu Tadbir Kewangan")
            with col_p3:
                jawatan_selected = st.selectbox("Jawatan Hakiki (Kod H):", options=options_jawatan, index=default_jaw_idx)

            st.markdown("---")

            # SEKSYEN 2: JADUAL PDP (HANYA UNTUK GURU)
            pdp_inputs = {}
            max_pdp = st.session_state['pdp_batch_count']
            if kumpulan_baharu == "Guru":
                kadar_teks = "40 Minit = 0.67 Jam" if is_sm else "30 Minit = 0.5 Jam"
                with st.expander(f"📖 2. Perincian Jadual Pengajaran & Pembelajaran (PdP) — (Paparan 1 hingga {max_pdp})", expanded=False):
                    st.caption(f"Pilih Subjek rasmi KPM ({'Sekolah Menengah' if is_sm else 'Sekolah Rendah'}), Kelas, dan Bilangan Waktu (Nombor Bulat; 1 Waktu: {kadar_teks}).")
                    for i in range(1, max_pdp + 1):
                        c1, c2, c3 = st.columns([2, 1.5, 1])
                        with c1:
                            pdp_inputs[f'Subjek_{i}'] = st.selectbox(f"Subjek {i}:", options=list_subjek_kpm, key=f"dyn_subj_{i}")
                        with c2:
                            pdp_inputs[f'Kelas_{i}'] = st.text_input(f"Kelas {i}:", key=f"dyn_kelas_{i}")
                        with c3:
                            pdp_inputs[f'Waktu_{i}'] = st.number_input(f"Waktu {i}:", min_value=0, step=1, value=0, key=f"dyn_waktu_{i}")

            # SEKSYEN 3: PORTFOLIO TANPA JAWATAN
            p_inputs = {}
            max_p = st.session_state['p_batch_count']
            with st.expander(f"💼 3. Perincian Portfolio Tanpa Jawatan (Kod P) — (Paparan 1 hingga {max_p})", expanded=False):
                st.caption("Pilih Kod P dan masukkan butiran terperinci (Detail P) sekiranya ada.")
                for i in range(1, max_p + 1):
                    cp1, cp2 = st.columns([2, 2])
                    with cp1:
                        p_inputs[f'Kod_P_{i}'] = st.selectbox(f"Kod P_{i}:", options=opts_p, key=f"dyn_kod_p_{i}")
                    with cp2:
                        p_inputs[f'Detail_P_{i}'] = st.text_input(f"Butiran Detail P_{i}:", key=f"dyn_det_p_{i}")

            # SEKSYEN 4: JAWATANKUASA SEKOLAH
            j_inputs = {}
            max_j = st.session_state['j_batch_count']
            with st.expander(f"🏛️ 4. Perincian Jawatankuasa Sekolah (Kod J) — (Paparan 1 hingga {max_j})", expanded=False):
                st.caption("Pilih Kod J dan masukkan butiran terperinci (Detail J) sekiranya ada.")
                for i in range(1, max_j + 1):
                    cj1, cj2 = st.columns([2, 2])
                    with cj1:
                        j_inputs[f'Kod_J_{i}'] = st.selectbox(f"Kod J_{i}:", options=opts_j, key=f"dyn_kod_j_{i}")
                    with cj2:
                        j_inputs[f'Detail_J_{i}'] = st.text_input(f"Butiran Detail J_{i}:", key=f"dyn_det_j_{i}")

            st.markdown("<br>", unsafe_allow_html=True)

            # KAWALAN AKSES (RBAC) - PIN PENGESAHAN
            pin_pengesahan_1 = st.text_input("🔑 Masukkan PIN Pengesahan Pentadbir untuk menyimpan:", type="password", key="pin_tambah_staf")
            btn_add = st.form_submit_button("➕ Simpan & Daftarkan Kakitangan Baharu", type="primary", use_container_width=True)

            if btn_add:
                expected_pin = str(school_info.get('admin_pin', '1234') or '1234').strip()
                clean_nama = nama_baharu.upper().strip()

                existing_names = []
                if df_staff is not None and not df_staff.empty and 'Nama' in df_staff.columns:
                    existing_names = [str(x).upper().strip() for x in df_staff['Nama'].dropna().tolist()]

                if str(pin_pengesahan_1).strip() != expected_pin:
                    st.error("🔒 PIN Pengesahan salah! Akses ditolak. Hanya pentadbir yang sah dibenarkan mengubah data.")
                elif not clean_nama:
                    st.toast("⚠️ Sila masukkan Nama Penuh Kakitangan!", icon="⚠️")
                    st.error("⚠️ Sila masukkan Nama Penuh Kakitangan.")
                elif clean_nama in existing_names:
                    st.toast("⚠️ Nama kakitangan telah wujud!", icon="⚠️")
                    st.error(f"⚠️ Rekod bagi **{clean_nama}** sudah wujud dalam pangkalan data. Sila guna Tab 5 untuk mengemas kini tugas beliau.")
                else:
                    clean_dh = detail_h_baharu.strip() if detail_h_baharu.strip() else None

                    new_row = {
                        'Nama': clean_nama,
                        'No_KP': no_kp_baharu.strip() if no_kp_baharu.strip() else None,
                        'Kumpulan': kumpulan_baharu,
                        'Gred': gred_baharu.upper().strip() if gred_baharu.strip() else default_gred,
                        'Jawatan': jawatan_selected,
                        'Tugas_Hakiki': jawatan_selected,
                        'Kod_H_1': jawatan_selected,
                        'Detail_H_1': clean_dh
                    }

                    # Isi Subjek PdP (Pastikan waktu hanya dikira jika subjek dipilih)
                    total_waktu_calc = 0
                    for i in range(1, 16):
                        if kumpulan_baharu == "Guru" and i <= max_pdp:
                            s_val = pdp_inputs.get(f'Subjek_{i}', '').strip()
                            k_val = pdp_inputs.get(f'Kelas_{i}', '').strip()
                            w_val = int(pdp_inputs.get(f'Waktu_{i}', 0) or 0)
                        else:
                            s_val, k_val, w_val = '', '', 0

                        new_row[f'Subjek_{i}'] = s_val if s_val else None
                        new_row[f'Kelas_{i}'] = k_val if (s_val and k_val) else None
                        new_row[f'Waktu_{i}'] = float(w_val) if (s_val and w_val > 0) else None
                        if s_val and w_val > 0:
                            total_waktu_calc += w_val

                    new_row['JUMLAH_WAKTU_PDP'] = float(total_waktu_calc)

                    # Isi Kod P & Detail P
                    p_codes_collected = []
                    for i in range(1, 16):
                        kp_val = p_inputs.get(f'Kod_P_{i}', '').strip() if i <= max_p else ''
                        dp_val = p_inputs.get(f'Detail_P_{i}', '').strip() if i <= max_p else ''
                        new_row[f'Kod_P_{i}'] = kp_val if kp_val else None
                        new_row[f'Detail_P_{i}'] = dp_val if (kp_val and dp_val) else None
                        if kp_val:
                            clean_kp = kp_val.split('|')[0].strip().upper().replace('PR', 'P').replace('PM', 'P')
                            p_codes_collected.append(clean_kp)

                    # Isi Kod J & Detail J (Dengan Sokongan Auto-Binding Jawatankuasa)
                    j_codes_collected = []
                    j_details_collected = []
                    for i in range(1, 16):
                        kj_val = j_inputs.get(f'Kod_J_{i}', '').strip() if i <= max_j else ''
                        dj_val = j_inputs.get(f'Detail_J_{i}', '').strip() if i <= max_j else ''
                        if kj_val:
                            clean_kj = kj_val.split('|')[0].strip().upper().replace('JR', 'J').replace('JM', 'J')
                            j_codes_collected.append(clean_kj)
                            j_details_collected.append({'kod': clean_kj, 'raw_kj': kj_val, 'raw_dj': dj_val})

                    if callable(inject_auto_jawatankuasa):
                        final_j_codes = inject_auto_jawatankuasa(p_codes_collected, j_codes_collected)
                        for i in range(1, 16):
                            if i <= len(final_j_codes):
                                curr_j = final_j_codes[i - 1]
                                existing_detail = next((item for item in j_details_collected if item['kod'] == curr_j), None)
                                if existing_detail:
                                    new_row[f'Kod_J_{i}'] = existing_detail['raw_kj']
                                    new_row[f'Detail_J_{i}'] = existing_detail['raw_dj'] if existing_detail['raw_dj'] else None
                                else:
                                    formatted_code = curr_j.replace('J', prefix_j)
                                    j_name = MYSG_JAWATANKUASA_J.get(curr_j, ("", 1.0))[0]
                                    new_row[f'Kod_J_{i}'] = f"{formatted_code} | {j_name}"
                                    new_row[f'Detail_J_{i}'] = "Diserap Secara Automatik"
                            else:
                                new_row[f'Kod_J_{i}'] = None
                                new_row[f'Detail_J_{i}'] = None
                    else:
                        for i in range(1, 16):
                            kj_val = j_inputs.get(f'Kod_J_{i}', '').strip() if i <= max_j else ''
                            dj_val = j_inputs.get(f'Detail_J_{i}', '').strip() if i <= max_j else ''
                            new_row[f'Kod_J_{i}'] = kj_val if kj_val else None
                            new_row[f'Detail_J_{i}'] = dj_val if (kj_val and dj_val) else None

                    # GABUNGKAN DATA KAKITANGAN INDUK
                    df_new_entry = pd.DataFrame([new_row])
                    if df_staff is not None and not df_staff.empty:
                        df_combined_raw = pd.concat([df_staff, df_new_entry], ignore_index=True)
                    else:
                        df_combined_raw = df_new_entry

                    try:
                        df_recalculated = calculate_workload_df(df_combined_raw, jenis_sek)
                        st.session_state['staff_df'] = df_recalculated
                        st.session_state['data_version'] = int(time.time())

                        if 'audit_log' not in st.session_state:
                            st.session_state['audit_log'] = []
                        st.session_state['audit_log'].append({
                            "timestamp": datetime.now(TZ_MALAYSIA).strftime("%Y-%m-%d %H:%M:%S"),
                            "action": "PENDAFTARAN BAHARU",
                            "staff_name": clean_nama
                        })

                        st.toast(f"🎉 Kakitangan {clean_nama} berjaya didaftarkan!", icon="✅")
                        st.success(f"✅ Kakitangan **{clean_nama}** berjaya didaftarkan ke dalam sistem!")
                        time.sleep(1)
                        st.rerun()
                    except Exception as e:
                        st.toast("❌ Ralat semasa menyimpan data!", icon="🚨")
                        st.error(f"❌ Ralat memproses data kakitangan: {str(e)}")

        # BUTANG KAWALAN TAMBAH RUANG (DI LUAR FORM)
        st.markdown("##### ➕ Tambah Ruang Input Tambahan (Jika Perlu)")
        col_b1, col_b2, col_b3 = st.columns(3)

        with col_b1:
            if kumpulan_baharu == "Guru" and st.session_state['pdp_batch_count'] < 15:
                next_pdp = st.session_state['pdp_batch_count'] + 5
                if st.button(f"➕ Buka Ruang PdP ({next_pdp-4} - {next_pdp})", use_container_width=True, key="btn_add_pdp"):
                    st.session_state['pdp_batch_count'] = next_pdp
                    st.toast(f"📖 Ruang PdP ({next_pdp-4} - {next_pdp}) dibuka!", icon="🔓")
                    st.rerun()

        with col_b2:
            if st.session_state['p_batch_count'] < 15:
                next_p = st.session_state['p_batch_count'] + 5
                if st.button(f"➕ Buka Ruang Kod P ({next_p-4} - {next_p})", use_container_width=True, key="btn_add_p"):
                    st.session_state['p_batch_count'] = next_p
                    st.toast(f"💼 Ruang Kod P ({next_p-4} - {next_p}) dibuka!", icon="🔓")
                    st.rerun()

        with col_b3:
            if st.session_state['j_batch_count'] < 15:
                next_j = st.session_state['j_batch_count'] + 5
                if st.button(f"➕ Buka Ruang Kod J ({next_j-4} - {next_j})", use_container_width=True, key="btn_add_j"):
                    st.session_state['j_batch_count'] = next_j
                    st.toast(f"🏛️ Ruang Kod J ({next_j-4} - {next_j}) dibuka!", icon="🔓")
                    st.rerun()

    # -------------------------------------------------------------------
    # SUB-TAB 2: DAFTAR KAKITANGAN KELUAR / BERSARA
    # -------------------------------------------------------------------
    with sub2:
        st.markdown("##### 🗑️ Pengeluaran Rekod Kakitangan (Bertukar / Bersara)")

        if df_staff is not None and not df_staff.empty and 'Nama' in df_staff.columns:
            st.warning("⚠️ **Peringatan:** Tindakan ini akan mengeluarkan rekod kakitangan daripada jadual beban kerja sekolah terkini.")

            senarai_nama_bersih = [
                str(nama).strip() for nama in df_staff['Nama'].dropna().tolist()
                if str(nama).strip() and str(nama).strip().lower() not in ['nan', 'none', 'null']
            ]

            if not senarai_nama_bersih:
                st.info("ℹ️ Tiada nama kakitangan yang sah ditemui untuk dikeluarkan.")
                return

            col_del_sel, col_del_btn = st.columns([2.5, 1.5])

            with col_del_sel:
                staf_to_remove = st.selectbox(
                    "Pilih Kakitangan untuk Dikeluarkan:",
                    options=senarai_nama_bersih,
                    key="select_staf_remove"
                )

            matched_staff = df_staff[df_staff['Nama'].astype(str).str.strip() == str(staf_to_remove).strip()]

            if not matched_staff.empty:
                row_to_remove = matched_staff.iloc[0]
                st.caption(f"📌 **Profil Dipilih:** {row_to_remove.get('Nama')} | {row_to_remove.get('Jawatan')} ({row_to_remove.get('Kumpulan')})")

                with col_del_btn:
                    pin_pengesahan_2 = st.text_input("🔑 PIN Pentadbir:", type="password", key="pin_buang_staf")

                    if st.button("🔴 Pengesahan Keluarkan Kakitangan", type="primary", use_container_width=True, key="btn_confirm_remove_staf"):
                        expected_pin = str(school_info.get('admin_pin', '1234') or '1234').strip()
                        if str(pin_pengesahan_2).strip() != expected_pin:
                            st.error("🔒 PIN Pengesahan salah! Akses ditolak.")
                        else:
                            df_filtered_raw = df_staff[
                                df_staff['Nama'].astype(str).str.strip() != str(staf_to_remove).strip()
                            ].reset_index(drop=True)

                            if not df_filtered_raw.empty:
                                df_recalculated = calculate_workload_df(df_filtered_raw, jenis_sek)
                                st.session_state['staff_df'] = df_recalculated
                            else:
                                st.session_state['staff_df'] = pd.DataFrame()

                            st.session_state['data_version'] = int(time.time())

                            if 'audit_log' not in st.session_state:
                                st.session_state['audit_log'] = []
                            st.session_state['audit_log'].append({
                                "timestamp": datetime.now(TZ_MALAYSIA).strftime("%Y-%m-%d %H:%M:%S"),
                                "action": "PENGELUARAN REKOD",
                                "staff_name": staf_to_remove
                            })

                            st.toast(f"🗑️ Rekod {staf_to_remove} berjaya dikeluarkan!", icon="🗑️")
                            st.success(f"✅ Rekod kakitangan **{staf_to_remove}** telah berjaya dikeluarkan.")
                            time.sleep(1)
                            st.rerun()
            else:
                st.error("❌ Ralat: Sila pilih kakitangan yang sah dari senarai di atas.")
        else:
            st.info("ℹ️ Tiada rekod kakitangan ditemui untuk dikeluarkan.")
