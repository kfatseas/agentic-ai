"""Email draft generation prompt."""

Draft a reply to the following email using the provided context.

Email to Reply to:
From: {from_addr}
To: {to_addrs}
Subject: {subject}
Body:
{body}

{context_section}

Instructions:
1. Write a professional, helpful reply
2. If you retrieved relevant documents, cite them naturally (e.g., "According to our policy document...")
3. State any assumptions explicitly
4. If information is missing, ask clarifying questions
5. Suggest next steps
6. Do NOT make commitments without approval (avoid "I will..." use "we can...")
7. Keep it concise but complete

Output JSON:
{{
  "summary": "One sentence summary of the email",
  "assumptions": ["Assumption 1", "Assumption 2"],
  "draft_reply": "Full email reply text here",
  "suggested_labels": ["label1", "label2"],
  "suggested_tasks": [
    {{
      "title": "Task title",
      "description": "Task description",
      "due_days": 3
    }}
  ],
  "questions_for_user": ["Any questions for human?"]
}}
