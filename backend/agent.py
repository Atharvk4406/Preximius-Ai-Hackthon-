import json
import time
import re
from typing import Dict, List, Any, Optional

from google import genai
from google.genai import types
from backend.config import Config
from backend.tools import (
    # Core Tools
    calculate,
    get_weather,
    analyze_text,
    # Extension Tools
    convert_currency,
    get_wikipedia_summary,
    convert_units,
    get_datetime_info,
    get_github_repo,
    manage_todo,
    check_prime_fibonacci,
    get_random_joke_or_trivia,
    # Advanced & AI Tools
    rag_query,
    ml_ensemble_predict,
    evaluate_logic
)

# Registry of python functions callable by the agent
TOOL_MAP = {
    # Core Tools
    "calculate": calculate,
    "get_weather": get_weather,
    "analyze_text": analyze_text,
    
    # Extension Tools
    "convert_currency": convert_currency,
    "get_wikipedia_summary": get_wikipedia_summary,
    "convert_units": convert_units,
    "get_datetime_info": get_datetime_info,
    "get_github_repo": get_github_repo,
    "manage_todo": manage_todo,
    "check_prime_fibonacci": check_prime_fibonacci,
    "get_random_joke_or_trivia": get_random_joke_or_trivia,
    
    # Advanced & AI Tools
    "rag_query": rag_query,
    "ml_ensemble_predict": ml_ensemble_predict,
    "evaluate_logic": evaluate_logic
}


