import os
import re
from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from werkzeug.utils import secure_filename
from PyPDF2 import PdfReader
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER
import datetime

app = Flask(__name__)
app.secret_key = 'YOUR_SECRET_KEY_HERE'  # Replace with a secure secret key

# Configuration
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'output'
ALLOWED_EXTENSIONS = {'pdf'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure folders exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def extract_text_from_pdf(pdf_path):
    """Extract text from PDF file"""
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        print(f"Error extracting PDF text: {e}")
        return ""


def extract_keywords(text):
    """Extract keywords and important terms from text"""
    # Common technical skills and keywords
    common_skills = [
        'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node.js',
        'sql', 'nosql', 'mongodb', 'postgresql', 'mysql', 'docker', 'kubernetes',
        'aws', 'azure', 'gcp', 'git', 'agile', 'scrum', 'ci/cd', 'rest api',
        'machine learning', 'data analysis', 'project management', 'leadership',
        'communication', 'teamwork', 'problem solving', 'flask', 'django',
        'html', 'css', 'typescript', 'c++', 'c#', 'ruby', 'php', 'golang',
        'tensorflow', 'pytorch', 'pandas', 'numpy', 'excel', 'powerpoint',
        'jira', 'confluence', 'jenkins', 'linux', 'windows', 'macos'
    ]

    text_lower = text.lower()
    found_keywords = []

    for skill in common_skills:
        if skill in text_lower:
            found_keywords.append(skill.title())

    # Extract words that appear to be important (capitalized, technical terms)
    words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
    important_words = [w for w in words if len(w) > 3 and w not in ['The', 'This', 'That', 'With', 'From']]

    # Combine and deduplicate
    all_keywords = list(set(found_keywords + important_words[:20]))
    return all_keywords[:30]  # Return top 30 keywords


def analyze_resume_and_job(resume_text, job_description):
    """Analyze resume against job description"""
    resume_keywords = set([k.lower() for k in extract_keywords(resume_text)])
    job_keywords = set([k.lower() for k in extract_keywords(job_description)])

    # Find matched skills
    matched_skills = resume_keywords.intersection(job_keywords)

    # Find job requirements not in resume
    missing_skills = job_keywords - resume_keywords

    analysis = {
        'matched_skills': sorted([s.title() for s in matched_skills]),
        'missing_skills': sorted([s.title() for s in missing_skills])[:15],
        'job_keywords': sorted([k.title() for k in job_keywords])[:20],
        'match_percentage': int((len(matched_skills) / len(job_keywords) * 100)) if job_keywords else 0
    }

    return analysis


def extract_sections_from_resume(resume_text):
    """Extract different sections from resume text"""
    sections = {
        'header': '',
        'summary': '',
        'experience': '',
        'education': '',
        'skills': '',
        'other': ''
    }

    lines = resume_text.split('\n')
    current_section = 'header'
    section_content = []

    for line in lines:
        line_lower = line.lower().strip()

        # Detect section headers
        if any(keyword in line_lower for keyword in ['summary', 'objective', 'profile']):
            if section_content:
                sections[current_section] = '\n'.join(section_content)
            current_section = 'summary'
            section_content = [line]
        elif any(keyword in line_lower for keyword in ['experience', 'work history', 'employment']):
            if section_content:
                sections[current_section] = '\n'.join(section_content)
            current_section = 'experience'
            section_content = [line]
        elif any(keyword in line_lower for keyword in ['education', 'academic']):
            if section_content:
                sections[current_section] = '\n'.join(section_content)
            current_section = 'education'
            section_content = [line]
        elif any(keyword in line_lower for keyword in ['skills', 'technical skills', 'competencies']):
            if section_content:
                sections[current_section] = '\n'.join(section_content)
            current_section = 'skills'
            section_content = [line]
        else:
            section_content.append(line)

    # Save the last section
    if section_content:
        sections[current_section] = '\n'.join(section_content)

    return sections


def generate_tailored_resume_pdf(resume_text, job_description, analysis, output_path):
    """Generate a tailored resume PDF"""
    doc = SimpleDocTemplate(output_path, pagesize=letter,
                           rightMargin=0.75*inch, leftMargin=0.75*inch,
                           topMargin=0.75*inch, bottomMargin=0.75*inch)

    # Container for the 'Flowable' objects
    elements = []

    # Define styles
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor='#1a56db',
        spaceAfter=12,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )

    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor='#1a56db',
        spaceAfter=6,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )

    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=6,
        fontName='Helvetica'
    )

    # Extract sections from original resume
    sections = extract_sections_from_resume(resume_text)

    # Add header/contact info
    if sections['header']:
        header_lines = sections['header'].split('\n')[:5]  # First 5 lines
        for line in header_lines:
            if line.strip():
                elements.append(Paragraph(line.strip(), title_style if len(elements) == 0 else normal_style))

    elements.append(Spacer(1, 0.2*inch))

    # Add professional summary with tailored content
    elements.append(Paragraph("PROFESSIONAL SUMMARY", heading_style))
    if sections['summary']:
        summary_text = sections['summary'].split('\n', 1)[-1] if '\n' in sections['summary'] else sections['summary']
    else:
        summary_text = "Experienced professional with strong background in " + ", ".join(analysis['matched_skills'][:5])

    elements.append(Paragraph(summary_text.strip(), normal_style))
    elements.append(Spacer(1, 0.1*inch))

    # Add key skills section - emphasize matched skills
    elements.append(Paragraph("KEY SKILLS", heading_style))
    if analysis['matched_skills']:
        skills_text = " • ".join(analysis['matched_skills'][:15])
        elements.append(Paragraph(skills_text, normal_style))
    elif sections['skills']:
        skills_text = sections['skills'].split('\n', 1)[-1] if '\n' in sections['skills'] else sections['skills']
        elements.append(Paragraph(skills_text.strip(), normal_style))

    elements.append(Spacer(1, 0.1*inch))

    # Add experience section
    if sections['experience']:
        elements.append(Paragraph("PROFESSIONAL EXPERIENCE", heading_style))
        exp_content = sections['experience'].split('\n', 1)[-1] if '\n' in sections['experience'] else sections['experience']
        for line in exp_content.split('\n'):
            if line.strip():
                elements.append(Paragraph(line.strip(), normal_style))
        elements.append(Spacer(1, 0.1*inch))

    # Add education section
    if sections['education']:
        elements.append(Paragraph("EDUCATION", heading_style))
        edu_content = sections['education'].split('\n', 1)[-1] if '\n' in sections['education'] else sections['education']
        for line in edu_content.split('\n'):
            if line.strip():
                elements.append(Paragraph(line.strip(), normal_style))

    # Build PDF
    doc.build(elements)
    return output_path


