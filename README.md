# CareerIQ – Engineering Resume Analysis & Job Matching Platform

CareerIQ is an engineering career assistance platform designed to help engineering students and job seekers evaluate their resumes against specific job opportunities.

It analyzes resume skills, compares them with job descriptions, identifies missing skills, calculates a resume-job match percentage, and provides personalized improvement suggestions.

The platform also allows users to search company-specific job vacancies and compare their resumes with the selected job descriptions.

---

## 🚀 Key Features

### 1. Resume Upload and Analysis
- Upload your resume for analysis.
- Extract text from supported PDF and DOCX documents.
- Identify technical skills and important resume sections.
- Analyze resume content.

### 2. Company-Specific Job Search
- Select a company and engineering job role.
- Search available job vacancies using the Adzuna API.
- View vacancy titles, company names, locations, descriptions and original links.
- Select a vacancy for further analysis.

### 3. Resume and Job Description Comparison
- Compare an uploaded resume with a job description.
- Calculate the resume-job match percentage.
- Identify matched and missing technical skills.
- Classify job description requirements into different sections.
- Display detailed comparison results.

### 4. Personalized Improvement Plan
- Identify skills missing from the selected job requirements.
- Receive suggestions for improving your technical skills.
- Understand which skills need attention for the selected job role.

### 5. Manual Job Description Analysis
- Paste a complete job description manually.
- Compare it with the previously uploaded resume.
- View the comparison results without searching for an online vacancy.

### 6. PDF Report Generation
- Download the resume comparison report.
- Review match percentage, matched skills and missing skills.
- Keep a copy of your analysis results.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, FastAPI |
| API Communication | REST API, HTTPX |
| Resume Processing | PyPDF, Python-docx |
| Environment Configuration | Python-dotenv |
| Job Search | Adzuna API |
| PDF Report | jsPDF |
| Development Tools | VS Code, Git, GitHub |

---

## 📁 Project Structure

```text
CareerIQ/
│
├── backend/
│   └── app/
│       └── main.py
│
├── frontend/
│   ├── css/
│   │   └── style.css
│   │
│   ├── js/
│   │   ├── analyze.js
│   │   └── script.js
│   │
│   ├── index.html
│   ├── analyze.html
│   └── jobs.html
│
├── .gitignore
└── README.md
```

The backend `.env` file is created locally and is not uploaded to GitHub.

---

## ⚙️ Installation and Setup

Follow these instructions to run CareerIQ on your local computer.

### Prerequisites

- Python 3.12
- Visual Studio Code
- Git
- Live Server extension for VS Code

### Step 1: Clone the Repository

```bash
git clone https://github.com/shraddhapawar72865-source/CareerIQ.git
```

Navigate into the project directory:

```bash
cd CareerIQ
```

### Step 2: Create a Virtual Environment

```powershell
py -3.12 -m venv venv
```

### Step 3: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install Backend Dependencies

```bash
pip install fastapi uvicorn python-multipart python-dotenv httpx pypdf python-docx
```

### Step 5: Configure Adzuna API Credentials

CareerIQ uses the Adzuna API to retrieve available job vacancy listings.

The developer must configure valid Adzuna API credentials in the backend environment variables.

Create a file named `.env` inside the `backend` folder.

Add:

```text
ADZUNA_APP_ID=your_app_id
ADZUNA_APP_KEY=your_app_key
```

Replace the placeholder values with your own Adzuna API credentials.

**Important:**
- The developer configures the API credentials on the backend.
- End users of the deployed application do not need their own Adzuna API credentials.
- Never upload the actual `.env` file or private API credentials to GitHub.
- The `.gitignore` file excludes private environment files.

### Step 6: Start the Backend Server

Run this command from the main CareerIQ folder:

```powershell
python -m uvicorn app.main:app --reload --app-dir backend
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

Keep the backend server running while using CareerIQ.

### Step 7: Run the Frontend

1. Open the `frontend` folder in Visual Studio Code.
2. Right-click `index.html`.
3. Select **Open with Live Server**.
4. CareerIQ will open in your browser.

---

## 🔄 How CareerIQ Works

1. Upload your resume.
2. Select your engineering branch, company and job role.
3. Search available job vacancies or choose manual job description entry.
4. If searching vacancies, select a suitable job.
5. Review the selected vacancy's job description.
6. Provide the complete job description if the vacancy contains only a short snippet.
7. Compare your resume against the job description.
8. View your match percentage, matched skills and missing skills.
9. Review your personalized improvement suggestions.
10. Download your comparison report as a PDF.

---

## 🔗 External API Integration

### Adzuna API

CareerIQ integrates with the Adzuna API for retrieving job vacancy information.

The application sends the selected company and job role to the Adzuna job search service. The API returns available vacancy information, which CareerIQ processes and displays to the user.

The retrieved information may include:
- Job title
- Company name
- Location
- Job description
- Original vacancy link
- Salary information, when available

**Note:** Vacancy availability and search results depend on the external provider. Adzuna may not contain every vacancy published by a company. Job descriptions may also be incomplete, so users should review the original vacancy before comparison.

---

## 📌 Important Notes

- Resume matching is based on extracted skills and job description requirements.
- The match percentage indicates skill alignment; it does not guarantee interview selection or employment.
- Users should provide complete and accurate job descriptions for better comparison.
- Job vacancy search requires valid Adzuna API credentials configured by the developer.
- Manual job description comparison does not require the Adzuna job search service.

---

## 👩‍💻 Developer

**Shraddha Pawar**

GitHub: [shraddhapawar72865-source](https://github.com/shraddhapawar72865-source)

Project Repository: [CareerIQ](https://github.com/shraddhapawar72865-source/CareerIQ)

---

**CareerIQ – Understand Your Skills. Improve Your Resume. Prepare for Your Career.**