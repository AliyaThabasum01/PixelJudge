
import streamlit as st
import plotly.graph_objects as go
from PIL import Image
from google import genai
from google.genai import types
import io

# ---------------- CONFIG ----------------
st.set_page_config(
    page_title="PixelJudge | AI Design Critic",
    page_icon="🎨",
    layout="wide"
)

# ---------------- THEME ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background: #090B12;
    color: #F4F3FA;
}
section[data-testid="stSidebar"] {
    background: #111421;
    border-right: 1px solid #292D40;
}
.hero {
    padding: 35px;
    border-radius: 22px;
    border: 1px solid #34304F;
    background: linear-gradient(120deg, #21183B, #101D35);
    margin-bottom: 25px;
}
.hero h1 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 46px;
    color: white;
    margin: 0;
}
.hero p {
    color: #B5B2CE;
    font-size: 16px;
}
.metric {
    background: #151A2A;
    border: 1px solid #30364C;
    border-radius: 16px;
    padding: 20px;
}
.metric-label {
    color: #A5ABC0;
    font-size: 13px;
}
.metric-value {
    color: #B7A1FF;
    font-size: 30px;
    font-weight: 700;
}
div.stButton > button {
    background: linear-gradient(90deg, #7957F5, #A45DF5);
    border: none;
    border-radius: 10px;
    color: white;
    font-weight: 700;
    min-height: 45px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- STATE ----------------
if "report" not in st.session_state:
    st.session_state.report = None

if "score" not in st.session_state:
    st.session_state.score = None

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## 🎨 PixelJudge")
    st.caption("AI DESIGN INTELLIGENCE")
    st.divider()

    api_key = st.text_input(
        "Gemini API Key",
        type="password"
    )

    st.markdown(
        "[Get your API key](https://aistudio.google.com/apikey)"
    )

    st.divider()
    st.markdown("### Evaluation Categories")
    st.write("🎨 Visual Design")
    st.write("📐 Layout & Spacing")
    st.write("🔤 Typography")
    st.write("🧭 User Experience")
    st.write("♿ Accessibility")
    st.write("✨ Design Consistency")

    st.divider()
    st.caption("PixelJudge • Your AI Design Critic")

# ---------------- HEADER ----------------
st.markdown("""
<div class="hero">
    <h1>Design deserves a second opinion.</h1>
    <p>Upload your interface. Let AI inspect its design,
    uncover UX problems and suggest meaningful improvements.</p>
</div>
""", unsafe_allow_html=True)

# ---------------- UPLOAD ----------------
st.markdown("### 01 / Upload Your Design")

uploaded_file = st.file_uploader(
    "Upload a website or app screenshot",
    type=["png", "jpg", "jpeg", "webp"],
    help="Upload a clear screenshot of your UI."
)

design_context = st.text_area(
    "Tell us about your design (optional)",
    placeholder="Example: This is a mobile shopping app homepage designed for young adults.",
    height=90
)

# ---------------- PREVIEW ----------------
if uploaded_file:
    image = Image.open(uploaded_file).convert("RGB")

    col1, col2 = st.columns([1.5, 1])

    with col1:
        st.markdown("### Your Uploaded Design")
        st.image(image, use_container_width=True)

    with col2:
        st.markdown("### Image Information")
        st.write(f"**Width:** {image.width}px")
        st.write(f"**Height:** {image.height}px")
        st.write(f"**Format:** {uploaded_file.type}")
        st.write(f"**Size:** {uploaded_file.size / 1024:.1f} KB")

    # ---------------- ANALYSIS ----------------
    st.markdown("### 02 / AI Design Evaluation")

    if st.button("⚡ Judge My Design", use_container_width=True):

        if not api_key.strip():
            st.warning("Enter your Gemini API key in the sidebar.")
        else:
            prompt = f"""
You are PixelJudge, an expert UI/UX designer and design critic.

Analyze the uploaded interface screenshot.

Additional context:
{design_context if design_context else "No additional context provided."}

Evaluate these six categories:
1. Visual Design
2. Layout and Spacing
3. Typography
4. User Experience
5. Accessibility
6. Design Consistency

Give each category a score from 0 to 100.

Then calculate an overall score as the average of the six category scores.

Use this exact report structure:

# PIXELJUDGE DESIGN REPORT

## Overall Score
Score: XX/100

## Category Scores
- Visual Design: XX/100
- Layout and Spacing: XX/100
- Typography: XX/100
- User Experience: XX/100
- Accessibility: XX/100
- Design Consistency: XX/100

## Design Strengths
List specific positive observations.

## Design Weaknesses
Identify visible problems.

## UX Problems
Explain usability issues and confusing interactions that can reasonably be inferred from the screenshot.

## Improvement Recommendations
Give practical, prioritized suggestions.

## Professional Verdict
Provide a short, balanced conclusion.

IMPORTANT:
- Judge only what is visible.
- Never invent interactions or hidden functionality.
- Do not claim accessibility compliance from a screenshot alone.
- Be constructive and specific.
- Make scores fair, not artificially high.
"""

            try:
                client = genai.Client(api_key=api_key)

                with st.spinner("PixelJudge is inspecting your design..."):
                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=[
                            prompt,
                            types.Part.from_bytes(
                                data=uploaded_file.getvalue(),
                                mime_type=uploaded_file.type
                            )
                        ]
                    )

                report = response.text

                if not report:
                    st.error("The AI returned an empty report. Please try again.")
                else:
                    st.session_state.report = report
                    st.session_state.design_name = uploaded_file.name
                    st.success("Your design evaluation is ready!")

            except Exception as error:
                st.error(f"Analysis failed: {error}")

# ---------------- RESULTS ----------------
if st.session_state.report:

    st.divider()
    st.markdown("### 03 / Your Design Report")

    report = st.session_state.report

    st.markdown(report)

    # Extract overall score from the AI report
    import re

    match = re.search(
        r"Overall Score\s*\n?\s*Score:\s*(\d{1,3})\s*/\s*100",
        report,
        re.IGNORECASE
    )

    if match:
        score = min(100, int(match.group(1)))

        st.markdown("### Your Design Score")

        col1, col2 = st.columns([1, 2])

        with col1:
            st.markdown(f"""
            <div class="metric">
                <div class="metric-label">OVERALL DESIGN SCORE</div>
                <div class="metric-value">{score}/100</div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=score,
                number={"suffix": "/100"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#A78BFA"},
                    "bgcolor": "#20263A",
                    "borderwidth": 0
                }
            ))

            fig.update_layout(
                paper_bgcolor="#090B12",
                font_color="white",
                height=250,
                margin=dict(t=25, b=10, l=25, r=25)
            )

            st.plotly_chart(fig, use_container_width=True)

    st.download_button(
        "⬇️ Download Design Report",
        data=report,
        file_name="PixelJudge_Report.md",
        mime="text/markdown"
    )

# ---------------- FOOTER ----------------
st.divider()
st.markdown(
    "<center style='color:#777F98'>PIXELJUDGE • YOUR AI DESIGN CRITIC</center>",
    unsafe_allow_html=True
)
