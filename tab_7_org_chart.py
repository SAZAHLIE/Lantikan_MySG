"""
========================================================================
MYSG KPM: SISTEM PENGURUSAN & ANALISIS BEBAN KERJA
MODULE: TAB 7 - CARTA ORGANISASI SEKOLAH (AUTO-JANA)
========================================================================
"""

import streamlit as st
import pandas as pd


def clean_val(val):
    if val is None or pd.isna(val):
        return ""
    s = str(val).strip()
    return "" if s.lower() in ["nan", "none", "null", "-", "none | none"] else s


def get_effective_h_code(row):
    """Mendapatkan kod H (contoh: HR01 / HM12) daripada Kod_H_1 atau fallback ke lajur Jawatan."""
    kh = clean_val(row.get('Kod_H_1', ''))
    if kh:
        return kh.split('|')[0].strip().upper()
    jaw = clean_val(row.get('Jawatan', ''))
    if jaw:
         calon = jaw.split('|')[0].strip().upper()
         if calon.startswith(('HR', 'HM')):
             return calon
    return ""


def get_display_jawatan(row, default_label="-"):
    """Memaparkan nama jawatan yang bersih berserta gred jika ada."""
    kh = clean_val(row.get('Kod_H_1', ''))
    jaw = clean_val(row.get('Jawatan', ''))
    label = kh if kh else (jaw if jaw else default_label)
    gred = clean_val(row.get('Gred', ''))
    if gred and f"({gred})" not in label:
        return f"{label} ({gred})"
    return label


