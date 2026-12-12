import os
import streamlit as st
from pypdf import PdfReader
from groq import Groq

# Initialize Groq Client (reads from GROQ_API_KEY env var or .streamlit/secrets.toml)
api_key = os.environ.get("GROQ_API_KEY") or st.secrets.get("GROQ_API_KEY", None)
client = Groq(api_key=api_key)

st.set_page_config(page_title="SignSafe AI", page_icon="🤖", layout="wide")

# --- CUSTOM STYLING (SHINY LIGHT RED THEME + CENTERED LARGE TITLE) ---
st.markdown("""
<style>
    /* Main page with shiny glossy light-red/rose gradient & radial light sheen */
    .stApp {
        background: 
            radial-gradient(circle at 18% 12%, rgba(255, 255, 255, 0.92) 0%, rgba(255, 255, 255, 0) 42%),
            radial-gradient(circle at 85% 82%, rgba(254, 202, 202, 0.60) 0%, rgba(254, 202, 202, 0) 50%),
            linear-gradient(135deg, #fef2f2 0%, #fee2e2 48%, #fecaca 100%) !important;
        background-attachment: fixed !important;
        color: #0f172a !important;
    }

    /* Translucent top header bar */
    [data-testid="stHeader"] {
        background: rgba(254, 242, 242, 0.78) !important;
        backdrop-filter: blur(8px);
    }

    /* Left sidebar with matching glossy soft-red tint */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #fee2e2 0%, #fecaca 100%) !important;
        border-right: 1px solid #fca5a5;
    }
    [data-testid="stSidebar"] * {
        color: #0f172a !important;
    }

    /* Sidebar & form inputs */
    [data-testid="stSidebar"] textarea,
    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    [data-testid="stForm"] input {
        background-color: rgba(255, 255, 255, 0.94) !important;
        color: #0f172a !important;
        border: 1px solid #f87171 !important;
    }

    /* Frosted glass look for expanders, alerts, and chat messages */
    [data-testid="stExpander"],
    [data-testid="stChatMessage"],
    [data-testid="stMetric"] {
        background-color: rgba(255, 255, 255, 0.82) !important;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(252, 165, 165, 0.85) !important;
        border-radius: 12px !important;
        padding: 0.75rem 1rem !important;
        box-shadow: 0 4px 14px rgba(220, 38, 38, 0.08);
    }

    /* Primary button in glossy crimson red */
    button[kind="primary"] {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%) !important;
        border: none !important;
        color: #ffffff !important;
        box-shadow: 0 3px 10px rgba(220, 38, 38, 0.25);
    }
    button[kind="primary"]:hover {
        background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%) !important;
    }

    /* Centered Header Banner with Big Title */
    .main-header {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.94) 0%, rgba(254, 226, 226, 0.90) 55%, rgba(254, 202, 202, 0.94) 100%);
        padding: 1.6rem 2rem;
        border-radius: 16px;
        border-top: 5px solid #dc2626;
        border-left: 1px solid #fca5a5;
        border-right: 1px solid #fca5a5;
        border-bottom: 1px solid #fca5a5;
        box-shadow: 0 8px 24px rgba(220, 38, 38, 0.14);
        margin-bottom: 1.5rem;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
    }
    .title-row {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 1rem;
    }
    .main-header h1 {
        margin: 0;
        color: #7f1d1d;
        font-size: 3.2rem;
        font-weight: 800;
        letter-spacing: -0.5px;
    }
    .main-header p {
        margin: 0.5rem 0 0 0;
        color: #991b1b;
        font-size: 1.15rem;
        font-weight: 500;
    }
    .bot-badge {
        background: linear-gradient(145deg, #ffffff, #fee2e2);
        border: 2px solid #f87171;
        border-radius: 50%;
        width: 62px;
        height: 62px;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 4px 12px rgba(220, 38, 38, 0.2);
    }
</style>

<div class="main-header">
    <div class="title-row">
        <div class="bot-badge" title="SignSafe AI Agent">
            <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#dc2626" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <rect x="3" y="11" width="18" height="10" rx="2" fill="#fee2e2"/>
                <circle cx="12" cy="5" r="2" fill="#dc2626"/>
                <path d="M12 7v4"/>
                <line x1="8" y1="16" x2="8" y2="16" stroke-width="3"/>
                <line x1="16" y1="16" x2="16" y2="16" stroke-width="3"/>
                <path d="M9 19h6"/>
            </svg>
        </div>
        <h1>SignSafe AI</h1>
    </div>
    <p>Know what you sign, know what you do — Intelligent Contract & T&C Risk Agent</p>
</div>
""", unsafe_allow_html=True)

