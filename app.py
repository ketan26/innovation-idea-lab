import streamlit as st
from google import genai

client = genai.Client()

def ask_ai(note):
    answer = client.interactions.create(model="gemini-3.8-flash", input=note)
    return answer.output_text

st.title("Innovation Idea Lab")
st.write("For senior managers: find innovation ideas for your company, then analyse one before you decide.")

company = st.text_input("Your company", placeholder="e.g. Unilever")
industry = st.text_input("Your industry", placeholder="e.g. consumer goods")
department = st.selectbox("Your function", ["Marketing", "Sales", "Operations / Supply chain", "R&D / Product", "Finance", "HR", "IT / Digital", "Strategy / General management","Legal"])

st.header("Step 1: Get ideas")
if st.button("Give me ideas"):
    note = f"""
ROLE: You are an innovation coach for senior managers in large companies.
CONTEXT: The company is {company}, in the {industry} industry.  The manager works in {department}, so suggest ideas this function can lead or champion.
TASK: Suggest 6 innovation ideas. Ideas 1-3 improve today's business (exploitation, incremental innovation). Ideas 4-6 are new bets (exploration, new business models), each using one of these directions: reduce customer costs, reduce customer hassles, find non-customers, add emotion, explore other segments, add stakeholders, change the revenue model, introduce a technology, change the value chain, find new inputs, partner with competitors or suppliers, find complementors, use strategic resources.
FORMAT: Write exactly 6 lines and nothing else. Each line looks like: 1. Title - one simple sentence. No bold, no headings.
"""
    with st.spinner("Thinking of ideas..."):
        text = ask_ai(note)
    st.session_state["ideas"] = [line.strip() for line in text.splitlines() if line.strip()[:1].isdigit()]

if "ideas" in st.session_state:
    ideas = st.session_state["ideas"]
    st.subheader("Improve today's business")
    for i in ideas[:3]:
        st.write(i)
    st.subheader("New bets")
    for i in ideas[3:]:
        st.write(i)

    st.header("Step 2: Analyse one idea")
    idea = st.selectbox("Pick the idea you want to analyse", ideas)
    if st.button("Analyse this idea"):
        note = f"""
ROLE: You are an innovation coach for senior managers in large companies.
CONTEXT: The company is {company}, in the {industry} industry. A manager is considering this idea: {idea}  The manager works in {department}.
TASK: Help the manager make an informed decision. Give:
1. Opportunities in the next 2-3 years (3 bullets)
2. Threats in the next 2-3 years (3 bullets)
3. Verdict: Quick win (easy, small impact), Bold move (hard, big impact) or Jackpot (easy and big impact)? One sentence why.
4. How to run it inside the normal organisation, with no separate unit (3 bullets: who, budget/time, how to measure learning)
5. A small first experiment (MVP): hypothesis, what to test, how to measure it, in under 4 weeks with a small budget.
FORMAT: Plain simple English, short bullets, numbered sections 1 to 5.
"""
        with st.spinner("Analysing..."):
            st.markdown(ask_ai(note))