@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')


@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')


@app.route('/upload', methods=['POST'])
def upload_files():
    """Handle file upload and process resume"""
    # Check if files are present
    if 'resume' not in request.files:
        flash('No resume file uploaded', 'error')
        return redirect(url_for('index'))

    if 'job_description' not in request.form or not request.form['job_description'].strip():
        flash('No job description provided', 'error')
        return redirect(url_for('index'))

    resume_file = request.files['resume']
    job_description = request.form['job_description']

    # Validate file
    if resume_file.filename == '':
        flash('No resume file selected', 'error')
        return redirect(url_for('index'))

    if not allowed_file(resume_file.filename):
        flash('Please upload a PDF file', 'error')
        return redirect(url_for('index'))

    try:
        # Save uploaded resume
        filename = secure_filename(resume_file.filename)
        resume_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        resume_file.save(resume_path)

        # Extract text from resume
        resume_text = extract_text_from_pdf(resume_path)

        if not resume_text.strip():
            flash('Could not extract text from PDF. Please ensure your PDF contains selectable text.', 'error')
            return redirect(url_for('index'))

        # Analyze resume and job description
        analysis = analyze_resume_and_job(resume_text, job_description)

        # Generate tailored resume
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        output_filename = f"tailored_resume_{timestamp}.pdf"
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)

        generate_tailored_resume_pdf(resume_text, job_description, analysis, output_path)

        # Clean up uploaded file
        os.remove(resume_path)

        flash('Resume successfully tailored!', 'success')
        return render_template('result.html', filename=output_filename, analysis=analysis)

    except Exception as e:
        flash(f'An error occurred: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route('/download/<filename>')
def download_file(filename):
    """Download generated resume"""
    try:
        file_path = os.path.join(app.config['OUTPUT_FOLDER'], filename)
        return send_file(file_path, as_attachment=True, download_name=filename)
    except Exception as e:
        flash(f'Error downloading file: {str(e)}', 'error')
        return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
