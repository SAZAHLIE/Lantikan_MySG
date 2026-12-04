"""
========================================================================
SISTEM PENGURUSAN & PENGIRAAN BEBAN KERJA KAKITANGAN SEKOLAH (MYSG KPM)
APP UTAMA - STREAMLIT ENTRY POINT (ZERO-SERVER-STORAGE COMPLIANT)
========================================================================
"""

import streamlit as st
from mysg_core import SYSTEM_NAME

st.set_page_config(
    page_title=SYSTEM_NAME,
    page_icon="🏫",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# -------------------------------------------------------------------
# SUNTIKAN CSS UNTUK NAIK TARAF UI (MESRA PENGGUNA)
# -------------------------------------------------------------------
st.markdown("""
<style>
    /* 1. SKALA FONT ASAS: Besarkan teks biasa untuk mudah dibaca */
    html, body, [class*="css"] {
        font-size: 16px !important;
    }

    /* 2. TAJUK (HEADERS): Lebih jelas dan berhierarki */
    h1 { font-size: 2.2rem !important; font-weight: 700 !important; }
    h2 { font-size: 1.8rem !important; font-weight: 600 !important; }
    h3 { font-size: 1.5rem !important; }

    /* 3. BUTANG TINDAKAN (CTA): Lebih besar, tebal, dan mudah diklik */
    .stButton > button, .stDownloadButton > button {
        min-height: 48px !important;
        font-size: 15.5px !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
    }

    .stButton > button:hover, .stDownloadButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }

    /* 4. RUANG INPUT (Borang/Fail): Ketinggian selesa */
    .stTextInput > div > div > input,
    .stSelectbox > div > div > div,
    .stFileUploader {
        font-size: 15px !important;
    }

    /* 5. RUANG BERNAFAS (Padding) */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
        max-width: 1240px !important;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------------
# SEKATAN KLIK KANAN & PINTASAN PEMBANGUN (MEMBENARKAN SUNTINGAN INPUT)
# -------------------------------------------------------------------
st.components.v1.html("""
    <script>
    (function() {
        var targetDoc = window.parent ? window.parent.document : document;
        var targetWin = window.parent ? window.parent : window;

        if (targetWin.__mysgSecurityBound) return;
        targetWin.__mysgSecurityBound = true;

        function isEditableField(el) {
            if (!el || !el.tagName) return false;
            var tag = el.tagName.toUpperCase();
            return tag === 'INPUT' || tag === 'TEXTAREA' || el.isContentEditable;
        }

        function disableRightClick(e) {
            if (isEditableField(e.target)) return true;
            if (e.stopPropagation) e.stopPropagation();
            if (e.preventDefault) e.preventDefault();
            e.returnValue = false;
            return false;
        }

        targetDoc.addEventListener('contextmenu', disableRightClick, true);

        targetDoc.addEventListener('selectstart', function(e) {
            if (isEditableField(e.target)) return true;
            e.preventDefault();
        }, false);

        targetDoc.addEventListener('dragstart', function(e) {
            if (isEditableField(e.target)) return true;
            e.preventDefault();
        }, false);

        function disableShortcuts(e) {
            var evt = e || targetWin.event;
            var keyCode = evt.keyCode || evt.which;
            var ctrlOrCmd = evt.ctrlKey || evt.metaKey;

            if (keyCode === 123) {
                evt.preventDefault();
                return false;
            }

            if (ctrlOrCmd) {
                if (keyCode === 85 || keyCode === 83) {
                    evt.preventDefault();
                    return false;
                }
                if (evt.shiftKey && (keyCode === 73 || keyCode === 74 || keyCode === 67)) {
                    evt.preventDefault();
                    return false;
                }
                if (evt.altKey && (keyCode === 73 || keyCode === 74)) {
                    evt.preventDefault();
                    return false;
                }
            }
        }

        targetDoc.addEventListener('keydown', disableShortcuts, true);
    })();
    </script>
""", height=0)

from page_1_requirements import render_page_1
from page_2_school_profile import render_page_2
from page_3_main_system import render_page_3
from navigation_component import render_navigation_bar
from footer_component import render_footer


def main():
    if 'current_step' not in st.session_state:
        st.session_state.current_step = 1

    current = st.session_state.current_step

    if current == 1:
        render_page_1()
    elif current == 2:
        render_page_2()
    elif current == 3:
        render_page_3()

    render_navigation_bar(current_step=current, total_steps=3)
    render_footer()


if __name__ == "__main__":
    main()
