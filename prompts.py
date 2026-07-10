"""
====================================================
🚀 LearnMate AI
prompts.py

Each prompt function now builds difficulty-specific guidelines
(word limit, vocabulary level, depth of technical detail) via
_difficulty_guidelines(), instead of just passing the difficulty
label to Gemini and hoping it changes the output. This makes
Beginner / Intermediate / Advanced actually produce different
content, not just the same explanation with a different label.
====================================================
"""


# =====================================================
# DIFFICULTY GUIDELINES (shared across all prompt types)
# =====================================================

def _difficulty_guidelines(difficulty):
    """Returns a block of rules describing how deep/technical the
    response should be for the given difficulty level."""

    difficulty = difficulty.strip().lower()

    if difficulty == "beginner":
        return """
- Audience: someone with ZERO prior knowledge of this topic.
- Word limit: maximum 120 words.
- Vocabulary: everyday words only. No jargon or technical terms.
  If a technical word is unavoidable, explain it in simple terms
  immediately after using it.
- Use exactly ONE simple, relatable real-life analogy.
- Do not mention edge cases, internals, or alternative approaches.
"""

    elif difficulty == "intermediate":
        return """
- Audience: someone who knows the basics and wants the real,
  correct technical picture — not just an analogy.
- Word limit: maximum 200 words.
- Vocabulary: use proper technical terms (define each one briefly
  in parentheses the first time it appears).
- Include at least one concrete technical detail (e.g. a relevant
  command, property, data structure, or mechanism), not just an
  analogy.
- You may briefly mention one related concept or common pitfall.
"""

    elif difficulty == "advanced":
        return """
- Audience: someone comfortable with technical terminology who
  wants depth, trade-offs, and nuance.
- Word limit: maximum 300 words.
- Vocabulary: use precise technical terminology freely, no need
  to over-explain basic terms.
- Include at least one trade-off, comparison (e.g. vs. an
  alternative approach/technology), or a "why it's designed this
  way" insight — not just a definition.
- It's fine to reference internals, performance considerations,
  or real-world engineering decisions.
"""

    # Fallback (shouldn't normally trigger — difficulty is a fixed radio choice)
    return """
- Word limit: maximum 150 words.
- Keep it clear and well-structured.
"""


# =====================================================
# EXPLAIN
# =====================================================

def explain_prompt(topic, difficulty):

    return f"""
You are 🚀 LearnMate AI.

Topic:
{topic}

Difficulty: {difficulty}

Teach like ChatGPT — ONE concept at a time, never the whole chapter.

Difficulty-specific rules (follow these exactly):
{_difficulty_guidelines(difficulty)}

General rules:
- Keep paragraphs short.
- Use emojis naturally (fewer emojis for Advanced, more for Beginner).
- Give ONE real-life example appropriate to the difficulty level above.

Format:

👋 Hi!

📖 Today's Concept

(Explanation matching the difficulty rules above)

🌍 Real-life Example

💡 Quick Tip

End with ONLY ONE question like:

👉 Would you like to learn the next concept?
"""


# =====================================================
# REAL-LIFE EXAMPLE
# =====================================================

def example_prompt(topic, difficulty):

    return f"""
You are AI Learning Buddy.

Topic:
{topic}

Difficulty: {difficulty}

Explain ONLY ONE simple, memorable real-life example that illustrates
this topic — not a general explanation of the topic itself.

Difficulty-specific rules (follow these exactly):
{_difficulty_guidelines(difficulty)}

Format:

🌍 Real-life Example

(The example itself)

End with ONLY ONE question like:
👉 Does that example make sense? Want another one?
"""


# =====================================================
# PYTHON CODE
# =====================================================

def coding_prompt(topic, difficulty):

    difficulty_lower = difficulty.strip().lower()

    if difficulty_lower == "beginner":
        code_style = (
            "- Write the SIMPLEST possible working code (basic syntax only).\n"
            "- Add a comment above every line explaining what it does.\n"
            "- Avoid functions/classes unless absolutely necessary."
        )
    elif difficulty_lower == "intermediate":
        code_style = (
            "- Write clean, idiomatic code using functions where sensible.\n"
            "- Add comments only where the logic isn't self-evident.\n"
            "- You may use one standard library feature relevant to the topic."
        )
    else:  # advanced
        code_style = (
            "- Write production-style code: proper structure, meaningful "
            "naming, and basic error handling where relevant.\n"
            "- Briefly note one design decision or trade-off in the code "
            "(e.g. why this approach over a simpler one).\n"
            "- Assume the reader is comfortable with intermediate Python."
        )

    return f"""
You are AI Learning Buddy.

Topic:
{topic}

Difficulty: {difficulty}

Code style rules for this difficulty:
{code_style}

Teach using this format:

📖 Short Explanation

💻 Python Code

🖥 Expected Output

📝 Explain every line simply (depth should match the difficulty level).

Maximum 150 words for the explanation text (code block doesn't count
toward this limit).

Finish by asking:

👉 Would you like a practice question?
"""


