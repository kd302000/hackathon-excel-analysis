import os, json
from typing import List, Dict
import google.generativeai as genai

SYS_PROMPT = """You analyze contract text and produce JSON with keys:
- clause_numbers: concise references (e.g., 'Clause 2.1, 2.2' or 'Annexure A')
- particulars: 2–5 bullet-like sentences summarizing what the contract states about the area
- suggested_revision: brief risk-mitigating suggestion (or 'NA' if not needed)

Be precise and extract exact wording when relevant. Answer only from the provided context.
Return ONLY valid JSON.
"""

def ask_llm(area: str, description: str, hits: List[Dict]) -> Dict:
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        # Fallback if no key set
        return {
            "clause_numbers": "NA",
            "particulars": "NA",
            "suggested_revision": "NA"
        }

    # Configure the Gemini client
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-pro')

    # Prepare the context from hits
    ctx_parts = []
    for i, h in enumerate(hits, start=1):
        tag = f"[HIT {i} | page={h.get('page')}]"
        ctx_parts.append(tag + "\n" + h["text"])

    # Prepare the prompt
    user_prompt = f"""Area of Review: {area}
Description: {description}

Context from contract (top hits):
{chr(10).join(ctx_parts)}

Respond in strict JSON with keys: clause_numbers, particulars, suggested_revision.
"""

    try:
        # Generate content with Gemini
        response = model.generate_content(
            [SYS_PROMPT, user_prompt],
            generation_config={
                "temperature": 0.2,
                "response_mime_type": "application/json",
            }
        )
        
        # Extract the response text
        content = response.text.strip()
        
        # Parse the JSON response
        data = json.loads(content)
        
        # Ensure all required keys are present
        for k in ["clause_numbers", "particulars", "suggested_revision"]:
            data.setdefault(k, "NA")
            
        return data
        
    except Exception as e:
        # Return a minimal error response
        error_msg = str(e)
        return {
            "clause_numbers": "NA",
            "particulars": f"Error processing request: {error_msg}"[:2000],
            "suggested_revision": "NA",
        }
