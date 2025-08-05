# app2_ai_expert.py

import streamlit as st
from openai import OpenAI

# --- CONFIGURATION ---
a4f_api_key = "ddc-a4f-8e7da07911b743719103d82d372727d9"
a4f_base_url = "https://api.a4f.co/v1"

client = OpenAI(
    api_key=a4f_api_key,
    base_url=a4f_base_url,
)

# --- LANGUAGE SUPPORT ---
LANGUAGES = {
    "English": {
        "title": "🌿 AI Plant Disease Expert",
        "description": "Ask about plant diseases, treatments, prevention, and symptoms.",
        "placeholder": "Type your question about plant diseases...",
        "error": "❌ Failed to get a response:",
        "system_prompt": "You are a knowledgeable agricultural expert. Respond clearly and accurately in English about plant diseases, their causes, treatments, and prevention."
    },
    "தமிழ்": {
        "title": "🌿 AI தாவர நோய் நிபுணர்",
        "description": "தாவர நோய்கள், சிகிச்சைகள், தடுப்பு மற்றும் அறிகுறிகள் பற்றி கேளுங்கள்.",
        "placeholder": "தாவர நோய்கள் பற்றிய உங்கள் கேள்வியை உள்ளிடுங்கள்...",
        "error": "❌ பதிலை பெற முடியவில்லை:",
        "system_prompt": "நீங்கள் தாவர நோய்கள் அடையாளம் காணும் மற்றும் பராமரிக்கும் தமிழ் நிபுணராக இருக்கிறீர்கள். எப்போதும் தெளிவாகவும் தமிழில் பதிலளிக்கவும்."
    },
    "हिन्दी": {
        "title": "🌿 एआई पौधों के रोग विशेषज्ञ",
        "description": "पौधों के रोग, उपचार, रोकथाम और लक्षणों के बारे में पूछें।",
        "placeholder": "पौधों के रोगों से संबंधित अपना प्रश्न टाइप करें...",
        "error": "❌ उत्तर प्राप्त करने में विफल:",
        "system_prompt": "आप एक कृषि विशेषज्ञ हैं जो पौधों के रोगों की पहचान और उपचार में निपुण हैं। कृपया हिन्दी में स्पष्ट और सटीक उत्तर दें।"
    }
}

# --- STREAMLIT UI SETUP ---
st.set_page_config(page_title="AI Plant Disease Expert", layout="centered")
language = st.sidebar.selectbox("🌐 Language / மொழி / भाषा", list(LANGUAGES.keys()))
txt = LANGUAGES[language]

st.title(txt["title"])
st.markdown(txt["description"])

# --- INITIALIZE SESSION STATE ---
if "language" not in st.session_state or st.session_state.language != language:
    st.session_state.messages = [{"role": "system", "content": txt["system_prompt"]}]
    st.session_state.language = language
    st.session_state.auto_question_handled = False

# --- AUTO-INJECT QUERY FROM URL ---
query_params = st.query_params
initial_disease_query = query_params.get("disease")

if initial_disease_query and len(st.session_state.messages) == 1 and not st.session_state.auto_question_handled:
    auto_question = f"Tell me more about {initial_disease_query}"
    st.session_state.messages.append({"role": "user", "content": auto_question})
    with st.chat_message("user"):
        st.markdown(auto_question)

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        try:
            response = client.chat.completions.create(
                model="provider-3/llama-3.2-3b",
                messages=st.session_state.messages,
                temperature=0.7,
                max_tokens=600
            )
            reply = response.choices[0].message.content
            response_placeholder.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})
        except Exception as e:
            response_placeholder.error(f"{txt['error']} {e}")

    # ✅ Prevent auto-injection from repeating
    st.session_state.auto_question_handled = True

# --- DISPLAY CHAT HISTORY ---
for msg in st.session_state.messages[1:]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- USER CHAT INPUT ---
user_input = st.chat_input(txt["placeholder"])
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        try:
            response = client.chat.completions.create(
                model="provider-3/llama-3.2-3b",
                messages=st.session_state.messages,
                temperature=0.7,
                max_tokens=600
            )
            reply = response.choices[0].message.content
            response_placeholder.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})
        except Exception as e:
            response_placeholder.error(f"{txt['error']} {e}")
