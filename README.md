# AI Career Copilot

An AI-powered career platform that helps students and freshers check how ready they are for a job. It combines resume analysis, skill gap detection, mock interviews and one combined readiness score. The app interface works in English, Hindi and Punjabi, and each user has a private account.

## Live demo

https://ai-career-copilot-8lfgqhknjmhbyqn5di6ib2.streamlit.app/

The app runs on a free server, so it may take a minute to wake up after a quiet period.

## Modules

| Module | What it does |
|---|---|
| Resume Analyzer | Upload a PDF resume and paste a job description to get a match score, matched and missing skills, and a rule-based recommendation |
| Skill Gap | Compares your resume skills with a target role and lists missing skills by priority (high, medium, low) with learn and practice suggestions |
| Mock Interview Bot | AI interviewer "Ira" with 3 modes: Personalized (based on your skill gap), Role-Based (10 questions for a role) and Adaptive (difficulty follows your answers). Gives feedback and a score for every answer |
| Career Insights | Combines resume score, skill gap match and interview average into one overall career readiness score |
| My History | Results you chose to save, with filters and delete |
| Account and Privacy Policy | Delete your account and all saved data, and read what the app stores |
| Admin (owner only) | User counts and account emails. Never shows passwords, resumes or results |

## Features

- Email and password login with Supabase Auth. Passwords are hashed by Supabase and cannot be read by anyone, including the app owner.
- Private data. Row Level Security in the database lets every user see only their own saved results.
- Nothing is saved automatically. Results are stored only when you click Save to my history.
- The resume file and its text are never stored, and interview answers you type are not stored.
- Interface languages: English, Hindi and Punjabi. Buttons and labels come from a pre-translated file (translations.json). New text is translated at run time.
- Voice: questions are read aloud, and answers can be recorded with the browser microphone (Record your answer) and converted to text. Microphone permission is needed.
- AI provider chain: Groq first, Google Gemini as the fallback. If one fails or hits a limit, the next one answers.
- Per-user daily AI limit (40 calls) counted in the database, so refreshing or logging out cannot reset it.
- Interview questions for skills come from a stored question bank when available, so fewer AI calls are used.
- Admin page with user counts and a Problems view of short error and usage events per user. Answers and resumes are never logged.
- Forgot password: the user gets a one-time 6-digit code by email and sets a new password with it. The admin can also set a temporary password for a user from the Admin page.
- Interview difficulty adapts to your scores, and the score is read from Ira's feedback automatically.

## Architecture

~~~
Browser -> Streamlit app (app.py)
             |-- Supabase: login (Auth) + saved_results table with Row Level Security
             |-- llm_client.py: Groq -> Gemini fallback
             |-- translations.json (pre-translated UI) + run-time translation fallback
             `-- Rule-based modules (resume match, skill gap, readiness score), no AI cost
~~~

## Tech stack

Python, Streamlit, Supabase (Auth and Postgres), Groq API, Google Gemini API, pdfplumber, deep-translator, gTTS, SpeechRecognition.

## Project structure

~~~
AI-Career-Copilot/
|-- app.py                  # Main Streamlit app: login, pages, navigation
|-- auth_client.py          # Supabase sign up, sign in and sign out (one client per user session)
|-- history_store.py        # Save, list and delete saved results
|-- translations.json       # Pre-translated labels (Hindi, Punjabi)
|-- build_translations.py   # Rebuilds translations.json with the LLM
|-- supabase_setup.sql      # Database tables, security policies and functions
|-- requirements.txt
|-- resume_analyzer/        # Resume vs job description matching
|-- skill_gap/              # Role-based skill gap and priorities
|-- mock_interview_bot/     # Interview questions, feedback, scoring, llm_client.py
|-- career_insights/        # Overall readiness score
`-- multilingual_layer/     # Translation, text-to-speech, speech-to-text
~~~

## Setup

**1. Clone the repo**

~~~
git clone https://github.com/khushisingh916228-droid/AI-Career-Copilot.git
cd AI-Career-Copilot
~~~

**2. Create and activate a virtual environment (Python 3.10 or newer)**

~~~
python -m venv venv
venv\Scripts\activate
~~~

**3. Install dependencies**

~~~
pip install -r requirements.txt
~~~

**4. Set up Supabase**

Create a free Supabase project, open its SQL Editor and run the whole file `supabase_setup.sql`. Then, in Authentication, Sign In / Providers, turn off Confirm email while testing.

**5. Create the key files from the examples**

- Copy `.env.example` to `.env` and fill in SUPABASE_URL and SUPABASE_KEY (use the publishable key, never the secret key).
- Copy `mock_interview_bot/.env.example` to `mock_interview_bot/.env` and fill in GROQ_API_KEY and GEMINI_API_KEY.

**6. Run the app**

~~~
streamlit run app.py
~~~

**7. Optional: make yourself the admin**

Run this in the Supabase SQL Editor with your own login email, then log out and log in again. An Admin page appears in the sidebar.

~~~
insert into public.app_admins (email) values ('your-email@example.com');
~~~

## Question bank (optional, admin only)

After running the SQL file, log in as the admin account and run `python build_question_bank.py`. It stores a few interview questions for every skill and level in Supabase. The Personalized interview reads from this bank first and calls the AI only when a question is missing. The script can be stopped and run again, it continues where it stopped.

## Rebuilding the translations

After adding new text that goes through tr("..."), run:

~~~
python build_translations.py
~~~

It translates only the labels that are missing from translations.json.

## Deployment

- Hosted on Streamlit Community Cloud with Python 3.11.
- The secrets SUPABASE_URL, SUPABASE_KEY, GROQ_API_KEY and GEMINI_API_KEY are set in the app settings on Streamlit Cloud and are never committed to the repository.
- Every push to the main branch redeploys the app automatically.

## Known limitations

- Free AI tiers have rate limits, so many users at the same moment can still hit them. Every user except the admin is limited to 40 Mock Interview AI calls per day to protect the shared quota.
- Voice input uses Google speech recognition, so it needs an internet connection and clear speech. Very short or noisy recordings may not be understood, and the user can always type the answer instead.
- Email confirmation is turned off for testing. Turn it on and set up an email service before a public launch.
- Password reset emails are sent through a Gmail account (App Password) and may land in the spam folder. Gmail and Supabase email limits apply, so a real launch needs a proper email service and domain.
- The app is hosted on Streamlit Community Cloud's free tier and has not been load tested. Roughly 5-10 simultaneous users is a realistic limit because the free resources and the AI quota are shared.

## Privacy

See the Privacy Policy page inside the app. In short: the app stores your email, a hashed password and only the results you choose to save, plus short error and usage events (for example that the microphone or an AI call failed), which never contain your answers or resume and are visible only to the admin. You can delete any result, or your whole account, at any time; deleting the account also removes these events.

## Author

Khushi, B.Tech AI and ML, Khalsa College of Engineering and Technology, Amritsar