def render_tab_7(school_info):
    """Menjana paparan Carta Organisasi Automatik berasaskan kod Jawatan (H) dan Portfolio (P)."""
    st.subheader("🏢 Carta Organisasi Sekolah (Janaan Automatik MySG)")
    st.caption("Carta ini dijana secara automatik berdasarkan Jawatan Hakiki (Kod H) dan Portfolio Tanpa Jawatan (Kod P) yang telah ditetapkan dalam sistem.")

    df_staff = st.session_state.get('staff_df', pd.DataFrame())

    if df_staff is None or df_staff.empty or 'Nama' not in df_staff.columns:
        st.warning("⚠️ Tiada data kakitangan ditemui. Sila muat naik CSV di Tab 1 terlebih dahulu.")
        return

    df_clean = df_staff.copy().reset_index(drop=True)
    df_clean['_Nama_Bersih'] = df_clean['Nama'].apply(clean_val)
    df_clean = df_clean[df_clean['_Nama_Bersih'] != ""].reset_index(drop=True)

    if df_clean.empty:
        st.warning("⚠️ Tiada rekod kakitangan yang sah untuk dipaparkan.")
        return

    df_clean['_Kod_H'] = df_clean.apply(get_effective_h_code, axis=1)

    # --- 1. PUNCAK PIMPINAN: PENGETUA / GURU BESAR (HR01 / HM01) ---
    pgb_mask = (
        df_clean['_Kod_H'].isin(['HR01', 'HM01']) |
        df_clean['Jawatan'].astype(str).str.upper().str.contains('GURU BESAR|PENGETUA', na=False)
    )
    pgb_df = df_clean[pgb_mask]
    assigned_indices = set(pgb_df.index.tolist())

    # --- 2. BARISAN GURU PENOLONG KANAN (HR02-HR07 / HM02-HM11) ---
    gpk_codes = {f"HR{i:02d}" for i in range(2, 8)} | {f"HM{i:02d}" for i in range(2, 12)}
    gpk_mask = (
        (~df_clean.index.isin(assigned_indices)) &
        (
            df_clean['_Kod_H'].isin(gpk_codes) |
            df_clean['Jawatan'].astype(str).str.upper().str.contains('PENOLONG KANAN|GPK', na=False)
        )
    )
    gpk_df = df_clean[gpk_mask]
    assigned_indices.update(gpk_df.index.tolist())

    # --- 3. GKMP / KETUA BIDANG (HM12-HM14) & KETUA PANITIA (P08 / PR08 / PM08) ---
    gkmp_codes = {"HM12", "HM13", "HM14"}
    kp_gkmp_list = []

    for idx, row in df_clean.iterrows():
        if idx in assigned_indices:
            continue

        kod_h = row['_Kod_H']
        peranan_list = []

        # Semak GKMP / Ketua Bidang (Sekolah Menengah)
        if kod_h in gkmp_codes or "GKMP" in clean_val(row.get('Jawatan', '')).upper() or "GURU KANAN MATA PELAJARAN" in clean_val(row.get('Jawatan', '')).upper():
            det_h = clean_val(row.get('Detail_H_1', ''))
            jaw_h = get_display_jawatan(row, "Guru Kanan Mata Pelajaran (GKMP)")
            peranan_list.append(f"{jaw_h}{f' - {det_h}' if det_h else ''}")

        # Semak Ketua Panitia melalui Kod P08 / PR08 / PM08
        for i in range(1, 16):
            raw_kp = clean_val(row.get(f'Kod_P_{i}', ''))
            if raw_kp:
                kod_p_clean = raw_kp.split('|')[0].strip().upper().replace('PR', 'P').replace('PM', 'P')
                if kod_p_clean == "P08":
                    det_p = clean_val(row.get(f'Detail_P_{i}', ''))
                    if det_p and "KETUA PANITIA" not in det_p.upper():
                        peranan_list.append(f"Ketua Panitia ({det_p})")
                    elif det_p:
                        peranan_list.append(det_p)
                    else:
                        peranan_list.append("Ketua Panitia Mata Pelajaran")

        if peranan_list:
            assigned_indices.add(idx)
            kp_gkmp_list.append({
                'Nama': row['_Nama_Bersih'],
                'Jawatan': " | ".join(peranan_list),
                'Kumpulan': clean_val(row.get('Kumpulan', 'Guru'))
            })

    df_kp_gkmp = pd.DataFrame(kp_gkmp_list)

    # --- 4. GURU LANTIKAN KHUSUS (GPM, GURU DATA, BESTARI, GBK, PEMULIHAN) ---
    khusus_codes = {"HR08", "HR09", "HR10", "HR18", "HR22", "HR23", "HM15", "HM16", "HM17", "HM52"}
    khusus_mask = (
        (~df_clean.index.isin(assigned_indices)) &
        (df_clean.get('Kumpulan', 'Guru') == 'Guru') &
        (df_clean['_Kod_H'].isin(khusus_codes))
    )
    khusus_df = df_clean[khusus_mask]
    assigned_indices.update(khusus_df.index.tolist())

    # --- 5. KUMPULAN GURU AKADEMIK / SUBJEK ---
    gab_df = df_clean[
        (~df_clean.index.isin(assigned_indices)) &
        (df_clean.get('Kumpulan', 'Guru') == 'Guru')
    ]
    assigned_indices.update(gab_df.index.tolist())

    # --- 6. ANGGOTA KUMPULAN PELAKSANA (AKP) ---
    akp_df = df_clean[
        (~df_clean.index.isin(assigned_indices)) &
        (df_clean.get('Kumpulan', '') == 'Anggota Kumpulan Pelaksana')
    ]

    # ================= PAPARAN CARTA ORGANISASI =================
    st.markdown("<br>", unsafe_allow_html=True)

    # KOTAK 1: PGB
    with st.container(border=True):
        st.markdown("<h4 style='text-align: center; color: #1e3a8a; margin-bottom: 8px;'>🏛️ PENGURUSAN TERTINGGI SEKOLAH</h4>", unsafe_allow_html=True)
        if not pgb_df.empty:
            for _, pgb_row in pgb_df.iterrows():
                st.markdown(
                    f"<div style='text-align: center; background-color: #eff6ff; padding: 12px; border-radius: 8px; border: 2px solid #2563eb; margin-bottom: 4px;'>"
                    f"<b style='font-size: 16px; color: #0f172a;'>{pgb_row['_Nama_Bersih']}</b><br>"
                    f"<span style='color: #334155; font-size: 13.5px;'>{get_display_jawatan(pgb_row)}</span></div>",
                    unsafe_allow_html=True
                )
        else:
            st.info("📌 Rekod Pengetua / Guru Besar (Kod HR01 / HM01) belum ditetapkan.")

    # KOTAK 2: BARISAN GPK
    st.markdown("<div style='text-align: center; font-size: 22px; color: #94a3b8;'>⬇</div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown("<h5 style='text-align: center; color: #0284c7; margin-bottom: 14px;'>👔 BARISAN GURU PENOLONG KANAN (GPK)</h5>", unsafe_allow_html=True)
        if not gpk_df.empty:
            num_cols = min(len(gpk_df), 4)
            gpk_cols = st.columns(num_cols)
            for i, (_, row) in enumerate(gpk_df.iterrows()):
                with gpk_cols[i % num_cols]:
                    st.markdown(
                        f"<div style='text-align: center; background-color: #f8fafc; padding: 10px; border-radius: 8px; border: 1px solid #bae6fd; margin-bottom: 8px;'>"
                        f"<b style='font-size: 14px; color: #0f172a;'>{row['_Nama_Bersih']}</b><br>"
                        f"<span style='font-size: 12px; color: #475569;'>{get_display_jawatan(row)}</span></div>",
                        unsafe_allow_html=True
                    )
        else:
            st.info("📌 Tiada rekod Guru Penolong Kanan (Kod HR02–HR07 / HM02–HM11) ditemui.")

    # KOTAK 3: GKMP & KETUA PANITIA
    st.markdown("<div style='text-align: center; font-size: 22px; color: #94a3b8;'>⬇</div>", unsafe_allow_html=True)
    with st.expander(f"📂 GURU KANAN MATA PELAJARAN (GKMP) & KETUA PANITIA ({len(df_kp_gkmp)} Orang)", expanded=True):
        if not df_kp_gkmp.empty:
            for _, row in df_kp_gkmp.iterrows():
                st.markdown(f"• **{row['Nama']}** — <span style='color: #475569;'>{row['Jawatan']}</span>", unsafe_allow_html=True)
        else:
            st.info("📌 Tiada rekod Guru Kanan (HM12–HM14) atau Ketua Panitia (Kod PR08 / PM08) ditemui.")

    # KOTAK 4: GURU KHUSUS (JIKA ADA)
    if not khusus_df.empty:
        with st.expander(f"🌟 GURU LANTIKAN KHUSUS — GPM / DATA / BESTARI / GBK / PEMULIHAN ({len(khusus_df)} Orang)", expanded=True):
            for _, row in khusus_df.iterrows():
                st.markdown(f"• **{row['_Nama_Bersih']}** — <span style='color: #475569;'>{get_display_jawatan(row)}</span>", unsafe_allow_html=True)

    # KOTAK 5: GURU AKADEMIK & AKP
    col_gab, col_akp = st.columns(2)
    with col_gab:
        with st.expander(f"🎓 GURU AKADEMIK / SUBJEK ({len(gab_df)} Orang)", expanded=False):
            if not gab_df.empty:
                for _, row in gab_df.iterrows():
                    st.markdown(f"• **{row['_Nama_Bersih']}** <span style='color: #64748b; font-size: 12.5px;'>({get_display_jawatan(row)})</span>", unsafe_allow_html=True)
            else:
                st.write("Tiada rekod.")

    with col_akp:
        with st.expander(f"🏢 ANGGOTA KUMPULAN PELAKSANA ({len(akp_df)} Orang)", expanded=False):
            if not akp_df.empty:
                for _, row in akp_df.iterrows():
                    st.markdown(f"• **{row['_Nama_Bersih']}** <span style='color: #64748b; font-size: 12.5px;'>({get_display_jawatan(row)})</span>", unsafe_allow_html=True)
            else:
                st.write("Tiada rekod.")
