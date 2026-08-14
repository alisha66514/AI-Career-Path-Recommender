"""
AI Career Path Recommender
---------------------------
Streamlit web app for interns to input their skills/interests and
receive AI-powered, personalized career path recommendations with
a learning roadmap, plus progress tracking over time.

Run with:
    streamlit run app.py
"""

import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from data.careers import ALL_SKILLS
from model.recommender import predict_careers
from llm.roadmap_generator import generate_personalized_roadmap
from db.progress_tracker import (
    save_profile, get_profile_history, get_milestones, toggle_milestone
)

st.set_page_config(page_title="AI Career Path Recommender", page_icon="🎯", layout="centered")

st.title("🎯 AI Career Path Recommender")
st.caption("Powered by a TensorFlow matching model + LLM-generated personalized guidance")

tab1, tab2 = st.tabs(["🔍 Get Recommendation", "📈 My Progress"])

# ---------------------------------------------------------------
# TAB 1: Input profile -> get recommendation
# ---------------------------------------------------------------
with tab1:
    st.subheader("Tell us about yourself")

    name = st.text_input("Your name")
    skills = st.multiselect(
        "Select your skills",
        options=ALL_SKILLS,
        help="Pick everything you currently know, even at a basic level."
    )
    extra_skills = st.text_input("Any other skills not listed? (comma separated)")
    interests = st.text_area("What kind of work interests you? (free text)",
                              placeholder="e.g. I enjoy building automations and working with APIs...")

    if st.button("✨ Get My Recommendation", type="primary"):
        if not name or not skills:
            st.warning("Please enter your name and select at least one skill.")
        else:
            all_user_skills = skills + [s.strip().lower() for s in extra_skills.split(",") if s.strip()]

            with st.spinner("Running TensorFlow matching model..."):
                predictions = predict_careers(all_user_skills, top_k=3)

            with st.spinner("Generating your personalized roadmap..."):
                roadmap_text = generate_personalized_roadmap(name, all_user_skills, interests, predictions)

            top = predictions[0]
            save_profile(name, all_user_skills, interests, top["career"],
                         top["match_score"], top["learning_path"])

            st.success(f"Top match: **{top['career']}** ({top['match_score']}% match)")

            st.markdown("### 🧠 Personalized Recommendation")
            st.write(roadmap_text)

            st.markdown("### 📊 All Matches")
            for p in predictions:
                with st.expander(f"{p['career']} — {p['match_score']}% match"):
                    st.write(p["description"])
                    st.markdown("**Missing skills:** " + (", ".join(p["missing_skills"]) or "None 🎉"))
                    st.markdown("**Learning path:**")
                    for step in p["learning_path"]:
                        st.markdown(f"- {step}")

            st.info("Your profile has been saved. Check the 'My Progress' tab to track milestones.")

# ---------------------------------------------------------------
# TAB 2: Progress tracking
# ---------------------------------------------------------------
with tab2:
    st.subheader("Track your learning progress")
    lookup_name = st.text_input("Enter your name to view history", key="lookup")

    if lookup_name:
        history = get_profile_history(lookup_name)
        if not history:
            st.warning("No profile found yet. Submit one in the first tab.")
        else:
            for profile in history:
                st.markdown(f"#### {profile['top_career']}  \n"
                            f"*Recommended on {profile['created_at'][:10]} — "
                            f"{profile['match_score']}% match*")
                milestones = get_milestones(profile["id"])
                for m in milestones:
                    checked = st.checkbox(
                        m["milestone"],
                        value=bool(m["completed"]),
                        key=f"m_{m['id']}"
                    )
                    if checked != bool(m["completed"]):
                        toggle_milestone(m["id"], checked)
                done = sum(1 for m in milestones if m["completed"])
                st.progress(done / len(milestones) if milestones else 0)
                st.caption(f"{done}/{len(milestones)} milestones completed")
                st.divider()
