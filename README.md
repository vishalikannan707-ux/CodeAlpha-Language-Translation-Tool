# CodeAlpha_LanguageTranslationTool

Translate text between languages in the browser. CodeAlpha AI Internship, Task 1.

## Features
- Source and target language selection, with auto detect
- Copy button (icon at the top right of the result)
- Text-to-speech for supported languages

## Run
    pip install -r requirements.txt
    streamlit run app.py

## How it works
The app sends your text to Google Translate through the `deep-translator`
library and shows the response. `gTTS` turns the result into speech.
No API key is needed. An internet connection is required.

## Limitations
This uses Google Translate's free web service, not the paid Cloud Translation
API, so heavy use may be rate limited. Input is limited to 5,000 characters.
