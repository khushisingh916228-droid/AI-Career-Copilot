import streamlit as st
import importlib.util
import io
import os
import json
import hashlib
from dotenv import load_dotenv

def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

st.set_page_config(page_title="AI Career Copilot", page_icon="🎯", layout="wide")

# ---------- LOGIN / SIGNUP (Supabase Auth) ----------
# Each browser session keeps its own Supabase client in st.session_state (never shared),
# so one user's login can never be picked up by another user.
import auth_client
import history_store

def _start_session(email, client):
    st.session_state.logged_in = True
    st.session_state.sb_client = client
    st.session_state.user_email = email
    st.session_state.username = email.split("@")[0]

def login_gate():
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False

    if not st.session_state.logged_in:
        st.title("\U0001F3AF AI Career Copilot")
        st.write("Log in or create a new account.")
        if st.session_state.pop("account_deleted", False):
            st.success("Your account and all saved data have been deleted.")

        tab1, tab2 = st.tabs(["\U0001F510 Login", "\U0001F195 Sign Up"])

        with tab1:
            login_email = st.text_input("Email", key="login_email")
            login_pass = st.text_input("Password", type="password", key="login_pass")
            if st.button("Login"):
                if not login_email or not login_pass:
                    st.warning("Please enter both email and password.")
                else:
                    ok, msg, client = auth_client.sign_in(login_email.strip(), login_pass)
                    if ok:
                        _start_session(login_email.strip(), client)
                        st.rerun()
                    else:
                        st.error(msg)

            with st.expander("Forgot password?"):
                st.caption("Enter your email and we will send a 6-digit code. Then enter the code and a new password below.")
                fp_email = st.text_input("Your account email", key="fp_email")
                if st.button("Send reset code", key="fp_send"):
                    if not fp_email.strip():
                        st.warning("Please enter your email.")
                    else:
                        ok, msg = auth_client.send_reset_code(fp_email.strip())
                        if ok:
                            st.success(msg)
                        else:
                            st.error(msg)
                fp_code = st.text_input("6-digit code from the email", key="fp_code")
                fp_pass = st.text_input("New password (8+ characters, letters and digits)", type="password", key="fp_pass")
                fp_pass2 = st.text_input("Confirm new password", type="password", key="fp_pass2")
                if st.button("Reset password", key="fp_reset"):
                    if not (fp_email.strip() and fp_code.strip() and fp_pass):
                        st.warning("Please fill in the email, the code and the new password.")
                    elif fp_pass != fp_pass2:
                        st.error("The two passwords do not match.")
                    else:
                        ok, msg = auth_client.reset_password_with_code(fp_email.strip(), fp_code.strip(), fp_pass)
                        if ok:
                            st.success(msg)
                        else:
                            st.error(msg)
                st.caption("Did not get the email? Check your spam folder, or write to singhvkhu7040@gmail.com and the app owner can set a temporary password for you.")

        with tab2:
            new_email = st.text_input("Email", key="signup_email")
            new_pass = st.text_input("New password (8+ characters, letters and digits)", type="password", key="signup_pass")
            new_pass2 = st.text_input("Confirm password", type="password", key="signup_pass2")
            with st.expander("What we store (short privacy summary)"):
                st.write("We store your email and a hashed password. Your resume and your interview answers are never stored. Results are saved only when you click Save to my history, and only you can see them. You can delete any result, or your whole account, at any time. The full policy is in the Privacy Policy page inside the app.")
            if st.button("Sign Up"):
                if not new_email or not new_pass:
                    st.warning("Please enter both email and password.")
                elif new_pass != new_pass2:
                    st.error("The two passwords do not match.")
                else:
                    ok, msg, client = auth_client.sign_up(new_email.strip(), new_pass)
                    if ok:
                        _start_session(new_email.strip(), client)
                        st.rerun()
                    else:
                        st.error(msg)

        st.stop()

login_gate()

ml_main = load_module("ml_main", os.path.join("multilingual_layer", "main.py"))

TRANSLATIONS = {
    "en": {
        "app_title": "🎯 AI Career Copilot",
        "nav_label": "Choose a module:",
        "home": "🏠 Home",
        "resume": "📄 Resume Analyzer",
        "interview": "🎤 Mock Interview Bot",
        "skillgap": "🧠 Skill Gap",
        "career": "📊 Career Insights",
        "history": "\U0001F4DA My History",
        "account": "\U0001F464 Account",
        "privacy": "\U0001F512 Privacy Policy",
        "admin": "\U0001F4C8 Admin",
        "welcome": "Welcome to AI Career Copilot 🎯",
        "welcome_sub": "Select any module from the sidebar.",
    },
    "hi": {
        "app_title": "🎯 एआई करियर कोपायलट",
        "nav_label": "मॉड्यूल चुनो:",
        "home": "🏠 होम",
        "resume": "📄 रिज़्यूमे एनालाइज़र",
        "interview": "🎤 मॉक इंटरव्यू बॉट",
        "skillgap": "🧠 स्किल गैप",
        "career": "📊 करियर इनसाइट्स",
        "history": "\U0001F4DA \u092e\u0947\u0930\u093e \u0907\u0924\u093f\u0939\u093e\u0938",
        "account": "\U0001F464 \u0916\u093e\u0924\u093e",
        "privacy": "\U0001F512 \u0917\u094b\u092a\u0928\u0940\u092f\u0924\u093e \u0928\u0940\u0924\u093f",
        "admin": "\U0001F4C8 \u090f\u0921\u092e\u093f\u0928",
        "welcome": "एआई करियर कोपायलट में स्वागत है 🎯",
        "welcome_sub": "साइडबार से कोई भी मॉड्यूल चुनो।",
    },
    "pa": {
        "app_title": "🎯 ਏਆਈ ਕਰੀਅਰ ਕੋਪਾਇਲਟ",
        "nav_label": "ਮੋਡਿਊਲ ਚੁਣੋ:",
        "home": "🏠 ਹੋਮ",
        "resume": "📄 ਰੈਜ਼ਿਊਮੇ ਵਿਸ਼ਲੇਸ਼ਕ",
        "interview": "🎤 ਮੌਕ ਇੰਟਰਵਿਊ ਬੋਟ",
        "skillgap": "🧠 ਸਕਿੱਲ ਗੈਪ",
        "career": "📊 ਕਰੀਅਰ ਇਨਸਾਈਟਸ",
        "history": "\U0001F4DA \u0a2e\u0a47\u0a30\u0a3e \u0a07\u0a24\u0a3f\u0a39\u0a3e\u0a38",
        "account": "\U0001F464 \u0a16\u0a3e\u0a24\u0a3e",
        "privacy": "\U0001F512 \u0a17\u0a4b\u0a2a\u0a28\u0a40\u0a2f\u0a24\u0a3e \u0a28\u0a40\u0a24\u0a40",
        "admin": "\U0001F4C8 \u0a10\u0a21\u0a2e\u0a3f\u0a28",
        "welcome": "ਏਆਈ ਕਰੀਅਰ ਕੋਪਾਇਲਟ ਵਿੱਚ ਸੁਆਗਤ ਹੈ 🎯",
        "welcome_sub": "ਸਾਈਡਬਾਰ ਤੋਂ ਕੋਈ ਵੀ ਮੋਡਿਊਲ ਚੁਣੋ।",
    },
}

