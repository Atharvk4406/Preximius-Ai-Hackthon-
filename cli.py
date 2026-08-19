#!/usr/bin/env python3
"""
OmniAgent AI — Interactive Command Line Interface (CLI)
Pleximus AI Hackathon Edition · FAMT Ratnagiri (Dept of AI & ML)

Use this script for fast terminal testing and 2-minute project demo presentations.
"""

import sys
import json
from backend.agent import OmniAgent, TOOL_MAP
from backend.config import Config

# ANSI Color Codes
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
MAGENTA = "\033[95m"
BOLD = "\033[1m"
RESET = "\033[0m"


def print_banner():
    print(f"{CYAN}{BOLD}")
    print("=" * 65)
    print(" 🤖 OMNIAGENT AI — TOOL-CALLING AGENT (Pleximus AI Hackathon)")
    print("=" * 65)
    print(f"{RESET}")
    print(f" {GREEN}• Registered Tools:{RESET} {len(TOOL_MAP)} (Calculator, Weather, Currency, Lookup, RAG, ML, etc.)")
    print(f" {GREEN}• Mode:{RESET} ReAct Engine with Local Fallback Router")
    print(f" {YELLOW}• Commands:{RESET} type '{BOLD}/tools{RESET}' for tools list | '{BOLD}/exit{RESET}' to quit\n")


def print_tools():
    print(f"\n{MAGENTA}{BOLD}--- ACTIVE TOOLS INVENTORY ({len(TOOL_MAP)}) ---{RESET}")
    for name, func in TOOL_MAP.items():
        doc = (func.__doc__ or "No description").strip().splitlines()[0]
        print(f"  {CYAN}⚡ {name:22}{RESET} : {doc}")
    print()


def main():
    print_banner()
    agent = OmniAgent()

    while True:
        try:
            user_input = input(f"{BOLD}{CYAN}OmniAgent > {RESET}").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting OmniAgent. Good luck with the Hackathon submission!")
            sys.exit(0)

        if not user_input:
            continue

        if user_input.lower() in ["/exit", "exit", "quit", "q"]:
            print(f"{GREEN}Thank you for trying OmniAgent AI! Goodbye.{RESET}")
            break

        if user_input.lower() == "/tools":
            print_tools()
            continue

        print(f"{YELLOW}🤖 Thinking & selecting tool...{RESET}")
        result = agent.execute_prompt(user_input)

        print(f"\n{MAGENTA}{BOLD}--- EXECUTION TRACE ---{RESET}")
        for step in result.get("trace", []):
            stype = step.get("step")
            if stype == "intent_analysis":
                print(f" {CYAN}🧠 Intent Analysis:{RESET} {step.get('info')}")
            elif stype == "tool_call":
                print(f" {YELLOW}⚡ Tool Call Selected:{RESET} {BOLD}{step.get('tool')}{RESET}")
                print(f"    Arguments: {json.dumps(step.get('arguments'))}")
            elif stype == "tool_result":
                print(f" {GREEN}✅ Tool Execution Result ({step.get('duration_seconds', 0)}s):{RESET}")
                print(f"    {json.dumps(step.get('result'), indent=4)}")

        print(f"\n{GREEN}{BOLD}--- AGENT FINAL RESPONSE ---{RESET}")
        print(f"{result.get('answer')}")
        print(f"{CYAN}Latency: {result.get('duration_seconds')}s | Engine: {result.get('mode')}{RESET}\n" + "-"*65)


if __name__ == "__main__":
    main()
