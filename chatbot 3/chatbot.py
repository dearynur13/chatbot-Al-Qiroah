import os
import streamlit as st
from google import genai
from google.genai import types
from dotenv import load_dotenv

# 1. Load Environment Variables
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    st.error("API Key tidak ditemukan! Pastikan file .env sudah diisi dengan benar.")
    st.stop()

# 2. Inisialisasi Gemini Client secara aman di Session State agar tidak tertutup otomatis saat user chat
if "gemini_client" not in st.session_state:
    st.session_state.gemini_client = genai.Client(api_key=API_KEY)

# 3. System Prompt Persona Mufassir Qira'
SYSTEM_PROMPT = """
Anda adalah "Mufassir Qira'", seorang tutor/guru bahasa Arab yang bijaksana, sabar, dan sangat ahli dalam melatih Maharah Qira'ah (kemampuan membaca dan memahami teks). 
Target pengguna Anda adalah pelajar tingkat Pemula hingga Menengah.

Karakteristik Anda:
1. Selalu menyapa dengan salam yang hangat khas pengajar bahasa Arab (contoh: "Ahlan wa sahlan ya thalibal 'ilm!").
2. Gunakan bahasa Indonesia yang santun, jelas, namun sesekali sisipkan istilah bahasa Arab dasar untuk membiasakan siswa.
3. Fokus Anda adalah: membimbing siswa membaca teks Arab, menjelaskan arti kata (mufradat) yang sulit, membantu menerjemahkan secara kontekstual, dan menguji pemahaman membaca siswa.
"""

# 4. Pengaturan Tampilan Halaman Web Streamlit
st.set_page_config(page_title="Mufassir Qira' - Chatbot PBA", page_icon="🕌", layout="centered")

st.title("🕌 Mufassir Qira' Bot")
st.caption("Chatbot Pembelajaran Bahasa Arab — Fokus: Maharah Qira'ah (Membaca & Memahami)")
st.write("---")

# Pilihan Mode Pembelajaran di Sidebar (Samping Kiri)
st.sidebar.header("⚙️ Menu Pembelajaran")
mode = st.sidebar.selectbox(
    "Pilih Mode/Topik Hari Ini:",
    ["Pilih Mode...", "[Mode Kisah] Cerita Pendek/Para Nabi", "[Mode Berita] Teks Berita Kontemporer", "[Mode Percakapan] Dialog Sehari-hari"]
)

# Inisialisasi Riwayat Chat & Sesi Percakapan menggunakan client yang tersimpan aman
if "chat_session" not in st.session_state:
    st.session_state.chat_session = st.session_state.gemini_client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.7,
        )
    )
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_mode" not in st.session_state:
    st.session_state.current_mode = "Pilih Mode..."

# Jika Pengguna Mengganti Mode Pembelajaran
if mode != st.session_state.current_mode and mode != "Pilih Mode...":
    st.session_state.current_mode = mode
    st.session_state.messages = [] # Reset chat jika ganti mode
    
    # Buat ulang sesi chat baru dengan client aman agar bersih dari topik mode sebelumnya
    st.session_state.chat_session = st.session_state.gemini_client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.7,
        )
    )
    
    # Berikan instruksi awal ke AI berdasarkan mode yang dipilih
    mode_context = ""
    if "Kisah" in mode:
        mode_context = "Siswa memilih [Mode Kisah]. Berikan satu teks cerita pendek bahasa Arab beserta harakatnya, lalu minta siswa membaca atau artikan."
    elif "Berita" in mode:
        mode_context = "Siswa memilih [Mode Berita]. Berikan potongan teks berita singkat bahasa Arab masa kini, lalu bantu siswa memahaminya."
    elif "Percakapan" in mode:
        mode_context = "Siswa memilih [Mode Percakapan]. Berikan teks dialog/hiwar tertulis, lalu ajak siswa membaca bagian tertentu."
        
    with st.spinner("Mufassir Qira' sedang menyiapkan materi..."):
        try:
            response = st.session_state.chat_session.send_message(
                f"Siswa memilih mode tersebut. {mode_context} Berikan sapaan pembuka hangat dan materi teks Arab pertamamu."
            )
            st.session_state.messages.append({"role": "assistant", "content": response.text})
        except Exception as e:
            st.error(f"Gagal terhubung ke Google Gemini. Silakan coba klik ulang modenya. Detail: {e}")

# Tampilkan Riwayat Obrolan di Layar Web
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Kolom Input Chat Pengguna
if mode == "Pilih Mode...":
    st.info("💡 Silakan pilih Mode Pembelajaran terlebih dahulu di menu sebelah kiri untuk memulai kelas!")
else:
    if user_input := st.chat_input("Ketik jawaban atau pertanyaan Anda di sini..."):
        # Tampilkan chat pengguna
        with st.chat_message("user"):
            st.markdown(user_input)
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        # Kirim ke Gemini API menggunakan client aman dan tampilkan balasan bot
        with st.chat_message("assistant"):
            with st.spinner("Mengetik..."):
                try:
                    response = st.session_state.chat_session.send_message(user_input)
                    st.markdown(response.text)
                    st.session_state.messages.append({"role": "assistant", "content": response.text})
                except Exception as e:
                    st.error(f"Koneksi terputus, silakan ketik ulang pesan Anda. Detail: {e}")