def t(key):
    lang = st.session_state.get("interface_lang", "en")
    english_text = TRANSLATIONS["en"][key]
    if lang in TRANSLATIONS:
        return TRANSLATIONS[lang][key]
    return tr(english_text, lang)  # other languages use dynamic Google Translate

@st.cache_data(show_spinner=False)
def _tr_cached(text, lang):
    # Raises on failure, so a failed translation is never cached
    return ml_main.translate_smart(text, lang)

import json as _json
try:
    with open("translations.json", "r", encoding="utf-8") as _f:
        STATIC_TR = _json.load(_f)
except Exception:
    STATIC_TR = {}

def tr(text, lang):
    if not text or lang == "en":
        return text
    hit = STATIC_TR.get(lang, {}).get(text)
    if hit:
        return hit
    try:
        return _tr_cached(text, lang)
    except Exception:
        return text

def save_button(kind, title, data, key):
    """Shows a Save to my history button. Saves only when clicked, then shows a check mark."""
    import hashlib as _h
    import json as _j
    lang = st.session_state.get("interface_lang", "en")
    token = kind + ":" + _h.sha1(_j.dumps(data, sort_keys=True, default=str).encode()).hexdigest()
    saved = st.session_state.setdefault("saved_tokens", set())
    if token in saved:
        st.success("\u2705 " + tr("Saved in your history", lang))
        return
    if st.button("\U0001F4BE " + tr("Save to my history", lang), key=key):
        ok, msg = history_store.save_result(st.session_state.get("sb_client"), kind, title, data)
        if ok:
            saved.add(token)
            st.success("\u2705 " + tr("Saved in your history", lang))
        else:
            st.error(tr("Could not save. Please try again.", lang))

def get_interview_avg():
    """Average score across all three interview modes (Personalized + Adaptive + Role-Based)"""
    interview_scores = []
    for item in st.session_state.get("queue_answers", []):
        if item.get("score") is not None:
            interview_scores.append(item["score"])
    for item in st.session_state.get("adaptive_history", []):
        if item.get("score") is not None:
            interview_scores.append(item["score"])
    for score in st.session_state.get("rolebased_scores", []):
        if score is not None:
            interview_scores.append(score)
    return (sum(interview_scores) / len(interview_scores)) if interview_scores else None

def _read_and_delete(path):
    """Reads an audio file and deletes it right away (so temp files do not pile up)"""
    try:
        with open(path, "rb") as f:
            return f.read()
    finally:
        try:
            os.remove(path)
        except OSError:
            pass

def speak_button(text, lang, key):
    """Button that plays the translated text as audio"""
    if st.button("🔊 Listen", key=key):
        try:
            with st.spinner("Generating audio..."):
                audio_file = ml_main.text_to_speech(text, lang)
            audio_bytes = _read_and_delete(audio_file)
            st.audio(audio_bytes, format="audio/mp3")
        except Exception:
            st.warning("Audio is not available for this language yet.")

_RUN_AUDIO = {"played": False}  # resets on every Streamlit rerun, so only one audio autoplays per run

def auto_speak(text, lang, unique_key):
    """
    Speaks automatically like Ira (autoplay), no button click needed.
    Tracks an 'already played' set so the same text/question is not autoplayed again.
    """
    if "auto_played" not in st.session_state:
        st.session_state.auto_played = set()

    if unique_key not in st.session_state.auto_played:
        try:
            audio_file = ml_main.text_to_speech(text, lang)
            if audio_file:
                audio_bytes = _read_and_delete(audio_file)
                _first = not _RUN_AUDIO["played"]
                st.audio(audio_bytes, format="audio/mp3", autoplay=_first)
                _RUN_AUDIO["played"] = True
        except Exception:
            pass
        st.session_state.auto_played.add(unique_key)

def autoplay_once(text, lang):
    """Speaks the text AUTOMATICALLY (no button press), but only once per unique text —
    so reruns do not replay the same audio."""
    if "played_texts" not in st.session_state:
        st.session_state.played_texts = set()

    if text and text not in st.session_state.played_texts:
        try:
            audio_file = ml_main.text_to_speech(text, lang)
            audio_bytes = _read_and_delete(audio_file)
            st.audio(audio_bytes, format="audio/mp3", autoplay=True)
            st.session_state.played_texts.add(text)
        except Exception:
            pass


# Dropdown language -> Google speech recognition language code.
# Bhojpuri has no Google speech code, so it falls back to Hindi.
MIC_LANG = {
    "en": "en-IN", "hi": "hi-IN", "pa": "pa-Guru-IN", "bho": "hi-IN",
    "mr": "mr-IN", "gu": "gu-IN", "bn": "bn-IN", "ta": "ta-IN",
    "te": "te-IN", "kn": "kn-IN", "ml": "ml-IN", "ur": "ur-IN",
}

def log_event(kind, module, detail=""):
    """Writes a short error/usage event for the logged-in user. Never stores answers or resumes and never crashes the app."""
    try:
        client = st.session_state.get("sb_client")
        if client is None:
            return
        client.table("app_events").insert({
            "kind": kind,
            "module": module,
            "detail": str(detail)[:300],
        }).execute()
    except Exception as _e:
        print("log_event failed:", _e)


def mic_text_area(label, key, lang, placeholder=""):
    """Text area where you can type OR record your voice in the browser. A mic error never crashes the app."""
    if key not in st.session_state:
        st.session_state[key] = ""

    with st.expander("\U0001F3A4 Record your answer (optional)"):
        audio = st.audio_input("Record", key=f"{key}_audio", label_visibility="collapsed")
        if audio is not None:
            data = audio.getvalue()
            sig = (len(data), hash(data))
            if st.session_state.get(f"{key}_last_audio") != sig:
                st.session_state[f"{key}_last_audio"] = sig
                try:
                    with st.spinner(tr("Listening... speak now", lang)):
                        spoken = ml_main.speech_from_audio(data, MIC_LANG.get(lang, "en-IN"))
                    error_phrases = ["Could not understand", "your internet connection", "problem with the microphone"]
                    if spoken and not any(p in spoken for p in error_phrases):
                        st.session_state[key] = spoken
                        st.rerun()
                    elif spoken:
                        log_event("error", "mic", spoken)
                        st.warning(spoken)
                except st.errors.StreamlitAPIException:
                    raise
                except Exception:
                    log_event("error", "mic", "mic input raised an exception")
                    st.warning(tr("Couldn't understand the mic input. You can type instead.", lang))

    return st.text_area(label, key=key, placeholder=placeholder)

# ---------- SIDEBAR ----------
st.sidebar.title(t("app_title"))

lang_display = {
    "English": "en",
    "हिंदी (Hindi)": "hi",
    "ਪੰਜਾਬੀ (Punjabi)": "pa",
}
chosen_lang_label = st.sidebar.selectbox("🌐 Language (applies to all modules)", list(lang_display.keys()))
st.session_state.interface_lang = lang_display[chosen_lang_label]
current_lang = st.session_state.interface_lang

st.sidebar.markdown("---")

# If a button requested navigation, apply it BEFORE the widget is created
if "nav_target" in st.session_state:
    st.session_state["current_page"] = st.session_state.pop("nav_target")

page_ids = ["home", "resume", "interview", "skillgap", "career", "history", "account", "privacy"]
if "is_admin" not in st.session_state:
    try:
        st.session_state["is_admin"] = bool(st.session_state["sb_client"].rpc("is_admin").execute().data)
    except Exception:
        st.session_state["is_admin"] = False
