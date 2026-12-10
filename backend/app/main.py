
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from io import BytesIO
from pypdf import PdfReader
import zipfile
import xml.etree.ElementTree as ET
import re
import os
from pathlib import Path
from dotenv import load_dotenv
import httpx


# ==========================================
# LOAD ADZUNA API CREDENTIALS
# ==========================================

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"

load_dotenv(ENV_FILE)

ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY")


# ==========================================
# CREATE CAREERIQ BACKEND
# ==========================================

app = FastAPI(
    title="CareerIQ API",
    description="Engineering Resume Analysis and Job Matching Platform",
    version="1.0.0"
)


# ==========================================
# CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# BASIC ROUTES
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Welcome to CareerIQ Backend!",
        "status": "Running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "CareerIQ"
    }


# ==========================================
# EXTRACT TEXT FROM PDF
# ==========================================

def extract_pdf_text(file_content):

    try:

        pdf_file = BytesIO(file_content)

        reader = PdfReader(pdf_file)

        if reader.is_encrypted:
            raise HTTPException(
                status_code=400,
                detail="Password-protected PDFs are not supported."
            )

        extracted_text = ""

        for page in reader.pages:
            extracted_text += (page.extract_text() or "") + "\n"

        page_count = len(reader.pages)

        return extracted_text.strip(), page_count

    except HTTPException:
        raise

    except Exception:

        raise HTTPException(
            status_code=400,
            detail="Unable to read this PDF. Please upload a valid PDF."
        )


# ==========================================
# EXTRACT TEXT FROM DOCX
# ==========================================

def extract_docx_text(file_content):

    try:

        with zipfile.ZipFile(BytesIO(file_content)) as docx_file:
            xml_content = docx_file.read("word/document.xml")

        root = ET.fromstring(xml_content)

        namespace = {
            "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
        }

        extracted_text = []

        body = root.find("w:body", namespace)

        if body is None:
            raise ValueError("DOCX document body not found.")

        for element in body:

            if element.tag.endswith("}p"):

                paragraph_text = "".join(
                    node.text or ""
                    for node in element.findall(".//w:t", namespace)
                )

                if paragraph_text.strip():
                    extracted_text.append(paragraph_text)

            elif element.tag.endswith("}tbl"):

                for row in element.findall(".//w:tr", namespace):

                    row_text = []

                    for cell in row.findall("w:tc", namespace):

                        cell_text = " ".join(
                            node.text or ""
                            for node in cell.findall(".//w:t", namespace)
                        )

                        row_text.append(cell_text.strip())

                    if any(row_text):
                        extracted_text.append(" | ".join(row_text))

        return "\n".join(extracted_text).strip()

    except Exception:

        raise HTTPException(
            status_code=400,
            detail="Unable to read this DOCX. Please upload a valid DOCX."
        )


# ==========================================
# IDENTIFY RESUME SECTIONS
# ==========================================


def  extract_resume_sections(resume_text):

    section_keywords = {
        "education": ["education", "academic qualification"],
        "skills": ["skills", "technical skills", "key skills"],
        "projects": ["projects", "academic projects", "personal projects"],
        "experience": ["experience", "work experience", "internship"],
        "certifications": ["certifications", "certificates", "courses"],
        "achievements": ["achievements", "awards", "accomplishments"]
    }

    sections = {}

    current_section = None

    for line in resume_text.splitlines():

        cleaned_line = line.strip()

        if not cleaned_line:
            continue

        heading = re.sub(
            r"[^a-z ]",
            "",
            cleaned_line.lower()
        ).strip()

        matched_section = None

        for section, keywords in section_keywords.items():

            if heading in keywords:
                matched_section = section
                break

        if matched_section:

            current_section = matched_section

            sections[current_section] = []

        elif current_section:

            sections[current_section].append(cleaned_line)

    for section in sections:

        sections[section] = "\n".join(sections[section])

    return sections


# ==========================================
# SHARED SKILL DICTIONARY
# ==========================================

