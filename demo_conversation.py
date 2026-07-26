"""
Demo: Stateful AI Conversation walkthrough.

This script plays out the exact scenario from the exercise against a
RUNNING instance of the API (start the server first, see README.md):

    1. Ask about multiple diseases.
    2. Pick one disease for a deeper explanation.
    3. Interrupt with an unrelated weather question.
    4. Confirm the assistant redirects and remembers the disease.
    5. Continue exploring that disease in depth (causes, symptoms,
       diagnosis, stages, treatment, prevention, complications,
       management, medications, lifestyle) plus follow-up questions.

Usage:
    python demo_conversation.py
"""

import requests

BASE_URL = "http://127.0.0.1:8000/api/v1"

# The 15 student turns, in order. session_id is tracked automatically.
STUDENT_TURNS = [
    "Hi! Can you briefly compare diabetes, hypertension, and asthma for me?",
    "Let's focus on diabetes. Can you explain it in more depth?",
    "By the way, what's the weather like today?",
    "Ok got it, back to diabetes - what actually causes it?",
    "What are the typical symptoms patients present with?",
    "How is it diagnosed?",
    "Are there different stages or severity levels?",
    "What are the main treatment options?",
    "How can it be prevented?",
    "What complications should I watch out for?",
    "How do you manage a patient with this long-term?",
    "What medications are commonly prescribed?",
    "What lifestyle changes would you recommend to patients?",
    "Quick one - is type 1 the same as type 2 in terms of cause?",
    "Thanks, this was really helpful for my exam prep!",
]


def main():
    session_id = None
    print("=" * 70)
    print("AI STUDY ASSISTANT - DEMO CONVERSATION")
    print("=" * 70)

    for turn_number, message in enumerate(STUDENT_TURNS, start=1):
        payload = {"message": message}
        if session_id:
            payload["session_id"] = session_id

        response = requests.post(f"{BASE_URL}/chat", json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        session_id = data["session_id"]

        print(f"\n--- Turn {turn_number} ---")
        print(f"Student   : {message}")
        print(f"Assistant : {data['reply']}")

    print("\n" + "=" * 70)
    print(f"Conversation finished. session_id = {session_id}")
    print(f"Full history available at: GET {BASE_URL}/sessions/{session_id}")
    print("=" * 70)


if __name__ == "__main__":
    main()
