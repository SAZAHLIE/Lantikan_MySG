"""
========================================================================
MYSG KPM: SISTEM PENGURUSAN & ANALISIS BEBAN KERJA
MODULE: NAVIGATION COMPONENT - MUAT TURUN 1-KLIK TANPA KATA LALUAN MANUAL
========================================================================
"""

import io
import streamlit as st
import pandas as pd
from crypto_vault import encrypt_payload


def go_to_previous_step():
    """Fungsi kembali ke langkah sebelumnya secara selamat."""
    if st.session_state.get('current_step', 1) > 1:
        st.session_state.current_step -= 1


def go_to_next_step():
    """Fungsi maju ke langkah seterusnya secara selamat."""
    if st.session_state.get('current_step', 1) < 3:
        st.session_state.current_step += 1


def build_excel_or_csv_export(df):
    """Menjana fail Excel (.xlsx) atau fallback ke CSV jika enjin Excel tidak dipasang."""
    for eng in ("openpyxl", "xlsxwriter"):
        try:
            buf = io.BytesIO()
            with pd.ExcelWriter(buf, engine=eng) as writer:
                df.to_excel(writer, index=False, sheet_name="Data_Kakitangan_MySG")
            return (
                buf.getvalue(),
                "xlsx",
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        except Exception:
            continue

    csv_bytes = df.to_csv(index=False).encode("utf-8-sig")
    return csv_bytes, "csv", "text/csv"


def render_navigation_bar(current_step=1, total_steps=3):
    """Menjana bar navigasi bawah berserta menu Simpan & Keluar 1-Klik tanpa input kata kunci."""
    st.markdown("<br><hr style='border:none; border-top:1px dashed #cbd5e1; margin: 20px 0;'>", unsafe_allow_html=True)

    col_nav1, col_nav2, col_nav3, col_nav4 = st.columns([1.5, 2, 1.5, 1.5])

    # 1. BUTANG LANGKAH SEBELUMNYA
    with col_nav1:
        if current_step > 1:
            st.button(
                "⬅️ Langkah Sebelumnya",
                type="secondary",
                use_container_width=True,
                key=f"nav_btn_back_step_{current_step}",
                on_click=go_to_previous_step
            )
        else:
            st.button("⬅️ Langkah Sebelumnya", disabled=True, use_container_width=True, key="nav_btn_back_disabled")

    # 2. STATUS HALAMAN
    with col_nav2:
        st.markdown(
            f"""
            <div style="padding-top: 10px; text-align: center; font-size: 13.5px; color: #475569;">
                📌 <b>Status Navigasi:</b> Halaman {current_step} daripada {total_steps}
            </div>
            """,
            unsafe_allow_html=True
        )

    # 3. BUTANG LANGKAH SETERUSNYA
    with col_nav3:
        if current_step < total_steps:
            st.button(
                "Langkah Seterusnya ➡️",
                type="primary",
                use_container_width=True,
                key=f"nav_btn_next_step_{current_step}",
                on_click=go_to_next_step
            )
        else:
            st.button("Selesai (Halaman Akhir) ✅", disabled=True, use_container_width=True, key="nav_btn_next_disabled")

    # 4. BUTANG SIMPAN & KELUAR (TANPA INPUT KATA KUNCI)
    with col_nav4:
        with st.popover("💾 Simpan & Keluar", use_container_width=True):
            st.markdown("### 💾 Simpan Data & Keluar")
            st.caption("Muat turun fail kerja anda secara terus tanpa perlu memasukkan sebarang kata laluan:")

            pilihan_keluar = st.radio(
                "Pilihan Tindakan:",
                [
                    "💾 Simpan Fail kerja (.mysg)",
                    "📊 Eksport Dataset (Excel / CSV)",
                    "🧹 Keluar & Bersihkan Sesi"
                ],
                key=f"popover_pilihan_keluar_{current_step}"
            )

            school_info = st.session_state.get('school_info', {})
            staff_df = st.session_state.get('staff_df', pd.DataFrame())
            kod_sek = str(school_info.get('kod_sekolah', 'SEKOLAH') or 'SEKOLAH').strip().upper()

            if pilihan_keluar == "💾 Simpan Fail kerja (.mysg)":
                try:
                    staff_dict = (
                        staff_df.where(pd.notna(staff_df), None).to_dict(orient='records')
                        if isinstance(staff_df, pd.DataFrame) and not staff_df.empty
                        else []
                    )
                    audit_log = st.session_state.get('audit_log', [])
                    payload = {
                        'school_info': school_info,
                        'staff_df_dict': staff_dict,
                        'audit_log': audit_log
                    }
                    encrypted_bytes = encrypt_payload(payload)
                    file_name = f"Vault_MySG_{kod_sek}.mysg"

                    st.download_button(
                        label=f"📥 Muat Turun Fail ({file_name})",
                        data=encrypted_bytes,
                        file_name=file_name,
                        mime="application/octet-stream",
                        type="primary",
                        use_container_width=True,
                        key=f"btn_direct_download_vault_{current_step}"
                    )

                    st.caption("Selepas muat turun selesai, anda boleh terus bekerja atau klik butang di bawah untuk menutup sesi:")
                    if st.button("🧹 Selesai & Bersihkan Memori Sesi", use_container_width=True, key=f"btn_clear_after_vault_{current_step}"):
                        st.session_state.clear()
                        st.rerun()
                except Exception as e:
                    st.error(f"❌ Ralat menjana fail simpanan: {str(e)}")

            elif pilihan_keluar == "📊 Eksport Dataset (Excel / CSV)":
                if isinstance(staff_df, pd.DataFrame) and not staff_df.empty:
                    data_bytes, ext, mime_type = build_excel_or_csv_export(staff_df)
                    export_name = f"Dataset_Terkini_MySG_{kod_sek}.{ext}"
                    st.download_button(
                        label=f"📥 Muat Turun {export_name}",
                        data=data_bytes,
                        file_name=export_name,
                        mime=mime_type,
                        type="primary",
                        use_container_width=True,
                        key=f"btn_export_dataset_{current_step}"
                    )
                else:
                    st.warning("⚠️ Tiada rekod kakitangan untuk dieksport buat masa ini.")

            else:
                st.warning("Tindakan ini akan mengosongkan memori sesi semasa.")
                if st.button("🔴 Sahkan Keluar & Bersihkan Memori", type="primary", use_container_width=True, key=f"popover_btn_no_save_{current_step}"):
                    st.session_state.clear()
                    st.rerun()