# --- DEMO SAMPLE PRESETS ---
SAMPLES = {
    "None (Enter my own)": "",
    "🔴 High Risk Subscription T&C": (
        "TERMS OF SERVICE & SUBSCRIPTION AGREEMENT\n"
        "By clicking 'I Agree' or accessing our platform, you enroll in a recurring annual membership billed at "
        "$199.99 per year with automatic renewal unless canceled in writing via certified mail 60 days prior to the "
        "renewal date. All charges, deposits, and subscription fees are strictly non-refundable under any circumstances.\n"
        "We reserve the right, at our sole discretion and without notice, to modify pricing, suspend your account, or "
        "sell and share your personal browsing history, contact list, and uploaded content with third party advertising "
        "partners. You grant us a worldwide, perpetual, irrevocable license to monetize any content you upload.\n"
        "Furthermore, you agree to indemnify and hold the company harmless from all claims, waive your right to a jury "
        "trial or class action waiver participation, and resolve any disputes exclusively through binding arbitration."
    ),
    "🟡 Caution Rental Lease": (
        "RESIDENTIAL RENTAL AGREEMENT\n"
        "Tenant agrees to pay monthly rent of $1,500 due on the 1st of each month, with a $75 late fee applied after "
        "a 5-day grace period. Security deposit of $1,500 is refundable within 30 days of move-out, minus documented "
        "repair costs beyond normal wear and tear. This lease will auto-renew on a month-to-month basis unless either "
        "party gives 30 days' written notice. Early termination by the Tenant requires payment of a two-month lease break fee."
    ),
    "🟢 Safe User Agreement": (
        "STANDARD USER AGREEMENT\n"
        "Welcome to OpenNotes. You retain 100% ownership and copyright of all notes, files, and content you create on "
        "our platform. We never sell your personal data to third parties and only process your information to provide "
        "and secure the service. Monthly plans cost $9/month and can be canceled anytime with one click in your account "
        "settings; if you cancel within 14 days of any payment, you receive a full refund."
    ),
}

# --- OBJECTIVE 2: DETERMINISTIC RISK SCANNER ---
def scan_legal_red_flags(document_text: str) -> dict:
    red_flag_terms = {
        "auto-renew": "Automatic subscription renewal",
        "automatic renewal": "Automatic subscription renewal",
        "arbitration": "Mandatory arbitration (waives right to sue in court)",
        "class action waiver": "Waives right to join a class-action lawsuit",
        "non-refundable": "Strict no-refund policy",
        "sole discretion": "Company can change terms or terminate anytime",
        "third party": "Potential data sharing with third parties",
        "indemnify": "Shifts legal liability onto the user",
        "irrevocable": "Permanent grant of rights (e.g., to your content/data)",
        "without notice": "Changes can happen without warning you",
    }

    text_lower = document_text.lower()
    detected_flags = [
        f"{term.upper()}: {explanation}"
        for term, explanation in red_flag_terms.items()
        if term in text_lower
    ]

    penalty = len(detected_flags) * 1.2
    baseline_score = max(1.0, round(10.0 - penalty, 1))

    if baseline_score >= 8.0:
        verdict = "SAFE TO SIGN"
        level = "safe"
    elif baseline_score >= 5.0:
        verdict = "PROCEED WITH CAUTION"
        level = "caution"
    else:
        verdict = "HIGH RISK"
        level = "danger"

    return {
        "flag_count": len(detected_flags),
        "baseline_safety_score": baseline_score,
        "verdict": verdict,
        "level": level,
        "detected_keywords": detected_flags,
    }