SKILL_KEYWORDS = {

    "Java": ["java"],
    "Python": ["python"],
    "JavaScript": ["javascript", "js"],

    "C": ["c"],
    "C++": ["c++", "cpp"],
    "C#": ["c#", "c sharp"],

    "HTML": ["html"],
    "CSS": ["css"],

    "React": ["react", "react.js", "reactjs"],
    "Node.js": ["node.js", "nodejs"],
    "Express.js": ["express.js", "express"],

    "MySQL": ["mysql"],
    "SQL": ["sql"],
    "MongoDB": ["mongodb"],

    "FastAPI": ["fastapi"],
    "Flask": ["flask"],
    "Django": ["django"],

    "Git": ["git"],
    "GitHub": ["github"],

    "NumPy": ["numpy"],
    "Pandas": ["pandas"],
    "Matplotlib": ["matplotlib"],
    "Scikit-learn": ["scikit-learn", "scikit learn", "sklearn"],

    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],

    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure", "microsoft azure"],
    "Google Cloud": ["google cloud", "gcp"],

    "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"],
    "Linux": ["linux"],

    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning"],
    "Data Structures": ["data structures", "data structure"],
    "Algorithms": ["algorithms", "algorithm"],

    "REST API": ["rest api", "restful api", "rest apis"],

    "Natural Language Processing": [
        "natural language processing",
        "nlp"
    ],

    "Computer Vision": ["computer vision"],

    "Generative AI": [
        "generative ai",
        "genai",
        "gen ai"
    ],

    "Large Language Models": [
        "large language models",
        "large language model",
        "llms",
        "llm"
    ],

    "Retrieval-Augmented Generation": [
        "retrieval augmented generation",
        "retrieval-augmented generation",
        "rag"
    ],

    "Statistics": ["statistics", "statistical analysis"],
    "Data Analysis": ["data analysis", "data analytics"],

    "Power BI": ["power bi"],
    "Tableau": ["tableau"],
    "Excel": ["excel", "microsoft excel"]
}


# ==========================================
# SKILL KEYWORD MATCHING
# ==========================================

def _contains_skill_keyword(text, keyword):

    # Prevent C from being detected inside C++ or C#.
    if keyword.lower() == "c":

        pattern = r"(?<!\w)c(?![\w+#])"

    else:

        pattern = r"(?<!\w)" + re.escape(keyword) + r"(?!\w)"

    return re.search(
        pattern,
        text,
        re.IGNORECASE
    ) is not None


# ==========================================
# COMMON SKILL EXTRACTION
# ==========================================

def _extract_skills(text):

    detected_skills = []

    for canonical_skill, keywords in SKILL_KEYWORDS.items():

        if any(
            _contains_skill_keyword(text, keyword)
            for keyword in keywords
        ):

            detected_skills.append(canonical_skill)

    return detected_skills


# ==========================================
# EXTRACT SKILLS FROM RESUME
# ==========================================

def extract_resume_skills(resume_text):

    return _extract_skills(resume_text)


# ==========================================
# ANALYZE RESUME COMPLETENESS
# ==========================================

def analyze_resume_quality(resume_sections):

    required_sections = [
        "education",
        "skills",
        "projects",
        "experience",
        "certifications",
        "achievements"
    ]

    present_sections = []

    missing_sections = []

    for section in required_sections:

        if resume_sections.get(section, "").strip():

            present_sections.append(section)

        else:

            missing_sections.append(section)

    total_sections = len(required_sections)

    completed_sections = len(present_sections)

    completeness_percentage = round(
        (completed_sections / total_sections) * 100
    )

    suggestions = []

    for section in missing_sections:

        suggestions.append(
            f"Consider adding a {section} section to your resume."
        )

    return {
        "completed_sections": present_sections,
        "missing_sections": missing_sections,
        "completeness_percentage": completeness_percentage,
        "suggestions": suggestions
    }


# ==========================================
# EXTRACT SKILLS FROM JOB DESCRIPTION
# ==========================================

