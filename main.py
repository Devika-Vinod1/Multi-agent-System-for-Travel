# =========================================
# LEVEL-4 AUTONOMOUS MULTI-AGENT HOTEL PLANNER
# Powered by Groq LLM
# =========================================

import json
import re
import time
import datetime
import requests
import os
from groq import Groq

# =========================================
# CONFIGURATION
# =========================================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
HOTEL_API_KEY = os.getenv("HOTEL_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in environment variables.")

client = Groq(api_key=GROQ_API_KEY)

MODEL = "llama3-70b-8192"
CHECK_INTERVAL = 60

# =========================================
# JSON UTILS
# =========================================

def safe_json_loads(text):
    try:
        return json.loads(text)
    except:
        match = re.search(r'(\{[\s\S]*\}|\[[\s\S]*\])', text)
        if match:
            return json.loads(match.group(0))
    raise ValueError("Invalid JSON from LLM")

# =========================================
# LLM CALL
# =========================================

def call_llm(system_prompt, user_prompt):

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": str(system_prompt)},
            {"role": "user", "content": str(user_prompt)}
        ],
        temperature=0
    )

    return response.choices[0].message.content.strip()

# =========================================
# GOAL / MEMORY
# =========================================

def setup_goal():
    city = input("Enter city: ")
    budget = int(input("Enter budget: "))
    monitor = input("Monitor continuously? (yes/no): ").lower() == "yes"
    drop_percent = int(input("Alert if price drops by %: "))

    goal = {
        "city": city,
        "budget": budget,
        "monitor": monitor,
        "price_drop_alert_percent": drop_percent
    }

    with open("goal.json", "w") as f:
        json.dump(goal, f, indent=2)

    print("✅ Goal saved!")

def load_goal():
    with open("goal.json", "r") as f:
        return json.load(f)

def load_memory():
    try:
        with open("memory.json", "r") as f:
            return json.load(f)
    except:
        return {"last_prices": {}, "decisions": []}

def save_memory(memory):
    with open("memory.json", "w") as f:
        json.dump(memory, f, indent=2)

# =========================================
# MOCK HOTEL SEARCH (Replace with real API)
# =========================================

def search_agent(city, memory):

    # Mock data for demo purposes
    hotels = [
        {"name": "Grand Palace", "price": 4500, "rating": 4.5},
        {"name": "Budget Stay", "price": 2500, "rating": 4.0},
        {"name": "Luxury Inn", "price": 7000, "rating": 4.8},
        {"name": "Comfort Suites", "price": 3500, "rating": 4.2},
    ]

    return hotels

# =========================================
# MULTI AGENT SYSTEM
# =========================================

def create_agents():
    system_prompt = "Define 3 hotel selection agents with unique priorities. Respond ONLY with JSON."
    user_prompt = """
Return JSON array:
[
  {"name": "...", "rules": "..."}
]
"""
    return safe_json_loads(call_llm(system_prompt, user_prompt))


def opinion_agent(agent, hotels, budget=None):
    system_prompt = f"You are {agent['name']}. Follow these rules: {agent['rules']}"
    user_prompt = f"""
Hotels:
{json.dumps(hotels, indent=2)}

Pick the best hotel under budget {budget}.

Return ONLY JSON:
{{
 "selected_hotel": "...",
 "reason": "..."
}}
"""
    return safe_json_loads(call_llm(system_prompt, user_prompt))


def critic_agent(opinions):
    system_prompt = "Evaluate which agent selected the best value hotel."
    user_prompt = f"""
Opinions:
{json.dumps(opinions, indent=2)}

Return ONLY JSON:
{{
 "best_opinion": "...",
 "critique": "..."
}}
"""
    return safe_json_loads(call_llm(system_prompt, user_prompt))


def final_synthesizer(opinions, critic_feedback):
    system_prompt = "Select final hotel based on all feedback."
    user_prompt = f"""
Opinions:
{json.dumps(opinions, indent=2)}

Critic Feedback:
{json.dumps(critic_feedback, indent=2)}

Return ONLY JSON:
{{
 "final_selected_hotel": "...",
 "reason": "..."
}}
"""
    return safe_json_loads(call_llm(system_prompt, user_prompt))

# =========================================
# AUTONOMOUS LOOP
# =========================================

def autonomous_loop():

    goal = load_goal()
    memory = load_memory()

    hotels = search_agent(goal["city"], memory)

    agents = create_agents()
    opinions = [opinion_agent(agent, hotels, goal["budget"]) for agent in agents]
    critic = critic_agent(opinions)
    final = final_synthesizer(opinions, critic)

    print("\n🏆 Final Decision:")
    print(final)

# =========================================
# MAIN
# =========================================

if __name__ == "__main__":
    print("🚀 Autonomous Multi-Agent Hotel Planner")
    setup_goal()
    autonomous_loop()