def extract_pdf_text(uploaded_file) -> str:
    reader = PdfReader(uploaded_file)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


SYSTEM_PROMPT = """
You are SignSafe AI, an intelligent legal-risk analysis agent helping users decide 
whether contracts, leases, or Terms & Conditions documents are safe to sign.

Rules:
1. Tailor your risk analysis specifically to the user's selected role (e.g., Tenant, Freelancer, Student, App User).
2. Give a clear Verdict based on the risk scan and document context:
   - 🟢 SAFE TO SIGN (Score 8–10)
   - 🟡 PROCEED WITH CAUTION (Score 5–7.9)
   - 🔴 HIGH RISK / DO NOT SIGN WITHOUT CHANGES (Score 1–4.9)
3. Whenever a document is NOT safe to sign (Score below 8.0), explicitly explain **WHY it is dangerous to sign** in plain, everyday terms (e.g., financial traps, losing court rights, or giving away IP/data).
4. Quote exact risky sentences from the document(s) in blockquotes before explaining their real-world impact.
5. When comparing two documents, clearly state which document is safer, explain why the other is unsafe, and highlight major differences in a Markdown table.
6. Answer all follow-up user questions strictly based on the uploaded document(s).
7. End initial reports with a brief reminder that you are an AI assistant, not a lawyer.
"""


