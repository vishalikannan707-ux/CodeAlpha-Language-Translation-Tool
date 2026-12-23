
"""Language Translation Tool: CodeAlpha AI Internship, Task 1."""

from io import BytesIO

import requests
import streamlit as st
from gtts import gTTS
from gtts.lang import tts_langs

MAX_CHARS = 500
API_URL = "https://api.mymemory.translated.net/get"


@st.cache_data
def get_languages():
    """Return supported languages."""
    return {
        "arabic": "ar",
        "bengali": "bn",
        "chinese (simplified)": "zh-CN",
        "english": "en",
        "french": "fr",
        "german": "de",
        "greek": "el",
        "gujarati": "gu",
        "hindi": "hi",
        "indonesian": "id",
        "italian": "it",
        "japanese": "ja",
        "kannada": "kn",
        "korean": "ko",
        "malayalam": "ml",
        "marathi": "mr",
        "nepali": "ne",
        "portuguese": "pt",
        "punjabi": "pa",
        "russian": "ru",
        "spanish": "es",
        "swahili": "sw",
        "tamil": "ta",
        "telugu": "te",
        "thai": "th",
        "turkish": "tr",
        "urdu": "ur",
        "vietnamese": "vi"
    }


@st.cache_data(ttl=300)
def translate_text(text, source_code, target_code):
    """Translate text using MyMemory API."""

    params = {
        "q": text,
        "langpair": f"{source_code}|{target_code}"
    }

    try:
        response = requests.get(
            API_URL,
            params=params,
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        if data.get("responseStatus") != 200:
            return None, data.get(
                "responseDetails",
                "Translation service unavailable."
            )

        translated = data.get(
            "responseData", {}
        ).get("translatedText", "")

        if not translated:
            return None, "No translation returned."

        return translated, None

    except requests.Timeout:
        return None, "Translation service timed out."

    except requests.RequestException as error:
        return None, f"Connection error: {error}"

    except (ValueError, KeyError):
        return None, "Invalid response from translation service."


def speak(text, code):
    """Generate MP3 audio."""
    if code not in tts_langs():
        return None

    audio = BytesIO()
    gTTS(text=text, lang=code).write_to_fp(audio)

    return audio.getvalue()


st.set_page_config(
    page_title="Language Translator",
    page_icon="🌐",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Anek+Latin:wght@400;600;800&display=swap');

html, body, .stApp, h1, button, textarea {
    font-family: 'Anek Latin', sans-serif;
}

.block-container {
    max-width: 1050px;
    padding-top: 3.5rem;
}

.hero {
    background: #14325c;
    color: #fff;
    border-radius: 20px;
    padding: 28px 32px;
    margin-bottom: 12px;
    border-bottom: 8px solid #f4a920;
}

.hero h1 {
    color: #fff;
    margin: 0;
    padding: 0;
    font-size: 2.6rem;
    font-weight: 800;
}

.hero p {
    margin: 6px 0 0;
    font-size: 1.15rem;
    color: #ffd98a;
}

.st-key-source, .st-key-output {
    background: rgba(127,127,127,.06);
    border-radius: 18px;
    padding: 20px;
    border-top: 6px solid #14325c;
    box-shadow: 0 6px 20px rgba(20,50,92,.12);
}

.st-key-output {
    border-top-color: #0f8b8d;
}
</style>

<div class="hero">
    <h1>Language Translator</h1>
    <p>Hello &nbsp; வணக்கம் &nbsp; नमस्ते &nbsp;
    Bonjour &nbsp; こんにちは</p>
</div>
""", unsafe_allow_html=True)


languages = get_languages()
names = sorted(languages)

left, right = st.columns(2, gap="large")

with left.container(key="source"):

    source = st.selectbox(
        "From",
        ["auto detect"] + names,
        format_func=str.title
    )

    text = st.text_area(
        "Text to translate",
        max_chars=MAX_CHARS,
        height=220,
        placeholder="Type or paste your text here"
    )

    clicked = st.button(
        "Translate",
        type="primary",
        use_container_width=True
    )


with right.container(key="output"):

    target = st.selectbox(
        "To",
        names,
        index=names.index("tamil"),
        format_func=str.title
    )

    if clicked:

        st.session_state.pop("result", None)

        if not text.strip():
            st.warning("Enter some text to translate.")

        elif source == target:
            st.warning("Choose two different languages.")

        else:
            source_code = (
                "autodetect"
                if source == "auto detect"
                else languages[source]
            )

            target_code = languages[target]

            # MyMemory requires an explicit source language.
            # Detect the source using a lightweight language detector.
            if source_code == "autodetect":
                try:
                    from langdetect import detect
                    source_code = detect(text)
                except Exception:
                    source_code = "en"

            with st.spinner("Translating..."):

                result, error = translate_text(
                    text,
                    source_code,
                    target_code
                )

            if error:
                st.error(error)

            else:
                st.session_state["result"] = (
                    result,
                    target_code
                )

    if "result" in st.session_state:

        result, code = st.session_state["result"]

        st.caption("Translation")

        st.code(
            result,
            language=None,
            wrap_lines=True
        )

        st.download_button(
            "Download translation",
            data=result,
            file_name="translation.txt",
            mime="text/plain",
            use_container_width=True
        )

        if st.button("Listen", use_container_width=True):

            try:
                audio = speak(result, code)

                if audio:
                    st.audio(
                        audio,
                        format="audio/mp3",
                        autoplay=True
                    )
                else:
                    st.info(
                        "Speech isn't available for this language."
                    )

            except Exception as error:
                st.error(f"Couldn't create audio: {error}")

    else:
        st.caption("Your translation will appear here.")
