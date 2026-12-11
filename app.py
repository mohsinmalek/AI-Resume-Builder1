import streamlit as st
from google import genai
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
from xml.sax.saxutils import escape
import textwrap

st.set_page_config(
    page_title="AI Resume Builder",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Builder")
st.write("Create your professional resume using Artificial Intelligence.")

try:
    GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    GEMINI_API_KEY = ""

if not GEMINI_API_KEY:
    st.error("Gemini API Key missing. Please configure Streamlit Secrets.")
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

def create_pdf(resume_text):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4
    margin = 50
    y = height - margin

    pdf.setTitle("Professional Resume")
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(margin, y, "PROFESSIONAL RESUME")

    y -= 35
    pdf.setFont("Helvetica", 10)

    for paragraph in resume_text.split("\n"):
        paragraph = paragraph.strip()

        if not paragraph:
            y -= 10
            continue

        lines = textwrap.wrap(paragraph, width=95)

        for line in lines:
            if y < margin:
                pdf.showPage()
                y = height - margin
                pdf.setFont("Helvetica", 10)

            safe_line = line.encode(
                "latin-1", errors="replace"
            ).decode("latin-1")

            pdf.drawString(margin, y, safe_line)
            y -= 15

    pdf.save()
    buffer.seek(0)

    return buffer


if st.button("Generate AI Resume", type="primary"):

    if not name or not email or not skills:
        st.warning("Please enter Name, Email and Skills.")

    else:
        prompt = f"""
Create a professional and ATS-friendly resume.

Use only the information provided below.
Do not invent qualifications, experience, achievements,
certifications, or personal details.

Personal Information:
Name: {name}
Email: {email}
Phone: {phone}
Address: {address}

Professional Information:
Career Objective: {career}
Education: {education}
Skills: {skills}
Work Experience: {experience}
Projects: {projects}

Instructions:
1. Use professional English.
2. Organize information into clear sections.
3. Improve grammar and wording.
4. Make the resume ATS-friendly.
5. Use clear headings and bullet points.
6. Do not invent missing information.
7. Keep the resume concise and professional.
"""

        try:
            with st.spinner("AI is creating your professional resume..."):

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

                resume_text = response.text

                if not resume_text:
                    st.error("AI returned an empty response. Please try again.")
                    st.stop()

                st.session_state["resume_text"] = resume_text

        except Exception as e:
            st.error(f"AI Error: {e}")


if "resume_text" in st.session_state:

    resume_text = st.session_state["resume_text"]

    st.success("AI Resume Generated Successfully!")

    st.subheader("Your Professional Resume")

    st.markdown(resume_text)

    pdf_file = create_pdf(resume_text)

    st.download_button(
        label="📥 Download Resume PDF",
        data=pdf_file,
        file_name="Professional_Resume.pdf",
        mime="application/pdf"
    )