def ask_groq(api_messages: list) -> str:
    try:
        if "groq_model" not in st.session_state:
            available = [
                m.id for m in client.models.list().data
                if "whisper" not in m.id and "guard" not in m.id and "tts" not in m.id
            ]
            available.sort(key=lambda x: (0 if "llama" in x.lower() else 1, x))
            st.session_state.groq_model = available[0]

        completion = client.chat.completions.create(
            model=st.session_state.groq_model,
            messages=api_messages,
            temperature=0.2,
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"⚠️ **AI Error:** {str(e)}"


# --- LEFT SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Analysis Mode")
    analysis_mode = st.radio("Select mode:", ["Single Document", "Compare Two Documents"])

    st.header("👤 User Role Lens")
    user_role = st.selectbox(
        "I am signing as a:",
        ["Everyday App User", "Tenant / Renter", "Freelancer / Creator", "Student / Intern"],
    )

    st.header("📄 Document Input")
    input_method = st.radio("Input source:", ["Paste Text", "Upload PDF"])

    raw_text_a = ""
    raw_text_b = ""

    if analysis_mode == "Single Document":
        if input_method == "Upload PDF":
            uploaded_file = st.file_uploader("Upload Contract / T&C (PDF)", type=["pdf"])
            if uploaded_file:
                raw_text_a = extract_pdf_text(uploaded_file)
                st.success(f"Loaded {len(raw_text_a):,} characters.")
        else:
            preset_choice = st.selectbox("Quick Demo Preset:", list(SAMPLES.keys()))
            raw_text_a = st.text_area(
                "Paste Terms & Conditions or Contract text:",
                value=SAMPLES[preset_choice],
                height=180,
            )
    else:
        st.subheader("Document A (Option 1)")
        if input_method == "Upload PDF":
            file_a = st.file_uploader("Upload Document A (PDF)", type=["pdf"], key="pdf_a")
            if file_a:
                raw_text_a = extract_pdf_text(file_a)
        else:
            preset_a = st.selectbox("Preset A:", list(SAMPLES.keys()), index=1, key="pre_a")
            raw_text_a = st.text_area("Paste Document A text:", value=SAMPLES[preset_a], height=120, key="txt_a")

        st.subheader("Document B (Option 2)")
        if input_method == "Upload PDF":
            file_b = st.file_uploader("Upload Document B (PDF)", type=["pdf"], key="pdf_b")
            if file_b:
                raw_text_b = extract_pdf_text(file_b)
        else:
            preset_b = st.selectbox("Preset B:", list(SAMPLES.keys()), index=3, key="pre_b")
            raw_text_b = st.text_area("Paste Document B text:", value=SAMPLES[preset_b], height=120, key="txt_b")

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        analyze_btn = st.button("🔍 Analyze", type="primary", use_container_width=True)
    with col_btn2:
        clear_btn = st.button("🗑️ Clear", use_container_width=True)

    if clear_btn:
        st.session_state.clear()
        st.rerun()

    st.divider()
    st.markdown("**🎯 Core Objectives**")
    st.caption("1. Plain-English Translation\n2. Role-Aware Red-Flag Scoring\n3. Multi-Doc Comparison & Q&A")

# --- SESSION STATE ---
if "report_md" not in st.session_state:
    st.session_state.report_md = ""
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []
if "api_history" not in st.session_state:
    st.session_state.api_history = []
if "has_doc" not in st.session_state:
    st.session_state.has_doc = False
if "active_mode" not in st.session_state:
    st.session_state.active_mode = "Single Document"
if "scan_result_a" not in st.session_state:
    st.session_state.scan_result_a = None
if "scan_result_b" not in st.session_state:
    st.session_state.scan_result_b = None

# --- RUN INITIAL SCAN ---
if analyze_btn:
    if analysis_mode == "Single Document" and raw_text_a.strip():
        with st.spinner(f"Analyzing document for a {user_role}..."):
            st.session_state.has_doc = True
            st.session_state.active_mode = "Single Document"
            scan_a = scan_legal_red_flags(raw_text_a)
            st.session_state.scan_result_a = scan_a
            st.session_state.scan_result_b = None
            st.session_state.chat_messages = []

            analysis_prompt = f"""
            User Role: {user_role}
            Automated Keyword Scan Results: {scan_a}

            Using the scan results above and the document text below, generate a clear report tailored to a {user_role}:
            ### 🚨 Why This Document Is (or Isn't) Safe to Sign
            (Directly explain in 2–4 plain-English sentences the biggest real-world consequences if a {user_role} signs this today.)
            ### 📝 Objective 1: Plain-English Summary (What You Are Agreeing To)
            (3–5 clear bullet points)
            ### ⚠️ Objective 2: Clause-by-Clause Red Flags & Real-World Impact
            (Quote exact risky sentences in blockquotes, explain what they mean, and state the danger to a {user_role})
            ### ✅ Fair / User-Friendly Clauses
            (Highlight anything that protects the user, or state "None found")

            DOCUMENT TEXT:
            {raw_text_a[:25000]}
            """

            st.session_state.api_history = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": analysis_prompt},
            ]
            reply = ask_groq(st.session_state.api_history)
            st.session_state.api_history.append({"role": "assistant", "content": reply})
            st.session_state.report_md = reply

    elif analysis_mode == "Compare Two Documents" and raw_text_a.strip() and raw_text_b.strip():
        with st.spinner(f"Comparing Document A vs. Document B for a {user_role}..."):
            st.session_state.has_doc = True
            st.session_state.active_mode = "Compare Two Documents"
            scan_a = scan_legal_red_flags(raw_text_a)
            scan_b = scan_legal_red_flags(raw_text_b)
            st.session_state.scan_result_a = scan_a
            st.session_state.scan_result_b = scan_b
            st.session_state.chat_messages = []

            compare_prompt = f"""
            User Role: {user_role}
            Document A Scan: {scan_a}
            Document B Scan: {scan_b}

            Compare Document A and Document B for a {user_role}. Structure your response into:
            ### 🏆 Safer Choice Winner & Why the Other Is Unsafe
            (State clearly whether Document A or Document B is safer and explain why the riskier document is dangerous to sign)
            ### 📊 Side-by-Side Clause Comparison
            (Markdown table comparing Document A vs. Document B across Pricing/Refunds, Cancellation, Data/IP Rights, and Liability/Disputes)
            ### ⚠️ Key Red Flags Added or Removed
            (Quote specific clauses that make one riskier than the other)

            DOCUMENT A TEXT:
            {raw_text_a[:12500]}

            DOCUMENT B TEXT:
            {raw_text_b[:12500]}
            """

            st.session_state.api_history = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": compare_prompt},
            ]
            reply = ask_groq(st.session_state.api_history)
            st.session_state.api_history.append({"role": "assistant", "content": reply})
            st.session_state.report_md = reply
    else:
        st.warning("⚠️ Please provide text or upload PDFs in the sidebar before clicking **Analyze**.")