if st.session_state["is_admin"]:
    page_ids.append("admin")
page = st.sidebar.radio(t("nav_label"), page_ids, format_func=lambda pid: t(pid), key="current_page")

st.sidebar.markdown("---")
st.sidebar.write(f"👤 {st.session_state.username}")
if st.sidebar.button(f"🚪 {tr('Logout', current_lang)}"):
    auth_client.sign_out(st.session_state.get("sb_client"))
    st.session_state.clear()  # remove all of this user's data so the next user cannot see it
    st.rerun()

# ================= PAGES =================

if page == "home":
    st.title(f"{tr('Welcome', current_lang)}, {st.session_state.username}! 🎯")
    st.write(t("welcome_sub"))

    ci_main = load_module("ci_main", os.path.join("career_insights", "main.py"))
    resume_score = st.session_state.get("resume_score")
    skillgap_pct = st.session_state.get("sg_percentage")
    interview_avg = get_interview_avg()

    overall, label = ci_main.compute_readiness(resume_score, skillgap_pct, interview_avg)

    if overall is not None:
        st.markdown("### " + tr("Your Career Readiness", current_lang))
        st.progress(min(overall / 100, 1.0))
        st.markdown(f"#### {tr(label, current_lang)} — {overall:.1f}%")
    else:
        st.info(tr("You haven't used any module yet — get started with one below!", current_lang))

    st.markdown("---")
    st.markdown("### " + tr("Quick Access", current_lang))

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        if st.button(t("resume"), use_container_width=True):
            st.session_state["nav_target"] = "resume"
            st.rerun()
    with col2:
        if st.button(t("interview"), use_container_width=True):
            st.session_state["nav_target"] = "interview"
            st.rerun()
    with col3:
        if st.button(t("skillgap"), use_container_width=True):
            st.session_state["nav_target"] = "skillgap"
            st.rerun()
    with col4:
        if st.button(t("career"), use_container_width=True):
            st.session_state["nav_target"] = "career"
            st.rerun()

elif page == "resume":
    st.title(tr("🎯 AI Resume Analyzer", current_lang))
    st.write(tr("Upload your resume and paste the job description — get your match score instantly!", current_lang))

    ra_main = load_module("ra_main", os.path.join("resume_analyzer", "main.py"))

    uploaded_file = st.file_uploader(tr("Upload your resume (PDF)", current_lang), type="pdf")
    jd_text = mic_text_area(tr("Paste the Job Description here", current_lang), "jd_text", current_lang)

    if st.button(tr("Analyze", current_lang)):
        if uploaded_file and jd_text:
            # The resume is never saved to disk (it is read in memory), so users cannot overlap
            resume_file = io.BytesIO(uploaded_file.getvalue())

            score, matched, missing, resume_skills = ra_main.analyze_resume(resume_file, jd_text)

            if not resume_skills and score == 0:
                st.error(tr("Couldn't extract text from the resume. The PDF may be a scanned image or corrupted — try a text-based PDF.", current_lang))
            else:
                st.success(tr("✅ Analysis complete!", current_lang))

            st.session_state.user_skills = resume_skills
            st.session_state.matched_skills = matched
            st.session_state.missing_skills = missing
            st.session_state.resume_score = score
        else:
            st.warning(tr("Please upload a resume and paste the job description!", current_lang))

    # Render the result from session_state so it does not disappear when Listen is pressed
    if "resume_score" in st.session_state:
        score = st.session_state.resume_score
        missing = st.session_state.missing_skills
        matched_display = st.session_state.matched_skills

        col_a, col_b = st.columns(2)
        with col_a:
            st.metric(tr("🎯 Overall Match", current_lang), f"{score:.1f}%")
        with col_b:
            ats_score = min(100, score + (10 if len(matched_display) >= 3 else 0))
            st.metric(tr("📊 ATS-Friendly Score", current_lang), f"{ats_score:.0f}%")

        st.progress(score / 100)

        col1, col2 = st.columns(2)

        with col1:
            st.markdown(f"### ✅ {tr('Skills Found', current_lang)}")
            if matched_display:
                for skill in sorted(matched_display):
                    st.markdown(f"- {tr(skill.title(), current_lang)}")
            else:
                st.write(tr("No matches found", current_lang))

        with col2:
            st.markdown(f"### ❌ {tr('Missing Skills', current_lang)}")
            if missing:
                for skill in sorted(missing):
                    st.markdown(f"- {tr(skill.title(), current_lang)}")
            else:
                st.write(tr("All skills matched! 🎉", current_lang))

        st.markdown("---")
        st.markdown(f"### 🤖 {tr('AI Recommendation', current_lang)}")
        recommendation = ra_main.generate_recommendation(score, missing)
        st.info(tr(recommendation, current_lang))

        summary_text = tr(
            f"Match score {score:.1f} percent. Matched skills: {', '.join(matched_display) if matched_display else 'none'}. "
            f"Missing skills: {', '.join(missing) if missing else 'none'}. {recommendation}",
            current_lang
        )
        speak_button(summary_text, current_lang, "speak_resume")

        # Save button: the result is saved only when the user clicks (no resume text or PDF is stored)
        save_key = (round(score, 1), tuple(sorted(matched_display)), tuple(sorted(missing)))
        if st.session_state.get("saved_resume_key") == save_key:
            st.success("\u2705 " + tr("Saved in your history", current_lang))
        elif st.button("\U0001F4BE " + tr("Save to my history", current_lang), key="save_resume_btn"):
            ok, msg = history_store.save_result(
                st.session_state.get("sb_client"),
                "resume",
                f"Resume match {score:.1f}%",
                {
                    "score": round(score, 1),
                    "matched": sorted(matched_display),
                    "missing": sorted(missing),
                    "skills": sorted(st.session_state.get("user_skills", [])),
                    "recommendation": recommendation,
                },
            )
            if ok:
                st.session_state["saved_resume_key"] = save_key
                st.success("\u2705 " + tr("Saved in your history", current_lang))
            else:
                st.error(tr("Could not save. Please try again.", current_lang))

        st.markdown("---")
        col_x, col_y = st.columns(2)
        with col_x:
            if st.button(f"🧠 {tr('Check Skill Gap', current_lang)}", use_container_width=True):
                st.session_state["nav_target"] = "skillgap"
                st.rerun()
        with col_y:
            if st.button(f"📊 {tr('View Career Insights', current_lang)}", use_container_width=True):
                st.session_state["nav_target"] = "career"
                st.rerun()

