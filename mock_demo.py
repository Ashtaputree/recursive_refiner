"""
Mock Version - Demo without API key
Use this to show the interface and flow without needing an actual API key
"""

import streamlit as st
import json
import time
from datetime import datetime
import plotly.graph_objects as go

# Load sample results
with open('sample_results.json', 'r') as f:
    SAMPLE_RESULTS = json.load(f)

st.set_page_config(
    page_title="Recursive Answer Refiner - Mock Demo",
    page_icon="🔄",
    layout="wide"
)

st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .iteration-box {
        border: 2px solid #1f77b4;
        border-radius: 10px;
        padding: 1rem;
        margin: 1rem 0;
        background-color: #f0f8ff;
    }
    .critique-box {
        border-left: 4px solid #ff7f0e;
        padding-left: 1rem;
        margin: 1rem 0;
        background-color: #fff5e6;
    }
</style>
""", unsafe_allow_html=True)

def create_improvement_chart(history):
    """Create improvement visualization"""
    iterations = []
    scores = []
    
    for i, iter_data in enumerate(history['iterations']):
        if iter_data.get('improvement_score'):
            iterations.append(f"Iteration {i}")
            scores.append(iter_data['improvement_score'].get('overall', 0))
    
    if scores:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=iterations,
            y=scores,
            mode='lines+markers',
            name='Improvement Score',
            line=dict(color='#1f77b4', width=3),
            marker=dict(size=10)
        ))
        
        fig.update_layout(
            title='Answer Quality Improvement Over Iterations',
            xaxis_title='Iteration',
            yaxis_title='Quality Score (1-10)',
            yaxis_range=[0, 10],
            height=400
        )
        
        return fig
    return None

def main():
    st.markdown('<div class="main-header">🔄 Recursive Answer Refiner</div>', unsafe_allow_html=True)
    st.markdown('<div style="text-align: center; color: #666;">Mock Demo Version - No API Key Required</div>', unsafe_allow_html=True)
    
    st.info("👋 This is a **mock demo** showing pre-recorded results. For live refinement, use the full version with an API key.")
    
    with st.sidebar:
        st.header("📋 Sample Queries")
        sample_queries = [
            "What is machine learning?",
            "Explain quantum computing",
            "How does blockchain work?",
        ]
        
        selected_query = st.selectbox("Select a query to see results", sample_queries)
        
        st.divider()
        
        st.header("ℹ️ About")
        st.info("""
        This demo shows how the Recursive Answer Refiner works:
        
        1. Initial answer generation
        2. Self-critique
        3. Iterative refinement
        4. Quality improvement tracking
        """)
    
    st.markdown("### 💭 Selected Query")
    st.write(f"**{selected_query}**")
    
    if st.button("🚀 Show Refinement Process", type="primary"):
        with st.spinner("🔄 Simulating refinement process..."):
            # Simulate processing time
            progress_bar = st.progress(0)
            for i in range(100):
                time.sleep(0.02)
                progress_bar.progress(i + 1)
            
            results = SAMPLE_RESULTS
            
            st.success("✅ Refinement complete!")
            
            # Metrics
            st.markdown("## 📊 Results")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Iterations", results['total_iterations'])
            
            with col2:
                initial_words = results['iterations'][0]['word_count']
                final_words = results['iterations'][-1]['word_count']
                st.metric("Final Word Count", final_words, delta=final_words - initial_words)
            
            with col3:
                final_score = results['iterations'][-1]['improvement_score'].get('overall', 'N/A')
                st.metric("Final Quality", f"{final_score}/10")
            
            with col4:
                st.metric("Status", "✅ Complete")
            
            # Chart
            st.markdown("### 📈 Performance Metrics")
            chart = create_improvement_chart(results)
            if chart:
                st.plotly_chart(chart, use_container_width=True)
            
            # Iterations
            st.markdown("### 🔍 Iteration-by-Iteration View")
            
            tabs = st.tabs([f"Iteration {i['iteration']}" for i in results['iterations']])
            
            for idx, tab in enumerate(tabs):
                with tab:
                    iter_data = results['iterations'][idx]
                    
                    st.markdown(f"#### Answer (Version {iter_data['iteration']})")
                    st.markdown(f'<div class="iteration-box">{iter_data["answer"]}</div>', 
                              unsafe_allow_html=True)
                    
                    if iter_data.get('critique'):
                        st.markdown("#### 📝 Critique")
                        st.markdown(f'<div class="critique-box">{iter_data["critique"]["full_critique"]}</div>',
                                  unsafe_allow_html=True)
                    
                    if iter_data.get('improvement_score'):
                        st.markdown("#### 📊 Improvement Metrics")
                        score_data = iter_data['improvement_score']
                        
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Accuracy", f"{score_data.get('accuracy', 'N/A')}/10")
                        with col2:
                            st.metric("Completeness", f"{score_data.get('completeness', 'N/A')}/10")
                        with col3:
                            st.metric("Clarity", f"{score_data.get('clarity', 'N/A')}/10")
                        with col4:
                            st.metric("Overall", f"{score_data.get('overall', 'N/A')}/10")
                        
                        st.info(f"**Analysis**: {score_data.get('explanation')}")
            
            # Comparison
            st.markdown("### ⚖️ Initial vs Final Comparison")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### 🥚 Initial Answer")
                st.markdown(f'<div class="iteration-box">{results["iterations"][0]["answer"]}</div>',
                          unsafe_allow_html=True)
                st.caption(f"Word count: {results['iterations'][0]['word_count']}")
            
            with col2:
                best_iter = results.get('best_iteration', 'N/A')
                st.markdown(f"#### 🏆 Final Best Answer (Iteration {best_iter})")
                st.markdown(f'<div class="iteration-box" style="border-color: #2ecc71;">{results.get("best_answer", results["iterations"][-1]["answer"])}</div>',
                          unsafe_allow_html=True)
                st.caption("Chosen based on highest composite score")

if __name__ == "__main__":
    main()
