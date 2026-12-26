import streamlit as st
from utils import optimize_resume, generate_cover_letter, create_pdf, get_usage_count, increment_usage, FREE_LIMIT, extract_text_from_pdf, extract_text_from_docx
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page Config
st.set_page_config(
    page_title="JobLens AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load Custom CSS
def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

try:
    local_css("styles.css")
except FileNotFoundError:
    pass # CSS file might not exist yet

# Sidebar
st.sidebar.title("JobLens AI 🚀")
st.sidebar.markdown("Your personalized AI career co-pilot.")
page = st.sidebar.radio("Navigate", ["Resume Rewriter", "Cover Letter Generator", "About"])

# Main Content
if page == "Resume Rewriter":
    st.title("ATS-Optimized Resume Rewriter")
    st.markdown("Tailor your resume to a specific job description in seconds.")
    
    col1, col2 = st.columns(2)
    with col1:
        uploaded_file = st.file_uploader("Upload your Resume (PDF or DOCX)", type=["pdf", "docx"])
        resume_text = ""
        if uploaded_file is not None:
            with st.spinner("Extracting text from resume..."):
                if uploaded_file.name.endswith(".pdf"):
                    resume_text = extract_text_from_pdf(uploaded_file)
                elif uploaded_file.name.endswith(".docx"):
                    resume_text = extract_text_from_docx(uploaded_file)
            
            if resume_text.startswith("Error"):
                st.error(resume_text)
                resume_text = ""
            else:
                st.success("Resume uploaded successfully!")
                with st.expander("View Extracted Text"):
                    st.text(resume_text)
        
        if not resume_text:
            resume_text = st.text_area("Or paste your current Resume", height=300)
    with col2:
        job_description = st.text_area("Paste the Job Description", height=300)
        
    if st.button("Optimize Resume"):
        if not resume_text or not job_description:
            st.warning("Please provide both your resume and the job description.")
        else:
            usage = get_usage_count()
            if usage >= FREE_LIMIT:
                st.error(f"You have reached your free limit of {FREE_LIMIT} uses. Please upgrade to Premium.")
                st.info("💡 Upgrade for $47 to get unlimited access!")
            else:
                with st.spinner("Optimizing your resume..."):
                    optimized_text = optimize_resume(resume_text, job_description)
                    st.subheader("Optimized Resume")
                    st.text_area("Result", value=optimized_text, height=400)
                    
                    # Increment usage
                    new_usage = increment_usage()
                    st.success(f"Resume optimized! You have used {new_usage}/{FREE_LIMIT} free credits.")
                    
                    # PDF Download
                    pdf_bytes = create_pdf(optimized_text, is_free_tier=True)
                    st.download_button(
                        label="Download PDF",
                        data=pdf_bytes,
                        file_name="optimized_resume.pdf",
                        mime="application/pdf"
                    )

elif page == "Cover Letter Generator":
    st.title("Job-Specific Cover Letter Generator")
    st.markdown("Generate a compelling cover letter that bridges your experience with the job's needs.")
    
    col1, col2 = st.columns(2)
    with col1:
        resume_text = st.text_area("Paste your current Resume", height=300, key="cl_resume")
    with col2:
        job_description = st.text_area("Paste the Job Description", height=300, key="cl_jd")
        
    if st.button("Generate Cover Letter"):
        if not resume_text or not job_description:
            st.warning("Please provide both your resume and the job description.")
        else:
            usage = get_usage_count()
            if usage >= FREE_LIMIT:
                st.error(f"You have reached your free limit of {FREE_LIMIT} uses. Please upgrade to Premium.")
                st.info("💡 Upgrade for $47 to get unlimited access!")
            else:
                with st.spinner("Writing your cover letter..."):
                    cover_letter = generate_cover_letter(resume_text, job_description)
                    st.subheader("Your Cover Letter")
                    st.text_area("Result", value=cover_letter, height=400)
                    
                    # Increment usage
                    new_usage = increment_usage()
                    st.success(f"Cover Letter generated! You have used {new_usage}/{FREE_LIMIT} free credits.")
                    
                    # PDF Download
                    pdf_bytes = create_pdf(cover_letter, is_free_tier=True)
                    st.download_button(
                        label="Download PDF",
                        data=pdf_bytes,
                        file_name="cover_letter.pdf",
                        mime="application/pdf"
                    )

elif page == "About":
    st.title("About JobLens AI")
    st.markdown("""
    **JobLens AI** helps you land more interviews by tailoring your application package to specific jobs.
    
    **Features:**
    - ATS-Optimized Resume Rewriting
    - Job-Specific Cover Letter Generation
    """)