elif page == "interview":
    st.title(tr("🎤 AI Mock Interview Bot", current_lang))

    load_dotenv(os.path.join("mock_interview_bot", ".env"))
    mib_main = load_module("mib_main", os.path.join("mock_interview_bot", "main.py"))

    # ---- Daily AI limit per user. It is counted in the database, so refresh or logout cannot reset it ----
    AI_DAILY_LIMIT = 40  # keep in sync with daily_limit inside the SQL functions use_ai_call() and ai_calls_left()
    _ai_client = st.session_state.get("sb_client")
    _is_admin = st.session_state.get("is_admin", False)

    if not _is_admin:
        try:
            _left = int(_ai_client.rpc("ai_calls_left").execute().data)
        except Exception as _e:
            print("AI limit check failed:", _e)
            _left = AI_DAILY_LIMIT
        if _left <= 0:
            st.warning(tr("You have used all of today's AI interview calls. Please come back tomorrow.", current_lang))
            st.stop()
        st.caption(f"{tr('AI calls left today', current_lang)}: {_left}")

    _orig_safe_generate = mib_main.safe_generate

    def _limited_safe_generate(prompt):
        if not _is_admin:
            try:
                allowed = bool(_ai_client.rpc("use_ai_call").execute().data)
            except Exception as _e:
                print("AI usage count failed:", _e)
                allowed = True  # if the usage check itself fails, do not block the user
            if not allowed:
                log_event("event", "ai", "daily AI limit reached")
                return "The daily AI limit has been reached. Please come back tomorrow."
        _result = _orig_safe_generate(prompt)
        if isinstance(_result, str) and "\u26a0" in _result[:4]:
            log_event("error", "ai", "AI call failed or all providers busy")
        return _result

    mib_main.safe_generate = _limited_safe_generate

    # ---- Question bank: serve a stored question first (no AI call), fall back to the AI ----
    _orig_skill_q = mib_main.generate_skill_based_question

    def _banked_skill_question(skill, role="", difficulty="medium"):
        try:
            import random as _random
            rows = (
                _ai_client.table("question_bank")
                .select("question")
                .eq("skill", str(skill).strip().lower())
                .eq("level", str(difficulty).strip().lower())
                .execute()
                .data
                or []
            )
            used = {it.get("question") for it in st.session_state.get("queue_answers", [])}
            fresh = [r["question"] for r in rows if r["question"] not in used]
            if fresh:
                print("[bank] served from question bank:", skill, difficulty)
                return _random.choice(fresh)
        except Exception as _e:
            print("Question bank lookup failed:", _e)
        print("[bank] not in bank, asking AI:", skill, difficulty)
        return _orig_skill_q(skill, role, difficulty)

    mib_main.generate_skill_based_question = _banked_skill_question

    interview_mode = st.radio(
        tr("Choose Interview Type:", current_lang),
        [
            tr("🤖 Personalized Interview — Based on your Skill Gap", current_lang),
            tr("🎯 Role-Based Interview — Based on your Target Role", current_lang),
            tr("🧠 AI Adaptive Interview — Difficulty/topic adjusts automatically", current_lang),
        ]
    )

    is_personalized = "Personalized" in interview_mode or "🤖" in interview_mode
    is_adaptive = "Adaptive" in interview_mode or "🧠" in interview_mode

    st.markdown("---")

    # ============ PERSONALIZED MODE (Skill Gap based) ============
    if is_personalized:
        missing = st.session_state.get("sg_missing")

        if not missing:
            st.warning(tr("Check your skills in the 'Skill Gap' module first, so your weak areas can be identified.", current_lang))
        else:
            subject_text = ', '.join(sorted(missing))

            if "interview_queue" not in st.session_state:
                st.session_state.interview_queue = None

            if not st.session_state.interview_queue:
                st.markdown("### 🎓 " + tr("Interview Summary", current_lang))
                st.info(
                    f"**{tr('Mode', current_lang)}:** {tr('Personalized Interview', current_lang)}\n\n"
                    f"**{tr('Subject', current_lang)}:** {subject_text}"
                )
                ira_msg = mib_main.get_ira_greeting("Personalized Interview", subject_text)
                translated_greeting = tr(ira_msg, current_lang)
                st.write("🎙️ " + translated_greeting)
                auto_speak(translated_greeting, current_lang, "greeting_personalized")

            if st.button(tr("Confirm & Start Interview", current_lang)):
                st.session_state.interview_queue = mib_main.build_personalized_queue(missing, total_questions=10)
                st.session_state.queue_index = 0
                st.session_state.queue_answers = []
                st.session_state.p_question = None
                st.session_state.p_feedback = None
                st.rerun()

            if st.session_state.interview_queue:
                idx = st.session_state.queue_index
                total = len(st.session_state.interview_queue)

                if idx < total:
                    current_skill = st.session_state.interview_queue[idx]
                    st.progress((idx) / total)
                    st.caption(f"{tr('Question', current_lang)} {idx + 1} / {total} — {tr('Skill', current_lang)}: {current_skill.title()}")

                    if st.session_state.p_question is None:
                        target_role = st.session_state.get("target_role", "")
                        st.session_state.p_question = mib_main.generate_skill_based_question(current_skill, target_role, mib_main.get_next_difficulty(st.session_state.queue_answers))

                    translated_q = tr(st.session_state.p_question, current_lang)
                    st.subheader(tr("Question:", current_lang))
                    st.write(translated_q)
                    auto_speak(translated_q, current_lang, f"autoq_p_{idx}")
                    speak_button(translated_q, current_lang, f"speak_pq_{idx}")

                    p_answer = mic_text_area(tr("Your Answer", current_lang), f"p_answer_{idx}", current_lang)

                    if st.button(tr("Submit Answer", current_lang), key=f"submit_p_{idx}"):
                        if p_answer:
                            with st.spinner(tr("Evaluating your answer...", current_lang)):
                                target_role = st.session_state.get("target_role", "the role")
                                st.session_state.p_feedback = mib_main.evaluate_answer(st.session_state.p_question, p_answer, target_role)
                        else:
                            st.warning(tr("Please write an answer first!", current_lang))

                    if st.session_state.p_feedback:
                        translated_fb = tr(st.session_state.p_feedback, current_lang)
                        st.subheader("🎙️ " + tr("Ira's Feedback:", current_lang))
                        st.write(translated_fb)
                        speak_button(translated_fb, current_lang, f"speak_pfb_{idx}")

                        if st.button(tr("Next Question ➡️", current_lang), key=f"next_{idx}"):
                            p_score = mib_main.extract_score(st.session_state.p_feedback)
                            st.session_state.queue_answers.append({
                                "skill": current_skill, "question": st.session_state.p_question,
                                "feedback": st.session_state.p_feedback, "score": p_score
                            })
                            st.session_state.queue_index += 1
                            st.session_state.p_question = None
                            st.session_state.p_feedback = None
                            st.rerun()
                else:
                    st.success(tr("🎉 Interview complete! Here's your summary:", current_lang))
                    scores_p = [it["score"] for it in st.session_state.queue_answers if it.get("score") is not None]
                    if scores_p:
                        st.metric(tr("Average Score", current_lang), f"{sum(scores_p) / len(scores_p):.1f} / 10")
                    for i, item in enumerate(st.session_state.queue_answers):
                        score_text = f"{item['score']}/10" if item.get("score") is not None else "-"
                        with st.expander(f"{i + 1}. {item['skill'].title()} ({score_text})"):
                            st.write(tr(item["question"], current_lang))
                            st.write(tr(item["feedback"], current_lang))
                    save_button(
                        "interview",
                        f"Personalized interview {sum(scores_p) / len(scores_p):.1f}/10" if scores_p else "Personalized interview",
                        {
                            "mode": "personalized",
                            "average": round(sum(scores_p) / len(scores_p), 1) if scores_p else None,
                            "items": [
                                {"skill": it["skill"], "question": it["question"], "score": it.get("score"), "feedback": it.get("feedback")}
                                for it in st.session_state.queue_answers
                            ],
                        },
                        "save_personalized_btn",
                    )
                    if st.button(tr("Start a New Interview", current_lang), key="restart_personalized"):
                        st.session_state.interview_queue = None
                        st.rerun()

    # ============ ADAPTIVE MODE (AI adjusts topic/difficulty) ============
    elif is_adaptive:
        role = st.text_input(tr("Job Role", current_lang), placeholder="e.g. Data Analyst", key="adaptive_role")
        num_questions = st.slider(tr("Total Questions", current_lang), 5, 12, 8)

        if "adaptive_history" not in st.session_state:
            st.session_state.adaptive_history = []
            st.session_state.adaptive_question = None
            st.session_state.adaptive_feedback = None
            st.session_state.adaptive_count = 0

        if role and st.session_state.adaptive_count == 0 and not st.session_state.adaptive_question:
            st.markdown("### 🎓 " + tr("Interview Summary", current_lang))
            st.info(
                f"**{tr('Mode', current_lang)}:** {tr('AI Adaptive Interview', current_lang)}\n\n"
                f"**{tr('Subject', current_lang)}:** {role}"
            )
            ira_msg = mib_main.get_ira_greeting("AI Adaptive Interview", role)
            translated_greeting = tr(ira_msg, current_lang)
            st.write("🎙️ " + translated_greeting)
            auto_speak(translated_greeting, current_lang, "greeting_adaptive")

        if st.button(tr("Start Adaptive Interview", current_lang)):
            if role:
                st.session_state.target_role = role
                st.session_state.adaptive_history = []
                st.session_state.adaptive_question = None
                st.session_state.adaptive_feedback = None
                st.session_state.adaptive_count = 0
            else:
                st.warning(tr("Please enter a role first!", current_lang))

        # Interview in progress (while a role is set and count < total)
        if role and st.session_state.adaptive_count < num_questions:
            idx = st.session_state.adaptive_count
            st.progress(idx / num_questions)
            st.caption(f"{tr('Question', current_lang)} {idx + 1} / {num_questions}")

            if st.session_state.adaptive_question is None:
                with st.spinner(tr("Preparing the next question...", current_lang)):
                    st.session_state.adaptive_question = mib_main.generate_adaptive_question(role, st.session_state.adaptive_history)

            translated_q = tr(st.session_state.adaptive_question, current_lang)
            st.subheader(tr("Question:", current_lang))
            st.write(translated_q)
            auto_speak(translated_q, current_lang, f"autoq_a_{idx}")
            speak_button(translated_q, current_lang, f"speak_aq_{idx}")

            a_answer = mic_text_area(tr("Your Answer", current_lang), f"a_answer_{idx}", current_lang)

            if st.button(tr("Submit Answer", current_lang), key=f"submit_a_{idx}"):
                if a_answer:
                    with st.spinner(tr("Evaluating your answer...", current_lang)):
                        st.session_state.adaptive_feedback = mib_main.evaluate_answer(st.session_state.adaptive_question, a_answer, role)
                else:
                    st.warning(tr("Please write an answer first!", current_lang))

            if st.session_state.adaptive_feedback:
                translated_fb = tr(st.session_state.adaptive_feedback, current_lang)
                st.subheader("🎙️ " + tr("Ira's Feedback:", current_lang))
                st.write(translated_fb)
                speak_button(translated_fb, current_lang, f"speak_afb_{idx}")

                score = mib_main.extract_score(st.session_state.adaptive_feedback)

                if st.button(tr("Next Question ➡️", current_lang), key=f"next_a_{idx}"):
                    st.session_state.adaptive_history.append({
                        "question": st.session_state.adaptive_question,
                        "answer": a_answer,
                        "score": score if score is not None else 5
                    })
                    st.session_state.adaptive_count += 1
                    st.session_state.adaptive_question = None
                    st.session_state.adaptive_feedback = None
                    st.rerun()

        elif role and st.session_state.adaptive_count >= num_questions and st.session_state.adaptive_history:
            st.success(tr("🎉 Adaptive interview complete! Here's your summary:", current_lang))
            scores = [h["score"] for h in st.session_state.adaptive_history if h["score"] is not None]
            if scores:
                avg = sum(scores) / len(scores)
                st.metric(tr("Average Score", current_lang), f"{avg:.1f} / 10")
            for i, item in enumerate(st.session_state.adaptive_history):
                st.markdown(f"**{i+1}. {tr(item['question'], current_lang)}**")
                st.write(f"{tr('Score', current_lang)}: {item['score']}/10")
                st.markdown("---")
            save_button(
                "interview",
                f"Adaptive interview: {role} {sum(scores) / len(scores):.1f}/10" if scores else f"Adaptive interview: {role}",
                {
                    "mode": "adaptive",
                    "role": role,
                    "average": round(sum(scores) / len(scores), 1) if scores else None,
                    "items": [
                        {"question": h["question"], "score": h["score"]}
                        for h in st.session_state.adaptive_history
                    ],
                },
                "save_adaptive_btn",
            )

    # ============ ROLE-BASED MODE (10 questions, progress bar, summary) ============
    else:
        RB_TOTAL = 10
        if "rb_active" not in st.session_state:
            st.session_state.rb_active = False
            st.session_state.rb_run = 0

        if not st.session_state.rb_active:
            role = st.text_input(tr("Job Role", current_lang), placeholder="e.g. Machine Learning Engineer", key="rb_role_input")
            difficulty = st.selectbox(tr("Difficulty Level", current_lang), ["Easy", "Medium", "Hard"], key="rb_difficulty_input")

            if role:
                st.markdown("### \U0001F393 " + tr("Interview Summary", current_lang))
                st.info(
                    f"**{tr('Mode', current_lang)}:** {tr('Role-Based Interview', current_lang)}\n\n"
                    f"**{tr('Subject', current_lang)}:** {role} ({difficulty})"
                )
                ira_msg = mib_main.get_ira_greeting("Role-Based Interview", role)
                translated_greeting = tr(ira_msg, current_lang)
                st.write("\U0001F399\ufe0f " + translated_greeting)
                auto_speak(translated_greeting, current_lang, "greeting_rolebased")

            if st.button(tr("Start Interview", current_lang)):
                if role:
                    st.session_state.rb_active = True
                    st.session_state.rb_run += 1
                    st.session_state.rb_role = role
                    st.session_state.rb_difficulty = difficulty
                    st.session_state.rb_index = 0
                    st.session_state.rb_history = []
                    st.session_state.rb_question = None
                    st.session_state.rb_feedback = None
                    st.session_state.target_role = role
                    st.rerun()
                else:
                    st.warning(tr("Please enter a role first!", current_lang))
        else:
            role = st.session_state.rb_role
            difficulty = st.session_state.rb_difficulty
            idx = st.session_state.rb_index
            run = st.session_state.rb_run

            if idx < RB_TOTAL:
                st.progress(idx / RB_TOTAL)
                st.caption(f"{tr('Question', current_lang)} {idx + 1} / {RB_TOTAL} - {role} ({difficulty})")

                if st.session_state.rb_question is None:
                    asked = [h["question"] for h in st.session_state.rb_history]
                    with st.spinner(tr("Preparing the next question...", current_lang)):
                        q = mib_main.generate_interview_question(role, difficulty)
                        for _ in range(2):
                            if q not in asked:
                                break
                            q = mib_main.generate_interview_question(role, difficulty)
                    st.session_state.rb_question = q

                translated_q = tr(st.session_state.rb_question, current_lang)
                st.subheader(tr("Interview Question:", current_lang))
                st.write(translated_q)
                auto_speak(translated_q, current_lang, f"autoq_r_{run}_{idx}")
                speak_button(translated_q, current_lang, f"speak_rq_{run}_{idx}")

                rb_answer = mic_text_area(tr("Your Answer", current_lang), f"rb_answer_{run}_{idx}", current_lang)

                if st.button(tr("Submit Answer", current_lang), key=f"submit_rb_{run}_{idx}"):
                    if rb_answer:
                        with st.spinner(tr("Evaluating your answer...", current_lang)):
                            st.session_state.rb_feedback = mib_main.evaluate_answer(st.session_state.rb_question, rb_answer, role)
                    else:
                        st.warning(tr("Please write an answer first!", current_lang))

                if st.session_state.rb_feedback:
                    translated_fb = tr(st.session_state.rb_feedback, current_lang)
                    st.subheader("\U0001F399\ufe0f " + tr("Ira's Feedback:", current_lang))
                    st.write(translated_fb)
                    speak_button(translated_fb, current_lang, f"speak_rfb_{run}_{idx}")

                    if idx + 1 >= RB_TOTAL:
                        next_label = tr("Finish Interview", current_lang)
                    else:
                        next_label = tr("Next Question \u27a1\ufe0f", current_lang)

                    if st.button(next_label, key=f"next_rb_{run}_{idx}"):
                        rb_score = mib_main.extract_score(st.session_state.rb_feedback)
                        st.session_state.rb_history.append({
                            "question": st.session_state.rb_question,
                            "answer": rb_answer,
                            "feedback": st.session_state.rb_feedback,
                            "score": rb_score,
                        })
                        if rb_score is not None:
                            if "rolebased_scores" not in st.session_state:
                                st.session_state.rolebased_scores = []
                            st.session_state.rolebased_scores.append(rb_score)
                        st.session_state.rb_index += 1
                        st.session_state.rb_question = None
                        st.session_state.rb_feedback = None
                        st.rerun()

                st.markdown("---")
                if st.button(tr("End Interview", current_lang), key=f"end_rb_{run}_{idx}"):
                    st.session_state.rb_active = False
                    st.rerun()
            else:
                st.progress(1.0)
                st.success(tr("Interview complete! Here is your summary:", current_lang))
                scores = [h["score"] for h in st.session_state.rb_history if h["score"] is not None]
                if scores:
                    st.metric(tr("Average Score", current_lang), f"{sum(scores) / len(scores):.1f} / 10")
                for i, item in enumerate(st.session_state.rb_history):
                    st.markdown(f"**{i + 1}. {tr(item['question'], current_lang)}**")
                    score_text = f"{item['score']}/10" if item["score"] is not None else "-"
                    st.write(f"{tr('Score', current_lang)}: {score_text}")
                    st.markdown("---")
                save_button(
                    "interview",
                    f"Role-based interview: {role} {sum(scores) / len(scores):.1f}/10" if scores else f"Role-based interview: {role}",
                    {
                        "mode": "role_based",
                        "role": role,
                        "difficulty": difficulty,
                        "average": round(sum(scores) / len(scores), 1) if scores else None,
                        "items": [
                            {"question": h["question"], "score": h["score"], "feedback": h["feedback"]}
                            for h in st.session_state.rb_history
                        ],
                    },
                    "save_rolebased_btn",
                )
                if st.button(tr("Start a New Interview", current_lang)):
                    st.session_state.rb_active = False
                    st.rerun()

