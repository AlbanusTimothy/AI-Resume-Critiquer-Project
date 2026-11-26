
import streamlit as st
import PyPDF2
import io
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title ="AI Resume Critiquer", page_icon ="📃", layout ="centered")

st.title("Ai Resume Critiquer")
st.markdown("upload your resume and get Ai powered feedback tailored to your needs!")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


uploaded_file = st.file_uploader("upload your resume (PDF or TXT)",type = ["pdf","txt"])
job_role=st.text_input("enter the job role you are targetting(optional)")


analyze = st.button("annalyze Resume")

def extract_text_from_pdf(pdf_file):
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in pdf_reader.pages:
        text+=page.extract_text() + "\n"
    return text    


def extract_text_from_file(uploaded_file):
    if uploaded_file.type== "application/pdf":
        return  extract_text_from_pdf(io.BytesIO(uploaded_file.read()))
    return uploaded_file.read().decode("utf-8")

if analyze and uploaded_file:
    try:
        file_content = extract_text_from_file(uploaded_file)
        if not file_content.strip():
            st.error("File does not have any content...")
            st.stop()
        prompt = f""" please annalyse this resume and provide contsructive feedback.
        Focus on the following aspects:
        1.Content Clarity and impact
        2.Skills presentation
        3.Experience descriptions
        4.Specific improvements for {job_role if job_role else 'general job applications'}
        Resume Content:
        {file_content}
        
        Please provide your annalysis in a clear,structured format with specific recommendations."""

        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="chatgpt-4o-latest",
            messages=[
                {"role": "system", "content": "you are an exper resume reviewer with years of experience in HR and recruitment."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1000
        )
        st.markdown("### Analysis Results")
        st.markdown(response.choices[0].message.content)

    except Exception as e:
        st.error(f"An error occured: {str(e)}")
