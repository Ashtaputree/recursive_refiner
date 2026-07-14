import os
import json
import streamlit as st
from recursive_refiner import RecursiveRefiner

st.set_page_config(page_title="Recursive Answer Refiner", layout="wide")

st.title("🔄 Recursive Answer Refiner")
st.markdown("Enter a question, run recursive refinement, and compare iterations.")

with st.sidebar:
    st.header("Settings")

    api_key = st.text_input(
        "Groq API Key",
        type="password",
        value=os.getenv("GROQ_API_KEY", "")
    )

    max_iterations = st.slider("Max Iterations", min_value=1, max_value=5, value=3)

    st.divider()
    st.header("Optimization")
    speed_preset = st.selectbox(
        "Optimization Mode",
        options=["🚀 Turbo (Hybrid)", "🎯 Precision (70B)", "⚡ Instant (8B)"],
        index=0,
        help="Turbo is recommended: 70B for the base answer + 8B for fast refinements."
    )

    # Map presets to models
    if "Turbo" in speed_preset:
        base_m = RecursiveRefiner.MODEL_QUALITY
        refine_m = RecursiveRefiner.MODEL_SPEED
    elif "Precision" in speed_preset:
        base_m = RecursiveRefiner.MODEL_QUALITY
        refine_m = RecursiveRefiner.MODEL_QUALITY
    else:
        base_m = RecursiveRefiner.MODEL_SPEED
        refine_m = RecursiveRefiner.MODEL_SPEED



query = st.text_area(
    "Enter your question",
    placeholder="Example: Explain machine learning like I am 10 years old.",
    height=150
)

run_button = st.button("🚀 Run Refinement")

if run_button:
    if not api_key:
        st.error("Please enter your Groq API key in the sidebar.")
    elif not query.strip():
        st.error("Please enter a question.")
    else:
        try:
            refiner = RecursiveRefiner(
                api_key=api_key,
                max_iterations=max_iterations,
                base_model=base_m,
                refine_model=refine_m
            )

            with st.spinner("Running recursive refinement..."):
                results = refiner.run_refinement(query, verbose=False)

            st.success("Refinement complete.")

            st.subheader("Final Best Answer 🏆")
            st.info(f"Chosen based on highest composite score (Iteration {results.get('best_iteration', 'N/A')})")
            st.write(results.get("best_answer", results["iterations"][-1]["answer"]))

            st.subheader("Iteration Breakdown")

            iterations = results["iterations"]

            for idx, item in enumerate(iterations):
                iter_num = item["iteration"]
                with st.expander(f"Iteration {iter_num}", expanded=(iter_num == 0)):
                    st.markdown(f"**Word Count:** {item['word_count']}")

                    # ── Quality Metrics with deltas ──
                    qm = item.get("quality_metrics")
                    if qm:
                        # Get previous iteration metrics for delta
                        prev_qm = iterations[idx - 1].get("quality_metrics") if idx > 0 else None

                        st.markdown("**Quality Metrics**")
                        c1, c2, c3, c4, c5 = st.columns(5)

                        read_val = qm['readability_score']
                        vocab_val = round(qm['vocabulary_richness'] * 100, 1)
                        struct_val = qm['structure_score']
                        kw_val = round(qm['keyword_coverage'] * 100, 1)
                        comp_val = qm.get('composite_score', 0.0)

                        if prev_qm:
                            read_delta = round(read_val - prev_qm['readability_score'], 1)
                            vocab_delta = round(vocab_val - round(prev_qm['vocabulary_richness'] * 100, 1), 1)
                            struct_delta = round(struct_val - prev_qm['structure_score'], 1)
                            kw_delta = round(kw_val - round(prev_qm['keyword_coverage'] * 100, 1), 1)
                            comp_delta = round(comp_val - prev_qm.get('composite_score', 0.0), 1)

                            c1.metric("📖 Readability", f"{read_val}/100", delta=f"{read_delta:+.1f}")
                            c2.metric("🔤 Vocab Richness", f"{vocab_val}%", delta=f"{vocab_delta:+.1f}%")
                            c3.metric("🏗️ Structure", f"{struct_val}/100", delta=f"{struct_delta:+.1f}")
                            c4.metric("🎯 Keyword Coverage", f"{kw_val}%", delta=f"{kw_delta:+.1f}%")
                            c5.metric("⭐ Composite", f"{comp_val}/100", delta=f"{comp_delta:+.1f}")
                        else:
                            c1.metric("📖 Readability", f"{read_val}/100")
                            c2.metric("🔤 Vocab Richness", f"{vocab_val}%")
                            c3.metric("🏗️ Structure", f"{struct_val}/100")
                            c4.metric("🎯 Keyword Coverage", f"{kw_val}%")
                            c5.metric("⭐ Composite", f"{comp_val}/100")

                    if item["improvement_score"]:
                        score = item["improvement_score"]
                        
                        # Defensive UI: Filter out "explanation" if it looks like a raw API error
                        if isinstance(score, dict):
                            # Copy to avoid mutating original result data
                            ui_score = score.copy()
                            explanation = str(ui_score.get("explanation", "")).lower()
                            error_sigs = ["error code:", "failed to generate", "auto-continue", "json_validate_failed"]
                            
                            if any(sig in explanation for sig in error_sigs):
                                ui_score["explanation"] = "⚠️ Internal LLM error encountered during metric generation. Scores are estimates."
                            
                            st.markdown("**LLM Improvement Scores**")
                            st.json(ui_score)
                        else:
                            st.markdown("**LLM Improvement Scores**")
                            st.json(score)

                    st.markdown("**Answer**")
                    st.write(item["answer"])

                    if item["critique"]:
                        st.markdown("**Critique**")
                        st.write(item["critique"]["full_critique"])

            st.subheader("Download Results")
            json_data = json.dumps(results, indent=2, ensure_ascii=False)
            st.download_button(
                label="📥 Download JSON",
                data=json_data,
                file_name="refinement_results.json",
                mime="application/json"
            )

        except Exception as e:
            st.error(f"Error: {str(e)}")