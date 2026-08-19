import pytest
from backend.agent import OmniAgent
from backend.tools import (
    calculate,
    get_weather,
    analyze_text,
    get_github_repo,
    rag_query,
    ml_ensemble_predict,
    evaluate_logic
)


# --- 1. RAG, ML Ensemble & Logic Engine Tests ---

def test_rag_query():
    res = rag_query("Pleximus AI Hackathon brief requirements")
    assert "error" not in res
    assert res["results_found"] > 0
    assert "retrieved_documents" in res

def test_ml_ensemble_predict():
    res = ml_ensemble_predict("This AI application is outstanding and works great")
    assert "error" not in res
    assert res["ensemble_prediction"] in ["Positive", "Negative", "Neutral/Query"]
    assert "individual_model_predictions" in res
    assert "Random_Forest" in res["individual_model_predictions"]
    assert "Naive_Bayes" in res["individual_model_predictions"]

def test_logic_engine():
    facts = {
        "core_tools_built": 3,
        "extension_tools_built": 1,
        "total_tools": 7,
        "has_react_inspector": True
    }
    res = evaluate_logic(facts)
    assert "error" not in res
    assert res["rules_fired"] > 0
    assert "deduced_conclusions" in res


# --- 2. Core Tool Tests ---

def test_calculator_basic():
    res = calculate("15 * 84 + sqrt(256)")
    assert "error" not in res
    assert res["result"] == 1276

def test_calculator_division_by_zero():
    res = calculate("100 / 0")
    assert "error" in res
    assert "Division by zero" in res["error"]

def test_calculator_invalid_syntax():
    res = calculate("import os; os.system('echo hi')")
    assert "error" in res

def test_text_utils():
    res = analyze_text("Pleximus AI Hackathon Agent", operation="full")
    assert res["word_count"] == 4
    assert res["char_count"] == 27
    
    res_rev = analyze_text("hello", operation="reverse")
    assert res_rev["processed_text"] == "olleh"

def test_weather_valid_and_invalid():
    res = get_weather("Ratnagiri")
    if "error" not in res:
        assert res["city"] == "Ratnagiri"
        assert "temperature_celsius" in res
    
    res_bad = get_weather("XyZ123NonExistentCity999")
    assert "error" in res_bad or "not found" in str(res_bad).lower()


# --- 3. Extension Tools Tests ---

def test_currency_tool():
    from backend.tools import convert_currency
    res = convert_currency(100, "USD", "INR")
    assert "error" not in res
    assert res["amount"] == 100
    assert res["from_currency"] == "USD"
    assert res["to_currency"] == "INR"
    assert res["converted_amount"] > 0
    assert "exchange_rate" in res

def test_wikipedia_tool():
    from backend.tools import get_wikipedia_summary
    res = get_wikipedia_summary("Alan Turing")
    if "error" not in res:
        assert "title" in res
        assert "Alan Turing" in res["title"]
        assert "summary" in res

def test_unit_converter():
    from backend.tools import convert_units
    res_km = convert_units(10, "km", "miles")
    assert "error" not in res_km
    assert round(res_km["result"], 2) == 6.21

def test_datetime_tool():
    from backend.tools import get_datetime_info
    res = get_datetime_info("London")
    assert "error" not in res
    assert "current_time" in res
    assert "timezone" in res

def test_todo_tool():
    from backend.tools import manage_todo
    add_res = manage_todo(action="add", task_text="Test automated task")
    assert "error" not in add_res
    assert "added" in add_res["message"].lower()

    list_res = manage_todo(action="list")
    assert "error" not in list_res
    assert list_res["total_tasks"] > 0

def test_prime_fibonacci_tool():
    from backend.tools import check_prime_fibonacci
    prime_res = check_prime_fibonacci("check_prime", 97)
    assert prime_res["is_prime"] is True

    fib_res = check_prime_fibonacci("fibonacci_sequence", 7)
    assert fib_res["sequence"] == [0, 1, 1, 2, 3, 5, 8]

def test_trivia_tool():
    from backend.tools import get_random_joke_or_trivia
    joke_res = get_random_joke_or_trivia("joke")
    assert "joke" in joke_res or "setup" in joke_res

def test_github_repo():
    res = get_github_repo("torvalds/linux")
    if "error" not in res:
        assert res["full_name"] == "torvalds/linux"
        assert res["stars"] > 50000

    res_bad = get_github_repo("invalid_format_without_slash")
    assert "error" in res_bad


# --- 4. Agent Integration & Fallback Router Tests ---

def test_agent_execution_currency():
    agent = OmniAgent()
    res = agent.execute_prompt("Convert 100 USD to INR")
    assert "answer" in res
    assert "convert_currency" in res.get("tools_called", [])

def test_agent_execution_weather():
    agent = OmniAgent()
    res = agent.execute_prompt("What is the weather in London?")
    assert "answer" in res
    assert "get_weather" in res.get("tools_called", [])

def test_agent_execution_math():
    agent = OmniAgent()
    res = agent.execute_prompt("Calculate 25 * 40 + 100")
    assert "answer" in res
    assert "calculate" in res.get("tools_called", [])

def test_agent_execution_rag():
    agent = OmniAgent()
    res = agent.execute_prompt("RAG: What are the brief requirements?")
    assert "answer" in res
    assert "rag_query" in res.get("tools_called", [])

def test_agent_execution_ml_ensemble():
    agent = OmniAgent()
    res = agent.execute_prompt("ML Ensemble: Predict sentiment of 'OmniAgent is incredible'")
    assert "answer" in res
    assert "ml_ensemble_predict" in res.get("tools_called", [])

def test_agent_execution_logic_engine():
    agent = OmniAgent()
    res = agent.execute_prompt("Logic: Evaluate rules with default facts")
    assert "answer" in res
    assert "evaluate_logic" in res.get("tools_called", [])
    assert "trace" in res

def test_agent_github_commands_copilot_response():
    agent = OmniAgent()
    res = agent.execute_prompt("tell me differnt github commands")
    assert "answer" in res
    # Must NOT call get_github_repo tool
    assert "get_github_repo" not in res.get("tools_called", [])
    # Must contain Git command instructions
    assert "git init" in res["answer"]
    assert "git commit" in res["answer"]
    assert "git branch" in res["answer"]

def test_agent_project_architecture_response():
    agent = OmniAgent()
    res = agent.execute_prompt("What is OmniAgent AI and its 7 tools?")
    assert "answer" in res
    assert "Calculator" in res["answer"]
    assert "RAG Vector Search" in res["answer"]
    assert "ML Ensemble Classifier" in res["answer"]
    assert "Symbolic Logic Engine" in res["answer"]

