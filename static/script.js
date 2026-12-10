document.addEventListener("DOMContentLoaded", function () {

    const fileInput = document.getElementById("codeFile");
    const fileName = document.getElementById("fileName");
    const scanForm = document.getElementById("scanForm");
    const scanButton = document.getElementById("scanButton");
    const buttonText = document.getElementById("buttonText");

    // Display selected filename
    if (fileInput) {
        fileInput.addEventListener("change", function () {

            if (fileInput.files.length > 0) {
                fileName.textContent = fileInput.files[0].name;
            } else {
                fileName.textContent = "No file selected";
            }

        });
    }

    // Show scanning message when form is submitted
    if (scanForm) {
        scanForm.addEventListener("submit", function () {

            if (!fileInput.files.length) {
                return;
            }

            scanButton.disabled = true;
            buttonText.textContent = "Scanning... Please wait";

        });
    }

    // Automatically show scan results after submission
    const results = document.getElementById("results");

    if (results) {
        results.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    }

});