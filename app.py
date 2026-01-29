import streamlit as st
from gemini_chat import GeminiChat
import io

def download_story(full_story):
    buffer = io.BytesIO()
    buffer.write(full_story.encode("utf-8"))
    buffer.seek(0)
    return buffer

def main():
    st.set_page_config(page_title="Story Generator", layout="wide")

    st.title("📖 Story Generator")
    st.caption("AI-powered, multi-chapter story creation")

    gemini_chat = GeminiChat()

    with st.sidebar:
        st.header("Story Settings")

        target_audience = st.text_input("Target Audience / Style")
        story_title = st.text_input("Story Title")
        story_concept = st.text_input("Story Concept")
        niche_genre = st.text_input("Niche / Genre")
        desired_word_count = st.number_input("Target Word Count", min_value=1, step=1)
        num_chapters = st.number_input("Number of Chapters", min_value=1, step=1)

        st.info("Recommended: ~500 words per chapter")

        generate_outline = st.button("Generate Outline")

    if generate_outline:
        missing_variables = []
        if not target_audience:
            missing_variables.append("target audience/style")
        if not story_title:
            missing_variables.append("story title")
        if not story_concept:
            missing_variables.append("story concept")
        if not niche_genre:
            missing_variables.append("niche/genre")
        if not desired_word_count:
            missing_variables.append("target word count")
        if not num_chapters:
            missing_variables.append("number of chapters")

        if missing_variables:
            with st.spinner("Filling missing details intelligently..."):
                missing_variable_prompt = f"""
                The user has not provided the following variables: {', '.join(missing_variables)}.
                Autonomously suggest suitable values for a compelling story.

                Target Audience / Style: {target_audience}
                Story Title: {story_title}
                Story Concept: {story_concept}
                Niche / Genre: {niche_genre}
                Target Word Count: {desired_word_count}
                Number of Chapters: {num_chapters}
                """
                missing_variable_response = gemini_chat.send_message(missing_variable_prompt)
                st.subheader("Suggested Values")
                st.write(missing_variable_response)

        with st.spinner("Generating story outline..."):
            outline_prompt = f"""
            You are an AI story outliner.

            Target Audience / Style: {target_audience}
            Story Title: {story_title}
            Story Concept: {story_concept}
            Niche / Genre: {niche_genre}
            Target Word Count: {desired_word_count}
            Number of Chapters: {num_chapters}

            Generate a detailed story outline including:
            - Story arc
            - Chapter summaries
            - Character profiles
            - Settings
            - Themes and conflicts
            """
            outline_response = gemini_chat.send_message(outline_prompt)
            st.session_state.outline_response = outline_response

    outline_response = st.session_state.get("outline_response", "")

    if outline_response:
        st.divider()
        st.subheader("Story Outline")
        st.write(outline_response)

        col1, col2 = st.columns(2)

        with col1:
            approve = st.button("Approve Outline & Generate Story")

        with col2:
            improve = st.button("Request Improvements")

        if approve:
            with st.spinner("Generating full story..."):
                story_parts = []
                progress = st.progress(0)

                for chapter in range(1, int(num_chapters) + 1):
                    story_prompt = f"""
                    Write Chapter {chapter} based on this outline:

                    {outline_response}

                    Ensure consistency, strong character development,
                    vivid descriptions, and engaging pacing.
                    """
                    part_response = gemini_chat.send_message(story_prompt)
                    story_parts.append(part_response)
                    progress.progress(chapter / num_chapters)

                full_story = "\n\n".join(story_parts)
                st.session_state.story_parts = story_parts
                st.session_state.full_story = full_story

        if improve:
            st.session_state.requesting_improvements = True

    if st.session_state.get("requesting_improvements"):
        st.subheader("Outline Feedback")
        user_feedback = st.text_area("What would you like to improve?")

        if st.button("Submit Feedback"):
            with st.spinner("Improving outline..."):
                improvement_prompt = f"""
                Improve the following outline based on user feedback.

                Outline:
                {outline_response}

                Feedback:
                {user_feedback}
                """
                improved_outline = gemini_chat.send_message(improvement_prompt)
                st.session_state.outline_response = improved_outline
                st.session_state.requesting_improvements = False
                st.success("Outline updated successfully")

    if "full_story" in st.session_state:
        st.divider()
        st.subheader("Final Story")

        for i, part in enumerate(st.session_state.story_parts):
            with st.expander(f"Chapter {i + 1}", expanded=False):
                st.write(part)

        st.subheader("Download")
        buffer = download_story(st.session_state.full_story)
        st.download_button(
            label="Download Story as TXT",
            data=buffer,
            file_name="generated_story.txt",
            mime="text/plain"
        )

        if st.button("Restart Project"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.experimental_rerun()

if __name__ == "__main__":
    main()