elif page == "skillgap":
    st.title(tr("🧠 Skill Gap Analysis", current_lang))
    st.write(tr("Compare your skills with the target role and see what you still need to learn.", current_lang))

    sg_main = load_module("sg_main", os.path.join("skill_gap", "main.py"))

    if "user_skills" not in st.session_state or not st.session_state.user_skills:
        st.warning(tr("Analyze your resume in 'Resume Analyzer' first, so your skills can be used here.", current_lang))
    else:
        st.info(f"{tr('Skills found from resume:', current_lang)} {len(st.session_state.user_skills)}")

        category = st.selectbox(tr("Choose a category:", current_lang), list(sg_main.ROLE_CATEGORIES.keys()))
        roles_in_category = sg_main.ROLE_CATEGORIES[category] + ["✍️ Enter my own role"]
        selected_option = st.selectbox(tr("Choose target role:", current_lang), roles_in_category)

        if selected_option == "✍️ Enter my own role":
            target_role = st.text_input(tr("Type your target role:", current_lang), placeholder="e.g. DevOps Engineer")
        else:
            target_role = selected_option

        if st.button(tr("Check Skill Gap", current_lang)):
            if not target_role:
                st.warning(tr("Please type or select a role first.", current_lang))
            elif target_role not in sg_main.ROLE_SKILLS:
                st.error(f"'{target_role}' {tr('is not in our database yet.', current_lang)}")
            else:
                matched, missing, percentage = sg_main.get_skill_gap(st.session_state.user_skills, target_role)
                st.session_state.sg_matched = matched
                st.session_state.sg_missing = missing
                st.session_state.sg_percentage = percentage
                st.session_state.target_role = target_role

        if "sg_percentage" in st.session_state:
            matched = st.session_state.sg_matched
            missing = st.session_state.sg_missing
            percentage = st.session_state.sg_percentage

            st.subheader(f"{tr('Match', current_lang)}: {percentage:.1f}%")
            st.progress(percentage / 100)

            st.markdown(f"### ✅ {tr('Skills You Have', current_lang)}")
            if matched:
                for skill in sorted(matched):
                    st.markdown(f"- {tr(skill.title(), current_lang)}")
            else:
                st.write(tr("No matches found", current_lang))

            st.markdown("---")
            st.markdown(f"### 📚 {tr('Missing / Weak Skills (By Priority)', current_lang)}")

            if missing:
                high, medium, low = sg_main.get_priority_skills(missing)

                if high:
                    st.markdown(f"#### 🔴 {tr('High Priority', current_lang)}")
                    for skill in high:
                        rec = sg_main.get_skill_recommendation(skill)
                        with st.expander(f"{skill.title()}"):
                            st.write(f"**{tr('Learn', current_lang)}:** {tr(rec['learn'], current_lang)}")
                            st.write(f"**{tr('Practice', current_lang)}:** {tr(rec['practice'], current_lang)}")

                if medium:
                    st.markdown(f"#### 🟠 {tr('Medium Priority', current_lang)}")
                    for skill in medium:
                        rec = sg_main.get_skill_recommendation(skill)
                        with st.expander(f"{skill.title()}"):
                            st.write(f"**{tr('Learn', current_lang)}:** {tr(rec['learn'], current_lang)}")
                            st.write(f"**{tr('Practice', current_lang)}:** {tr(rec['practice'], current_lang)}")

                if low:
                    st.markdown(f"#### 🟢 {tr('Low Priority', current_lang)}")
                    for skill in low:
                        rec = sg_main.get_skill_recommendation(skill)
                        with st.expander(f"{skill.title()}"):
                            st.write(f"**{tr('Learn', current_lang)}:** {tr(rec['learn'], current_lang)}")
                            st.write(f"**{tr('Practice', current_lang)}:** {tr(rec['practice'], current_lang)}")

                st.markdown("---")
                if st.button(f"🎤 {tr('Practice Weak Skills', current_lang)}", use_container_width=True):
                    st.session_state["nav_target"] = "interview"
                    st.rerun()
            else:
                st.write(tr("You already have all the required skills! 🎉", current_lang))

            summary_text = tr(
                f"Match {percentage:.1f} percent. You have: {', '.join(matched) if matched else 'none'}. "
                f"You need to learn: {', '.join(missing) if missing else 'none'}.",
                current_lang
            )
            speak_button(summary_text, current_lang, "speak_skillgap")

            save_button(
                "skillgap",
                f"Skill gap: {st.session_state.get('target_role', '')} {percentage:.1f}%",
                {
                    "role": st.session_state.get("target_role", ""),
                    "match": round(percentage, 1),
                    "matched": sorted(matched),
                    "missing": sorted(missing),
                },
                "save_skillgap_btn",
            )