def extract_jd_skills(job_description):

    return _extract_skills(job_description)

# ==========================================
# SKILL IMPROVEMENT GUIDANCE
# ==========================================

IMPROVEMENT_GUIDANCE = {

    "Java": {
        "learn": "Java fundamentals, OOP, collections and exception handling.",
        "practice": "Solve basic Java programming and OOP problems.",
        "project": "Build a Student Management System using Java."
    },

    "Python": {
        "learn": "Python syntax, data structures, functions and OOP.",
        "practice": "Solve Python problems involving lists, dictionaries and functions.",
        "project": "Build a Python-based Expense Tracker."
    },

    "JavaScript": {
        "learn": "Variables, functions, arrays, objects, DOM and asynchronous JavaScript.",
        "practice": "Create interactive features using JavaScript.",
        "project": "Build a To-Do List application."
    },

    "React": {
        "learn": "Components, props, state, hooks and React routing.",
        "practice": "Create reusable components and manage application state.",
        "project": "Build a React-based Job Application Tracker."
    },

    "SQL": {
        "learn": "SELECT, JOIN, GROUP BY, subqueries and database operations.",
        "practice": "Solve SQL queries using sample databases.",
        "project": "Build a Student Database Management System."
    },

    "MySQL": {
        "learn": "Tables, relationships, joins, constraints and database design.",
        "practice": "Create tables and perform CRUD operations.",
        "project": "Build a College Management Database."
    },

    "MongoDB": {
        "learn": "Documents, collections, CRUD operations and aggregation.",
        "practice": "Create collections and perform database queries.",
        "project": "Build a Student Record Management Application."
    },

    "Machine Learning": {
        "learn": "Supervised learning, unsupervised learning and model evaluation.",
        "practice": "Train and evaluate a basic ML model using sample data.",
        "project": "Build a Student Performance Prediction System."
    },

    "Deep Learning": {
        "learn": "Neural networks, activation functions, loss functions and training.",
        "practice": "Train a simple neural network on a sample dataset.",
        "project": "Build a handwritten digit recognition system."
    },

    "TensorFlow": {
        "learn": "Tensors, Keras, model creation and model training.",
        "practice": "Train a basic classification model using TensorFlow.",
        "project": "Build an image classification application."
    },

    "Pandas": {
        "learn": "DataFrames, data cleaning, filtering and data manipulation.",
        "practice": "Clean and analyse a CSV dataset.",
        "project": "Build a Student Performance Data Analysis project."
    },

    "NumPy": {
        "learn": "Arrays, indexing, broadcasting and mathematical operations.",
        "practice": "Perform calculations and transformations on NumPy arrays.",
        "project": "Build a small numerical data analysis project."
    },

    "Scikit-learn": {
        "learn": "Preprocessing, model training, prediction and evaluation.",
        "practice": "Train and test a classification model.",
        "project": "Build a House Price Prediction model."
    },

    "Data Structures": {
        "learn": "Arrays, linked lists, stacks, queues, trees and hash maps.",
        "practice": "Solve beginner-level data structure problems.",
        "project": "Build a Contact Management System."
    },

    "Algorithms": {
        "learn": "Searching, sorting, recursion and problem-solving techniques.",
        "practice": "Solve searching and sorting problems.",
        "project": "Build a Visual Sorting Algorithm Demonstration."
    },

    "REST API": {
        "learn": "HTTP methods, status codes, endpoints and JSON.",
        "practice": "Create and test API endpoints.",
        "project": "Build a REST API for a Student Management System."
    },

    "Git": {
        "learn": "Repositories, commits, branches and merging.",
        "practice": "Track changes in a small coding project.",
        "project": "Manage a project using Git branches and commits."
    }
}


def generate_improvement_plan(missing_skills):

    improvement_plan = []

    for skill in missing_skills:

        guidance = IMPROVEMENT_GUIDANCE.get(
            skill,
            {
                "learn": f"Understand the fundamentals and important concepts of {skill}.",
                "practice": f"Complete beginner-level exercises using {skill}.",
                "project": f"Build a small practical project using {skill}."
            }
        )

        improvement_plan.append({
            "skill": skill,
            "what_to_learn": guidance["learn"],
            "practice": guidance["practice"],
            "project_idea": guidance["project"]
        })

    return improvement_plan


