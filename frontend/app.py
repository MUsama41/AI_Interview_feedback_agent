import streamlit as st
import requests

st.set_page_config(page_title="ATS Job Match", layout="centered")

try:
    with open("frontend/assets/styles.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
except:
    pass

st.title("Job Match Application")
st.subheader("Upload files for analysis")

resume_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
jd_file = st.file_uploader("Upload Job Description (PDF)", type=["pdf"])
video_file = st.file_uploader("Upload Introduction Video (MP4)", type=["mp4"])

if st.button("Analyze Candidate"):
    if resume_file and jd_file and video_file:
        with st.spinner("Processing... This may take a few minutes."):
            files = {
                "resume": (resume_file.name, resume_file.getvalue(), "application/pdf"),
                "jd": (jd_file.name, jd_file.getvalue(), "application/pdf"),
                "video": (video_file.name, video_file.getvalue(), "video/mp4")
            }
            try:
                response = requests.post("http://backend:8000/analyze", files=files)
                if response.status_code == 200:
                    report = response.json().get("report")
                    st.success("Analysis Complete!")
                    st.markdown("### 📝 Evaluation Report")
                    st.markdown(report)
                else:
                    st.error(f"Error: {response.status_code}")
            except Exception as e:
                st.error(f"Backend unreachable: {str(e)}")
    else:
        st.warning("Please upload all required files.")