elif page == "career":
    st.title(tr("📊 Career Insights", current_lang))
    st.write(tr("A combined summary of all your modules — see how ready you are.", current_lang))

    ci_main = load_module("ci_main", os.path.join("career_insights", "main.py"))

    resume_score = st.session_state.get("resume_score")
    skillgap_pct = st.session_state.get("sg_percentage")
    interview_avg = get_interview_avg()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"### 📄 {tr('Resume Match', current_lang)}")
        if resume_score is not None:
            st.metric(tr("Score", current_lang), f"{resume_score:.1f}%")
        else:
            st.info(tr("You haven't used Resume Analyzer yet.", current_lang))

    with col2:
        st.markdown(f"### 🧠 {tr('Skill Gap Match', current_lang)}")
        if skillgap_pct is not None:
            st.metric(tr("Score", current_lang), f"{skillgap_pct:.1f}%")
        else:
            st.info(tr("You haven't checked Skill Gap yet.", current_lang))

    with col3:
        st.markdown(f"### 🎤 {tr('Interview Average', current_lang)}")
        if interview_avg is not None:
            st.metric(tr("Score", current_lang), f"{interview_avg:.1f} / 10")
        else:
            st.info(tr("You haven't completed any interview yet.", current_lang))

    st.markdown("---")

    overall, label = ci_main.compute_readiness(resume_score, skillgap_pct, interview_avg)

    if overall is not None:
        st.subheader(tr("Overall Career Readiness", current_lang))
        st.progress(min(overall / 100, 1.0))
        st.markdown(f"## {tr(label, current_lang)} — {overall:.1f}%")

        summary_text = tr(f"Your overall career readiness score is {overall:.1f} percent. {label}", current_lang)
        speak_button(summary_text, current_lang, "speak_career")
    else:
        st.warning(tr("Use Resume Analyzer, Skill Gap, or Mock Interview first to see your Career Insights.", current_lang))