def compare_resume_with_jd(resume_skills, job_description):

    resume_skill_set = set()

    for skill in resume_skills:
        canonical_matches = _extract_skills(str(skill))

        if canonical_matches:
            resume_skill_set.update(canonical_matches)
        else:
            resume_skill_set.add(str(skill).strip())

    requirements = classify_jd_requirements(job_description)

    category_weights = {
        "mandatory": 3,
        "preferred": 2,
        "optional": 1,
        "responsibilities": 1
    }

    skill_weights = {}

    for category, weight in category_weights.items():

        section_text = "\n".join(
            requirements.get(category, [])
        )

        detected_skills = _extract_skills(section_text)

        for skill in detected_skills:
            skill_weights[skill] = max(
                skill_weights.get(skill, 0),
                weight
            )

    if not skill_weights:
        for skill in _extract_skills(job_description):
            skill_weights[skill] = 1

    jd_skill_set = set(skill_weights.keys())

    matched_skills = sorted(
        resume_skill_set.intersection(jd_skill_set)
    )

    missing_skills = sorted(
        jd_skill_set.difference(resume_skill_set)
    )

    total_weight = sum(skill_weights.values())

    matched_weight = sum(
        skill_weights[skill]
        for skill in matched_skills
    )

    if total_weight > 0:
        match_percentage = round(
            (matched_weight / total_weight) * 100,
            2
        )
    else:
        match_percentage = 0

    category_scores = {}

    for category, weight in category_weights.items():

        category_skills = [
            skill
            for skill, skill_weight in skill_weights.items()
            if skill_weight == weight
        ]

        category_scores[category] = {
            "total_skills": len(category_skills),
            "matched_skills": sum(
                1 for skill in category_skills
                if skill in resume_skill_set
            ),
            "weight": weight
        }

    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "total_resume_skills": len(resume_skill_set),
        "total_job_skills": len(jd_skill_set),
        "matched_skills_count": len(matched_skills),
        "missing_skills_count": len(missing_skills),
        "match_percentage": match_percentage,
        "matched_weight": matched_weight,
        "total_weight": total_weight,
        "category_scores": category_scores
    }

# ==========================================
# CLASSIFY JOB DESCRIPTION REQUIREMENTS
# ==========================================


def classify_jd_requirements(job_description):

    requirements = {
        "mandatory": [],
        "preferred": [],
        "optional": [],
        "responsibilities": [],
        "qualifications": [],
        "experience": [],
        "benefits": []
    }

    # Remove Markdown formatting symbols.
    clean_text = re.sub(
        r'(\*\*|__|[*_`])',
        '',
        job_description
    )

    heading_map = {
        "mandatory requirements": "mandatory",
        "required qualifications": "mandatory",
        "required skills": "mandatory",
        "required technical skills": "mandatory",
        "technical requirements": "mandatory",
        "requirements": "mandatory",

        "preferred skills": "preferred",
        "preferred requirements": "preferred",
        "preferred qualifications": "preferred",

        "optional skills": "optional",
        "optional requirements": "optional",

        "responsibilities": "responsibilities",
        "key responsibilities": "responsibilities",
        "job responsibilities": "responsibilities",
        "duties": "responsibilities",

        "educational qualifications": "qualifications",
        "academic qualifications": "qualifications",
        "qualifications": "qualifications",
        "education": "qualifications",

        "experience": "experience",
        "work experience": "experience",
        "professional experience": "experience",
        "experience required": "experience",

        "benefits / what we offer": "benefits",
        "what we offer": "benefits",
        "benefits": "benefits",
        "perks and benefits": "benefits",
        "compensation and benefits": "benefits"
    }

    # Detect only standalone heading lines.
    heading_pattern = (
        r"^[ \t]*(?:#{1,6}\s*)?(?:[-•]\s*)?("
        + "|".join(
            re.escape(heading)
            for heading in sorted(
                heading_map,
                key=len,
                reverse=True
            )
        )
        + r")\s*:?[ \t]*$"
    )

    heading_matches = list(
        re.finditer(
            heading_pattern,
            clean_text,
            re.IGNORECASE | re.MULTILINE
        )
    )

    # Extract content between consecutive headings.
    for index, match in enumerate(heading_matches):

        heading = match.group(1).lower()
        category = heading_map[heading]

        content_start = match.end()

        if index + 1 < len(heading_matches):
            content_end = heading_matches[index + 1].start()
        else:
            content_end = len(clean_text)

        section_content = clean_text[
            content_start:content_end
        ].strip()

        sentences = re.split(
            r'(?<=[.!?])\s+',
            section_content
        )

        for sentence in sentences:

            sentence = sentence.strip()

            sentence = re.sub(
                r'^(?:[-•*]\s*|\d+[.)]\s*)',
                '',
                sentence
            ).strip()

            if not sentence:
                continue

            if not any(
                sentence.lower() == existing.lower()
                for existing in requirements[category]
            ):
                requirements[category].append(sentence)

    return requirements



