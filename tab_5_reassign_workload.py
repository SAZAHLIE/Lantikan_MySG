"""
========================================================================
MYSG KPM: SISTEM PENGURUSAN & ANALISIS BEBAN KERJA
MODULE: TAB 5 - PENETAPAN SEMULA AGIHAN TUGAS (PDP, KOD P & KOD J)
========================================================================
"""

import streamlit as st
import pandas as pd
import numpy as np
import time
import datetime
from mysg_core import (
    calculate_workload_df, 
    MYSG_PORTFOLIO_H_SR, 
    MYSG_PORTFOLIO_H_SM,
    MYSG_PORTFOLIO_P,
    MYSG_JAWATANKUASA_J
)

# Sokongan selamat (fallback) jika auto-binding Jawatankuasa wujud dalam mysg_core
try:
    from mysg_core import inject_auto_jawatankuasa
except ImportError:
    inject_auto_jawatankuasa = None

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

def to_clean_str(val):
    if val is None or pd.isna(val):
        return ""
    s = str(val).strip()
    return "" if s.lower() in ["nan", "none", "null", "none | none"] else s

def to_clean_int(val):
    if val is None or pd.isna(val):
        return 0
    try:
        return int(float(val))
    except Exception:
        return 0

def to_clean_float(val, default=0.0):
    if val is None or pd.isna(val):
        return default
    try:
        return float(val)
    except Exception:
        return default

