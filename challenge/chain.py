"""
Triple-stated Tier 3 scoring methodology:
- exact-result-set equivalence
- deterministic mapper is the gold
- row order matters only for the two ranked questions
- REPORTED SEPARATELY in the autograder summary
- No partial credit on rows
"""

from __future__ import annotations
from typing import Any
import json
import re
from .allowlist import UnsupportedCypherError, validate_query_shape
from .few_shots import EXAMPLE_PAIRS, SCHEMA_PREAMBLE

# ... (بقية Imports الخاصة بـ LangChain تبقى كما هي)

def build_prompt(question: str) -> str:
    """Compose the LLM prompt: schema preamble + few-shots + question."""
    prompt = SCHEMA_PREAMBLE + "\n\n"
    for pair in EXAMPLE_PAIRS:
        # لاحظ استخدام pair['q'] بدلاً من pair['question']
        prompt += f"Q: {pair['q']}\nCypher: {pair['cypher']}\nParams: {json.dumps(pair['params'])}\n\n"
    prompt += f"Q: {question}\nCypher:"
    return prompt

def run_chain(driver, llm_client, question: str) -> dict[str, Any]:
    """Run one question through the chain end-to-end."""
    # 1. بناء الـ Prompt
    prompt = build_prompt(question)
    
    # 2. استدعاء الـ LLM
    response = llm_client.invoke(prompt)
    
    # 3. تحليل الاستجابة (Parsing)
    cypher_match = re.search(r"Cypher:\s*(.*?)(?:\nParams:|$)", response, re.DOTALL)
    params_match = re.search(r"Params:\s*({.*?})", response, re.DOTALL)
    
    cypher = cypher_match.group(1).strip() if cypher_match else None
    params = json.loads(params_match.group(1)) if params_match else {}
    
    # 4. التحقق عبر الـ Allowlist
    try:
        if cypher:
            validate_query_shape(cypher)
        else:
            raise UnsupportedCypherError("No Cypher generated")
    except UnsupportedCypherError as e:
        return {"question": question, "cypher": cypher, "params": params, "rows": [], "rejected": True, "rejection_reason": str(e)}
    
    # 5. التنفيذ
    with driver.session() as session:
        result = session.run(cypher, **params)
        rows = [dict(record) for record in result]
        return {"question": question, "cypher": cypher, "params": params, "rows": rows, "rejected": False, "rejection_reason": None}