
// CareerIQ Homepage JavaScript

const analyzeButton = document.getElementById("analyzeBtn");

if (analyzeButton) {
    analyzeButton.addEventListener("click", function () {
        window.location.href = "analyze.html";
    });
}

console.log("CareerIQ website loaded successfully!");
