"""
AI Assistant Page - Gemini-powered RAG chatbot
"""
import streamlit as st
from dashboard.components.utils import api_post, inject_css, section_header


def render():
    inject_css()
    st.markdown('<h1 style="color:#58a6ff;">💬 QualityGuard Assistant</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color:#8b949e;">Ask anything about your production quality, machines, or defect risks</p>',
                unsafe_allow_html=True)

    # Init chat history
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    # Suggested questions
    section_header("Quick Questions")
    suggestions = [
        "Why is the current production batch showing a high defect risk?",
        "What causes abnormal temperature readings?",
        "How can I reduce manufacturing defects?",
        "Which machine requires maintenance?",
        "Recommend optimal production parameters",
    ]
    cols = st.columns(len(suggestions))
    for i, q in enumerate(suggestions):
        with cols[i]:
            if st.button(q[:40] + "…" if len(q) > 40 else q, use_container_width=True):
                st.session_state._quick_question = q

    st.markdown("---")

    # Chat display
    section_header("Conversation")
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.chat_messages:
            role = msg["role"]
            content = msg["content"]
            if role == "user":
                st.markdown(f'<div class="chat-user">👤 {content}</div>', unsafe_allow_html=True)
            else:
                sources_html = ""
                if msg.get("sources"):
                    sources_html = "<br/><small style='color:#8b949e;'>Sources: " + \
                        ", ".join(s["source"] for s in msg["sources"]) + "</small>"
                st.markdown(
                    f'<div class="chat-assistant">🤖 {content}{sources_html}</div>',
                    unsafe_allow_html=True,
                )

    # Input
    user_input = st.chat_input("Ask about production quality, defects, machines, or recommendations …")

    # Handle quick question
    if hasattr(st.session_state, "_quick_question"):
        user_input = st.session_state._quick_question
        del st.session_state._quick_question

    if user_input:
        # Add user message
        st.session_state.chat_messages.append({"role": "user", "content": user_input})
        st.session_state.chat_history.append({"role": "user", "content": user_input})

        with st.spinner("Thinking …"):
            result = api_post("/api/assistant/chat", {
                "message":           user_input,
                "history":           st.session_state.chat_history[-10:],
                "include_live_data": True,
            })

        if result:
            answer = result.get("answer", "No response received.")
            sources = result.get("sources", [])
            model = result.get("model_used", "")

            st.session_state.chat_messages.append({
                "role":    "assistant",
                "content": answer,
                "sources": sources,
            })
            st.session_state.chat_history.append({"role": "assistant", "content": answer})

            if model:
                st.caption(f"Model: {model}")
        else:
            st.session_state.chat_messages.append({
                "role":    "assistant",
                "content": "⚠️ Could not get a response. Check that the backend is running.",
                "sources": [],
            })

        st.rerun()

    # Controls
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.session_state.chat_messages = []
            st.rerun()
    with col2:
        st.caption(f"Messages in context: {len(st.session_state.chat_messages)}")
