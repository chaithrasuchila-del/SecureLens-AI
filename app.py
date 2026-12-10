
import os
import uuid
import markdown
import bleach

from flask import (
    Flask,
    render_template,
    request,
    send_file,
    abort,
    redirect,
    url_for,
    session
)

from werkzeug.utils import secure_filename
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from backend.database import (
    create_tables,
    register_user,
    find_user,
    save_user_scan,
    get_user_scans
)

from backend.scanner import scan_code, get_scan_summary
from backend.ai_assistant import explain_vulnerability
from backend.pdf_report import generate_pdf_report


# --------------------------------------------------
# FLASK CONFIGURATION
# --------------------------------------------------

app = Flask(__name__)

app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "change-this-secret-key"
)

app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

ALLOWED_EXTENSIONS = {"py", "js"}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

REPORT_FOLDER = os.path.join(BASE_DIR, "reports")

os.makedirs(REPORT_FOLDER, exist_ok=True)

create_tables()


# --------------------------------------------------
# MARKDOWN TO HTML
# --------------------------------------------------

def markdown_to_html(text):

    html = markdown.markdown(
        text or "",
        extensions=["fenced_code", "tables", "nl2br"]
    )

    allowed_tags = bleach.sanitizer.ALLOWED_TAGS.union({
        "p", "pre", "code",
        "h1", "h2", "h3", "h4",
        "ul", "ol", "li",
        "blockquote", "hr",
        "table", "thead", "tbody",
        "tr", "th", "td",
        "br", "strong", "em"
    })

    return bleach.clean(
        html,
        tags=allowed_tags,
        attributes={"code": ["class"]},
        strip=True
    )


app.jinja_env.filters["markdown"] = markdown_to_html


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():

    return render_template("index.html")


# --------------------------------------------------
# REGISTRATION
# --------------------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:

            return render_template(
                "register.html",
                error="All fields are required."
            )

        if len(password) < 8:

            return render_template(
                "register.html",
                error="Password must contain at least 8 characters."
            )

        hashed_password = generate_password_hash(password)

        try:

            success = register_user(
                name,
                email,
                hashed_password
            )

            if not success:

                return render_template(
                    "register.html",
                    error="This email is already registered."
                )

        except Exception as error:

            print("Registration Error:", error)

            return render_template(
                "register.html",
                error="Unable to create account. Please try again."
            )

        return render_template(
            "register.html",
            success="Registration successful! You can now log in."
        )

    return render_template("register.html")


# --------------------------------------------------
# LOGIN
# --------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        if not email or not password:

            return render_template(
                "login.html",
                error="Please enter your email and password."
            )

        user = find_user(email)

        if user and check_password_hash(
            user["password"],
            password
        ):

            session.clear()

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]

            return redirect(url_for("dashboard"))

        return render_template(
            "login.html",
            error="Invalid email or password."
        )

    return render_template("login.html")


# --------------------------------------------------
# LOGOUT
# --------------------------------------------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))


# --------------------------------------------------
# USER DASHBOARD
# --------------------------------------------------

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    scans = get_user_scans(session["user_id"])

    total_scans = len(scans)

    total_vulnerabilities = sum(
        scan["total_vulnerabilities"]
        for scan in scans
    )

    return render_template(
        "dashboard.html",
        scans=scans,
        total_scans=total_scans,
        total_vulnerabilities=total_vulnerabilities
    )


# --------------------------------------------------
# CODE SCANNER
# --------------------------------------------------

@app.route("/scan", methods=["POST"])
def scan():

    uploaded_file = request.files.get("code_file")

    if not uploaded_file or uploaded_file.filename == "":

        return render_template(
            "index.html",
            error="Please select a file to scan."
        )

    filename = secure_filename(uploaded_file.filename)

    extension = (
        filename.rsplit(".", 1)[-1].lower()
        if "." in filename else ""
    )

    if extension not in ALLOWED_EXTENSIONS:

        return render_template(
            "index.html",
            error="Only Python (.py) and JavaScript (.js) files are allowed."
        )

    try:

        code = uploaded_file.read().decode("utf-8")

    except UnicodeDecodeError:

        return render_template(
            "index.html",
            error="Unable to read this file. Please upload a UTF-8 text file."
        )

    if not code.strip():

        return render_template(
            "index.html",
            error="The uploaded file is empty."
        )

    # RUN SECURITY SCANNER

    vulnerabilities = scan_code(code)

    # GENERATE SUMMARY

    summary = get_scan_summary(vulnerabilities)

    # GEMINI AI EXPLANATIONS

    for issue in vulnerabilities:

        try:

            issue["ai_explanation"] = explain_vulnerability(
                issue["code"],
                issue["name"],
                issue["description"]
            )

        except Exception as error:

            print("AI Explanation Error:", error)

            issue["ai_explanation"] = (
                "AI explanation temporarily unavailable."
            )

    # SAVE SCAN FOR LOGGED-IN USER

    if "user_id" in session:

        try:

            save_user_scan(
                session["user_id"],
                filename,
                vulnerabilities,
                summary
            )

        except Exception as error:

            print("User Scan Save Error:", error)

    # GENERATE PDF REPORT

    report_id = str(uuid.uuid4())

    report_path = os.path.join(
        REPORT_FOLDER,
        report_id + ".pdf"
    )

    try:

        generate_pdf_report(
            filename,
            vulnerabilities,
            summary,
            report_path
        )

    except Exception as error:

        print("PDF Generation Error:", error)

        return render_template(
            "index.html",
            error="Unable to generate the PDF report. Please try again."
        )

    return render_template(
        "index.html",
        filename=filename,
        vulnerabilities=vulnerabilities,
        summary=summary,
        scanned=True,
        report_id=report_id
    )


# --------------------------------------------------
# USER-SPECIFIC SCAN HISTORY
# --------------------------------------------------

@app.route("/history")
def history_page():

    if "user_id" not in session:
        return redirect(url_for("login"))

    history = get_user_scans(session["user_id"])

    return render_template(
        "history.html",
        history=history
    )


# --------------------------------------------------
# DOWNLOAD PDF REPORT
# --------------------------------------------------

@app.route("/download-report/<report_id>")
def download_report(report_id):

    try:

        parsed_id = uuid.UUID(report_id)

    except (ValueError, AttributeError):

        abort(404)

    if str(parsed_id) != report_id:
        abort(404)

    report_path = os.path.join(
        REPORT_FOLDER,
        report_id + ".pdf"
    )

    if not os.path.isfile(report_path):
        abort(404)

    return send_file(
        report_path,
        as_attachment=True,
        download_name="SecureLens_Security_Report.pdf"
    )


# --------------------------------------------------
# FILE SIZE ERROR
# --------------------------------------------------

@app.errorhandler(413)
def file_too_large(error):

    return render_template(
        "index.html",
        error="File is too large. Maximum upload size is 2 MB."
    ), 413


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        debug=True,
        port=5000
    )