# ==============================================================================
# MAIN WORKSPACE: MIDDLE (EXPLANATION & INSTRUCTIONS) | RIGHT (SCORE + Q&A CHAT)
# ==============================================================================
mid_col, right_col = st.columns([1.35, 1.0], gap="large")

# --- MIDDLE COLUMN: EXPLANATION & INSTRUCTIONS ---
with mid_col:
    if st.session_state.has_doc and st.session_state.report_md:
        st.subheader("📋 Contract Risk Explanation & Analysis")
        st.markdown(st.session_state.report_md)

        with st.expander("📖 Quick Instructions & Score Legend"):
            st.markdown("""
            * **🟢 8.0 – 10.0 (Safe to Sign):** Standard, fair terms with minimal risk.
            * **🟡 5.0 – 7.9 (Proceed with Caution):** Review fees, auto-renewals, or notice rules.
            * **🔴 1.0 – 4.9 (High Risk):** Heavy liability shifts, data-selling rights, or no-refund traps.
            * Use the **Chatbot Q&A** on the right to ask specific questions or rewrite unfair clauses.
            """)
    else:
        st.subheader("🚀 Instructions: How to Use SignSafe AI")
        st.success("👈 Use the left sidebar to choose your **Mode**, **User Role**, and **Document**, then click **🔍 Analyze**.")
        st.markdown("""
        1. **Choose Analysis Mode:** Select **Single Document** to audit one contract, or **Compare Two Documents** to evaluate two offers side-by-side.
        2. **Select Your Role Lens:** Pick *Everyday App User*, *Tenant / Renter*, *Freelancer / Creator*, or *Student / Intern* so risk explanations match your real-world situation.
        3. **Provide Document Text or PDF:** Paste Terms & Conditions, choose a **Quick Demo Preset**, or upload `.pdf` files.
        4. **Review Explanation & Chat:** Read the plain-English breakdown here in the center, and check your **Safety Score** + **Ask Questions** in the right panel.
        """)

        st.markdown("#### 🚦 Safety Score Guide")
        st.markdown("""
        * **🟢 8.0 – 10.0 (Safe to Sign):** Fair, balanced terms with clear cancellation and privacy protections.
        * **🟡 5.0 – 7.9 (Proceed with Caution):** Contains moderate lock-ins, late fees, or notice periods worth reviewing.
        * **🔴 1.0 – 4.9 (High Risk / Do Not Sign):** Contains predatory clauses such as binding arbitration, hidden auto-renewals, or IP/data grabs.
        """)

