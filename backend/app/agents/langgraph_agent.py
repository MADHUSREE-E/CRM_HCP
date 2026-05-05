import os
import json
import re
from typing import TypedDict, Optional, List
from datetime import datetime
from difflib import get_close_matches

import httpx
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END
from sqlalchemy.orm import Session
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# NOTE: gemma2-9b-it was decommissioned by Groq in 2025.
# We use the currently-supported Llama 3 models with automatic fallback.
PRIMARY_MODEL = "llama-3.3-70b-versatile"
FALLBACK_MODEL = "llama-3.1-8b-instant"


# ─────────────────────────────────────────────
#  Helpers
# ─────────────────────────────────────────────

def _make_http_client() -> httpx.Client:
    """Create an httpx client with SSL verification disabled.

    On Windows, Python often can't verify Groq's TLS chain because the
    system certificate store isn't exposed to OpenSSL. For local dev we
    disable verification; for production, set SSL_CERT_FILE to certifi
    instead.
    """
    return httpx.Client(verify=False, timeout=60.0)


def get_llm(model: str = PRIMARY_MODEL) -> ChatGroq:
    return ChatGroq(
        model=model,
        api_key=GROQ_API_KEY,
        temperature=0.1,
        max_tokens=2048,
        http_client=_make_http_client(),
    )


