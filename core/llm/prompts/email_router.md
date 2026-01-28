"""Email router prompt for classification."""

Classify the following email into exactly ONE category.

Email Details:
- From: {from_addr}
- Subject: {subject}
- Body: {body}

Categories:
- sales: New business opportunity, lead, or sales inquiry
- support: Customer support request or help needed
- invoice: Billing, payment, or invoice related
- appointment: Meeting scheduling or calendar request
- info_request: Request for information or documents
- spam: Unsolicited, promotional, or irrelevant
- other: None of the above

Output JSON:
{{
  "route": "category_name",
  "confidence": 0.95,
  "reasoning": "Brief explanation"
}}
