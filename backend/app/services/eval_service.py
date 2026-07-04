import re
import json
import logging
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from app.config.settings import settings
from app.utils.scorer import calculate_overall_score, get_score_label

logger = logging.getLogger(__name__)

# ---------------------------
# LLM for evaluation
# ---------------------------
eval_llm = ChatGroq(
    api_key=settings.GROQ_API_KEY,
    model_name="llama3-8b-8192",
    timeout=30,
    max_retries=2,
    max_tokens=200,
    temperature=0.0,  # Evaluation mein creativity nahi chahiye
)

# Context ko evaluation ke liye bhi limit karo
MAX_EVAL_CONTEXT_CHARS = 4000


# ---------------------------
# Helper: truncate context (FIX: context truncation missing)
# ---------------------------
def _truncate(text: str, max_chars: int = MAX_EVAL_CONTEXT_CHARS) -> str:
    if len(text) > max_chars:
        return text[:max_chars]
    return text


# ---------------------------
# Helper: robust number extraction (FIX: fragile float parsing)
# ---------------------------
def _extract_number(value, default: float = 0.0) -> float:
    """
    JSON se number aaye to seedha use karo, warna text ke andar se
    regex se number nikal lo — LLM chahe kaisa bhi format de, crash nahi hoga.
    """
    try:
        return max(0.0, min(1.0, float(value)))
    except (ValueError, TypeError):
        match = re.search(r"(\d+\.?\d*)", str(value))
        if match:
            return max(0.0, min(1.0, float(match.group(1))))
        return default


# ---------------------------
# Helper: robust boolean extraction (FIX: hallucination strict match)
# ---------------------------
def _extract_bool(value, default: bool = True) -> bool:
    """
    JSON boolean aaye to seedha use karo, warna text ke andar 'yes'/'true'
    dhundo — exact match ('yes' == result) fragile hai, isliye 'in' check.
    """
    if isinstance(value, bool):
        return value

    text = str(value).strip().lower()
    if "yes" in text or "true" in text:
        return True
    elif "no" in text or "false" in text:
        return False

    logger.warning(f"Unexpected hallucination value: '{value}' — True (safe default) return kar raha hai")
    return default


# ---------------------------
# Combined Evaluation — SINGLE LLM CALL
# (FIX: 3 sequential LLM calls -> ab sirf 1 call mein sab kuch)
# ---------------------------
def _run_combined_evaluation(question: str, answer: str, context: str) -> dict:
    context = _truncate(context)

    messages = [
        SystemMessage(content=(
            "You are a strict evaluator. Given a context, question, and answer, "
            "evaluate the answer on three metrics and reply with ONLY a valid JSON "
            "object in this exact format, nothing else, no explanation:\n"
            '{"faithfulness": 0.0, "relevancy": 0.0, "hallucination": false}\n\n'
            "faithfulness: how well the answer is grounded in the context (0.0 to 1.0)\n"
            "relevancy: how relevant the answer is to the question (0.0 to 1.0)\n"
            "hallucination: true if the answer contains info NOT present in the context, else false"
        )),
        HumanMessage(content=f"Context: {context}\n\nQuestion: {question}\n\nAnswer: {answer}")
    ]

    response = eval_llm.invoke(messages)
    raw = response.content.strip()

    # JSON ko response ke andar se dhundo (LLM kabhi extra text bhi de sakta hai)
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        logger.warning(f"JSON nahi mila evaluation response mein. Raw: '{raw}'")
        raise ValueError("Evaluator response mein JSON nahi mila")

    data = json.loads(match.group(0))

    return {
        "faithfulness_score": _extract_number(data.get("faithfulness")),
        "relevancy_score": _extract_number(data.get("relevancy")),
        "hallucination": _extract_bool(data.get("hallucination")),
    }


# ---------------------------
# Public wrappers (backward-compatible names, isolated error handling)
# ---------------------------
def check_faithfulness(answer: str, context: str) -> float:
    if not answer or not context:
        return 0.0
    try:
        result = _run_combined_evaluation("", answer, context)
        return result["faithfulness_score"]
    except Exception as e:
        logger.error(f"Faithfulness check error: {str(e)}")
        return 0.0


def check_relevancy(question: str, answer: str) -> float:
    if not question or not answer:
        return 0.0
    try:
        # Context nahi diya gaya to khali string bhej denge — combined call phir bhi kaam karega
        result = _run_combined_evaluation(question, answer, "")
        return result["relevancy_score"]
    except Exception as e:
        logger.error(f"Relevancy check error: {str(e)}")
        return 0.0


def check_hallucination(answer: str, context: str) -> bool:
    if not answer or not context:
        return True
    try:
        result = _run_combined_evaluation("", answer, context)
        return result["hallucination"]
    except Exception as e:
        logger.error(f"Hallucination check error: {str(e)}")
        return True


# ---------------------------
# Full Evaluation — MAIN ENTRY POINT (yahan sirf 1 LLM call lagega, 3 nahi)
# ---------------------------
def evaluate_answer(
    question: str,
    answer: str,
    context_chunks: list[str]
) -> dict:

    if not question or not answer or not context_chunks:
        logger.warning("Evaluation ke liye incomplete data — default scores return kar raha hai")
        return {
            "faithfulness_score": 0.0,
            "relevancy_score": 0.0,
            "hallucination": True,
            "overall_score": 0.0,
            "label": "Poor"
        }

    try:
        context = "\n".join(context_chunks)

        # Yahan sirf EK LLM call lag rahi hai, teen ki jagah
        result = _run_combined_evaluation(question, answer, context)

        faithfulness = result["faithfulness_score"]
        relevancy = result["relevancy_score"]
        hallucination = result["hallucination"]

        overall = calculate_overall_score(faithfulness, relevancy, hallucination)
        label = get_score_label(overall)

        logger.info(f"Evaluation done — Score: {overall} | Label: {label}")

        return {
            "faithfulness_score": faithfulness,
            "relevancy_score": relevancy,
            "hallucination": hallucination,
            "overall_score": overall,
            "label": label
        }

    except Exception as e:
        logger.error(f"Full evaluation error: {str(e)}")
        return {
            "faithfulness_score": 0.0,
            "relevancy_score": 0.0,
            "hallucination": True,
            "overall_score": 0.0,
            "label": "Poor"
        }