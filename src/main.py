import os
import sys
import json
from io import BytesIO

import random 
import PyPDF2
import streamlit as st
from uuid import uuid4
from dotenv import load_dotenv

from config import *
from utilities import save_pdfs, generate_fake_summary
from groq_infrence import groq_infr

random.seed(10)
load_dotenv()

# Simple JSON-based storage (no external dependencies!)
RESUME_DB_PATH = os.path.join(os.path.dirname(__file__), "resume_db.json")


def load_resume_db():
    """Load resumes from JSON file"""
    if os.path.exists(RESUME_DB_PATH):
        with open(RESUME_DB_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"resumes": []}


def save_resume_db(db):
    """Save resumes to JSON file"""
    with open(RESUME_DB_PATH, 'w', encoding='utf-8') as f:
        json.dump(db, f, indent=2, ensure_ascii=False)


def clear_message():
    st.session_state.resume_list = []
    st.session_state.chat_history = [{"role": "assistant", "content": "Welcome! Upload resumes to get started."}]


def upload_resume():
    if st.session_state.resume_uploaded is not None:
        db = load_resume_db()
        
        with st.spinner('Processing the uploaded resumes. This may take a while...'):
            for file in st.session_state.resume_uploaded:
                try:
                    bytes_data = file.read()
                    resume_text = extract_text(bytes_data)
                    
                    if not resume_text.strip():
                        st.warning(f"Could not extract text from {file.name}")
                        continue
                    
                    # Use Groq for summarization
                    summary_data = summarize_resume_groq(resume_text)
                    
                    # Store in database
                    resume_entry = {
                        "id": str(uuid4()),
                        "filename": str(file.name),
                        "summary": summary_data,
                        "raw_text": resume_text[:5000]  # Store first 5000 chars
                    }
                    
                    # Check if resume already exists (by filename)
                    existing = [r for r in db["resumes"] if r["filename"] == file.name]
                    if existing:
                        # Update existing
                        for r in db["resumes"]:
                            if r["filename"] == file.name:
                                r.update(resume_entry)
                    else:
                        db["resumes"].append(resume_entry)
                    
                    st.success(f"✅ Processed: {file.name}")
                    with st.expander(f"Summary: {file.name}"):
                        st.write(summary_data)
                    
                    save_pdfs(data=bytes_data, file_name=str(file.name), st=st)
                    
                except Exception as error:
                    st.error(f"Error processing {file.name}: {error}")
                    print(f"Error processing resume: {error}")
            
            # Save database
            save_resume_db(db)
            st.success(f"✅ Database updated! Total resumes: {len(db['resumes'])}")


def extract_text(file_data):
    try:
        pdf_stream = BytesIO(file_data)
        pdf_reader = PyPDF2.PdfReader(pdf_stream)
        text = ""
        for page in pdf_reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
        return text
    except UnicodeDecodeError:
        st.error("Error: Could not decode PDF. Please try a different file.")
        return ""
    except Exception as e:
        st.error(f"An error occurred while extracting text: {e}")
        return ""


def summarize_resume_groq(resume_text):
    """Summarize resume using Groq (free, fast LLM API)"""
    prompt = f"""
Analyze the following resume and generate a concise summary covering these aspects:

1. **Professional Experience**: Key roles, companies, and achievements
2. **Technical Skills**: Programming languages, tools, frameworks, technologies
3. **Education**: Degrees, institutions, and relevant certifications

Resume Content:
{resume_text[:8000]}

Provide a structured summary that would help a recruiter quickly understand this candidate's profile.
"""
    
    sys_instruction = "You are an expert HR assistant specialized in resume analysis. Provide clear, concise summaries."
    
    try:
        summary_text = groq_infr(sys_prompt=sys_instruction, message=prompt)
        return summary_text
    except Exception as e:
        st.warning(f"Groq API error: {e}. Using basic extraction.")
        return resume_text[:500] + "..."


def upload_job_req():
    """Process job requirement and find matching resumes"""
    if st.session_state.job_req_uploaded is not None:
        try:
            bytes_data = st.session_state.job_req_uploaded.read()
            job_req_text = extract_text(bytes_data)
            
            if not job_req_text.strip():
                st.error("Could not extract text from job requirement PDF")
                return
                
            st.info(f"📋 Job Requirement: {st.session_state.job_req_uploaded.name}")
            
            # Search for matching resumes
            find_matching_resumes(job_req_text)
            
        except Exception as error:
            st.error(f"Error processing job requirement: {error}")


