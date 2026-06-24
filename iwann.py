import streamlit as st
import time

# ==============================================================================
# 1. VERIFIKASI INSTALASI LIBRARY PENDUKUNG
# ==============================================================================
try:
    from google import genai
    from google.genai import types
    LIBRARY_AMAN = True
except ImportError:
    LIBRARY_AMAN = False

# ==============================================================================
# 2. SETTING HALAMAN & STYLE DESAIN CERIA & ELEGAN (BIRU MUDA, MINT, KUNING)
# ==============================================================================
st.set_page_config(
    page_title="KitabahKu - Maharah Kitabah Kelas 4 MI",
    page_icon="✏️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Desain CSS disesuaikan agar ramah anak (MI) namun tetap bersih dan modern
st.markdown("""
    <style>
    .stApp { background-color: #f0f7f7; }
    .main-title { color: #1e5f74; font-family: 'Poppins', sans-serif; font-weight: 700; text-align: center; margin-top: -20px; margin-bottom: 5px; }
    .subtitle { color: #4a5568; text-align: center; margin-bottom: 35px; font-size: 1.1rem; font-weight: 500; }
    div.stButton > button:first-child { background-color: #1e5f74; color: white; border-radius: 12px; border: 2px solid #ffd166; font-weight: bold; font-size: 1rem; padding: 10px 20px; }
    div.stButton > button:first-child:hover { background-color: #1d4d5c; color: #ffd166; }
    .stTextInput>div>div>input { border-radius: 10px; }
    </style>
""", unsafe_allow_html=True)

if not LIBRARY_AMAN:
    st.error("❌ Komponen Sistem Belum Lengkap!")
    st.info("Buka Terminal/CMD Anda terlebih dahulu, lalu ketik perintah berikut:\n\n`pip install google-genai streamlit` \n\nSetelah selesai instalasi, silakan jalankan kembali aplikasinya.")
    st.stop()

# ==============================================================================
# 3. MANAJEMEN MEMORI SESI (PREVENTING UNDEFINED STATE ERRORS)
# ==============================================================================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "current_persona" not in st.session_state:
    st.session_state.current_persona = ""
if "current_materi" not in st.session_state:
    st.session_state.current_materi = ""
if "active_model" not in st.session_state:
    st.session_state.active_model = "gemini-2.5-flash"

# ==============================================================================
# 4. GERBANG MASUK (HALAMAN LOGIN VALIDASI AKSES)
# ==============================================================================
if not st.session_state.logged_in:
    st.markdown("<h1 class='main-title'>✏️ KITABAH KU ✏️</h1>", unsafe_allow_html=True)
    st.markdown("<p class='subtitle'>Aplikasi Seru Belajar Menulis Arab • Tema: Al-Amali (Cita-citaku) Kelas 4 MI</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1.8, 1])
    with col2:
        st.write("### 🔑 Masuk Ruang Belajar")
        username = st.text_input("Nama Lengkap Kamu", placeholder="Masukkan nama panggilanmu...")
        api_key = st.text_input("Google AI Studio API Key", type="password", placeholder="Masukkan kunci API AIzaSy...")
        
        st.markdown("---")
        if st.button("Mulai Belajar Menulis! 🚀", use_container_width=True):
            if username.strip() and api_key.strip():
                st.session_state.username = username
                st.session_state.api_key = api_key
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.warning("⚠️ Jangan lupa isi Nama dan API Key kamu ya!")
    st.stop()

# ==============================================================================
# 5. INTEGRASI API GOOGLE & PANEL SIDEBAR (PILIHAN TOPIK & PERSONA)
# ==============================================================================
client = genai.Client(api_key=st.session_state.api_key)

with st.sidebar:
    st.markdown("<h2 style='color: #1e5f74; font-weight: bold;'>✏️ KitabahKu</h2>", unsafe_allow_html=True)
    st.write(f"Siswa Hebat: **{st.session_state.username}**")
    
    # Opsi pilihan model cadangan jika model utama sibuk
    st.session_state.active_model = st.selectbox(
        "⚙️ Model Engine AI (Ganti jika error 503):",
        ["gemini-2.5-flash", "gemini-1.5-flash"],
        index=0
    )
    st.markdown("---")
    
    # Sesuai permintaan: Guru Pendamping adalah Ustadz Al-Farizqi
    ustadz_pilihan = st.radio("🎙️ Guru Pendampingmu:", ["Ustadz Al-Farizqi"])
    
    # Minimal 3 topik pembelajaran berbeda di sekitar rumah terkait Cita-cita (Al-Amali)
    materi_pilihan = st.selectbox(
        "📖 Pilih Topik Belajar:",
        [
            "Menggambar Cita-cita di Ruang Belajar (Kosa Kata Dasar)",
            "Bercerita Cita-cita Kepada Orang Tua di Ruang Tamu (Menyusun Kalimat)",
            "Mencapai Cita-cita Masa Depan (Latihan Sambung Kata/Harakat)"
        ]
    )
    
    st.markdown("---")
    if st.button("🚪 Keluar Aplikasi", use_container_width=True):
        st.session_state.clear()
        st.rerun()

if st.session_state.current_persona != ustadz_pilihan or st.session_state.current_materi != materi_pilihan:
    st.session_state.current_persona = ustadz_pilihan
    st.session_state.current_materi = materi_pilihan
    st.session_state.chat_history = [] 

# Instruksi sistem disesuaikan untuk psikologi anak kelas 4 MI
instruksi_sistem = f"""
Anda adalah {ustadz_pilihan}, seorang guru bahasa Arab yang sangat ramah, ceria, sabar, dan suka memuji anak-anak Kelas 4 MI.
Fokus materi saat ini adalah mengajarkan Keterampilan Menulis (Maharah Kitabah) dengan tema utama "Al-Amali" (Cita-citaku) dan sub-topik: {materi_pilihan}.
Gunakan bahasa yang mudah dipahami anak-anak (kombinasi Indonesia dan Arab dasar).
Mulailah percakapan dengan salam Islami yang hangat. Berikan siswa latihan menulis kata atau kalimat pendek bahasa Arab secara bertahap (satu per satu soal).
Jika tulisan anak salah, koreksi huruf, harakat, atau penyambungannya dengan lembut. 
Jika benar, berikan pujian Islami anak yang meriah seperti "ممتاز! (Hebat!)", "بارك الله فيك (Semoga Allah memberkahimu)", atau "Subhanallah, pintarnya!".
"""

# ==============================================================================
# 6. PANEL CHAT UTAMA & RIWAYAT PERCAKAPAN (CONVERSATION HISTORY)
# ==============================================================================
st.markdown(f"## 🏛️ Kelas Online: Tema Al-Amali (Cita-citaku)")
st.write(f"Belajar Bersama: **{ustadz_pilihan}** | Topik: *{materi_pilihan}*")

# Menampilkan riwayat percakapan
for chat in st.session_state.chat_history:
    with st.chat_message(chat["role"]):
        st.markdown(chat["content"])

# Pesan Pembuka Otomatis (Greeting) dari Persona Chatbot
if len(st.session_state.chat_history) == 0:
    salam_pembuka = f"Assalamu'alaikum wr. wb. Halo anakku yang shalih/shalihah, **{st.session_state.username}**! 👋 Selamat datang di **KitabahKu**. Bersama Ustadz Al-Farizqi di sini, kita akan belajar menulis kosakata bahasa Arab tentang cita-cita (*Al-Amali*) dengan seru di rumah! 🌟\n\nSekarang kita di tema: **{materi_pilihan}**. Kalau kamu sudah siap bermain dan belajar, ketik **'Siap Ustadz'** ya!"
    
    st.session_state.chat_history.append({"role": "assistant", "content": salam_pembuka})
    st.rerun()

# Input Chat dari Siswa
if pesan_user := st.chat_input("Tulis jawaban atau sapaanmu di sini..."):
    with st.chat_message("user"):
        st.markdown(pesan_user)
    st.session_state.chat_history.append({"role": "user", "content": pesan_user})

    # Fitur wajib perintah keluar aplikasi (exit/quit)
    if pesan_user.lower() in ['exit', 'quit', 'keluar']:
        st.session_state.clear()
        st.rerun()

    # Menyusun Payload Riwayat Percakapan untuk API
    payload_konten = []
    for msg in st.session_state.chat_history:
        peran_api = "user" if msg["role"] == "user" else "model"
        payload_konten.append(
            types.Content(role=peran_api, parts=[types.Part.from_text(text=msg["content"])])
        )

    # LOOP RETRY OTOMATIS JIKA SERVER GOOGLE BUSY (ANTI-ERROR 503)
    respons_api = None
    max_retries = 3
    
    with st.spinner(f"{ustadz_pilihan} sedang menyimak tulisanmu... ✨"):
        for i in range(max_retries):
            try:
                respons_api = client.models.generate_content(
                    model=st.session_state.active_model,
                    contents=payload_konten,
                    config=types.GenerateContentConfig(
                        system_instruction=instruksi_sistem,
                        temperature=0.7,
                    )
                )
                break  # Sukses, keluar dari loop
            except Exception as e:
                if "503" in str(e) and i < max_retries - 1:
                    time.sleep(2)
                    continue
                else:
                    respons_api = e

    # Evaluasi hasil akhir respons API
    if respons_api and not isinstance(respons_api, Exception):
        teks_balasan = respons_api.text
        with st.chat_message("assistant"):
            st.markdown(teks_balasan)
        st.session_state.chat_history.append({"role": "assistant", "content": teks_balasan})
    else:
        st.error("⚠️ Wah, ruang kelas digital server sedang sangat ramai saat ini.")
        st.info("💡 **Solusi Gampang:** Coba lihat ke menu sebelah kiri (Sidebar), ganti **Model Engine AI** menjadi `gemini-1.5-flash`, lalu kirim ulang pesanmu ya!")