# --- RIGHT COLUMN: SAFETY SCORE + ASK QUESTIONS (CHATBOT) ---
with right_col:
    st.subheader("📊 Safety Score & Verdict")

    if st.session_state.scan_result_a and st.session_state.active_mode == "Single Document":
        res = st.session_state.scan_result_a
        s1, s2 = st.columns(2)
        s1.metric("Safety Score", f"{res['baseline_safety_score']} / 10")
        s2.metric("Red Flags", f"{res['flag_count']} Detected")

        reasons_list = "\n".join(f"- {flag}" for flag in res["detected_keywords"])
        if res["level"] == "safe":
            st.success(f"🟢 **{res['verdict']}** — No major predatory clauses found.")
        elif res["level"] == "caution":
            st.warning(f"🟡 **{res['verdict']}** — Why to pause:\n\n{reasons_list}")
        else:
            st.error(f"🔴 **{res['verdict']}** — Why it is unsafe:\n\n{reasons_list}")

        report_text = f"SIGNSAFE AI REPORT ({user_role})\nVerdict: {res['verdict']} ({res['baseline_safety_score']}/10)\n\n" + st.session_state.report_md
        st.download_button(
            label="📥 Download Safety Report",
            data=report_text,
            file_name="SignSafe_AI_Report.md",
            mime="text/markdown",
            use_container_width=True,
        )

    elif st.session_state.scan_result_a and st.session_state.scan_result_b and st.session_state.active_mode == "Compare Two Documents":
        res_a = st.session_state.scan_result_a
        res_b = st.session_state.scan_result_b

        c1, c2 = st.columns(2)
        c1.metric("Doc A Score", f"{res_a['baseline_safety_score']} / 10", f"{res_a['flag_count']} flags", delta_color="inverse")
        c2.metric("Doc B Score", f"{res_b['baseline_safety_score']} / 10", f"{res_b['flag_count']} flags", delta_color="inverse")

        if res_b["baseline_safety_score"] > res_a["baseline_safety_score"]:
            st.success(f"🏆 **Document B is Safer** ({res_b['baseline_safety_score']}/10 vs. {res_a['baseline_safety_score']}/10)")
        elif res_a["baseline_safety_score"] > res_b["baseline_safety_score"]:
            st.success(f"🏆 **Document A is Safer** ({res_a['baseline_safety_score']}/10 vs. {res_b['baseline_safety_score']}/10)")
        else:
            st.info("⚖️ **Tie Score:** See the comparison table in the middle panel.")

        report_text = (
            f"SIGNSAFE AI COMPARISON ({user_role})\n"
            f"Doc A: {res_a['baseline_safety_score']}/10 | Doc B: {res_b['baseline_safety_score']}/10\n\n"
            + st.session_state.report_md
        )
        st.download_button(
            label="📥 Download Comparison Report",
            data=report_text,
            file_name="SignSafe_AI_Comparison.md",
            mime="text/markdown",
            use_container_width=True,
        )
    else:
        st.info("Scorecard will appear here once you analyze a document.")

    st.divider()

    # --- RIGHT COLUMN BOTTOM: ASK QUESTIONS (CHATBOT) ---
    st.subheader("💬 Ask SignSafe AI")

    if st.session_state.has_doc:
        q1, q2 = st.columns(2)
        quick_prompt = None
        if q1.button("❓ Cancellation rules?", use_container_width=True):
            quick_prompt = "Explain the cancellation rules, notice periods, and any penalties in detail."
        if q2.button("🔒 Data & IP rights?", use_container_width=True):
            quick_prompt = "Who owns my uploaded content/work, and can they sell or share my personal data?"

        q3, q4 = st.columns(2)
        if q3.button("⚖️ Rewrite risky clauses", use_container_width=True):
            quick_prompt = (
                "Take the top 2 most dangerous clauses and show: "
                "**Original Unfair Clause** vs. **Fair Rewritten Clause** I can propose."
            )
        if q4.button("✉️ Draft counter-email", use_container_width=True):
            quick_prompt = "Draft a polite, firm email asking them to modify the highest-risk clauses before I sign."

        # Display chat history inside right column
        for msg in st.session_state.chat_messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        # Form-based input inside right column (works on Enter or Send click)
        with st.form("right_chat_form", clear_on_submit=True):
            in_col, btn_col = st.columns([4, 1.3])
            user_query = in_col.text_input(
                "Ask a question",
                placeholder="Ask a question about this document...",
                label_visibility="collapsed",
            )
            send_clicked = btn_col.form_submit_button("Send", type="primary", use_container_width=True)

        final_query = quick_prompt or (user_query.strip() if send_clicked and user_query.strip() else None)

        if final_query:
            st.session_state.chat_messages.append({"role": "user", "content": final_query})
            st.session_state.api_history.append({"role": "user", "content": final_query})

            with st.spinner("Thinking..."):
                reply = ask_groq(st.session_state.api_history)

            st.session_state.api_history.append({"role": "assistant", "content": reply})
            st.session_state.chat_messages.append({"role": "assistant", "content": reply})
            st.rerun()
    else:
        with st.expander("❓ Frequently Asked Questions", expanded=True):
            st.markdown("""
            **What files are supported?**  
            Paste any contract text or upload `.pdf` documents.

            **Does it store my files?**  
            No—documents stay only in your active session memory and wipe when you click **Clear**.

            **Can I ask follow-up questions?**  
            Yes! Once a document is analyzed, this panel turns into an interactive AI chatbot grounded in your contract.
            """)