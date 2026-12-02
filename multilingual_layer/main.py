from deep_translator import GoogleTranslator
from gtts import gTTS
import speech_recognition as sr
import os
import time

import threading

_last_call = [0.0]
_lock = threading.Lock()
MIN_INTERVAL = 0.4  # seconds between Google requests (about 2.5 per second, below the 5 per second limit)

def _throttle():
    with _lock:
        wait = MIN_INTERVAL - (time.time() - _last_call[0])
        if wait > 0:
            time.sleep(wait)
        _last_call[0] = time.time()

# Language codes: en=English, hi=Hindi, pa=Punjabi
def translate_text(text, target_language="hi", max_retries=5, raise_on_fail=False):
    for attempt in range(1, max_retries + 1):
        try:
            _throttle()
            translated = GoogleTranslator(source="auto", target=target_language).translate(text)
            
            if translated and ("Error 500" in translated or "Server Error" in translated):
                raise Exception("Google Translate ne error page bheja")
            
            return translated
        
        except Exception as e:
            print(f"Attempt {attempt} failed ({target_language}): {e}")
            if attempt < max_retries:
                time.sleep(attempt * 1.5)  # progressively longer wait: 1.5s, 3s, 4.5s, 6s...
            else:
                if raise_on_fail:
                    raise
                return text  # if translation fails, show the original text, not an error message

import os, tempfile, uuid

def text_to_speech(text, language="hi", output_file=None):
    try:
        tts = gTTS(text=text, lang=language)
        output_file = output_file or os.path.join(tempfile.gettempdir(), f"tts_{uuid.uuid4().hex}.mp3"); tts.save(output_file)
        return output_file
    except Exception:
        return None

def speech_to_text(language="en-IN"):
    """Listens from the mic. Does not crash if the mic is disconnected or missing."""
    try:
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            print("Listening... speak now")
            recognizer.adjust_for_ambient_noise(source)
            audio = recognizer.listen(source)

        try:
            text = recognizer.recognize_google(audio, language=language)
            return text
        except sr.UnknownValueError:
            return "Could not understand, please speak again."
        except sr.RequestError:
            return "Please check your internet connection."

    except OSError:
        return "Microphone not connected. Please check your headset/mic and try again."
    except Exception as e:
        return f"There was a problem with the microphone: {str(e)[:100]}"

_google_blocked_until = [0.0]
_LANG_NAMES = {"hi": "Hindi (Devanagari script)", "pa": "Punjabi (Gurmukhi script)"}

def _translate_with_llm(text, target_language):
    """Fallback translation with the LLM (Groq first, Gemini second) when Google Translate is blocked."""
    import sys
    llm_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mock_interview_bot")
    if llm_dir not in sys.path:
        sys.path.insert(0, llm_dir)
    from llm_client import ask_llm
    name = _LANG_NAMES.get(target_language, target_language)
    prompt = (
        "Translate the following text from English into " + name + ". "
        "Keep emojis, numbers, code, and technical terms (AI, SQL, API, PDF) unchanged. "
        "Return ONLY the translation, with no quotes and no explanation.\n\n" + text
    )
    out = ask_llm(prompt, temperature=0.2).strip()
    if len(out) > 6 * len(text) + 40:
        raise ValueError("translation looks wrong")
    return out

def translate_smart(text, target_language):
    """Google Translate first. If Google blocks us, skip it for 5 minutes and use the LLM instead.
    Raises if both fail, so a failed translation is never cached."""
    if not text or target_language == "en":
        return text
    if time.time() >= _google_blocked_until[0]:
        try:
            return translate_text(text, target_language, max_retries=1, raise_on_fail=True)
        except Exception:
            _google_blocked_until[0] = time.time() + 300
    return _translate_with_llm(text, target_language)

def process_text(text, target_language="hi"):
    """
    Takes a text, translates it, and also generates audio.
    Made to be called easily from the Streamlit UI or app.py.
    Returns: (translated_text, audio_file_path)
    """
    translated = translate_text(text, target_language)
    audio_file = text_to_speech(translated, target_language)
    return translated, audio_file

# For testing
if __name__ == "__main__":
    original_text = "What is the difference between supervised and unsupervised learning?"
    
    print("Original (English):")
    print(original_text)
    
    hindi_text = translate_text(original_text, "hi")
    print("\nTranslated (Hindi):")
    print(hindi_text)
    
    punjabi_text = translate_text(original_text, "pa")
    print("\nTranslated (Punjabi):")
    print(punjabi_text)
    
    audio_file = text_to_speech(hindi_text, "hi")
    print(f"\nAudio saved as: {audio_file}")
    print("\n--- Testing Speech-to-Text ---")
    spoken_text = speech_to_text()
    print("Tumne bola:")
    print(spoken_text)


def speech_from_audio(audio_bytes, language="en-IN"):
    """Converts audio recorded in the browser (WAV bytes) to text. Works online, no PyAudio needed."""
    import io
    try:
        recognizer = sr.Recognizer()
        with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
            audio = recognizer.record(source)
        return recognizer.recognize_google(audio, language=language)
    except sr.UnknownValueError:
        return "Could not understand, please speak again."
    except sr.RequestError:
        return "Please check your internet connection."
    except Exception as e:
        return f"There was a problem with the microphone: {str(e)[:100]}"
