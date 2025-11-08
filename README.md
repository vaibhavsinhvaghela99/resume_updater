# Resume Tailor

A modern web application that helps job seekers customize their resumes for specific job opportunities. Upload your resume and a job description, and get a tailored resume that emphasizes your most relevant skills and experiences.

## Features

- **PDF Upload**: Upload your current resume in PDF format
- **Job Description Analysis**: Paste any job description for analysis
- **Intelligent Matching**: Automatically identifies skills and experiences that match the job requirements
- **PDF Generation**: Creates a professionally formatted, tailored resume as a downloadable PDF
- **Modern UI**: Clean, responsive interface built with Tailwind CSS
- **Privacy-Focused**: Files are processed locally and not stored permanently

## Technology Stack

### Backend
- **Flask**: Python web framework for handling requests and routing
- **PyPDF2**: PDF parsing and text extraction
- **ReportLab**: Professional PDF generation
- **Werkzeug**: Secure file handling

### Frontend
- **Tailwind CSS**: Modern, responsive styling
- **Font Awesome**: Icon library
- **HTML5**: Semantic markup

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd resume_updater
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Update the secret key in `app.py`:
```python
app.secret_key = 'YOUR_SECRET_KEY_HERE'  # Replace with a secure random string
```

## Usage

### Running the Application

1. Start the Flask development server:
```bash
python app.py
```

2. Open your web browser and navigate to:
```
http://localhost:5000
```

3. Follow these steps in the application:
   - Upload your resume (PDF format)
   - Paste the job description you're targeting
   - Click "Generate Tailored Resume"
   - Review the analysis and download your customized resume

### Example Workflow

1. **Prepare Your Materials**
   - Have your current resume ready as a PDF
   - Copy the job description from the job posting

2. **Upload and Process**
   - Upload your resume on the home page
   - Paste the job description in the text area
   - Submit the form

3. **Download Results**
   - Review the matched skills and keywords
   - Download your tailored resume
   - Edit as needed before applying

## Project Structure

```
resume_updater/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── .gitignore             # Git ignore rules
├── README.md              # Project documentation
├── templates/             # HTML templates
│   ├── base.html         # Base template with navigation
│   ├── index.html        # Home page with upload form
│   ├── about.html        # About page
│   └── result.html       # Results page with download
├── static/               # Static assets (CSS, JS)
│   ├── css/
│   └── js/
├── uploads/              # Temporary storage for uploaded files
└── output/               # Generated tailored resumes
```

## How It Works

1. **PDF Parsing**: Extracts text content from the uploaded resume PDF
2. **Keyword Extraction**: Identifies technical skills, tools, and important terms from both the resume and job description
3. **Analysis**: Compares resume content against job requirements to find matches
4. **Resume Generation**: Creates a new PDF that emphasizes matched skills and relevant experiences
5. **Download**: Provides the tailored resume as a downloadable PDF file

## Configuration

### Environment Variables (Optional)

You can create a `.env` file for configuration:

```env
SECRET_KEY=your-secret-key-here
MAX_CONTENT_LENGTH=16777216  # 16MB in bytes
DEBUG=True
```

### File Size Limits

By default, the maximum upload size is 16MB. To change this, modify `app.py`:

```python
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Change as needed
```

## Security Considerations

- The application uses secure filename handling to prevent directory traversal attacks
- File type validation ensures only PDF files are processed
- Uploaded files are cleaned up after processing
- No permanent storage of user documents
- Secret key should be changed in production environments

## Limitations

- Only processes PDF files with selectable text (not scanned images)
- Analysis is based on keyword matching (not semantic understanding)
- Generated resume format is standardized and may need manual adjustments
- Best results when original resume has clear section headers

## Future Enhancements

Potential improvements for future versions:

- [ ] AI/ML-based semantic analysis using NLP models
- [ ] Multiple resume template options
- [ ] Support for additional file formats (DOCX, TXT)
- [ ] OCR support for scanned PDFs
- [ ] User accounts and resume history
- [ ] Cover letter generation
- [ ] ATS compatibility scoring
- [ ] Keyword optimization suggestions

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or suggestions, please open an issue in the repository.

## Disclaimer

This tool is designed to help organize and present your existing qualifications. Always review and customize the generated resume before submitting it to employers. Never include false information on your resume.
