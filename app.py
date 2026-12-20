import os
import streamlit as st
from log_analyzer import (
    extract_suspicious_events_from_file,
    filter_live_line,
)
from ai_client import ask_ai

st.set_page_config(page_title="AI Log Analyzer", layout="wide")
st.title(" AI Destekli Log Analizörü")

LOG_TYPES = ["ssh", "web", "database"]
LOG_LABELS = {
    "ssh": "SSH (auth.log)",
    "web": "Web (access.log)",
    "database": "Database (mysql.log)",
}

tab1, tab2 = st.tabs(["📁 Dosya Analizi", "📡 Canlı Takip"])

# ---------- SEKME 1: DOSYA ANALİZİ ----------
with tab1:
    uploaded = st.file_uploader("Log dosyası yükleyin", type=["log", "txt"])
    log_type_file = st.selectbox(
        "Log tipi",
        options=LOG_TYPES,
        format_func=lambda x: LOG_LABELS[x],
        key="file_type",
    )

    if uploaded and st.button("🔍 AI ile Analiz Et", key="btn_file"):
        with open("temp_upload.log", "wb") as f:
            f.write(uploaded.getbuffer())
        events = extract_suspicious_events_from_file("temp_upload.log", log_type_file)
        st.write(f"Toplam **{len(events)}** şüpheli olay bulundu.")
        if events:
            prompt = f"Aşağıdaki log kayıtlarını analiz et:\n{events[:30]}"
            with st.spinner("AI analiz ediyor..."):
                yanit = ask_ai(prompt, log_type_file)
            st.subheader("AI Analiz Raporu")
            st.markdown(yanit)
        else:
            st.info("Şüpheli olay bulunamadı.")

# ---------- SEKME 2: CANLI TAKİP ----------
with tab2:
    log_path_input = st.text_input(
        "İzlenecek log dosyası yolu",
        value="/tmp/live_auth.log",
        key="live_path_input",
    )
    log_type_live = st.selectbox(
        "Log tipi",
        options=LOG_TYPES,
        format_func=lambda x: LOG_LABELS[x],
        key="live_type_select",
    )

    col1, col2 = st.columns(2)
    with col1:
        start = st.button("▶️ Canlı Takibi Başlat", key="btn_live_start")
    with col2:
        stop = st.button("⏹️ Durdur", key="btn_live_stop")

    # Widget key'lerinden farklı, kendi iç anahtarlarımızı kullanıyoruz
    if start:
        if not os.path.exists(log_path_input):
            st.error(f"Dosya bulunamadı: {log_path_input}. Önce şunu çalıştır: touch {log_path_input}")
        else:
            st.session_state["active"] = True
            st.session_state["active_path"] = log_path_input
            st.session_state["active_type"] = log_type_live
            st.session_state["events"] = []
            st.session_state["live_pos"] = os.path.getsize(log_path_input)
            st.session_state["live_ai"] = None

    if stop:
        st.session_state["active"] = False

    if st.session_state.get("active"):
        st.info(f"📡 `{st.session_state['active_path']}` canlı izleniyor...")

        @st.fragment(run_every=2)
        def live_panel():
            path = st.session_state["active_path"]
            typ = st.session_state["active_type"]
            pos = st.session_state.get("live_pos", 0)

            try:
                with open(path, "r", errors="ignore") as f:
                    f.seek(pos)
                    new_lines = f.readlines()
                    st.session_state["live_pos"] = f.tell()
            except FileNotFoundError:
                st.error(f"Dosya bulunamadı: {path}")
                return

            for line in new_lines:
                ev = filter_live_line(line, typ)
                if ev:
                    st.session_state["events"].append(ev)

            events = st.session_state["events"]
            st.write(f"Toplam **{len(events)}** şüpheli olay yakalandı.")

            if events:
                for ev in events[-5:]:
                    st.code(f"[{ev['type']}] {ev['log']}")

                if st.button("🤖 Bu Olayları AI ile Analiz Et", key="btn_live_ai"):
                    prompt = f"Aşağıdaki canlı log olaylarını analiz et:\n{events[-20:]}"
                    with st.spinner("AI analiz ediyor..."):
                        st.session_state["live_ai"] = ask_ai(prompt, typ)

                if st.session_state.get("live_ai"):
                    st.subheader("AI Analiz Raporu (Canlı)")
                    st.markdown(st.session_state["live_ai"])

        live_panel()