elif page == "history":
    st.title("\U0001F4DA " + tr("My History", current_lang))
    st.write(tr("Your saved results. Only you can see them.", current_lang))

    hist_client = st.session_state.get("sb_client")
    rows = history_store.list_results(hist_client)

    hist_labels = {"all": "All", "resume": "Resume", "skillgap": "Skill Gap", "interview": "Interview"}
    hist_choice = st.radio(
        tr("Show:", current_lang),
        list(hist_labels.keys()),
        format_func=lambda k: tr(hist_labels[k], current_lang),
        horizontal=True,
        key="hist_filter",
    )
    shown = [r for r in rows if hist_choice == "all" or r["kind"] == hist_choice]

    if not shown:
        st.info(tr("Nothing saved yet. Use the Save button on a result to keep it here.", current_lang))

    for r in shown:
        d = r.get("data") or {}
        when = str(r.get("created_at", ""))[:16].replace("T", " ") + " UTC"
        with st.expander(f"{r['title']}  ({when})"):
            if r["kind"] == "resume":
                st.write(f"**{tr('Match score', current_lang)}:** {d.get('score')}%")
                st.write(f"**{tr('Skills Found', current_lang)}:** " + (", ".join(d.get("matched", [])) or "-"))
                st.write(f"**{tr('Missing Skills', current_lang)}:** " + (", ".join(d.get("missing", [])) or "-"))
                if d.get("recommendation"):
                    st.info(tr(d["recommendation"], current_lang))
            elif r["kind"] == "skillgap":
                st.write(f"**{tr('Target role', current_lang)}:** {d.get('role', '-')}")
                st.write(f"**{tr('Match', current_lang)}:** {d.get('match')}%")
                st.write(f"**{tr('Skills You Have', current_lang)}:** " + (", ".join(d.get("matched", [])) or "-"))
                st.write(f"**{tr('Missing Skills', current_lang)}:** " + (", ".join(d.get("missing", [])) or "-"))
            elif r["kind"] == "interview":
                avg = d.get("average")
                avg_text = f"{avg} / 10" if avg is not None else "-"
                st.write(f"**{tr('Average Score', current_lang)}:** {avg_text}")
                if d.get("role"):
                    st.write(f"**{tr('Job Role', current_lang)}:** {d['role']}")
                if st.toggle(tr("Show details", current_lang), key=f"det_{r['id']}"):
                    for i, it in enumerate(d.get("items", [])):
                        st.markdown(f"**{i + 1}. {tr(it.get('question', ''), current_lang)}**")
                        sc = it.get("score")
                        st.write(f"{tr('Score', current_lang)}: " + (f"{sc}/10" if sc is not None else "-"))
                        if it.get("feedback"):
                            st.write(tr(it["feedback"], current_lang))
                        st.markdown("---")

            st.markdown("---")
            if st.session_state.get("pending_delete") == r["id"]:
                st.warning(tr("Delete this saved result permanently?", current_lang))
                c_yes, c_no = st.columns(2)
                with c_yes:
                    if st.button(tr("Yes, delete", current_lang), key=f"yes_{r['id']}"):
                        history_store.delete_result(hist_client, r["id"])
                        st.session_state.pop("pending_delete", None)
                        st.session_state.pop("saved_tokens", None)
                        st.session_state.pop("saved_resume_key", None)
                        st.rerun()
                with c_no:
                    if st.button(tr("Cancel", current_lang), key=f"no_{r['id']}"):
                        st.session_state.pop("pending_delete", None)
                        st.rerun()
            elif st.button(tr("Delete", current_lang), key=f"del_{r['id']}"):
                st.session_state["pending_delete"] = r["id"]
                st.rerun()

elif page == "account":
    st.title("\U0001F464 " + tr("Account", current_lang))
    st.write(f"**{tr('Email', current_lang)}:** {st.session_state.get('user_email', '-')}")

    st.markdown("---")
    st.subheader(tr("Delete my account", current_lang))
    st.warning(tr("This permanently deletes your account and every result saved in My History. It cannot be undone.", current_lang))

    del_pass = st.text_input(tr("Enter your password to confirm", current_lang), type="password", key="del_pass")
    del_sure = st.checkbox(tr("I understand this cannot be undone", current_lang), key="del_sure")

    if st.button(tr("Delete my account", current_lang), key="del_account_btn"):
        if not del_pass or not del_sure:
            st.error(tr("Please enter your password and tick the checkbox.", current_lang))
        else:
            ok, msg, _chk = auth_client.sign_in(st.session_state.get("user_email", ""), del_pass)
            if not ok:
                st.error(tr("Incorrect password.", current_lang))
            else:
                try:
                    st.session_state["sb_client"].rpc("delete_my_account").execute()
                except Exception:
                    st.error(tr("Could not delete the account. Please try again.", current_lang))
                else:
                    auth_client.sign_out(st.session_state.get("sb_client"))
                    st.session_state.clear()
                    st.session_state["account_deleted"] = True
                    st.rerun()

