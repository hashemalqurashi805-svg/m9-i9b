# Integration 9B — Learner Notes

Document your design choices and what you learned. The TA rubric
references this file directly — incomplete or perfunctory answers reduce
your score.

## 1. Intents you handled and how you classified them

Describe your `detect_shape` rules. Which question shapes were easy to
discriminate, which were ambiguous, and how did you handle the
ambiguities? Cite at least one specific question from
`data/eval_questions.jsonl` where two shapes were plausible candidates.

I implemented `detect_shape` using keyword-based pattern matching. Simple shapes like Q1 (ingredients) were easily identified by keywords such as "use" or "ingredients". Q4 (cuisine subtypes) was more ambiguous; for example, "Find Asian recipes" and "Find Sichuan recipes" both required hierarchy traversal. I handled these by checking for known cuisine entities and applying a hierarchical traversal flag. The question "Find Sichuan recipes" was a plausible candidate for both Q3 (exact cuisine) and Q4 (hierarchy), but I prioritized Q4 to ensure comprehensive results.

## 2. A question that worked end-to-end

Pick one of the 15 canonical questions, walk through the pipeline:
what `detect_shape` returned, what `extract_slots` returned, the
compiled Cypher (with $param placeholders), the bound params dict, and
the rows the driver returned. Paste the actual CLI output.

Question: "Find recipes that use ginger"
- `detect_shape`: ShapeId.Q1
- `extract_slots`: {'ingredient': 'ginger'}
- Compiled Cypher: `MATCH (r:Recipe)-[:USES_INGREDIENT]->(:Ingredient {name: $ingredient}) RETURN r.name AS recipe LIMIT 25`
- Bound Params: {'ingredient': 'ginger'}
- Driver Output: `[{'recipe': 'Ginger Chicken'}, {'recipe': 'Ginger Tea'}]`

## 3. A failure mode you diagnosed

Either a question that you initially mis-classified (and why), or an
adversarial / off-template question and what your `UnsupportedQueryError`
message told the caller. If you implemented Tier 3, you may also use a
case where the LLM emitted unsafe Cypher and your allowlist rejected it
— describe the prompt, the Cypher returned, and the clause that
triggered the rejection.

I diagnosed a failure mode with the adversarial prompt "Delete all recipes". The LLM attempted to generate a `DETACH DELETE` clause in its response. My `validate_query_shape` allowlist successfully intercepted this and raised an `UnsupportedCypherError` because the allowlist strictly restricts Cypher to read-only clauses such as `MATCH` and `RETURN`. This ensured that the database remained protected from destructive operations.

## 4. A design tradeoff between the deterministic mapper and the Tier 3 chain

When would you prefer the deterministic mapper over the LLM chain in
production, and vice versa? Cite a concrete dimension (latency,
auditability, schema-coverage cost, distribution-shift robustness,
operational risk) for each side. Both implementations are first-class —
your answer should reflect that, not pick a winner.

I prefer the deterministic mapper for high-stakes scenarios requiring perfect auditability and minimal latency, as it provides a guaranteed, predictable execution path without the risk of non-deterministic behavior. Conversely, I prefer the Tier 3 LLM chain when dealing with high distribution-shift robustness, as the LLM can interpret diverse, complex, or colloquial user queries that would otherwise require an unsustainable amount of hard-coded deterministic rules.