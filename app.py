
# ==========================================
# VOICE NOTES QA - STREAMLIT APPLICATION
# ==========================================

import streamlit as st

from core import (
    classify_intent,
    extract_note,
    answer_question,
    general_response,
    update_existing_note,
)

from ledger import (
    create_note,
    find_notes,
    edit_note,
    remove_note,
    get_all_notes,
    count_notes,
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="VoiceNotesQA",
    page_icon="📝",
    layout="wide"
)


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("📝 VoiceNotesQA")

st.sidebar.caption("Your Personal AI Notebook")

st.sidebar.metric(
    "Total Saved Notes",
    count_notes()
)

page = st.sidebar.radio(
    "Navigation",
    [
        "AI Notebook",
        "All Notes"
    ]
)


# ==========================================
# ALL NOTES PAGE
# ==========================================

if page == "All Notes":

    st.title("📚 Your Saved Notes")

    notes = get_all_notes()

    if not notes:
        st.info("You haven't saved any notes yet.")

    for note in notes:

        with st.container(border=True):

            st.write(note["text"])

            st.caption(
                f"Saved: {note['saved_at']}"
            )

            with st.expander("Note actions"):

                new_text = st.text_area(
                    "Edit note",
                    value=note["text"],
                    key=f"edit_{note['id']}"
                )

                if st.button(
                    "Update Note",
                    key=f"update_{note['id']}"
                ):

                    result = edit_note(
                        note["id"],
                        new_text
                    )

                    st.write(result)
                    st.rerun()

                if st.button(
                    "Delete Note",
                    key=f"delete_{note['id']}"
                ):

                    result = remove_note(
                        note["id"]
                    )

                    st.write(result)
                    st.rerun()


# ==========================================
# AI NOTEBOOK PAGE
# ==========================================

else:

    st.title("🤖 VoiceNotesQA")

    st.caption(
        "Your personal AI-powered text notebook"
    )

    st.info(
        "Try: Remember my assignment is due Friday."
    )

    # Display previous messages

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # User input

    user_input = st.chat_input(
        "Ask something or save a note..."
    )

    if user_input:

        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.markdown(user_input)

        try:

            with st.chat_message("assistant"):

                with st.spinner("Processing..."):

                    intent = classify_intent(user_input)

                    # ==================================
                    # SAVE
                    # ==================================

                    if intent == "SAVE":

                        note = extract_note(user_input)

                        result = create_note(note)

                        if result["status"] == "saved":

                            response = (
                                "📝 Note saved successfully!"
                            )

                        elif result["status"] == "duplicate":

                            response = (
                                "This note already exists."
                            )

                        else:

                            response = str(result)

                    # ==================================
                    # SEARCH
                    # ==================================

                    elif intent == "SEARCH":

                        results = find_notes(
                            user_input
                        )

                        response = answer_question(
                            user_input,
                            results
                        )

                    # ==================================
                    # LIST
                    # ==================================

                    elif intent == "LIST":

                        notes = get_all_notes()

                        response = "\n".join(
                            f"- {note['text']}"
                            for note in notes
                        ) if notes else "No notes saved yet."

                    # ==================================
                    # COUNT
                    # ==================================

                    elif intent == "COUNT":

                        response = (
                            f"You have {count_notes()} saved notes."
                        )

                    # ==================================
                    # UPDATE
                    # ==================================

                    elif intent == "UPDATE":

                        response = update_existing_note(
                            user_input
                        )

                    # ==================================
                    # DELETE
                    # ==================================

                    elif intent == "DELETE":

                        response = (
                            "Please use the All Notes page "
                            "to select the exact note before "
                            "deleting it."
                        )

                    # ==================================
                    # GENERAL
                    # ==================================

                    else:

                        response = general_response(
                            user_input
                        )

                st.markdown(response)

            # Save assistant response to chat history

            st.session_state.messages.append({
                "role": "assistant",
                "content": response
            })

        except Exception as error:

            error_message = (
                f"Something went wrong: {error}"
            )

            st.error(error_message)

            st.session_state.messages.append({
                "role": "assistant",
                "content": error_message
            })
