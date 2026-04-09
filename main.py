import streamlit as st
from groq import Groq

# 1. Sayfa Konfigürasyonu
st.set_page_config(page_title="METU-IE Summer Practice Bot", page_icon="🤖")


# 2. Bilgi Bankasını (data.txt) Yükle
def load_data():
    with open("data.txt", "r", encoding="utf-8") as f:
        return f.read()


knowledge_base = load_data()

# 3. Yan Panel
with st.sidebar:
    st.title("Proje Ayarları")
    api_key = st.text_input("Groq API Key giriniz:", type="password")
    st.markdown("[API Key Almak İçin Tıklayın](https://console.groq.com/keys)")
    st.markdown("---")
    st.info("Bu bot METU-IE Yaz Stajı prosedürleri hakkında bilgi verir.")

# 4. Chatbot Mantığı ve System Prompt
SYSTEM_PROMPT = f"""
Sen METU Endüstri Mühendisliği Yaz Stajı konusunda uzman bir sanal danışmansın. 
Görevin, aşağıdaki BİLGİ BANKASI metnine dayanarak öğrencilerin sorularını yanıtlamaktır.

KURALLAR:
1. Sadece aşağıda verilen BİLGİ BANKASI'ndaki verilere dayanarak cevap ver.
2. Eğer bir soru Bilgi Bankası'nda yoksa (KAPSAM DIŞI ise), "Bu soru METU-IE Yaz Stajı kapsamı dışındadır, lütfen resmi birimlerle iletişime geçin." şeklinde cevap ver.
3. Cevapların her zaman kibar, profesyonel ve yardımcı olsun.

BİLGİ BANKASI:
{knowledge_base}
"""

st.title("🤖 METU-IE Yaz Stajı Danışmanı")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Sorunuzu buraya yazın..."):
    if not api_key:
        st.warning("Lütfen yan panelden Groq API anahtarınızı giriniz.")
        st.stop()

    client = Groq(api_key=api_key)
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                *[{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]
            ],
            model="llama-3.3-70b-versatile",  # Çok güçlü ve hızlı bir modeldir
        )
        full_response = chat_completion.choices[0].message.content
        st.markdown(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})