
// CareerIQ - Connect Frontend to Backend

const API_URL = "http://127.0.0.1:8000";

const resumeForm = document.getElementById("resumeForm");

const resumeFile = document.getElementById("resumeFile");
const fileName = document.getElementById("fileName");

const branch = document.getElementById("branch");
const company = document.getElementById("company");
const jobRole = document.getElementById("jobRole");

const submitButton = resumeForm.querySelector(
    'button[type="submit"]'
);


// Display selected resume filename
resumeFile.addEventListener("change", function () {

    const file = resumeFile.files[0];

    fileName.textContent = file
        ? "Selected file: " + file.name
        : "";

});


// Upload resume to CareerIQ backend
resumeForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const file = resumeFile.files[0];

    if (!file) {
        alert("Please upload your resume.");
        return;
    }

    const allowedFormats = [".pdf", ".docx"];

    const extension = file.name
        .substring(file.name.lastIndexOf("."))
        .toLowerCase();

    if (!allowedFormats.includes(extension)) {
        alert("Please upload a PDF or DOCX file.");
        return;
    }

    if (file.size > 5 * 1024 * 1024) {
        alert("Resume must be smaller than 5 MB.");
        return;
    }

    if (!branch.value || !company.value || !jobRole.value) {
        alert("Please complete all selections.");
        return;
    }

    // Disable button during upload
    submitButton.disabled = true;
    submitButton.textContent = "Uploading Resume...";

    const formData = new FormData();

    formData.append("resume", file);
    formData.append("branch", branch.value);
    formData.append("company", company.value);
    formData.append("job_role", jobRole.value);

    try {

        const response = await fetch(
            `${API_URL}/api/resume-check`,
            {
                method: "POST",
                body: formData
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Resume upload failed."
            );
        }

        // Verify extracted resume data
        if (!result.extracted_resume_text) {
            throw new Error(
                "Resume text could not be extracted. Please try another file."
            );
        }

        // Save actual resume data for the next page
        const resumeData = {

            fileName: result.filename,
            branch: result.branch,
            company: result.company,
            jobRole: result.job_role,

            resumeText: result.extracted_resume_text,
            resumeSkills: result.detected_skills,
            resumeSections: result.resume_sections,
            resumeQuality: result.resume_quality

        };

        sessionStorage.setItem(
            "careerIQSearch",
            JSON.stringify(resumeData)
        );

        // Clear previous vacancy selection and analysis
        sessionStorage.removeItem("careerIQSelectedJob");
        sessionStorage.removeItem("careerIQManualJobDescription");
        sessionStorage.removeItem("careerIQJobDescriptionAnalysis");
        sessionStorage.removeItem("careerIQJobSource");

        alert("Resume uploaded and processed successfully!");

        window.location.href = "jobs.html";

    } catch (error) {

        console.error("CareerIQ Error:", error);

        alert(
            "Unable to upload resume. " + error.message
        );

    } finally {

        submitButton.disabled = false;
        submitButton.textContent = "Find Matching Jobs";

    }

});


console.log("CareerIQ frontend connected to backend!");
