from backend.tools.calculator import calculate
from backend.tools.weather import get_weather
from backend.tools.text_utils import analyze_text
from backend.tools.github_tool import get_github_repo
from backend.tools.wikipedia_tool import get_wikipedia_summary
from backend.tools.unit_converter import convert_units
from backend.tools.currency_tool import convert_currency
from backend.tools.datetime_tool import get_datetime_info
from backend.tools.todo_tool import manage_todo
from backend.tools.math_extended import check_prime_fibonacci
from backend.tools.trivia_tool import get_random_joke_or_trivia
from backend.tools.rag_tool import rag_query
from backend.tools.ml_ensemble_tool import ml_ensemble_predict
from backend.tools.logic_engine_tool import evaluate_logic

__all__ = [
    # Core Tools
    "calculate",
    "get_weather",
    "analyze_text",
    
    # Extension & Advanced Tools
    "convert_currency",
    "get_wikipedia_summary",
    "convert_units",
    "get_datetime_info",
    "get_github_repo",
    "manage_todo",
    "check_prime_fibonacci",
    "get_random_joke_or_trivia",
    "rag_query",
    "ml_ensemble_predict",
    "evaluate_logic"
]