def find_matching_resumes(job_req_text):
    """Find resumes matching the job requirement using AI"""
    db = load_resume_db()
    
    if not db["resumes"]:
        st.warning("No resumes in database. Please upload some resumes first.")
        return
    
    # Use Groq to rank resumes
    resumes_info = "\n\n".join([
        f"Resume {i+1} - {r['filename']}:\n{r['summary'][:1000]}"
        for i, r in enumerate(db["resumes"])
    ])
    
    prompt = f"""
You are an expert recruiter. Analyze these resumes against the job requirement and rank them.

JOB REQUIREMENT:
{job_req_text[:3000]}

AVAILABLE RESUMES:
{resumes_info}

Rank the resumes from best to worst match. For each resume, provide:
1. Match score (1-10)
2. Key matching skills
3. Potential gaps

Be concise but thorough.
"""
    
    with st.spinner("Analyzing resumes against job requirements..."):
        try:
            response = groq_infr(
                sys_prompt="You are an expert HR recruiter specialized in matching candidates to jobs.",
                message=prompt
            )
            
            st.subheader("🎯 Resume Matching Results")
            st.write(response)
            
        except Exception as e:
            st.error(f"Error analyzing resumes: {e}")


def analyze_profiles():
    """Analyze all stored profiles"""
    db = load_resume_db()
    
    if db["resumes"]:
        st.subheader("📊 Stored Profiles")
        st.write(f"Total resumes in database: **{len(db['resumes'])}**")
        
        for i, resume in enumerate(db["resumes"]):
            with st.expander(f"{i+1}. {resume['filename']}"):
                st.write(resume['summary'])
    else:
        st.info("No resumes stored yet. Upload some resumes to get started!")


def clear_database():
    """Clear all stored resumes"""
    save_resume_db({"resumes": []})
    st.session_state.chat_history = [{"role": "assistant", "content": "Database cleared! Upload new resumes to get started."}]
    st.success("Database cleared!")


# Initialize session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [{"role": "assistant", "content": "Welcome! Upload resumes to get started."}]

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    st.subheader("📄 Upload Resumes")
    st.file_uploader(
        "Select PDF files", 
        type=["pdf"], 
        key="resume_uploaded", 
        on_change=upload_resume, 
        accept_multiple_files=True
    )
    
    st.divider()
    
    st.subheader("📋 Job Matching")
    st.file_uploader(
        "Upload job requirement", 
        type=["pdf"], 
        key="job_req_uploaded", 
        on_change=upload_job_req
    )
    
    st.divider()
    
    col1, col2 = st.columns(2)
    with col1:
        st.button("📊 View All", on_click=analyze_profiles)
    with col2:
        st.button("🗑️ Clear DB", on_click=clear_database)
    
    # Show database stats
    db = load_resume_db()
    st.caption(f"📁 {len(db['resumes'])} resumes stored")


def main():
    st.title("🎯 Resume Screener")
    st.caption("AI-powered resume screening using Groq LLM")
    
    # Display chat history
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.write(message["content"])
    
    # Chat input
    user_query = st.chat_input("Ask about resumes or job matching...")
    
    if user_query:
        # Add user message
        st.session_state.chat_history.append({"role": "user", "content": user_query})
        
        with st.chat_message("user"):
            st.write(user_query)
        
        # Generate response using Groq
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                db = load_resume_db()
                
                # Build context from resumes
                context = ""
                if db["resumes"]:
                    context = "\n\n".join([
                        f"Resume: {r['filename']}\n{r['summary'][:800]}"
                        for r in db["resumes"][:5]  # Top 5 resumes
                    ])
                
                prompt = f"""Based on the following resume information, answer the user's question.

Resume Database ({len(db['resumes'])} resumes):
{context if context else "No resumes uploaded yet."}

User Question: {user_query}

Provide a helpful, concise response. If the user asks about specific skills or candidates, reference the relevant resumes."""
                
                try:
                    response = groq_infr(
                        sys_prompt="You are a helpful HR assistant analyzing resumes. Be concise and helpful.",
                        message=prompt
                    )
                except Exception as e:
                    response = f"I encountered an error: {e}. Please check your Groq API key in the .env file."
                
                st.write(response)
                st.session_state.chat_history.append({"role": "assistant", "content": response})


if __name__ == "__main__":
    main()
