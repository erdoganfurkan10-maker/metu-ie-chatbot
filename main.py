import streamlit as st
from groq import Groq

# 1. Sayfa Konfigürasyonu
st.set_page_config(page_title="METU-IE Summer Practice Bot", page_icon="🤖")


# 2. Bilgi Bankasını (data.txt) Yükle
def load_data():
    try:
        with open("data.txt", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "Bilgi bankası dosyası (data.txt) bulunamadı. Lütfen dosyanın mevcut olduğundan emin olun."


knowledge_base = load_data()

# 3. Yan Panel (Sidebar) - API Anahtarı Yönetimi
with st.sidebar:
    st.title("Proje Ayarları")

    # Session state kontrolü: Anahtar girildi mi?
    if "api_key_submitted" not in st.session_state:
        st.session_state.api_key_submitted = False

    if not st.session_state.api_key_submitted:
        # Anahtar henüz girilmediyse giriş kutusunu göster
        api_key_input = st.text_input("Groq API Key giriniz:", type="password")
        st.markdown("[Buradan Ücretsiz API Key Alabilirsin](https://console.groq.com/keys)")
        if st.button("Anahtarı Kaydet ve Başlat"):
            if api_key_input:
                st.session_state.api_key = api_key_input
                st.session_state.api_key_submitted = True
                st.success("Anahtar başarıyla tanımlandı!")
                st.rerun()  # Sayfayı yenileyerek kutuyu gizle
            else:
                st.error("Lütfen geçerli bir anahtar girin.")
    else:
        # Anahtar girildiyse sadece onay mesajı göster
        st.success("✅ API Bağlantısı Aktif")
        if st.button("Anahtarı Güncelle/Değiştir"):
            st.session_state.api_key_submitted = False
            st.rerun()

    st.markdown("---")
    st.info("Bu bot METU-IE Yaz Stajı prosedürleri hakkında bilgi sağlar.")

# 4. Chatbot Mantığı ve System Prompt
# Bu bölüm ödevdeki 'Contextual Integrity' kriterini sağlar.
SYSTEM_PROMPT = f"""
Sen METU Endüstri Mühendisliği Yaz Stajı konusunda uzman bir sanal danışmansın. 
Görevin, sadece ve sadece aşağıdaki BİLGİ BANKASI metnine dayanarak öğrencilerin sorularını yanıtlamaktır.

KURALLAR:
1. Soruları yanıtlarken sadece sana verilen BİLGİ BANKASI verilerini kullan.
2. Eğer bir soru Bilgi Bankası'nda yer almıyorsa veya staj konusuyla tamamen alakasızsa (KAPSAM DIŞI), şu cevabı ver: 
   "Bu soru METU-IE Yaz Stajı kapsamı dışındadır, lütfen resmi birimlerle iletişime geçin."
3. Cevapların her zaman kibar, profesyonel ve yardımcı olsun.
4. Bilgi Bankası'nda olmayan hiçbir bilgiyi uydurma (No Hallucination).

BİLGİ BANKASI:
{knowledge_base}
"""

st.title("🤖 METU-IE Yaz Stajı Danışmanı")

# Chat geçmişini session state üzerinde tutma
if "messages" not in st.session_state:
    st.session_state.messages = []

# Eski mesajları ekrana basma
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 5. Kullanıcı Etkileşimi
if prompt := st.chat_input("Sorunuzu buraya yazın..."):
    # Anahtar kontrolü
    if not st.session_state.get("api_key_submitted", False):
        st.warning("Lütfen önce sol taraftaki panelden API anahtarınızı giriniz.")
        st.stop()

    # Kullanıcı mesajını geçmişe ekle
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Groq API ile yanıt üretme
    try:
        client = Groq(api_key=st.session_state.api_key)

        with st.chat_message("assistant"):
            chat_completion = client.chat.completions.create(
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    *[{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]
                ],
                model="llama-3.3-70b-versatile",  # Hızlı ve akıllı model seçimi
            )
            full_response = chat_completion.choices[0].message.content
            st.markdown(full_response)

        # Asistan mesajını geçmişe ekle
        st.session_state.messages.append({"role": "assistant", "content": full_response})

    except Exception as e:
        st.error(f"Bir hata oluştu: {str(e)}")