def render_tab_5(school_info):
    """Menjana kandungan Tab 5: Penyelarasan Agihan Tugas Kakitangan."""
    st.subheader("⚙️ Penetapan Semula Agihan Tugas & Transisi Sesi Baharu")
    st.caption("Kemaskini dan selaraskan agihan Portfolio Hakiki (H), Subjek PdP, Portfolio Tanpa Jawatan (P), dan Jawatankuasa Sekolah (J). PIN Pengesahan diperlukan.")

    raw_df = st.session_state.get('staff_df', pd.DataFrame())
    data_ver = st.session_state.get('data_version', 1)
    jenis_sek = school_info.get('jenis_sekolah', 'Sekolah Rendah')
    is_sm = "Menengah" in str(jenis_sek)

    list_subjek_kpm = SUBJEK_KPM_SM if is_sm else SUBJEK_KPM_SR
    
    # -------------------------------------------------------------------
    # PEMBINAAN KOD H, P DAN J DINAMIK (MENGIKUT JENIS SEKOLAH)
    # -------------------------------------------------------------------
    mapping_h = MYSG_PORTFOLIO_H_SM if is_sm else MYSG_PORTFOLIO_H_SR
    opts_h = [""] + [f"{k} | {v[0]}" for k, v in mapping_h.items()]

    prefix_p = "PM" if is_sm else "PR"
    prefix_j = "JM" if is_sm else "JR"
    opts_p = [""] + [f"{k.replace('P', prefix_p)} | {v[0]}" for k, v in MYSG_PORTFOLIO_P.items()]
    opts_j = [""] + [f"{k.replace('J', prefix_j)} | {v[0]}" for k, v in MYSG_JAWATANKUASA_J.items()]

    if raw_df is None or raw_df.empty or 'Nama' not in raw_df.columns:
        st.warning("⚠️ Tiada data kakitangan ditemui. Sila muat naik CSV di Tab 1 terlebih dahulu.")
        return

    # RESET INDEKS SECARA BERSIH (0, 1, 2...) SUPAYA SEPADAN 100% DENGAN SENARAI PYTHON (LIST)
    df_staff = raw_df.copy().reset_index(drop=True)
    for col in df_staff.columns:
        if str(col).startswith(('Subjek_', 'Kelas_', 'Kod_P_', 'Detail_P_', 'Kod_J_', 'Detail_J_', 'Kod_H_', 'Detail_H_')):
            df_staff[col] = df_staff[col].astype(object)

    # Tapis nilai kosong atau 'nan' daripada senarai pilihan nama staf
    valid_names = [
        str(n).strip() for n in df_staff['Nama'].dropna().tolist()
        if str(n).strip() and str(n).strip().lower() not in ['nan', 'none', 'null']
    ]

    if not valid_names:
        st.warning("⚠️ Tiada nama kakitangan yang sah ditemui dalam pangkalan data.")
        return

    selected_staf_name = st.selectbox(
        "Pilih Kakitangan untuk Kemaskini Tugas:",
        options=valid_names,
        key=f"select_reassign_staf_{data_ver}"
    )

    matched_rows = df_staff[df_staff['Nama'].astype(str).str.strip() == str(selected_staf_name).strip()]
    if matched_rows.empty:
        st.error("❌ Rekod kakitangan tidak ditemui. Sila pilih semula.")
        return

    # Pastikan staf_index ialah Python int tulen (mengelakkan TypeError pada df_dict_list[staf_index])
    staf_index = int(matched_rows.index[0])
    staf_row = matched_rows.iloc[0]

    # RINGKASAN PROFIL & BEBAN KERJA SEMASA
    col_info, col_metrics = st.columns(2)

    with col_info:
        st.markdown("##### 👤 Maklumat Pegawai:")
        st.write(f"• **Nama:** {staf_row.get('Nama', '-')}")
        st.write(f"• **Jawatan Hakiki (H):** {staf_row.get('Jawatan', '-')}")
        st.write(f"• **Kumpulan:** {staf_row.get('Kumpulan', 'Guru')}")
        st.write(f"• **Gred:** {staf_row.get('Gred', '-')}")

    with col_metrics:
        st.markdown("##### 📊 Beban Kerja Semasa:")
        waktu_pdp = to_clean_float(staf_row.get('JUMLAH_WAKTU_PDP', 0.0))
        jam_pdp = to_clean_float(staf_row.get('JUMLAH_JAM_PDP', 0.0))
        jam_h = to_clean_float(staf_row.get('JUMLAH_JAM_PORTFOLIO_H', 0.0))
        jam_p = to_clean_float(staf_row.get('JUMLAH_JAM_PORTFOLIO_P', 0.0))
        jam_j = to_clean_float(staf_row.get('JUMLAH_JAM_JAWATANKUASA', 0.0))
        total_jam = to_clean_float(staf_row.get('JUMLAH_BEBAN_KESELURAHAN'), default=(jam_pdp + jam_h + jam_p + jam_j))

        st.write(f"• **Waktu PdP:** {int(waktu_pdp)} waktu ({jam_pdp:.1f} jam)")
        st.write(f"• **Jam Portfolio Hakiki (H):** {jam_h:.1f} jam")
        st.write(f"• **Jam Portfolio (P):** {jam_p:.1f} jam")
        st.write(f"• **Jam Jawatankuasa (J):** {jam_j:.1f} jam")
        status_tag = "🟢 SEIMBANG" if 37.0 <= total_jam <= 45.0 else ("🔴 TINGGI" if total_jam > 45.0 else "🔵 RINGAN / OPTIMUM")
        st.write(f"• **Jumlah Beban Keseluruhan:** **{total_jam:.1f} JAM** ({status_tag})")

    st.markdown("<hr style='margin: 15px 0;'>", unsafe_allow_html=True)
    st.markdown("##### 📝 Kemaskini Perincian Agihan Tugas Baharu")

    if 're_pdp_batch' not in st.session_state:
        st.session_state['re_pdp_batch'] = 5
    if 're_p_batch' not in st.session_state:
        st.session_state['re_p_batch'] = 5
    if 're_j_batch' not in st.session_state:
        st.session_state['re_j_batch'] = 5

    with st.form(key=f"form_reassign_{staf_index}_{data_ver}", clear_on_submit=False):

        # A. KOD H (HAKIKI)
        with st.expander("💼 A. Portfolio Berjawatan Hakiki (Kod H)", expanded=True):
            st.caption("Pilih Jawatan Hakiki Utama. Kod HR (Rendah) atau HM (Menengah) dijana secara automatik.")
            
            ch1, ch2 = st.columns([2, 2])
            raw_kh = to_clean_str(staf_row.get('Kod_H_1'))
            raw_dh = to_clean_str(staf_row.get('Detail_H_1'))

            idx_h = 0
            if raw_kh:
                kod_h_only = raw_kh.split('|')[0].strip()
                for opt_idx, opt_val in enumerate(opts_h):
                    clean_opt_h = opt_val.split('|')[0].strip().replace('HR', '').replace('HM', '').replace('H', '')
                    clean_raw_h = kod_h_only.replace('HR', '').replace('HM', '').replace('H', '')
                    if clean_opt_h == clean_raw_h and clean_opt_h != "":
                        idx_h = opt_idx
                        break

            with ch1:
                h_re_input_kod = st.selectbox("Kod H (Hakiki):", options=opts_h, index=idx_h, key=f"re_kod_h_{staf_index}")
            with ch2:
                h_re_input_detail = st.text_input("Perincian Jawatan / Nama Tugas:", value=raw_dh, key=f"re_det_h_{staf_index}")

        # B. PDP
        pdp_re_inputs = {}
        max_pdp = st.session_state['re_pdp_batch']
        if str(staf_row.get('Kumpulan', 'Guru')).strip() == "Guru":
            with st.expander(f"📖 B. Pengajaran & Pembelajaran (PdP) — (Paparan 1 hingga {max_pdp})", expanded=True):
                st.caption("Kemaskini Subjek, Kelas, dan Bilangan Waktu (Nombor Bulat sahaja).")
                for i in range(1, max_pdp + 1):
                    c1, c2, c3 = st.columns([2, 1.5, 1])
                    existing_subj = to_clean_str(staf_row.get(f'Subjek_{i}'))
                    existing_kelas = to_clean_str(staf_row.get(f'Kelas_{i}'))
                    existing_waktu = to_clean_int(staf_row.get(f'Waktu_{i}'))

                    idx_subj = list_subjek_kpm.index(existing_subj) if existing_subj in list_subjek_kpm else 0

                    with c1:
                        pdp_re_inputs[f'Subjek_{i}'] = st.selectbox(f"Subjek {i}:", options=list_subjek_kpm, index=idx_subj, key=f"re_subj_{staf_index}_{i}")
                    with c2:
                        pdp_re_inputs[f'Kelas_{i}'] = st.text_input(f"Kelas {i}:", value=existing_kelas, key=f"re_kelas_{staf_index}_{i}")
                    with c3:
                        pdp_re_inputs[f'Waktu_{i}'] = st.number_input(f"Waktu {i}:", min_value=0, step=1, value=existing_waktu, key=f"re_waktu_{staf_index}_{i}")

        # C. KOD P
        p_re_inputs = {}
        max_p = st.session_state['re_p_batch']

        with st.expander(f"📁 C. Portfolio Tanpa Jawatan (Kod P) — (Paparan 1 hingga {max_p})", expanded=True):
            st.caption("Pilih Kod P dan perincian tugas.")
            for i in range(1, max_p + 1):
                cp1, cp2 = st.columns([2, 2])
                raw_kp = to_clean_str(staf_row.get(f'Kod_P_{i}'))
                raw_dp = to_clean_str(staf_row.get(f'Detail_P_{i}'))

                idx_p = 0
                if raw_kp:
                    kod_only = raw_kp.split('|')[0].strip()
                    for opt_idx, opt_val in enumerate(opts_p):
                        clean_opt = opt_val.split('|')[0].strip().replace('PR', '').replace('PM', '').replace('P', '')
                        clean_raw = kod_only.replace('PR', '').replace('PM', '').replace('P', '')
                        if clean_opt == clean_raw and clean_opt != "":
                            idx_p = opt_idx
                            break

                with cp1:
                    p_re_inputs[f'Kod_P_{i}'] = st.selectbox(f"Kod P_{i}:", options=opts_p, index=idx_p, key=f"re_kod_p_{staf_index}_{i}")
                with cp2:
                    p_re_inputs[f'Detail_P_{i}'] = st.text_input(f"Butiran Detail P_{i}:", value=raw_dp, key=f"re_det_p_{staf_index}_{i}")

        # D. KOD J 
        j_re_inputs = {}
        max_j = st.session_state['re_j_batch']

        with st.expander(f"🏛️ D. Jawatankuasa Sekolah (Kod J) — (Paparan 1 hingga {max_j})", expanded=True):
            st.caption("Pilih Kod J dan perincian jawatankuasa.")
            for i in range(1, max_j + 1):
                cj1, cj2 = st.columns([2, 2])
                raw_kj = to_clean_str(staf_row.get(f'Kod_J_{i}'))
                raw_dj = to_clean_str(staf_row.get(f'Detail_J_{i}'))

                idx_j = 0
                if raw_kj:
                    kod_j_only = raw_kj.split('|')[0].strip()
                    for opt_idx, opt_val in enumerate(opts_j):
                        clean_opt_j = opt_val.split('|')[0].strip().replace('JR', '').replace('JM', '').replace('J', '')
                        clean_raw_j = kod_j_only.replace('JR', '').replace('JM', '').replace('J', '')
                        if clean_opt_j == clean_raw_j and clean_opt_j != "":
                            idx_j = opt_idx
                            break

                with cj1:
                    j_re_inputs[f'Kod_J_{i}'] = st.selectbox(f"Kod J_{i}:", options=opts_j, index=idx_j, key=f"re_kod_j_{staf_index}_{i}")
                with cj2:
                    j_re_inputs[f'Detail_J_{i}'] = st.text_input(f"Butiran Detail J_{i}:", value=raw_dj, key=f"re_det_j_{staf_index}_{i}")

        st.markdown("<br>", unsafe_allow_html=True)
        
        # KAWALAN AKSES (RBAC) - PIN PENGESAHAN
        pin_pengesahan_3 = st.text_input("🔑 Masukkan PIN Pengesahan Pentadbir untuk menyimpan perubahan:", type="password", key="pin_kemaskini_staf")
        btn_save_reassign = st.form_submit_button("💾 Simpan & Kemaskini Penyelarasan Tugas Kakitangan", type="primary", use_container_width=True)

        if btn_save_reassign:
            expected_pin = str(school_info.get('admin_pin', '1234') or '1234').strip()
            if str(pin_pengesahan_3).strip() != expected_pin:
                st.error("🔒 PIN Pengesahan salah! Akses ditolak. Hanya pentadbir yang sah dibenarkan merombak tugas.")
            else:
                df_dict_list = df_staff.to_dict(orient='records')
                
                # Semakan berganda: guna indeks int yang sah, atau cari mengikut padanan Nama
                target_dict = None
                if isinstance(staf_index, int) and 0 <= staf_index < len(df_dict_list):
                    if str(df_dict_list[staf_index].get('Nama', '')).strip() == str(selected_staf_name).strip():
                        target_dict = df_dict_list[staf_index]
                
                if target_dict is None:
                    for item in df_dict_list:
                        if str(item.get('Nama', '')).strip() == str(selected_staf_name).strip():
                            target_dict = item
                            break

                if target_dict is None:
                    st.error("❌ Ralat: Rekod kakitangan tidak dapat dipadankan untuk simpanan.")
                    st.stop()

                # --- 1. KEMASKINI KOD H (HAKIKI) & JAWATAN ---
                kh_val = to_clean_str(h_re_input_kod)
                dh_val = to_clean_str(h_re_input_detail)
                target_dict['Kod_H_1'] = kh_val if kh_val else None
                target_dict['Detail_H_1'] = dh_val if dh_val else None
                
                if kh_val:
                    target_dict['Jawatan'] = kh_val
                    target_dict['Tugas_Hakiki'] = kh_val

                # --- 2. KEMASKINI PDP ---
                total_waktu_calc = 0
                if str(staf_row.get('Kumpulan', 'Guru')).strip() == "Guru":
                    for i in range(1, 16):
                        if i <= max_pdp:
                            s_val = to_clean_str(pdp_re_inputs.get(f'Subjek_{i}'))
                            k_val = to_clean_str(pdp_re_inputs.get(f'Kelas_{i}'))
                            w_val = to_clean_int(pdp_re_inputs.get(f'Waktu_{i}'))
                        else:
                            s_val = to_clean_str(target_dict.get(f'Subjek_{i}'))
                            k_val = to_clean_str(target_dict.get(f'Kelas_{i}'))
                            w_val = to_clean_int(target_dict.get(f'Waktu_{i}'))

                        target_dict[f'Subjek_{i}'] = s_val if s_val else None
                        target_dict[f'Kelas_{i}'] = k_val if k_val else None
                        target_dict[f'Waktu_{i}'] = float(w_val) if (s_val and w_val > 0) else None
                        if s_val and w_val > 0:
                            total_waktu_calc += w_val

                target_dict['JUMLAH_WAKTU_PDP'] = float(total_waktu_calc)

                # --- 3. KEMASKINI PORTFOLIO P ---
                p_codes_collected = []
                for i in range(1, 16):
                    if i <= max_p:
                        kp_val = to_clean_str(p_re_inputs.get(f'Kod_P_{i}'))
                        dp_val = to_clean_str(p_re_inputs.get(f'Detail_P_{i}'))
                    else:
                        kp_val = to_clean_str(target_dict.get(f'Kod_P_{i}'))
                        dp_val = to_clean_str(target_dict.get(f'Detail_P_{i}'))

                    target_dict[f'Kod_P_{i}'] = kp_val if kp_val else None
                    target_dict[f'Detail_P_{i}'] = dp_val if dp_val else None

                    if kp_val:
                        clean_kp = kp_val.split('|')[0].strip().replace('PR', 'P').replace('PM', 'P')
                        p_codes_collected.append(clean_kp)

                # --- 4. KEMASKINI JAWATANKUASA J (DENGAN SOKONGAN AUTO-BINDING) ---
                j_codes_collected = []
                j_details_collected = []
                for i in range(1, 16):
                    if i <= max_j:
                        kj_val = to_clean_str(j_re_inputs.get(f'Kod_J_{i}'))
                        dj_val = to_clean_str(j_re_inputs.get(f'Detail_J_{i}'))
                    else:
                        kj_val = to_clean_str(target_dict.get(f'Kod_J_{i}'))
                        dj_val = to_clean_str(target_dict.get(f'Detail_J_{i}'))

                    if kj_val:
                        clean_kj = kj_val.split('|')[0].strip().replace('JR', 'J').replace('JM', 'J')
                        j_codes_collected.append(clean_kj)
                        j_details_collected.append({'kod': clean_kj, 'raw_kj': kj_val, 'raw_dj': dj_val})

                if callable(inject_auto_jawatankuasa):
                    final_j_codes = inject_auto_jawatankuasa(p_codes_collected, j_codes_collected)
                    for i in range(1, 16):
                        if i <= len(final_j_codes):
                            curr_j = final_j_codes[i - 1]
                            existing_detail = next((item for item in j_details_collected if item['kod'] == curr_j), None)
                            if existing_detail:
                                target_dict[f'Kod_J_{i}'] = existing_detail['raw_kj']
                                target_dict[f'Detail_J_{i}'] = existing_detail['raw_dj'] if existing_detail['raw_dj'] else None
                            else:
                                formatted_code = curr_j.replace('J', prefix_j)
                                j_name = MYSG_JAWATANKUASA_J.get(curr_j, ("", 1.0))[0]
                                target_dict[f'Kod_J_{i}'] = f"{formatted_code} | {j_name}"
                                target_dict[f'Detail_J_{i}'] = "Diserap Secara Automatik"
                        else:
                            target_dict[f'Kod_J_{i}'] = None
                            target_dict[f'Detail_J_{i}'] = None
                else:
                    for i in range(1, 16):
                        if i <= max_j:
                            kj_val = to_clean_str(j_re_inputs.get(f'Kod_J_{i}'))
                            dj_val = to_clean_str(j_re_inputs.get(f'Detail_J_{i}'))
                        else:
                            kj_val = to_clean_str(target_dict.get(f'Kod_J_{i}'))
                            dj_val = to_clean_str(target_dict.get(f'Detail_J_{i}'))

                        target_dict[f'Kod_J_{i}'] = kj_val if kj_val else None
                        target_dict[f'Detail_J_{i}'] = dj_val if dj_val else None

                # --- 5. SIMPAN DAN KIRA SEMULA ---
                try:
                    df_updated_new = pd.DataFrame(df_dict_list)
                    df_recalculated = calculate_workload_df(df_updated_new, jenis_sek)
                    st.session_state['staff_df'] = df_recalculated
                    st.session_state['data_version'] = int(time.time())
                    
                    if 'audit_log' not in st.session_state:
                        st.session_state['audit_log'] = []
                    st.session_state['audit_log'].append({
                        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "action": "KEMASKINI TUGAS",
                        "staff_name": selected_staf_name
                    })

                    st.toast(f"💾 Agihan tugas {selected_staf_name} berjaya dikemaskini!", icon="✅")
                    st.success(f"✅ Agihan tugas bagi **{selected_staf_name}** telah berjaya dikemaskini dan diselaraskan!")
                    time.sleep(1)
                    st.rerun()
                except Exception as e:
                    st.toast("❌ Ralat dikemaskini tugas!", icon="🚨")
                    st.error(f"❌ Ralat semasa mengemaskini agihan tugas: {str(e)}")

    # BUTANG TAMBAH RUANG DINAMIK
    st.markdown("##### ➕ Tambah Ruang Input Tambahan Penyelarasan (Jika Perlu)")
    col_rb1, col_rb2, col_rb3 = st.columns(3)

    with col_rb1:
        if st.session_state['re_pdp_batch'] < 15:
            next_pdp = st.session_state['re_pdp_batch'] + 5
            if st.button(f"➕ Buka Ruang PdP ({next_pdp-4} - {next_pdp})", use_container_width=True, key="btn_re_add_pdp"):
                st.session_state['re_pdp_batch'] = next_pdp
                st.toast(f"📖 Ruang PdP ({next_pdp-4} - {next_pdp}) dibuka!", icon="🔓")
                st.rerun()

    with col_rb2:
        if st.session_state['re_p_batch'] < 15:
            next_p = st.session_state['re_p_batch'] + 5
            if st.button(f"➕ Buka Ruang Kod P ({next_p-4} - {next_p})", use_container_width=True, key="btn_re_add_p"):
                st.session_state['re_p_batch'] = next_p
                st.toast(f"💼 Ruang Kod P ({next_p-4} - {next_p}) dibuka!", icon="🔓")
                st.rerun()

    with col_rb3:
        if st.session_state['re_j_batch'] < 15:
            next_j = st.session_state['re_j_batch'] + 5
            if st.button(f"➕ Buka Ruang Kod J ({next_j-4} - {next_j})", use_container_width=True, key="btn_re_add_j"):
                st.session_state['re_j_batch'] = next_j
                st.toast(f"🏛️ Ruang Kod J ({next_j-4} - {next_j}) dibuka!", icon="🔓")
                st.rerun()