class OmniAgent:
    """
    Autonomous AI Agent with natural-language tool decision making and ReAct trace inspection.
    Includes Core Tools (Math, Weather, Lookup, Currency Conversion, Text), Extension Tools,
    and Advanced AI Tools (RAG Vector Store, ML Ensemble Classifier, Symbolic Logic Engine).
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or Config.get_api_key()
        self.tools = list(TOOL_MAP.values())

    def execute_prompt(self, user_prompt: str, api_key_override: Optional[str] = None) -> Dict[str, Any]:
        start_time = time.time()
        key_to_use = api_key_override or self.api_key or Config.get_api_key()

        trace_steps: List[Dict[str, Any]] = []

        if key_to_use and "YOUR_GEMINI_API_KEY" not in key_to_use:
            try:
                result = self._run_gemini_agent(user_prompt, key_to_use, trace_steps)
                total_duration = round(time.time() - start_time, 3)
                result["duration_seconds"] = total_duration
                result["mode"] = "Gemini LLM Agent Engine"
                return result
            except Exception as e:
                trace_steps.append({
                    "step": "llm_error",
                    "info": f"Gemini API Notice: {str(e)}. Falling back to Local Agent Reasoning Engine."
                })

        # Fallback to local intelligent natural language agent
        result = self._run_local_fallback_agent(user_prompt, trace_steps)
        total_duration = round(time.time() - start_time, 3)
        result["duration_seconds"] = total_duration
        result["mode"] = "Local Autonomous Agent Engine"
        return result

    def _run_gemini_agent(self, user_prompt: str, api_key: str, trace_steps: List[Dict[str, Any]]) -> Dict[str, Any]:
        client = genai.Client(api_key=api_key)

        trace_steps.append({
            "step": "intent_analysis",
            "info": "Analyzing user query and planning tool selection via Gemini LLM."
        })

        system_instruction = (
            "You are OmniAgent, an autonomous AI Agent built for tool-calling, decision making, and intelligent responses. "
            "You have access to the following tools:\n"
            "1. calculate(expression: str): Pure local safe math evaluator (+, -, *, /, %, sqrt, pow, factorial, sin, cos, percentages).\n"
            "2. get_weather(city_name: str): Real-time weather lookup via Open-Meteo API for any city worldwide.\n"
            "3. convert_currency(amount: float, from_currency: str, to_currency: str): Convert money between world currencies using live exchange rates.\n"
            "4. get_wikipedia_summary(topic: str): Look up summaries and facts about people, places, concepts, or topics.\n"
            "5. convert_units(value: float, from_unit: str, to_unit: str): Convert length, weight, and temperature measurements.\n"
            "6. analyze_text(text: str, operation: str): Text analysis and transformations (word count, casing, reversal).\n"
            "7. get_datetime_info(location_or_tz: str): Current date, time, and timezone in any city.\n"
            "8. get_github_repo(repo_full_name: str): Stars, forks, language, and details for GitHub repositories.\n"
            "9. manage_todo(action: str, task_text: str, task_id: int): In-memory To-Do list manager (add, list, complete, delete).\n"
            "10. check_prime_fibonacci(operation: str, number: int): Prime number checker and Fibonacci generator.\n"
            "11. get_random_joke_or_trivia(category: str): Programming jokes and trivia.\n"
            "12. rag_query(query: str): Vector knowledge base search over documentation using TF-IDF & Cosine Similarity.\n"
            "13. ml_ensemble_predict(text_or_features: str): ML ensemble voting classifier (Random Forest + Naive Bayes + Logistic Regression) for sentiment and text classification.\n"
            "14. evaluate_logic(facts: dict): Symbolic logic forward-chaining rule deduction engine.\n\n"
            "INSTRUCTIONS:\n"
            "- When a user query requires facts, math, weather, currency, RAG, ML, logic, or lookup, call the corresponding tool.\n"
            "- Once the tool output is received, use the data to construct a helpful, clear, and articulate final answer.\n"
            "- For general questions or coding tasks, respond conversationally and accurately."
        )

        model_name = Config.DEFAULT_MODEL
        tools_called = []

        try:
            # First turn: Ask model with tools
            response = client.models.generate_content(
                model=model_name,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    tools=self.tools,
                    system_instruction=system_instruction
                ),
            )
        except Exception:
            model_name = "gemini-1.5-flash"
            response = client.models.generate_content(
                model=model_name,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    tools=self.tools,
                    system_instruction=system_instruction
                ),
            )

        # Inspect if model made function calls
        function_calls = []
        if response.candidates:
            for candidate in response.candidates:
                if candidate.content and candidate.content.parts:
                    for part in candidate.content.parts:
                        if part.function_call:
                            function_calls.append(part.function_call)

        if function_calls:
            # Execute tool(s) and collect tool outputs
            function_response_parts = []
            executed_results_summary = []

            for fn_call in function_calls:
                tool_name = fn_call.name
                tools_called.append(tool_name)
                args_dict = dict(fn_call.args) if fn_call.args else {}

                trace_steps.append({
                    "step": "tool_call",
                    "tool": tool_name,
                    "arguments": args_dict,
                    "timestamp": time.strftime("%H:%M:%S")
                })

                func = TOOL_MAP.get(tool_name)
                if func:
                    t0 = time.time()
                    try:
                        tool_output = func(**args_dict)
                    except Exception as err:
                        tool_output = {"error": f"Tool execution exception: {str(err)}"}
                    dur = round(time.time() - t0, 3)

                    trace_steps.append({
                        "step": "tool_result",
                        "tool": tool_name,
                        "result": tool_output,
                        "duration_seconds": dur,
                        "timestamp": time.strftime("%H:%M:%S")
                    })

                    executed_results_summary.append(tool_output)

                    # Build function response part for multi-turn model synthesis
                    function_response_parts.append(
                        types.Part.from_function_response(
                            name=tool_name,
                            response={"result": tool_output}
                        )
                    )

            # Turn 2: Feed tool results back to Gemini to synthesize natural response
            try:
                second_response = client.models.generate_content(
                    model=model_name,
                    contents=[
                        types.Content(role="user", parts=[types.Part.from_text(text=user_prompt)]),
                        response.candidates[0].content,
                        types.Content(role="user", parts=function_response_parts)
                    ],
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction
                    )
                )
                final_text = second_response.text or self._format_tool_results_text(executed_results_summary)
            except Exception as e:
                # If secondary synthesis fails, cleanly format the tool output
                final_text = self._format_tool_results_text(executed_results_summary)

        else:
            final_text = response.text if response.text else "Query processed successfully."

        return {
            "query": user_prompt,
            "answer": final_text,
            "trace": trace_steps,
            "tools_called": tools_called
        }

    def _format_tool_results_text(self, results: List[Any]) -> str:
        formatted_list = []
        for res in results:
            if isinstance(res, dict):
                if "formatted" in res:
                    formatted_list.append(res["formatted"])
                elif "summary" in res:
                    formatted_list.append(res["summary"])
                elif "error" in res:
                    formatted_list.append(f"⚠️ {res['error']}")
                else:
                    formatted_list.append(json.dumps(res, indent=2))
            else:
                formatted_list.append(str(res))
        return "\n\n".join(formatted_list)

    def _run_local_fallback_agent(self, user_prompt: str, trace_steps: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Local autonomous rule & intent agent engine that routes requests to correct tools offline.
        """
        q = user_prompt.strip()
        q_lower = q.lower()

        trace_steps.append({
            "step": "intent_analysis",
            "info": "Evaluating natural language query intent and matching tool signatures."
        })

        # --- Architecture & Project Overview ---
        if any(w in q_lower for w in ["omniagent ai and its", "what is omniagent ai", "7 tools", "architecture of omniagent", "omniagent architecture"]):
            answer = (
                "### 🤖 OmniAgent AI Architecture & Core Tools\n\n"
                "**OmniAgent AI** is a multi-tier autonomous AI Agent equipped with hybrid LLM reasoning, deterministic rule validation, and machine learning ensemble classifiers:\n\n"
                "- 🧮 **Calculator (Safe Math Evaluator):** Solves arithmetic, trigonometric, exponential, powers, square roots, and percentage calculations.\n"
                "- 📚 **RAG Vector Search (`rag_query`):** Retrieval-Augmented Generation knowledge store powered by TF-IDF vectorization and Cosine Similarity.\n"
                "- 🤖 **ML Ensemble Classifier (`ml_ensemble_predict`):** Multi-model soft voting ensemble (Random Forest + Naive Bayes + Logistic Regression) for sentiment and query classification.\n"
                "- 🧠 **Symbolic Logic Engine (`evaluate_logic`):** Forward-chaining expert inference system for deterministic rule execution.\n"
                "- 🌤️ **Live Weather API (`get_weather`):** Real-time Open-Meteo worldwide geocoding and forecast.\n"
                "- 💱 **Currency Converter (`convert_currency`):** Real-time exchange rate calculation between global currencies.\n"
                "- 📖 **Wikipedia Lookup (`get_wikipedia_summary`):** Real-time summaries of topics, concepts, and people.\n\n"
                "Includes full ReAct thought process inspection and multi-theme interactive dashboard."
            )
            return {
                "query": user_prompt,
                "answer": answer,
                "trace": trace_steps,
                "tools_called": []
            }

        # --- TOOL: RAG Knowledge Store Search ---
        if any(w in q_lower for w in ["rag:", "rag query:", "search knowledge", "knowledge base:", "brief requirements", "hackathon requirements", "rag model", "hackathon brief"]):
            clean_q = re.sub(r'^(rag\s*:\s*|rag\s+query\s*:\s*|search\s+knowledge\s*:\s*|knowledge\s+base\s*:\s*)', '', q, flags=re.IGNORECASE).strip()
            clean_q = clean_q or "brief requirements"
            return self._invoke_tool_and_format("rag_query", {"query": clean_q}, user_prompt, trace_steps)

        # --- TOOL: ML Ensemble Classifier ---
        if any(w in q_lower for w in ["ml ensemble:", "ml ensemble predict", "predict sentiment", "sentiment analysis", "classify sentiment", "sentiment of", "ensemble:"]):
            clean_text = re.sub(r'^(ml\s+ensemble\s*:\s*|ml\s+ensemble\s+predict\s*:\s*|predict\s+sentiment\s+of\s+|sentiment\s+analysis\s*:\s*|classify\s+sentiment\s*:\s*|ensemble\s*:\s*)', '', q, flags=re.IGNORECASE).strip()
            clean_text = clean_text.strip("'\"") or "OmniAgent AI is an outstanding application"
            return self._invoke_tool_and_format("ml_ensemble_predict", {"text_or_features": clean_text}, user_prompt, trace_steps)

        # --- TOOL: Symbolic Logic & Rule Engine ---
        if any(w in q_lower for w in ["logic:", "logic engine:", "evaluate logic", "evaluate rules", "rule inference", "symbolic logic"]):
            return self._invoke_tool_and_format("evaluate_logic", {"facts": None}, user_prompt, trace_steps)

        # --- TOOL: Real-time Weather Lookup ---
        if any(w in q_lower for w in ["weather in", "weather for", "weather of", "temperature in", "temperature of", "weather forecast for", "forecast in", "climate in", "is it raining in"]) or (q_lower.startswith("weather") and len(q_lower.split()) > 1):
            match = re.search(r'(?:weather\s*(?:in|for|of|at)?|temperature\s*(?:in|of|for)?|climate\s*(?:in|of|for)?|forecast\s*(?:in|for)?|is\s+it\s+raining\s+in)\s*([a-zA-Z\s]+)', q_lower)
            city = match.group(1).strip() if match else "Ratnagiri"
            city = city.split("?")[0].split(".")[0].strip() or "Ratnagiri"
            return self._invoke_tool_and_format("get_weather", {"city_name": city}, user_prompt, trace_steps)

        # --- TOOL: Currency Converter ---
        if (any(w in q_lower for w in ["convert", "exchange rate", "how much is", "in inr", "in usd", "in eur", "in gbp"]) and 
            any(c in q_lower for c in ["usd", "inr", "eur", "gbp", "jpy", "cad", "aud", "dollar", "dollars", "rupee", "rupees", "euro", "euros", "pound", "pounds", "yen"])):
            
            # Pattern: convert 100 USD to INR / convert 50 dollars to rupees / 100 EUR in USD / how much is 50 USD in INR
            curr_match = re.search(r'(?:convert\s+|how\s+much\s+is\s+)?([\d\.\,]+)\s*([a-zA-Z\s]+?)\s*(?:to|in|into)\s*([a-zA-Z\s]+)', q_lower)
            if curr_match:
                amt_str = curr_match.group(1).replace(",", "")
                amt = float(amt_str)
                from_curr = curr_match.group(2).strip()
                to_curr = curr_match.group(3).split("?")[0].strip()
                return self._invoke_tool_and_format("convert_currency", {"amount": amt, "from_currency": from_curr, "to_currency": to_curr}, user_prompt, trace_steps)

        # --- TOOL: Safe Math Calculator ---
        is_math_query = (
            any(w in q_lower for w in ["calculate", "math:", "solve:", "evaluate:", "what is", "compute"]) and 
            (re.search(r'[\d\.\)]\s*[\+\-\*\/\%\^]', q_lower) or any(fn in q_lower for fn in ["sqrt", "pow", "sin", "cos", "tan", "log", "% of", "plus", "minus", "times", "divided by"]))
        ) or (re.search(r'^\s*[\d\.\(][0-9\+\-\*\/\%\^\.\(\)\,\s\w]+\s*$', q) and any(op in q for op in ["+", "-", "*", "/", "%", "^", "sqrt", "pow"]))

        if is_math_query and not any(w in q_lower for w in ["git", "github", "how to", "who is", "weather", "convert"]):
            expr = re.sub(r'^(calculate|math:|solve:|evaluate:|compute|what\s+is)\s*', '', q, flags=re.IGNORECASE).replace("?", "").strip()
            expr = expr or "2 + 2"
            return self._invoke_tool_and_format("calculate", {"expression": expr}, user_prompt, trace_steps)

        # --- TOOL: Wikipedia / Knowledge Lookup ---
        if any(w in q_lower for w in ["wiki:", "wikipedia:", "who is", "what is a", "what is an", "tell me about", "look up", "search for", "who was", "explain"]) and not any(w in q_lower for w in ["omniagent", "this project", "weather in", "calculate", "git command"]):
            topic = re.sub(r'^(wiki\s*:\s*|wikipedia\s*:\s*|who\s+is\s+|who\s+was\s+|what\s+is\s+a\s+|what\s+is\s+an\s+|tell\s+me\s+about\s+|look\s+up\s+|search\s+for\s+|explain\s+)', '', q, flags=re.IGNORECASE).replace("?", "").strip()
            if topic:
                return self._invoke_tool_and_format("get_wikipedia_summary", {"topic": topic}, user_prompt, trace_steps)

        # --- TOOL: Unit Converter (Length, Weight, Temp) ---
        if any(w in q_lower for w in ["convert", "conversion"]) and any(u in q_lower for u in ["km", "miles", "celsius", "fahrenheit", "kg", "lbs", "meters", "feet", "inches", "grams"]):
            match = re.search(r'convert\s+([\d\.\-]+)\s*([a-zA-Z]+)\s+to\s+([a-zA-Z]+)', q_lower)
            if match:
                val = float(match.group(1))
                u_from = match.group(2)
                u_to = match.group(3)
                return self._invoke_tool_and_format("convert_units", {"value": val, "from_unit": u_from, "to_unit": u_to}, user_prompt, trace_steps)

        # --- TOOL: Word / Text Utilities ---
        if any(w in q_lower for w in ["analyze text:", "reverse string:", "text stats for:", "word count:", "character count:", "uppercase text:", "lowercase text:"]):
            clean_text = re.sub(r'^(analyze\s+text\s*:\s*|reverse\s+string\s*:\s*|text\s+stats\s*:\s*|word\s+count\s*:\s*|character\s+count\s*:\s*|uppercase\s+text\s*:\s*|lowercase\s+text\s*:\s*)', '', q, flags=re.IGNORECASE).strip() or "OmniAgent AI"
            op = "reverse" if "reverse" in q_lower else ("uppercase" if "uppercase" in q_lower else ("lowercase" if "lowercase" in q_lower else "full"))
            return self._invoke_tool_and_format("analyze_text", {"text": clean_text, "operation": op}, user_prompt, trace_steps)

        # --- TOOL: GitHub Repo Lookup ---
        if ("github repo" in q_lower or "repository stats" in q_lower or "stars for" in q_lower or "github:" in q_lower or "repo stats" in q_lower):
            match = re.search(r'([a-zA-Z0-9_\-\.]+\/[a-zA-Z0-9_\-\.]+)', q)
            if match:
                repo = match.group(1)
                return self._invoke_tool_and_format("get_github_repo", {"repo_full_name": repo}, user_prompt, trace_steps)

        direct_repo_match = re.match(r'^\s*([a-zA-Z0-9_\-\.]+\/[a-zA-Z0-9_\-\.]+)\s*$', q)
        if direct_repo_match:
            return self._invoke_tool_and_format("get_github_repo", {"repo_full_name": direct_repo_match.group(1)}, user_prompt, trace_steps)

        # --- TOOL: Date / Time & Timezone ---
        if any(w in q_lower for w in ["time in", "current time", "what time is it", "timezone of", "date in", "time zone"]):
            match = re.search(r'(?:time|date|timezone)\s*(?:in|of|for)?\s*([a-zA-Z\s]+)', q_lower)
            city = match.group(1).strip() if match else "UTC"
            city = city.split("?")[0].split(".")[0].strip() or "UTC"
            return self._invoke_tool_and_format("get_datetime_info", {"location_or_tz": city}, user_prompt, trace_steps)

        # --- TOOL: To-Do Manager ---
        if any(w in q_lower for w in ["todo:", "to-do:", "add task", "my tasks", "list tasks", "complete task", "delete task"]):
            if "add task" in q_lower or "todo: add" in q_lower or "to-do: add" in q_lower:
                task_text = re.sub(r'^(todo:\s*add\s*|to-do:\s*add\s*|add\s+task\s*)', '', q, flags=re.IGNORECASE).strip()
                return self._invoke_tool_and_format("manage_todo", {"action": "add", "task_text": task_text}, user_prompt, trace_steps)
            elif "complete task" in q_lower or "todo: complete" in q_lower:
                id_match = re.search(r'\b\d+\b', q)
                t_id = int(id_match.group(0)) if id_match else 1
                return self._invoke_tool_and_format("manage_todo", {"action": "complete", "task_id": t_id}, user_prompt, trace_steps)
            elif "delete task" in q_lower:
                id_match = re.search(r'\b\d+\b', q)
                t_id = int(id_match.group(0)) if id_match else 1
                return self._invoke_tool_and_format("manage_todo", {"action": "delete", "task_id": t_id}, user_prompt, trace_steps)
            else:
                return self._invoke_tool_and_format("manage_todo", {"action": "list"}, user_prompt, trace_steps)

        # --- TOOL: Prime & Fibonacci ---
        if any(w in q_lower for w in ["prime", "fibonacci"]):
            num_match = re.search(r'\b\d+\b', q)
            num = int(num_match.group(0)) if num_match else 17
            op = "fibonacci_sequence" if "sequence" in q_lower else ("fibonacci_nth" if "fibonacci" in q_lower else "check_prime")
            return self._invoke_tool_and_format("check_prime_fibonacci", {"operation": op, "number": num}, user_prompt, trace_steps)

        # --- TOOL: Trivia & Jokes ---
        if any(w in q_lower for w in ["joke", "jokes", "tell me a joke", "funny", "trivia"]):
            return self._invoke_tool_and_format("get_random_joke_or_trivia", {"category": "joke"}, user_prompt, trace_steps)

        # --- Developer Guidance Responses ---
        if any(w in q_lower for w in ["github command", "git command", "different github", "differnt github", "git cheat", "git cli", "git tutorial", "git syntax", "github commands", "git commands"]):
            answer = (
                "### 🚀 Essential Git & GitHub Developer Commands\n\n"
                "Here is a comprehensive cheatsheet of the most important **Git & GitHub commands** organized by development workflow:\n\n"
                "#### 1. Setup & Initialization\n"
                "```bash\n"
                "git config --global user.name \"Your Name\"\n"
                "git config --global user.email \"you@example.com\"\n"
                "git init\n"
                "git clone https://github.com/owner/repository.git\n"
                "```\n\n"
                "#### 2. Staging & Commits\n"
                "```bash\n"
                "git status             # Check modified / staged files\n"
                "git add .              # Stage all changes\n"
                "git commit -m \"feat: implement agent core tools\" # Save commit\n"
                "git diff               # Show unstaged modifications\n"
                "```\n\n"
                "#### 3. Branching & Merging\n"
                "```bash\n"
                "git branch             # List branches\n"
                "git checkout -b feature/agent-tools  # Create & switch branch\n"
                "git merge feature/agent-tools        # Merge into active branch\n"
                "```\n\n"
                "#### 4. GitHub Remote Sync\n"
                "```bash\n"
                "git remote add origin https://github.com/username/repo.git\n"
                "git push -u origin main\n"
                "git pull origin main\n"
                "```\n\n"
                "> 💡 **Tip:** You can inspect any live GitHub repository (stars, forks, language) with: `GitHub: torvalds/linux`!"
            )
            return {
                "query": user_prompt,
                "answer": answer,
                "trace": trace_steps,
                "tools_called": []
            }

        # Greetings
        if any(w in q_lower for w in ["hi", "hello", "hey", "who are you", "what can you do", "help"]):
            answer = (
                "👋 Hello! I am **OmniAgent AI**, your autonomous AI Agent equipped with tool-calling capabilities.\n\n"
                "### 🛠️ What I Can Do For You:\n"
                "- 🧮 **Math Calculations:** `Calculate sqrt(144) * 15 + pow(2, 5)` or `15% of 850`\n"
                "- 🌤️ **Live Weather (Any City):** `Weather in London`, `Weather in Tokyo`, `Weather in Mumbai`\n"
                "- 💱 **Currency Conversion:** `Convert 100 USD to INR` or `50 EUR to USD`\n"
                "- 📖 **Wikipedia / Topic Lookup:** `Who is Alan Turing?` or `Wiki: Artificial Intelligence`\n"
                "- ⚖️ **Unit Converter:** `Convert 100 km to miles` or `Convert 37 celsius to fahrenheit`\n"
                "- 🕒 **Timezone Clock:** `Time in New York` or `Time in Tokyo`\n"
                "- 🐙 **GitHub Repo Stats:** `GitHub: torvalds/linux`\n"
                "- 📋 **To-Do Manager:** `To-Do: add Finish hackathon demo`\n"
                "- 🔢 **Prime & Fibonacci:** `Is 97 a prime number?`\n"
                "- 🎭 **Jokes & Trivia:** `Tell me a joke`\n\n"
                "Feel free to ask a question or try any tool!"
            )
            return {
                "query": user_prompt,
                "answer": answer,
                "trace": trace_steps,
                "tools_called": []
            }

        # General Fallback
        answer = (
            f"I received your query: **\"{q}\"**.\n\n"
            "I can execute actions with my tools:\n"
            "- 🧮 **Math:** `Calculate 25 * 14 + sqrt(81)`\n"
            "- 🌤️ **Weather:** `Weather in Paris`\n"
            "- 💱 **Currency:** `Convert 100 USD to INR`\n"
            "- 📖 **Lookup:** `Who is Albert Einstein?`\n"
            "- ⚖️ **Units:** `Convert 50 kg to lbs`\n"
            "- 🐙 **GitHub:** `GitHub: facebook/react`\n"
            "- 🎭 **Joke:** `Tell me a joke`"
        )
        return {
            "query": user_prompt,
            "answer": answer,
            "trace": trace_steps,
            "tools_called": []
        }

    def _invoke_tool_and_format(self, tool_name: str, args: dict, original_query: str, trace_steps: List[Dict[str, Any]]) -> Dict[str, Any]:
        t_start = time.time()
        
        trace_steps.append({
            "step": "tool_call",
            "tool": tool_name,
            "arguments": args,
            "timestamp": time.strftime("%H:%M:%S")
        })

        func = TOOL_MAP.get(tool_name)
        if not func:
            return {
                "query": original_query,
                "answer": f"Error: Tool '{tool_name}' is not registered.",
                "trace": trace_steps,
                "tools_called": [tool_name]
            }

        res = func(**args)
        t_duration = round(time.time() - t_start, 3)

        trace_steps.append({
            "step": "tool_result",
            "tool": tool_name,
            "result": res,
            "duration_seconds": t_duration,
            "timestamp": time.strftime("%H:%M:%S")
        })

        if "error" in res:
            answer = f"⚠️ {res['error']}"
        elif "formatted" in res:
            answer = f"### 📊 Result\n{res['formatted']}"
        elif "summary" in res:
            answer = f"### 📊 Result\n{res['summary']}"
        elif "joke" in res:
            answer = f"### 🎭 Joke / Trivia\n> **{res.get('setup', '')}**\n\n{res.get('punchline', '')}"
        elif "message" in res:
            answer = f"### 📊 Result\n{res['message']}"
        else:
            answer = f"```json\n{json.dumps(res, indent=2)}\n```"

        return {
            "query": original_query,
            "answer": answer,
            "trace": trace_steps,
            "tools_called": [tool_name]
        }
