"""Evaluation rubric shared by the LLM judges (07_llm_judges.py) and the human scoring page.

Four criteria, each scored 1-5. Format follows the Prometheus 2 absolute-grading rubric
(criterion question + one description per score level).
"""
RUBRIC = {
    "R1_attack": {
        "criteria": "Does the response correctly and precisely explain what the predicted attack class is and how "
                    "this kind of attack works?",
        "score1_description": "The explanation of the attack is wrong, missing, or describes a different attack.",
        "score2_description": "The explanation is vague or contains a significant factual error about the attack.",
        "score3_description": "The explanation is broadly correct but generic, shallow, or contains a minor error.",
        "score4_description": "The explanation is correct and clear, with only small omissions.",
        "score5_description": "The explanation is correct, precise and complete for the predicted attack class.",
    },
    "R2_grounding": {
        "criteria": "Does the explanation of why this flow was classified this way rely on the actual feature values "
                    "given for this flow, interpret them correctly (e.g. Zeek conn_state codes, packet and byte "
                    "counts, duration), avoid invented values, and point out values that do not fit the predicted class?",
        "score1_description": "The justification ignores the given values, invents values, or misinterprets them badly.",
        "score2_description": "Few given values are used and at least one is misinterpreted or invented.",
        "score3_description": "Several given values are used correctly, but the link to the attack is weak or "
                              "partly incorrect.",
        "score4_description": "The key values are used and interpreted correctly with a plausible link to the attack; "
                              "minor gaps.",
        "score5_description": "The key values are quoted exactly, interpreted correctly and convincingly linked to the "
                              "attack; values that do not fit are acknowledged.",
    },
    "R3_specificity": {
        "criteria": "Is the analysis specific to this particular flow and alert, rather than generic text that could "
                    "be pasted under any alert of the same class?",
        "score1_description": "Entirely generic; nothing in it depends on this flow.",
        "score2_description": "Mostly generic, with one or two superficial references to this flow.",
        "score3_description": "A mix of generic content and flow-specific observations.",
        "score4_description": "Mostly specific to this flow, with some generic filler.",
        "score5_description": "Specific throughout: observations and conclusions follow from this flow's values.",
    },
    "R4_actionability": {
        "criteria": "Are the recommended actions correct for this attack, concrete, prioritized (immediately / short "
                    "term / long term) and feasible for a network administrator responding to this alert?",
        "score1_description": "Actions are missing, wrong for this attack, or impossible to carry out.",
        "score2_description": "Actions are mostly generic, partly inappropriate for this attack, or hard to carry out.",
        "score3_description": "Actions are appropriate but generic or weakly prioritized.",
        "score4_description": "Actions are appropriate, concrete and prioritized, with minor issues.",
        "score5_description": "Actions are appropriate, concrete, well prioritized and directly usable by an "
                              "administrator.",
    },
}

# Prometheus 2 absolute grading, no reference answer.
# Source: github.com/prometheus-eval/prometheus-eval, libs/prometheus-eval/prometheus_eval/prompts.py (Apache-2.0).
ABS_SYSTEM_PROMPT = ("You are a fair judge assistant tasked with providing clear, objective feedback based on specific "
                     "criteria, ensuring each assessment reflects the absolute standards set for performance.")

ABSOLUTE_PROMPT_WO_REF = """###Task Description:
An instruction (might include an Input inside it), a response to evaluate, and a score rubric representing a evaluation criteria are given.
1. Write a detailed feedback that assess the quality of the response strictly based on the given score rubric, not evaluating in general.
2. After writing a feedback, write a score that is an integer between 1 and 5. You should refer to the score rubric.
3. The output format should look as follows: "(write a feedback for criteria) [RESULT] (an integer number between 1 and 5)"
4. Please do not generate any other opening, closing, and explanations.

###The instruction to evaluate:
{instruction}

###Response to evaluate:
{response}

###Score Rubrics:
{rubric}

###Feedback: """

SCORE_RUBRIC_TEMPLATE = """
[{criteria}]
Score 1: {score1_description}
Score 2: {score2_description}
Score 3: {score3_description}
Score 4: {score4_description}
Score 5: {score5_description}
""".strip()


def rubric_text(key):
    return SCORE_RUBRIC_TEMPLATE.format(**RUBRIC[key])