elif page == "privacy":
    CONTACT_EMAIL = "singhvkhu7040@gmail.com"
    st.title("\U0001F512 " + tr("Privacy Policy", current_lang))
    st.caption(tr("Last updated: 3 December 2026", current_lang))

    policy = [
        ("About this app", [
            "AI Career Copilot is a student project that helps you check how ready you are for a job.",
        ]),
        ("What we store", [
            "Your email address and password. The password is hashed by our login provider (Supabase), so nobody, including the app owner, can read it.",
            "Short error and usage events, for example that the microphone or an AI call failed, or that the daily AI limit was reached, with your account and the time. They never contain your answers or resume.",
            "Results you choose to save with the Save to my history button: resume match score, matched and missing skills, recommendations, skill gap results, and interview questions with their scores and Ira's feedback. The feedback may quote parts of your answer.",
        ]),
        ("What we do not store", [
            "Your resume file or its text.",
            "The job description you paste.",
            "The answers you type or speak in interviews.",
            "Audio recordings.",
        ]),
        ("Who can see your data", [
            "Only you can see your saved results. The database enforces this with row-level security.",
            "The app owner can see how many accounts exist, their email addresses and the short error and usage events described above, and has technical administrator access to the database for maintenance and support.",
        ]),
        ("Third-party services", [
            "Interview questions, feedback and some translations are generated by Groq and Google Gemini. Your interview answers are sent to them to be evaluated, but this app does not store them.",
            "Translations and the Listen button use Google Translate and Google text-to-speech. The Record your answer option sends your recording to Google speech recognition to turn it into text.",
            "Your resume is analysed inside this app and is not sent to these services.",
            "If you use Forgot password, your email address is used to send you a one-time reset code through our email provider.",
        ]),
        ("Where your data is stored", [
            "Accounts and saved results are stored in Supabase, in the Mumbai (India) region.",
        ]),
        ("Your choices", [
            "Nothing is saved unless you click Save to my history.",
            "You can delete any saved result in My History.",
            "You can delete your account in Account. This permanently deletes your account and all of your saved results.",
        ]),
    ]
    for heading, items in policy:
        st.markdown("### " + tr(heading, current_lang))
        for item in items:
            st.markdown("- " + tr(item, current_lang))

    st.markdown("### " + tr("Contact", current_lang))
    st.write(tr("For questions or data requests, write to:", current_lang) + " " + CONTACT_EMAIL)

elif page == "admin":
    import re as _re
    from datetime import datetime, timezone, timedelta

    if not st.session_state.get("is_admin"):
        st.error("Not allowed.")
        st.stop()

    st.title("\U0001F4C8 Admin")
    st.caption("Counts and account emails only. Passwords, resumes, interview answers and saved results are never shown here.")

    try:
        admin_rows = st.session_state["sb_client"].rpc("admin_user_stats").execute().data or []
    except Exception:
        admin_rows = []
        st.error("Could not load the user list.")

    def _parse_ts(value):
        if not value:
            return None
        try:
            return datetime.fromisoformat(_re.sub(r"\.\d+", "", str(value)).replace("Z", "+00:00"))
        except Exception:
            return None

    now_utc = datetime.now(timezone.utc)
    last_seen = [_parse_ts(r.get("last_sign_in_at")) for r in admin_rows]
    joined = [_parse_ts(r.get("created_at")) for r in admin_rows]
    active_1h = sum(1 for d in last_seen if d and now_utc - d <= timedelta(hours=1))
    active_24h = sum(1 for d in last_seen if d and now_utc - d <= timedelta(hours=24))
    new_7d = sum(1 for d in joined if d and now_utc - d <= timedelta(days=7))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Registered users", len(admin_rows))
    m2.metric("Logged in, last hour", active_1h)
    m3.metric("Logged in, last 24 hours", active_24h)
    m4.metric("New in last 7 days", new_7d)

    MASK = "\u2022" * 8
    table = []
    for r, j, s in zip(admin_rows, joined, last_seen):
        table.append({
            "Email": r.get("email"),
            "Password": MASK,
            "Signed up (UTC)": j.strftime("%Y-%m-%d %H:%M") if j else "-",
            "Last login (UTC)": s.strftime("%Y-%m-%d %H:%M") if s else "-",
        })
    st.dataframe(table, use_container_width=True, hide_index=True)
    st.caption("Passwords are hashed by the login provider, so nobody, including the app owner, can read them. The Password column is only a mask.")
    st.caption("Logged in counts use each user's last password login time. The exact number of people online right now is not available.")
    st.subheader("Reset a user's password")
    st.caption("For a user who forgot the password. Set a temporary password (8+ characters) and ask the user to change it after logging in.")
    rp_email = st.text_input("User email", key="rp_email")
    rp_pass = st.text_input("Temporary password", type="password", key="rp_pass")
    if st.button("Reset password", key="rp_btn"):
        if not rp_email.strip() or len(rp_pass) < 8:
            st.warning("Enter the user email and a temporary password of at least 8 characters.")
        else:
            try:
                done = st.session_state["sb_client"].rpc("admin_reset_password", {"target_email": rp_email.strip(), "new_password": rp_pass}).execute().data
                if done:
                    st.success("Password updated. Tell the user the temporary password and ask them to change it.")
                else:
                    st.error("No account found with that email.")
            except Exception:
                st.error("Could not reset the password.")

    st.subheader("Problems and usage events")
    st.caption("Only short error messages are stored here, never answers or resumes.")
    try:
        _ev = (
            st.session_state["sb_client"].table("app_events")
            .select("user_id,kind,module,detail,created_at")
            .order("created_at", desc=True)
            .limit(300)
            .execute()
            .data
            or []
        )
    except Exception:
        _ev = []
        st.error("Could not load events.")

    _email_by_id = {}
    for r in admin_rows:
        _uid = r.get("id") or r.get("user_id")
        if _uid:
            _email_by_id[str(_uid)] = r.get("email")

    def _who(uid):
        return _email_by_id.get(str(uid)) or ("user " + str(uid)[:8])

    _day_ago = now_utc - timedelta(hours=24)
    _errs = [e for e in _ev if e.get("kind") == "error"]
    _errs_24h = [e for e in _errs if (_parse_ts(e.get("created_at")) or _day_ago) > _day_ago]

    e1, e2, e3 = st.columns(3)
    e1.metric("Errors, last 24 hours", len(_errs_24h))
    e2.metric("Users with errors (24h)", len({e.get("user_id") for e in _errs_24h}))
    e3.metric("Events logged (latest 300)", len(_ev))

    if _errs:
        _per_user = {}
        for e in _errs:
            k = (_who(e.get("user_id")), e.get("module"))
            _per_user[k] = _per_user.get(k, 0) + 1
        st.write("Errors per user and module")
        st.dataframe(
            [{"User": k[0], "Module": k[1], "Errors": v} for k, v in sorted(_per_user.items(), key=lambda x: -x[1])],
            use_container_width=True, hide_index=True,
        )
    else:
        st.success("No errors logged yet.")

    st.write("Latest events")
    _rows = []
    for e in _ev[:50]:
        _t = _parse_ts(e.get("created_at"))
        _rows.append({
            "When (UTC)": _t.strftime("%Y-%m-%d %H:%M") if _t else "-",
            "User": _who(e.get("user_id")),
            "Type": e.get("kind"),
            "Module": e.get("module"),
            "Detail": e.get("detail"),
        })
    st.dataframe(_rows, use_container_width=True, hide_index=True)

    if st.button("Refresh", key="admin_refresh"):
        st.rerun()