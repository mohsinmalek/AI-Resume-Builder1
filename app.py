import streamlit as st
import os
from google import genai
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
 
from pathlib import Path
from dotenv import load_dotenv
from google import genai

st.set_page_config(
    page_title="AI Resume Builder",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Builder")
st.write("Create your professional resume using Artificial Intelligence.")
 
from pathlib import Path
from dotenv import load_dotenv
from google import genai
 

# Automatically load API key from .env
load_dotenv(Path(__file__).parent / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    st.error("Gemini API Key missing. Please check your .env file.")
    st.stop()

client = genai.Client(api_key=GEMINI_API_KEY)

st.divider()

st.header("Personal Information")

name = st.text_input("Full Name")
email = st.text_input("Email Address")
phone = st.text_input("Phone Number")
address = st.text_input("Address")

st.header("Professional Information")

career = st.text_area("Career Objective")
education = st.text_area("Education Details")
skills = st.text_area("Your Skills")
experience = st.text_area("Work Experience")
projects = st.text_area("Projects")

if st.button("Generate AI Resume", type="primary"):

    if not name or not email or not skills:
        st.warning("Please enter Name, Email and Skills.")

    else:
        prompt = f"""
        Create a professional and ATS-friendly resume.

        Use the following information:

        Name: {name}
        Email: {email}
        Phone: {phone}
        Address: {address}
        Career Objective: {career}
        Education: {education}
        Skills: {skills}
        Experience: {experience}
        Projects: {projects}

        Instructions:
        1. Use professional English.
        2. Organize information into clear sections.
        3. Improve grammar and wording.
        4. Make the resume ATS-friendly.
        5. Never invent qualifications or experience.
        6. Do not add information that the user
           has not provided.
        """

        try:
            with st.spinner("AI is creating your resume..."):

               response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt
)

            st.success("AI Resume Generated Successfully!")

            st.subheader("Your Professional Resume")

            st.markdown(response.text)

        except Exception as e:
            st.error(f"AI Error: {e}")
def create_pdf(resume_text):
    buffer = BytesIO()

    pdf = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4

    y = height - 50

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, y, "PROFESSIONAL RESUME")

    y -= 40

    pdf.setFont("Helvetica", 10)

    for line in resume_text.split("\n"):

        if y < 50:
            pdf.showPage()
            y = height - 50
            pdf.setFont("Helvetica", 10)

        pdf.drawString(50, y, line[:110])

        y -= 18

    pdf.save()

    buffer.seek(0) 
    
    return buffer
st.markdown(response.text)
pdf_file = create_pdf(response.text)

st.download_button(
    label="📥 Download Resume PDF",
    data=pdf_file,
    file_name="Professional_Resume.pdf",
    mime="application/pdf"
)
    
     	 