# ==========================================
# RESUME AND JOB DESCRIPTION COMPARISON API
# ==========================================

@app.post("/api/compare-resume")
async def compare_resume(
    resume_text: str = Form(...),
    job_description: str = Form(...)
):

    # Validate resume text.
    if not resume_text.strip():


        raise HTTPException(
            status_code=400,
            detail="Resume text cannot be empty."
        )

    # Validate job description.
    if not job_description.strip():

        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty."
        )

    # Extract skills from actual resume.
    resume_skills = extract_resume_skills(resume_text)

    # Compare resume skills with job skills.
    comparison = compare_resume_with_jd(
        resume_skills,
        job_description
    )

    # Classify job requirements.
    requirements = classify_jd_requirements(
        job_description
    )
    # Generate personalized skill improvement plan.
    improvement_plan = generate_improvement_plan(
    comparison["missing_skills"]
    )

    # Prepare comparison response.
    return {

        "message": "Resume comparison completed successfully.",

        "resume_skills": resume_skills,

        "job_skills": extract_jd_skills(job_description),

        "matched_skills": comparison["matched_skills"],

        "missing_skills": comparison["missing_skills"],

        "total_resume_skills": comparison["total_resume_skills"],

        "total_job_skills": comparison["total_job_skills"],

        "matched_skills_count": comparison["matched_skills_count"],

        "missing_skills_count": comparison["missing_skills_count"],

        "match_percentage": comparison["match_percentage"],

        "matched_weight": comparison["matched_weight"],

        "total_weight": comparison["total_weight"],

        "category_scores": comparison["category_scores"],

        "requirements": requirements,

        "improvement_plan": improvement_plan,


        "status": "success"

    }


# ==========================================
# RESUME UPLOAD AND ANALYSIS ENDPOINT
# ==========================================

