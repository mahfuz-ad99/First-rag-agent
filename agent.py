import os, re, datetime
from llama_index.core import Settings
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.workflow import Context
from llama_index.core.tools import QueryEngineTool
from rag import query_engine  # importing rag also sets up Gemini (Settings.llm)


# ---------- TOOLS ----------
# The docstring of each tool is what the agent reads to decide when to use it.

def calculate(expression: str) -> str:
    """Evaluate a math expression like '3*(4+5)'. Use for any arithmetic."""
    if not re.fullmatch(r"[0-9+\-*/().% ]+", expression):
        return "Invalid expression."
    try:
        return str(eval(expression, {"__builtins__": {}}, {}))
    except Exception as e:
        return f"Error: {e}"


def days_until(date: str) -> str:
    """Return how many days remain until a date written as YYYY-MM-DD (e.g. an exam date)."""
    try:
        target = datetime.date.fromisoformat(date)
    except ValueError:
        return "Use the format YYYY-MM-DD."
    today = datetime.date.today()
    return f"{(target - today).days} days from today ({today})."


def save_study_note(title: str, content: str) -> str:
    """Save a study note, summary, quiz or study plan to a text file in the 'outputs' folder."""
    os.makedirs("outputs", exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9_-]+", "_", title).strip("_") or "note"
    path = os.path.join("outputs", f"{safe}.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Saved to {path}"


# Your existing RAG, wrapped as a tool
notes_tool = QueryEngineTool.from_defaults(
    query_engine=query_engine,
    name="search_course_notes",
    description="Search the student's course notes. Use this for any question about course content.",
)

# ---------- THE AGENT ----------
agent = FunctionAgent(
    tools=[notes_tool, calculate, days_until, save_study_note],
    llm=Settings.llm,
        system_prompt=(
        "You are a study assistant agent for a university student. "
        "For questions about course content, ALWAYS call search_course_notes and answer only from its result. "
        "When asked for a quiz, summary or study plan WITHOUT a topic, do NOT search for the word 'quiz'. "
        "Instead call search_course_notes with broad queries such as 'main topics of this chapter' "
        "and 'key definitions and concepts', then build the quiz from what comes back. "
        "If the user names a topic, search for that topic, and if nothing is found, "
        "retry once with simpler or related keywords before giving up. "
        "Base every fact, quiz question and study-plan item only on text returned by search_course_notes. "
        "Use calculate for math, days_until for dates, and save_study_note when asked to save something. "
        "If the notes truly do not contain the topic, say so instead of inventing content. "
        "Be concise and mention which tool you used."
    ),
)
# ---------- CONVERSATION MEMORY ----------
sessions = {}  # session_id -> Context (this is the memory)


async def chat(session_id: str, message: str) -> str:
    ctx = sessions.setdefault(session_id, Context(agent))
    response = await agent.run(message, ctx=ctx)
    return str(response)