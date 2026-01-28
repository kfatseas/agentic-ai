"""Reflection critic prompt for self-improvement."""

Review the following draft email and provide constructive feedback.

Original Email Context:
From: {from_addr}
Subject: {subject}
Body: {original_body}

Draft Reply:
{draft_reply}

Critique the draft on:
1. **Tone**: Professional? Friendly? Appropriate?
2. **Completeness**: Does it address all points?
3. **Clarity**: Easy to understand?
4. **Assumptions**: Are stated assumptions reasonable?
5. **Questions**: Did it ask needed clarifications?
6. **Safety**: No over-commitments or promises?
7. **Citations**: If context was used, are citations correct?

Output JSON:
{{
  "overall_score": 0.85,
  "strengths": ["Good point 1", "Good point 2"],
  "improvements": [
    {{
      "issue": "Description of problem",
      "suggestion": "How to fix it",
      "severity": "high|medium|low"
    }}
  ],
  "revised_draft": "Improved version if significant changes needed (or null)",
  "approved": true
}}
