import os
import re
from dotenv import load_dotenv
import google.generativeai as genai
import PyPDF2

from flask import Flask, render_template, request
from werkzeug.utils import secure_filename

# ======================================================
# LOAD ENV VARIABLES
# ======================================================

load_dotenv()

# ======================================================
# GEMINI CONFIG
# ======================================================

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

genai.configure(api_key=API_KEY)

# ======================================================
# CHECK AVAILABLE MODELS
# ======================================================

print("\nAvailable Gemini Models:\n")

try:
    for m in genai.list_models():
        print(m.name)

except Exception as e:
    print("Error loading models:", e)

# ======================================================
# USE WORKING MODEL
# ======================================================

# CHANGE THIS MODEL NAME IF NEEDED
MODEL_NAME = "gemini-2.5-flash"

model = genai.GenerativeModel(MODEL_NAME)

# ======================================================
# TEST GEMINI
# ======================================================

try:

    response = model.generate_content("Hello")

    print("\nGemini Connected Successfully\n")

    print(response.text)

except Exception as e:

    print("\nGemini Error:\n", e)

# ======================================================
# FLASK APP
# ======================================================

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

ALLOWED_EXTENSIONS = {"pdf", "txt"}

# ======================================================
# SKILLS DATABASE
# ======================================================

SKILL_CATEGORIES = {

    "Programming": [
        "python",
        "java",
        "javascript",
        "html",
        "css",
        "sql"
    ],

    "AI": [
        "machine learning",
        "deep learning",
        "nlp",
        "tensorflow",
        "pytorch",
        "llm",
        "transformers",
        "hugging face"
    ],

    "Frameworks": [
        "flask",
        "django",
        "fastapi",
        "react"
    ],

    "Tools": [
        "git",
        "github",
        "docker",
        "aws",
        "mongodb",
        "mysql"
    ]
}

ALL_SKILLS = []

for category in SKILL_CATEGORIES.values():
    ALL_SKILLS.extend(category)

# ======================================================
# HELPER FUNCTIONS
# ======================================================

def allowed_file(filename):

    return (
        "." in filename and
        filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def normalize(text):

    return text.lower()


def extract_text_from_pdf(path):

    text = ""

    try:

        with open(path, "rb") as file:

            reader = PyPDF2.PdfReader(file)

            for page in reader.pages:

                page_text = page.extract_text()

                if page_text:
                    text += page_text + "\n"

    except Exception as e:

        print("PDF Error:", e)

    return text


def extract_text_from_txt(path):

    try:

        with open(path, "r", encoding="utf-8", errors="ignore") as file:

            return file.read()

    except Exception as e:

        print("TXT Error:", e)

        return ""


def extract_name(text):

    lines = [line.strip() for line in text.split("\n") if line.strip()]

    for line in lines[:5]:

        words = line.split()

        if 2 <= len(words) <= 4:
            return line

    return "Candidate"


def extract_skills(text):

    lower_text = normalize(text)

    found_skills = []

    for skill in ALL_SKILLS:

        pattern = r"\b" + re.escape(skill) + r"\b"

        if re.search(pattern, lower_text):
            found_skills.append(skill)

    return list(dict.fromkeys(found_skills))


def extract_keywords_from_jd(jd):

    lower_jd = normalize(jd)

    found_skills = []

    for skill in ALL_SKILLS:

        pattern = r"\b" + re.escape(skill) + r"\b"

        if re.search(pattern, lower_jd):
            found_skills.append(skill)

    return list(dict.fromkeys(found_skills))


def score_candidate(resume_skills, jd_skills):

    if not jd_skills:
        return 50, [], []

    matched = [
        skill for skill in jd_skills
        if skill in resume_skills
    ]

    missing = [
        skill for skill in jd_skills
        if skill not in resume_skills
    ]

    score = round(
        (len(matched) / len(jd_skills)) * 100
    )

    return score, matched, missing


def get_recommendation(score):

    if score >= 70:
        return "SHORTLIST"

    elif score >= 40:
        return "CONSIDER"

    return "REJECT"

# ======================================================
# GEMINI AI ANALYSIS
# ======================================================

def ai_resume_analysis(resume_text, jd):

    try:

        prompt = f"""
        Analyze this resume according to the job description.

        Give:
        1. Resume Summary
        2. Strengths
        3. Missing Skills
        4. Suggestions
        5. Job Fit Percentage

        Keep the response short and professional.

        JOB DESCRIPTION:
        {jd}

        RESUME:
        {resume_text[:3000]}
        """

        response = model.generate_content(prompt)

        return response.text

    except Exception as e:

        return f"Gemini Error: {str(e)}"

# ======================================================
# ROUTES
# ======================================================

@app.route("/")
def index():

    return render_template("index.html")


@app.route("/screen", methods=["POST"])
def screen():

    jd = request.form.get("job_description", "").strip()

    if not jd:

        return render_template(
            "index.html",
            error="Please enter a job description."
        )

    files = request.files.getlist("resumes")

    if not files or all(file.filename == "" for file in files):

        return render_template(
            "index.html",
            error="Please upload resume files."
        )

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    jd_skills = extract_keywords_from_jd(jd)

    results = []

    for file in files:

        if not allowed_file(file.filename):
            continue

        filename = secure_filename(file.filename)

        path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename
        )

        file.save(path)

        try:

            ext = filename.rsplit(".", 1)[1].lower()

            if ext == "pdf":

                resume_text = extract_text_from_pdf(path)

            else:

                resume_text = extract_text_from_txt(path)

            candidate_name = extract_name(resume_text)

            skills = extract_skills(resume_text)

            score, matched, missing = score_candidate(
                skills,
                jd_skills
            )

            recommendation = get_recommendation(score)

            ai_analysis = ai_resume_analysis(
                resume_text,
                jd
            )

            results.append({

                "name": candidate_name,

                "filename": filename,

                "score": score,

                "matched": matched,

                "missing": missing,

                "skills": skills,

                "recommendation": recommendation,

                "ai_analysis": ai_analysis
            })

        except Exception as e:

            print("Processing Error:", e)

        finally:

            if os.path.exists(path):
                os.remove(path)

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return render_template(

        "results.html",

        results=results,

        total=len(results),

        jd_skills=jd_skills
    )

# ======================================================
# MAIN
# ======================================================

if __name__ == "__main__":

    os.makedirs("uploads", exist_ok=True)

    print("\nStarting ResumeAI App...\n")

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )