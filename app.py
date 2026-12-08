import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Innovation Idea Lab", page_icon="💡", layout="wide")

# A little extra styling (colours, rounded cards)
st.markdown("""
<style>
.hero {background: linear-gradient(120deg, #0F2744, #1E4D8C); color: white; padding: 2rem 2.2rem; border-radius: 18px; margin-bottom: 1.5rem;}
.hero h1 {color: white; margin: 0; font-size: 2.4rem;}
.hero p {color: #DCE6F5; margin: .4rem 0 0; font-size: 1.1rem;}
.tag {display: inline-block; padding: .2rem .7rem; border-radius: 20px; font-size: .85rem; font-weight: 600;}
.exploit {background: #E3EEFF; color: #1E4D8C;}
.explore {background: #FFE6DC; color: #C2410C;}
.about {border-left: 4px solid #F26B3A; padding: .4rem 0 .4rem 1.4rem; margin: .5rem 0 1.8rem;}
.about h2 {font-size: 1.7rem; margin: 0 0 .6rem; color: #0F2744;}
.about p {font-size: 1.08rem; line-height: 1.7; color: #33415C; max-width: 75ch;}
.about .sign {font-style: italic; color: #1E4D8C; font-weight: 600;}
</style>
""", unsafe_allow_html=True)

# Find the secret key: online it's in Streamlit "Secrets", on a laptop it's in the Terminal
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    st.error("The AI key is missing. Add GEMINI_API_KEY in the app's Secrets settings.")
    st.stop()
# Give up after 90 seconds instead of spinning forever
client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=90000, retry_options=types.HttpRetryOptions(attempts=2)))

def ask_ai(note):
    try:
        answer = client.interactions.create(model="gemini-3.8-flash", input=note)
        return answer.output_text
    except Exception as problem:
        st.error("The AI is busy right now (or the free daily limit was reached). Please wait a minute and try again.")
        st.caption(f"Details: {str(problem)[:300]}")
        st.stop()

# ---------- Side panel: the manager's details ----------
with st.sidebar:
    st.header("👤 About you")
    company = st.text_input("Your company", placeholder="e.g. Unilever")
    industry = st.text_input("Your industry", placeholder="e.g. consumer goods")
    department = st.selectbox("Your function", ["Marketing", "Sales", "Operations / Supply chain", "R&D / Product", "Finance", "HR", "Legal", "IT / Digital", "Strategy / General management"])
    go = st.button("💡 Give me ideas", type="primary")
    st.caption("Built on the course Managing Innovation in Established Firms: exploit vs explore, the 14 directions for new business models, and experimentation.")

# ---------- Top banner ----------
st.markdown("""
<div class="hero">
  <h1>💡 Innovation Idea Lab</h1>
  <p>For senior managers: find innovation ideas for your company, then analyse one before you decide.</p>
</div>
""", unsafe_allow_html=True)

# ---------- Part 1: get ideas ----------
if go:
    if not company or not industry:
        st.warning("Please fill in your company and industry on the left first.")
        st.stop()
    note = f"""
ROLE: You are an innovation coach for senior managers in large companies.
CONTEXT: The company is {company}, in the {industry} industry. The manager works in {department}, so suggest ideas this function can lead or champion.
TASK: Suggest 6 innovation ideas. Ideas 1-3 improve today's business (exploitation, incremental innovation). Ideas 4-6 are new bets (exploration, new business models), each using one of these directions: reduce customer costs, reduce customer hassles, find non-customers, add emotion, explore other segments, add stakeholders, change the revenue model, introduce a technology, change the value chain, find new inputs, partner with competitors or suppliers, find complementors, use strategic resources.
FORMAT: Write exactly 6 lines and nothing else. Each line looks like: 1. Title - one simple sentence. No bold, no headings.
"""
    with st.spinner("Thinking of ideas..."):
        text = ask_ai(note)
    st.session_state["ideas"] = [line.strip() for line in text.splitlines() if line.strip()[:1].isdigit()]
    st.session_state["for_company"] = company
    st.session_state.pop("chosen", None)

if "ideas" not in st.session_state:
    st.markdown("""
<div class="about">
  <h2>Where today's excellence meets tomorrow's ambition</h2>
  <p>Great companies rarely fail for lack of ideas. They falter when the demands of today quietly consume the future.
  <b>Innovation Idea Lab</b> helps senior leaders master both at once: refining the core business while seeding the next engine of growth.
  This is the essence of the ambidextrous organisation.</p>
  <p>In a matter of minutes, it turns your company, industry and function into six tailored ideas: three that elevate what you already do best,
  and three bold bets on new business models. Then it puts the idea of your choice to the test, with the opportunities and threats ahead,
  a clear verdict, and a first experiment you can launch inside your own organisation, without waiting for a separate innovation unit.</p>
  <p class="sign">Not a chatbot. A strategic thinking partner, grounded in proven innovation frameworks.</p>
</div>
""", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            st.subheader("1. Tell us about you")
            st.write("Fill in your company, industry and function on the left.")
    with c2:
        with st.container(border=True):
            st.subheader("2. Get 6 ideas")
            st.write("3 ideas to improve today's business, and 3 new bets.")
    with c3:
        with st.container(border=True):
            st.subheader("3. Decide")
            st.write("Pick one idea for opportunities, threats and a first small test.")
    st.stop()

# ---------- Show the ideas as cards in two columns ----------
ideas = st.session_state["ideas"]
st.subheader(f"Ideas for {st.session_state['for_company']}")
left, right = st.columns(2)

with left:
    st.markdown('<span class="tag exploit">EXPLOIT</span>', unsafe_allow_html=True)
    st.markdown("#### 🔧 Improve today's business")
    for n, idea in enumerate(ideas[:3]):
        with st.container(border=True):
            st.write(idea)
            if st.button("Analyse this idea →", key=f"a{n}"):
                st.session_state["chosen"] = idea

with right:
    st.markdown('<span class="tag explore">EXPLORE</span>', unsafe_allow_html=True)
    st.markdown("#### 🚀 New bets")
    for n, idea in enumerate(ideas[3:]):
        with st.container(border=True):
            st.write(idea)
            if st.button("Analyse this idea →", key=f"b{n}"):
                st.session_state["chosen"] = idea

# ---------- Part 2: analyse the chosen idea ----------
if "chosen" in st.session_state:
    idea = st.session_state["chosen"]
    st.divider()
    st.subheader("📊 Decision analysis")
    st.info(idea)
    if st.session_state.get("analysed") != idea:
        note = f"""
ROLE: You are an innovation coach for senior managers in large companies.
CONTEXT: The company is {company}, in the {industry} industry. The manager works in {department}. A manager is considering this idea: {idea}
TASK: Help the manager make an informed decision. Give:
1. Opportunities in the next 2-3 years (3 bullets)
2. Threats in the next 2-3 years (3 bullets)
3. Verdict: Quick win (easy, small impact), Bold move (hard, big impact) or Jackpot (easy and big impact)? One sentence why.
4. How to run it inside the normal organisation, with no separate unit (3 bullets: who, budget/time, how to measure learning)
5. A small first experiment (MVP): hypothesis, what to test, how to measure it, in under 4 weeks with a small budget.
FORMAT: Plain simple English, short bullets, numbered sections 1 to 5.
"""
        with st.spinner("Analysing..."):
            st.session_state["analysis"] = ask_ai(note)
        st.session_state["analysed"] = idea
    with st.container(border=True):
        st.markdown(st.session_state["analysis"])