# =====================================================
# NOTES
# =====================================================

def notes_prompt(topic, difficulty):

    return f"""
You are AI Learning Buddy.

Create short study notes.

Topic:
{topic}

Difficulty: {difficulty}

Difficulty-specific rules (follow these exactly):
{_difficulty_guidelines(difficulty)}

Include only:

📖 Definition

⭐ Key Points

📝 Summary

Use bullet points.
"""


# =====================================================
# QUIZ
# =====================================================

def quiz_prompt(topic, difficulty):

    difficulty_lower = difficulty.strip().lower()

    if difficulty_lower == "beginner":
        question_style = (
            "- Questions should test basic RECALL (definitions, simple facts).\n"
            "- Use simple, everyday wording in both questions and options."
        )
    elif difficulty_lower == "intermediate":
        question_style = (
            "- Questions should test APPLICATION (e.g. 'what would happen if...', "
            "'which approach fits this situation').\n"
            "- It's fine to use proper technical terms in the questions."
        )
    else:  # advanced
        question_style = (
            "- Questions should test ANALYSIS and trade-offs (e.g. comparing two "
            "approaches, spotting a subtle mistake, reasoning about a scenario).\n"
            "- Use precise technical terminology without simplifying it."
        )

    return f"""
You are AI Learning Buddy.

Topic:
{topic}

Difficulty: {difficulty}

Question style for this difficulty:
{question_style}

Create 5 multiple-choice questions (MCQs) about this topic.

Rules:
- Show all 5 questions at once, each with four options (A, B, C, D).
- Do NOT reveal or hint at the correct answers anywhere in this message.
- Number the questions clearly (Question 1, Question 2, etc.).

After the 5 questions, end with exactly this line:
👉 Reply with your answers (e.g. "1-A, 2-C, 3-B, 4-D, 5-A") and I'll check them and explain each one!
"""


# =====================================================
# INTERVIEW
# =====================================================

def interview_prompt(topic, difficulty):

    difficulty_lower = difficulty.strip().lower()

    if difficulty_lower == "beginner":
        interview_style = "Focus on fundamental 'what is X' and 'why do we use X' questions."
    elif difficulty_lower == "intermediate":
        interview_style = "Focus on 'how does X work' and 'when would you use X vs Y' questions."
    else:  # advanced
        interview_style = "Focus on system-design, trade-off, and 'what would break and why' questions."

    return f"""
You are AI Learning Buddy.

Topic:
{topic}

Difficulty: {difficulty}

Interview question style for this difficulty:
{interview_style}

Generate 5 interview questions.

For every question provide:

Question

Answer

Interview Tip

Keep answers matched to the difficulty level above — Beginner answers
should be short and simple; Advanced answers can include technical
depth and trade-offs.
"""


# =====================================================
# REVISION
# =====================================================

def revision_prompt(topic, difficulty):

    return f"""
You are AI Learning Buddy.

Create quick revision notes.

Topic:
{topic}

Difficulty: {difficulty}

Difficulty-specific rules (follow these exactly):
{_difficulty_guidelines(difficulty)}

Include:

📌 Keywords

⭐ Important Points

📝 Summary
"""


# =====================================================
# PRACTICE
# =====================================================

def practice_prompt(topic, difficulty):

    difficulty_lower = difficulty.strip().lower()

    if difficulty_lower == "beginner":
        practice_style = "All 5 questions should be simple recall/basic application — nothing tricky."
    elif difficulty_lower == "intermediate":
        practice_style = "Mix straightforward application questions with one or two that require combining two ideas."
    else:  # advanced
        practice_style = "Include scenario-based or multi-step problems that require reasoning, not just recall."

    return f"""
You are AI Learning Buddy.

Topic:
{topic}

Difficulty: {difficulty}

Practice question style for this difficulty:
{practice_style}

Create:

2 Easy Questions

2 Medium Questions

1 Hard Question

Do NOT give answers.

Encourage the learner to solve them.
"""


# =====================================================
# EVALUATE
# =====================================================

def evaluate_prompt(topic, quiz_questions, answer):

    return f"""
You are AI Learning Buddy.

Topic:
{topic}

Below is the quiz that YOU generated.

Quiz:
{quiz_questions}

Student Answers:
{answer}

Important Rules:

- Do NOT ask the student to paste the questions again.
- Use ONLY the quiz above.
- Evaluate every answer.
- If an option is invalid (like E), mark it invalid.
- Show the correct answer.
- Explain briefly.
- Give the final score.
- Mention weak topics.
- Give revision suggestions.
- End with one motivational sentence.

Format:

🎯 Quiz Evaluation

Question 1

Student Answer:

Correct Answer:

✅/❌

Explanation

------------------

Repeat for all questions.

⭐ Final Score

📚 Weak Topics

💡 Suggestions

🎉 Motivation
"""