@app.post("/api/resume-check")
async def resume_check(
    resume: UploadFile = File(...),
    branch: str = Form(...),
    company: str = Form(...),
    job_role: str = Form(...)
):

    filename = resume.filename or ""

    extension = filename.lower().rsplit(".", 1)[-1]

    if extension not in ["pdf", "docx"]:

        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are allowed."
        )

    file_content = await resume.read(5 * 1024 * 1024 + 1)

    if len(file_content) > 5 * 1024 * 1024:

        raise HTTPException(
            status_code=400,
            detail="Resume must be smaller than 5 MB."
        )

    if extension == "pdf" and not file_content.startswith(b"%PDF-"):

        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    if extension == "docx" and not file_content.startswith(b"PK"):

        raise HTTPException(
            status_code=400,
            detail="Invalid DOCX file."
        )

    if extension == "pdf":

        resume_text, page_count = extract_pdf_text(file_content)

    else:

        resume_text = extract_docx_text(file_content)

        page_count = None

    if not resume_text.strip():

        raise HTTPException(
            status_code=400,
            detail=(
                "No readable text found. "
                "The resume may be scanned or image-based."
            )
        )

    # Extract resume sections and skills.
    resume_sections = extract_resume_sections(resume_text)

    resume_quality = analyze_resume_quality(resume_sections)

    detected_skills = extract_resume_skills(resume_text)

    return {
        "message": "Resume uploaded and text extracted successfully!",
        "filename": filename,
        "branch": branch,
        "company": company,
        "job_role": job_role,
        "file_size": len(file_content),
        "extracted_characters": len(resume_text),
        "page_count": page_count,
        "extracted_text_preview": resume_text[:500],
        "extracted_resume_text": resume_text,
        "resume_sections": resume_sections,
        "detected_skills": detected_skills,
        "resume_quality": resume_quality,
        "status": "success"
    }


# ==========================================
# MANUAL JOB DESCRIPTION ANALYSIS ENDPOINT
# ==========================================

@app.post("/api/analyze-job-description")
async def analyze_job_description(
    job_description: str = Form(...)
):

    if not job_description.strip():

        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty."
        )

    detected_skills = extract_jd_skills(job_description)

    requirements = classify_jd_requirements(job_description)

    return {
        "message": "Job description analyzed successfully!",
        "detected_skills": detected_skills,
        "total_skills_found": len(detected_skills),
        "requirements": requirements,
        "status": "success"
    }


# ==========================================
# SEARCH COMPANY JOB VACANCIES USING ADZUNA
# ==========================================

@app.get("/api/search-jobs")
async def search_jobs(company: str, job_role: str):

    # Validate input.
    if not company.strip() or not job_role.strip():

        raise HTTPException(
            status_code=400,
            detail="Company and job role are required."
        )

    # Check API credentials.
    if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:

        raise HTTPException(
            status_code=503,
            detail="Job search service is not configured."
        )

    # Adzuna India job search endpoint.
    url = "https://api.adzuna.com/v1/api/jobs/in/search/1"

    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_APP_KEY,
        "results_per_page": 20,
        "what": job_role.strip(),
        "company": company.strip(),
        "content-type": "application/json"
    }

    try:

        async with httpx.AsyncClient(timeout=20.0) as client:

            response = await client.get(url, params=params)

            response.raise_for_status()

            data = response.json()

    except httpx.HTTPStatusError as e:

        print(
            "Adzuna error status:",
            e.response.status_code
        )

        print(
            "Adzuna error details:",
            e.response.text[:1000]
        )

        raise HTTPException(
            status_code=502,
            detail="The job provider returned an error. Please try again later."
        )

    except httpx.RequestError as e:

        print(
            "Adzuna connection error:",
            str(e)
        )

        raise HTTPException(
            status_code=503,
            detail="Unable to connect to the job search service."
        )

    except ValueError:

        raise HTTPException(
            status_code=502,
            detail="The job provider returned an invalid response."
        )

    
    # Process results returned by Adzuna.
    jobs = []

    selected_company = company.strip().lower()

    for job in data.get("results", []):

        company_name = (
            job.get("company", {}).get("display_name", "")
        )

        # Keep only vacancies from the selected company.
        if selected_company not in company_name.lower():
            continue

        jobs.append({

            "id": job.get("id"),

            "title": job.get("title"),

            "company": company_name,

            "location": job.get("location", {}).get(
                "display_name",
                "Not specified"
            ),

            "description": job.get("description", ""),

            "redirect_url": job.get("redirect_url"),

            "created": job.get("created"),

            "salary_min": job.get("salary_min"),

            "salary_max": job.get("salary_max"),

            "source": "Adzuna"

        })


    return {

        "message": "Job search completed.",

        "selected_company": company,

        "selected_job_role": job_role,

        "total_jobs_found": len(jobs),

        "jobs": jobs,

        "status": "success"

    }