def extract_json_from_text(text: str) -> dict:
    if not text:
        return {}
    patterns = [
        r"```json\s*(\{.*?\})\s*```",
        r"```\s*(\{.*?\})\s*```",
        r"(\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                continue
    try:
        return json.loads(text.strip())
    except Exception:
        return {}


def llm_call(system: str, human: str, model: str = PRIMARY_MODEL) -> str:
    """Invoke the LLM with automatic fallback to a backup model."""
    try:
        llm = get_llm(model)
        response = llm.invoke([
            SystemMessage(content=system),
            HumanMessage(content=human),
        ])
        return response.content
    except Exception as exc:
        print(f"[LLM] primary model {model} failed: {exc}; trying fallback")
        if model != FALLBACK_MODEL:
            try:
                llm = get_llm(FALLBACK_MODEL)
                response = llm.invoke([
                    SystemMessage(content=system),
                    HumanMessage(content=human),
                ])
                return response.content
            except Exception as exc2:
                print(f"[LLM] fallback model also failed: {exc2}")
                raise
        raise


def find_hcp_by_name(db: Session, name: str):
    if not name:
        return None
    from app.models.models import HCP
    hcps = db.query(HCP).all()
    hcp_map = {h.name.lower(): h for h in hcps}
    name_lower = name.lower().strip()

    # Stage 1: Exact match
    if name_lower in hcp_map:
        print(f"[HCP Match] Exact match: '{name}' → {hcp_map[name_lower].name}")
        return hcp_map[name_lower]

    # Stage 2: Extract last name and try exact match (useful for "Patel" → "Dr. Rajesh Patel")
    name_clean = name_lower.replace("dr.", "").replace("dr ", "").strip()
    name_parts = name_clean.split()

    if len(name_parts) == 1 and len(name_parts[0]) > 2:
        # Single part (e.g., "Patel") — try matching on last name
        for hcp_name_key, hcp in hcp_map.items():
            hcp_parts = hcp_name_key.split()
            if hcp_parts and hcp_parts[-1] == name_parts[0]:
                print(f"[HCP Match] Last name match: '{name}' → {hcp.name}")
                return hcp

    # Stage 3: Fuzzy match with higher cutoff (0.75 is much stricter than 0.5)
    matches = get_close_matches(name_lower, hcp_map.keys(), n=5, cutoff=0.75)
    if matches:
        best_match = matches[0]
        best_hcp = hcp_map[best_match]
        print(f"[HCP Match] Fuzzy match (cutoff 0.75): '{name}' → {best_hcp.name}")
        return best_hcp

    # Stage 4: Substring match (strict: part must be > 3 chars to avoid false positives)
    for part in name_parts:
        if len(part) > 3:  # Stricter: was 2, now 3
            for hcp_name_key, hcp in hcp_map.items():
                if part in hcp_name_key:
                    print(f"[HCP Match] Substring match (part='{part}'): '{name}' → {hcp.name}")
                    return hcp

    print(f"[HCP Match] No match found for: '{name}'")
    return None


# ─────────────────────────────────────────────
#  Tool 4: analyze_sentiment
# ─────────────────────────────────────────────

def tool_analyze_sentiment(topics: str, notes: str) -> dict:
    combined = f"{topics or ''} {notes or ''}".strip()
    if not combined:
        return {"sentiment": "neutral", "confidence": 0.5, "indicators": []}

    system = """You are a pharmaceutical sales interaction analyst.
Analyze the sentiment of this interaction description.
Return ONLY a valid JSON object — no extra text:
{
  "sentiment": "positive",
  "confidence": 0.85,
  "indicators": ["doctor expressed strong interest", "requested follow-up samples"]
}
sentiment must be exactly one of: positive, neutral, negative
confidence is a float 0.0 to 1.0"""

    try:
        raw = llm_call(system, combined)
        result = extract_json_from_text(raw)
        if "sentiment" not in result or result["sentiment"] not in ("positive", "neutral", "negative"):
            result["sentiment"] = "neutral"
        result.setdefault("confidence", 0.5)
        result.setdefault("indicators", [])
        return result
    except Exception:
        return {"sentiment": "neutral", "confidence": 0.5, "indicators": []}


# ─────────────────────────────────────────────
#  Tool 5: suggest_next_steps
# ─────────────────────────────────────────────

def tool_suggest_next_steps(
    products: List[str],
    sentiment: str,
    topics: str,
    specialty: Optional[str] = None,
) -> dict:
    context = (
        f"Products discussed: {', '.join(products) if products else 'not specified'}\n"
        f"Sentiment: {sentiment}\n"
        f"Topics: {topics or 'not specified'}\n"
        f"HCP Specialty: {specialty or 'General Practice'}"
    )

    system = """You are a pharmaceutical sales strategy expert.
Based on this interaction, suggest 3 to 5 specific, actionable follow-up steps.
They must be clinically and pharma-contextually appropriate.
Return ONLY valid JSON — no extra text:
{
  "next_steps": [
    "Schedule follow-up call in 2 weeks to share Phase III trial results for [product]",
    "Send product monograph and clinical comparison chart via email",
    "Invite Dr. [name] to the upcoming regional cardiology symposium"
  ],
  "priority": "high"
}
priority must be one of: high, medium, low"""

    try:
        raw = llm_call(system, context)
        result = extract_json_from_text(raw)
        if "next_steps" not in result or not isinstance(result["next_steps"], list):
            raise ValueError("bad response")
        result.setdefault("priority", "medium")
        return result
    except Exception:
        return {
            "next_steps": [
                "Schedule a follow-up meeting in 2 weeks",
                "Send relevant clinical literature via email",
                "Follow up on sample availability and distribution",
            ],
            "priority": "medium",
        }


# ─────────────────────────────────────────────
#  AI Summary helper
# ─────────────────────────────────────────────

def generate_ai_summary(extracted: dict) -> str:
    system = (
        "Create a concise 2-3 sentence professional summary of this pharmaceutical "
        "HCP interaction for a CRM record. Be specific and include key outcomes."
    )
    try:
        return llm_call(system, json.dumps(extracted, indent=2, default=str)).strip()
    except Exception:
        hcp = extracted.get("hcp_name", "the HCP")
        products = extracted.get("products_discussed") or []
        loc = extracted.get("location", "")
        return (
            f"Meeting with {hcp}"
            + (f" at {loc}" if loc else "")
            + ". Discussed "
            + (", ".join(products) if products else "various topics")
            + "."
        )


# ─────────────────────────────────────────────
#  Tool 1: extract_and_log_interaction
# ─────────────────────────────────────────────

def tool_extract_and_log_interaction(message: str, db: Session) -> dict:
    today = datetime.now().strftime("%Y-%m-%d")

    system = f"""You are a pharmaceutical CRM data extraction assistant.
Today's date is {today}.
Extract structured interaction data from the user's natural language description.
Return ONLY a valid JSON object — no markdown, no extra text:
{{
  "hcp_name": "Dr. Full Name",
  "rep_name": null,
  "interaction_type": "in_person",
  "interaction_date": "{today}",
  "interaction_time": "14:00",
  "location": "hospital or clinic name",
  "attendees": [],
  "products_discussed": ["Product A"],
  "topics_discussed": "detailed description of topics covered",
  "materials_shared": [{{"name": "brochure title", "quantity": 2}}],
  "samples_distributed": [{{"product": "ProductName", "quantity": 5}}],
  "objectives": "meeting purpose",
  "notes": "additional observations"
}}

CRITICAL EXTRACTION RULES — read carefully:
- Extract ONLY information that is EXPLICITLY stated in the user's message.
- Do NOT invent, hallucinate, guess, or carry over information that isn't in this specific message.
- Do NOT use placeholder, example, or default values from this prompt.
- If a field is not clearly mentioned, return null (for scalar fields) or [] (for list fields).
- Empty/missing is ALWAYS better than made up.

Format rules:
- interaction_type must be one of: in_person, phone_call, virtual_meeting, email, conference.
  Default to "in_person" ONLY if the user clearly describes meeting in person; otherwise null.
- interaction_date: YYYY-MM-DD; use {today} only if user says "today"/"this morning" etc.; else null.
- interaction_time: HH:MM 24h; null if not mentioned.
- attendees, products_discussed, materials_shared, samples_distributed, follow_up_actions:
  empty list [] if not mentioned — never make up product names, brochures, or attendees.
- topics_discussed, objectives, notes: short factual text drawn from the message; null if not stated."""

    try:
        raw = llm_call(system, message)
        extracted = extract_json_from_text(raw)
    except Exception as exc:
        print(f"[extract] LLM call failed: {exc}")
        extracted = {}

    if not extracted.get("hcp_name"):
        extracted["hcp_name"] = ""
    if not extracted.get("interaction_date"):
        extracted["interaction_date"] = today
    if not extracted.get("interaction_type"):
        extracted["interaction_type"] = "in_person"

    hcp_id = None
    hcp_specialty = None
    if extracted.get("hcp_name"):
        hcp = find_hcp_by_name(db, extracted["hcp_name"])
        if hcp:
            hcp_id = hcp.id
            extracted["hcp_name"] = hcp.name
            extracted["hcp_specialty"] = hcp.specialty
            hcp_specialty = hcp.specialty

    sentiment_result = tool_analyze_sentiment(
        topics=extracted.get("topics_discussed", ""),
        notes=extracted.get("notes", ""),
    )
    extracted["sentiment"] = sentiment_result.get("sentiment", "neutral")

    next_steps_result = tool_suggest_next_steps(
        products=extracted.get("products_discussed") or [],
        sentiment=extracted.get("sentiment", "neutral"),
        topics=extracted.get("topics_discussed", ""),
        specialty=hcp_specialty,
    )
    extracted["follow_up_actions"] = next_steps_result.get("next_steps", [])
    extracted["next_steps"] = "\n".join(next_steps_result.get("next_steps", []))

    extracted["ai_summary"] = generate_ai_summary(extracted)
    extracted["hcp_id"] = hcp_id

    return {
        "extracted_fields": extracted,
        "hcp_id": hcp_id,
        "ai_summary": extracted["ai_summary"],
    }


# ─────────────────────────────────────────────
#  Tool 2: edit_interaction
# ─────────────────────────────────────────────

def tool_edit_interaction(message: str, current_form_state: dict, db: Session = None) -> dict:
    form_state_str = json.dumps(current_form_state, indent=2, default=str)

    system = f"""You are a CRM form editing assistant.
The user wants to correct a specific field in their interaction record.
Current form state:
{form_state_str}

Identify ONLY the field(s) that need changing and return ONLY a valid JSON object with the updated values.
Example: {{"interaction_time": "16:00"}}

Valid field names: hcp_name, rep_name, interaction_type, interaction_date, interaction_time,
location, attendees, products_discussed, topics_discussed, materials_shared,
samples_distributed, objectives, notes, sentiment, follow_up_actions, next_steps

Rules:
- If the user mentions changing a doctor's name (e.g., "change to Dr. X" or "change to vaishnavi"),
  ALWAYS extract hcp_name with the exact name the user provided.
- interaction_date: YYYY-MM-DD
- interaction_time: HH:MM 24h
- attendees, products_discussed, follow_up_actions: full updated list as JSON array
- Return ONLY the fields that change — do not repeat unchanged fields"""

    try:
        raw = llm_call(system, f"User correction: {message}")
        updated = extract_json_from_text(raw)
        print(f"[edit_interaction] LLM extracted: {updated}")
    except Exception as e:
        print(f"[edit_interaction] LLM extraction failed: {e}")
        updated = {}

    # If the user changed the HCP's name, try to re-match against the database
    # so hcp_id stays consistent with hcp_name. Otherwise, on save+reload, the
    # joined HCP record's name would override the user's correction.
    if db is not None and "hcp_name" in updated and updated["hcp_name"]:
        new_name = updated["hcp_name"]
        print(f"[edit_interaction] Attempting to match HCP name: '{new_name}'")
        matched = find_hcp_by_name(db, new_name)
        if matched:
            # Found a matching HCP — sync id/name/specialty
            print(f"[edit_interaction] Matched to database HCP: {matched.name} (id={matched.id})")
            updated["hcp_name"] = matched.name
            updated["hcp_id"] = matched.id
            updated["hcp_specialty"] = matched.specialty
        else:
            # No HCP in the DB matches — keep the user's free-text name but
            # clear the hcp_id so we don't keep pointing at the OLD doctor.
            print(f"[edit_interaction] No database match for '{new_name}' — storing as free-text")
            updated["hcp_id"] = None
            updated["hcp_specialty"] = ""

    print(f"[edit_interaction] Final updated fields: {updated}")

    return {
        "updated_fields": updated,
        "message": f"Updated {', '.join(updated.keys())}" if updated else "No changes identified",
    }


# ─────────────────────────────────────────────
#  Tool 3: get_hcp_history
# ─────────────────────────────────────────────

def tool_get_hcp_history(
    hcp_name: Optional[str],
    hcp_id: Optional[int],
    db: Session,
) -> dict:
    from app.models.models import HCP, Interaction

    hcp = None
    if hcp_id:
        hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
    if not hcp and hcp_name:
        hcp = find_hcp_by_name(db, hcp_name)

    if not hcp:
        return {
            "history": [],
            "summary": "I couldn't find that HCP in the database. Please check the name and try again.",
        }

    interactions = (
        db.query(Interaction)
        .filter(Interaction.hcp_id == hcp.id)
        .order_by(Interaction.interaction_date.desc())
        .limit(5)
        .all()
    )

    if not interactions:
        return {
            "history": [],
            "summary": f"No previous interactions found for {hcp.name}.",
        }

    history_list = []
    for inter in interactions:
        history_list.append({
            "date": inter.interaction_date.strftime("%B %d, %Y") if inter.interaction_date else "Unknown date",
            "type": inter.interaction_type or "unknown",
            "location": inter.location or "",
            "products": inter.products_discussed or [],
            "sentiment": inter.sentiment or "neutral",
            "notes": inter.notes or "",
            "ai_summary": inter.ai_summary or "",
        })

    system = (
        f"You are a pharmaceutical sales assistant. Summarize the following interaction history "
        f"for {hcp.name} ({hcp.specialty or 'General Practice'}) in a concise, professional narrative. "
        "Highlight key patterns, products discussed, relationship trend, and notable outcomes."
    )

    try:
        summary = llm_call(system, json.dumps(history_list, indent=2))
    except Exception:
        summary = (
            f"Found {len(interactions)} interaction(s) with {hcp.name}. "
            "Most recent: " + history_list[0]["date"] + "."
        )

    return {"history": history_list, "summary": summary, "hcp_name": hcp.name}


# ─────────────────────────────────────────────
#  LangGraph Agent State
# ─────────────────────────────────────────────

class AgentState(TypedDict):
    messages: List[dict]
    current_interaction: dict
    extracted_fields: dict
    tool_used: str
    hcp_id: Optional[int]
    reply: str
    intent: str


# ─────────────────────────────────────────────
#  LangGraph Nodes (closures over `db`)
# ─────────────────────────────────────────────

def make_router_node(db: Session):
    def router_node(state: AgentState) -> dict:
        messages = state.get("messages", [])
        last_msg = messages[-1]["content"] if messages else ""
        current = state.get("current_interaction") or state.get("extracted_fields") or {}
        has_existing = bool(current)

        system = """Classify the user's message as exactly one of: extract, edit, history

extract — user is describing a new HCP interaction (meeting, call, visit, conference)
edit    — user is correcting/updating a specific field (keywords: change, actually, update, wrong, it was, correct, make it, fix)
history — user is asking about past interactions (keywords: last, previous, history, before, last time, what did I, when was)

Return ONLY the single word: extract  OR  edit  OR  history"""

        try:
            raw = llm_call(system, last_msg)
            intent = raw.strip().lower().split()[0] if raw.strip() else "extract"
            if intent not in ("extract", "edit", "history"):
                intent = "extract"
        except Exception:
            intent = "extract"

        if intent == "edit" and not has_existing:
            intent = "extract"

        return {"intent": intent}

    return router_node


def make_extract_node(db: Session):
    def extract_node(state: AgentState) -> dict:
        messages = state.get("messages", [])
        last_msg = messages[-1]["content"] if messages else ""

        result = tool_extract_and_log_interaction(last_msg, db)
        extracted = result.get("extracted_fields", {})
        hcp_id = result.get("hcp_id")

        hcp_name = extracted.get("hcp_name") or "the HCP"
        itype = (extracted.get("interaction_type") or "interaction").replace("_", " ")
        location = extracted.get("location") or ""
        products = extracted.get("products_discussed") or []
        sentiment = extracted.get("sentiment", "neutral")
        next_steps = extracted.get("follow_up_actions") or []

        sentiment_emoji = {"positive": "😊", "neutral": "😐", "negative": "😕"}.get(sentiment, "😐")

        reply_parts = [f"I've logged your interaction with **{hcp_name}**!"]
        if location:
            reply_parts.append(f"This was a **{itype}** at **{location}**.")
        if products:
            reply_parts.append(f"Products discussed: **{', '.join(products)}**.")
        reply_parts.append(f"Sentiment: {sentiment_emoji} **{sentiment.capitalize()}**.")

        if next_steps:
            steps_text = "\n".join(f"• {s}" for s in next_steps[:3])
            reply_parts.append(f"\n**Suggested follow-up actions:**\n{steps_text}")

        reply_parts.append(
            "\n\nAll form fields have been auto-filled. "
            "Say something like *'Change the time to 4pm'* if anything needs correction."
        )

        return {
            "extracted_fields": extracted,
            "hcp_id": hcp_id,
            "tool_used": "extract_and_log_interaction",
            "reply": " ".join(reply_parts),
        }

    return extract_node


def make_edit_node(db: Session):
    def edit_node(state: AgentState) -> dict:
        messages = state.get("messages", [])
        last_msg = messages[-1]["content"] if messages else ""
        existing = {**(state.get("current_interaction") or {}), **(state.get("extracted_fields") or {})}

        result = tool_edit_interaction(last_msg, existing, db=db)
        updated = result.get("updated_fields", {})
        merged = {**existing, **updated}

        if updated:
            readable = ", ".join(k.replace("_", " ") for k in updated.keys())
            reply = f"Done! I've updated **{readable}** as requested. The form has been refreshed."
        else:
            reply = (
                "I couldn't identify exactly what to change. "
                "Try being more specific, e.g. *'Change the location to Apollo Hospital'* "
                "or *'Update the time to 4:30 PM'*."
            )

        return {
            "extracted_fields": merged,
            "tool_used": "edit_interaction",
            "reply": reply,
        }

    return edit_node


def make_history_node(db: Session):
    def history_node(state: AgentState) -> dict:
        messages = state.get("messages", [])
        last_msg = messages[-1]["content"] if messages else ""
        hcp_id = state.get("hcp_id")
        extracted = state.get("extracted_fields") or {}
        hcp_name = extracted.get("hcp_name")

        system = "Extract the doctor's name from this message. Return ONLY the name — nothing else. If no name found, return empty string."
        try:
            candidate = llm_call(system, last_msg).strip()
            if candidate and len(candidate) < 100:
                hcp_name = candidate
        except Exception:
            pass

        result = tool_get_hcp_history(hcp_name=hcp_name, hcp_id=hcp_id, db=db)
        summary = result.get("summary", "No history available.")

        reply = f"**Interaction History**\n\n{summary}"

        return {
            "tool_used": "get_hcp_history",
            "reply": reply,
        }

    return history_node


def route_intent(state: AgentState) -> str:
    return state.get("intent", "extract")


# ─────────────────────────────────────────────
#  Main entry point — builds & invokes the StateGraph
# ─────────────────────────────────────────────

def run_agent(
    message: str,
    interaction_id: Optional[int],
    current_form_state: dict,
    db: Session,
) -> dict:
    router_node = make_router_node(db)
    extract_node = make_extract_node(db)
    edit_node = make_edit_node(db)
    history_node = make_history_node(db)

    workflow = StateGraph(AgentState)

    workflow.add_node("router", router_node)
    workflow.add_node("extract", extract_node)
    workflow.add_node("edit", edit_node)
    workflow.add_node("history", history_node)

    workflow.set_entry_point("router")

    workflow.add_conditional_edges(
        "router",
        route_intent,
        {
            "extract": "extract",
            "edit": "edit",
            "history": "history",
        },
    )

    workflow.add_edge("extract", END)
    workflow.add_edge("edit", END)
    workflow.add_edge("history", END)

    app_graph = workflow.compile()

    initial_state: AgentState = {
        "messages": [{"role": "user", "content": message}],
        "current_interaction": current_form_state,
        "extracted_fields": {},
        "tool_used": "",
        "hcp_id": None,
        "reply": "",
        "intent": "",
    }

    result = app_graph.invoke(initial_state)

    return {
        "reply": result.get("reply", "I processed your request."),
        "extracted_fields": result.get("extracted_fields", {}),
        "tool_used": result.get("tool_used", "extract_and_log_interaction"),
    }
