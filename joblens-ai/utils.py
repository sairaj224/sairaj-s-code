import os
import json
from fpdf import FPDF
from dotenv import load_dotenv
from pathlib import Path
import google.generativeai as genai
from pypdf import PdfReader
import docx

# Load environment variables
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)

# Constants
USAGE_FILE = "usage_data.json"
FREE_LIMIT = 999999999 # Effectively unlimited

# Initialize Gemini Client
api_key = os.getenv("GEMINI_API_KEY")
print(f"DEBUG: Loaded Gemini API Key: {api_key[:5]}...{api_key[-5:] if api_key else 'None'}")

if api_key:
    genai.configure(api_key=api_key)
    # Using alias to ensure compatibility with available models
    model = genai.GenerativeModel('gemini-flash-latest')
else:
    model = None
    print("Error: GEMINI_API_KEY not found.")

def extract_text_from_pdf(file):
    """
    Extracts text from a PDF file.
    """
    try:
        pdf_reader = PdfReader(file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        return f"Error reading PDF: {str(e)}"

def extract_text_from_docx(file):
    """
    Extracts text from a DOCX file.
    """
    try:
        doc = docx.Document(file)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    except Exception as e:
        return f"Error reading DOCX: {str(e)}"

def optimize_resume(resume_text, job_description):
    """
    Rewrites resume bullet points using Gemini Pro.
    """
    if not model:
        return "Error: GEMINI_API_KEY not found. Please set it in .env file."

    prompt = f"""
    You are an expert resume writer and career coach.
    
    JOB DESCRIPTION:
    {job_description}
    
    RESUME:
    {resume_text}
    
    TASK:
    Rewrite the resume content to better align with the job description.
    1. Identify key skills and keywords from the job description.
    2. Rewrite the bullet points in the resume to highlight these skills using the STAR method (Situation, Task, Action, Result) where possible.
    3. Keep the tone professional and impactful.
    4. Do not invent experiences, but frame existing ones to match the job requirements.
    
    Output the full rewritten resume text.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error during optimization: {str(e)}"

def generate_cover_letter(resume_text, job_description):
    """
    Generates a tailored cover letter using Gemini Pro.
    """
    if not model:
        return "Error: GEMINI_API_KEY not found. Please set it in .env file."

    prompt = f"""
    You are an expert career coach.
    
    JOB DESCRIPTION:
    {job_description}
    
    RESUME:
    {resume_text}
    
    TASK:
    Write a compelling, professional cover letter for this job application.
    1. Address the hiring manager professionally.
    2. Hook the reader in the opening paragraph by mentioning the specific role and why the candidate is a great fit.
    3. Use the body paragraphs to bridge the candidate's specific experiences (from the resume) to the job's key requirements.
    4. Express enthusiasm and include a strong call to action in the closing.
    5. Keep it concise (under 400 words).
    
    Output the full cover letter text.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error during generation: {str(e)}"

def create_pdf(text, filename="output.pdf", is_free_tier=True):
    """
    Generates a PDF from the given text.
    Adds a watermark if is_free_tier is True.
    """
    pdf = FPDF()
    pdf.add_page()
    
    # Set font
    pdf.set_font("Arial", size=12)
    
    # Add text
    # FPDF doesn't handle utf-8 well by default, so we replace some common chars
    # In a real app, use a font that supports unicode
    safe_text = text.encode('latin-1', 'replace').decode('latin-1')
    pdf.multi_cell(0, 10, safe_text)
    
    # Add Watermark
    if is_free_tier:
        pdf.set_font("Arial", 'I', 10)
        pdf.set_text_color(128, 128, 128)
        pdf.set_y(-15)
        pdf.cell(0, 10, "Created with JobLens AI - Upgrade for Premium Features", 0, 0, 'C')
        
    return pdf.output(dest='S').encode('latin-1')

def get_usage_count(user_id="default_user"):
    """
    Gets the usage count for a user.
    """
    if not os.path.exists(USAGE_FILE):
        return 0
    
    try:
        with open(USAGE_FILE, 'r') as f:
            data = json.load(f)
            return data.get(user_id, 0)
    except:
        return 0

def increment_usage(user_id="default_user"):
    """
    Increments the usage count for a user.
    """
    data = {}
    if os.path.exists(USAGE_FILE):
        try:
            with open(USAGE_FILE, 'r') as f:
                data = json.load(f)
        except:
            pass
            
    data[user_id] = data.get(user_id, 0) + 1
    
    with open(USAGE_FILE, 'w') as f:
        json.dump(data, f)
        
    return data[user_id]
