import streamlit as st
import PyPDF2
import time
import re
import base64   # <-- ADDED

# ---- Background Image ----  (ADDED)
def add_bg_from_local(image_file):
    with open(image_file, "rb") as img:
        encoded_img = base64.b64encode(img.read()).decode()

    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("data:image/png;base64,{encoded_img}");
            background-size: cover;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )
# ---------------- Functions ----------------
def summarize_text(text, ratio=0.3):
    """
    Simple extractive summarizer:
    Scores sentences by word frequency and returns top sentences based on ratio.
    """
    if len(text.split(".")) < 2:
        return "Text too short to summarize. Please provide longer text."
    
    # Clean text
    text = re.sub(r'\s+', ' ', text)
    
    # Split into sentences
    sentences = text.split(". ")
    words = text.split()
    
    # Frequency table
    freq_table = {}
    for word in words:
        word = word.lower()
        if word in freq_table:
            freq_table[word] += 1
        else:
            freq_table[word] = 1

    # Score sentences
    sentence_scores = {}
    for sentence in sentences:
        sentence_lower = sentence.lower()
        for word in freq_table:
            if word in sentence_lower:
                if sentence in sentence_scores:
                    sentence_scores[sentence] += freq_table[word]
                else:
                    sentence_scores[sentence] = freq_table[word]

    # Sort sentences
    import heapq
    select_length = max(1, int(len(sentences) * ratio))
    summary_sentences = heapq.nlargest(select_length, sentence_scores, key=sentence_scores.get)
    summary = ". ".join(summary_sentences)
    if not summary.endswith("."):
        summary += "."
    return summary

def read_pdf(file):
    pdf_text = ""
    try:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            pdf_text += page.extract_text() + "\n"
    except Exception as e:
        return f"Error reading PDF: {e}"
    return pdf_text

# ---------------- Page Config ----------------
st.set_page_config(
    page_title="SumItUp",
    page_icon="📝",
    layout="wide"
)

# ---- Activate Background Image ---- (ADDED)
add_bg_from_local("3.jpg")   # ← put your file name here (bg.jpg, bg.png, etc.)

# ---------------- Custom CSS ----------------
st.markdown("""
<style>
body {background: linear-gradient(to right, #f5f7fa, #c3cfe2);}
h1, h2, h3 {text-align: center;}
.stButton>button {background: linear-gradient(to right,#6a11cb,#2575fc); color:white; border-radius:10px; height:50px; font-size:16px;}
.stTextArea textarea {background-color:#ffffff; border-radius:10px; padding:10px;}
.stSlider>div>div {color:#2E86C1;}
.stDownloadButton>button {background-color:#117A65; color:white; border-radius:10px;}
</style>
""", unsafe_allow_html=True)

# ---------------- Sidebar ----------------
st.sidebar.title("📝 SumItUp Menu")
st.sidebar.info("Simple Extractive Text Summarizer | Works Offline")

# ---------------- Title ----------------
st.title("📝 SumItUp")
st.subheader("Extractive Text Summarizer - Mobile & Laptop Friendly")

# ---------------- Collapsible Input Section ----------------
with st.expander("✏️ Input Section"):
    input_type = st.radio("Choose input type:", ["Paste Text", "Upload PDF"], horizontal=True)
    if input_type == "Paste Text":
        user_text = st.text_area("🖊️ Enter or paste your text here:", height=200)
        st.caption(f"Character count: {len(user_text)}")
    else:
        uploaded_file = st.file_uploader("📄 Upload PDF", type=["pdf"])
        if uploaded_file is not None:
            user_text = read_pdf(uploaded_file)
            st.success("✅ PDF successfully read!")
        else:
            user_text = ""

# ---------------- Summary Settings ----------------
with st.expander("⚙️ Summary Settings", expanded=True):
    ratio = st.slider("Summary Length Ratio", 0.1, 0.5, 0.3)

# ---------------- Generate Summary ----------------
if st.button("✨ Generate Summary"):
    if not user_text.strip():
        st.warning("⚠️ Please enter text or upload a PDF first!")
    else:
        # Progress bar
        my_bar = st.progress(0)
        for percent_complete in range(100):
            time.sleep(0.005)
            my_bar.progress(percent_complete + 1)

        summary = summarize_text(user_text, ratio)

        # ---------------- Summary Output ----------------
        with st.expander("📌 Summary Output", expanded=True):
            st.text_area("💡 Your Summary", value=summary, height=250)
            st.download_button("💾 Download Summary", summary, file_name="summary.txt")
            st.balloons()
