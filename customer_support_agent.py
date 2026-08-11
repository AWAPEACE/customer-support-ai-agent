import os
import urllib.request
import json

KNOWLEDGE_FILE = "knowledge_base.txt"

conversation_history = []


def load_knowledge():
    try:
        with open(KNOWLEDGE_FILE, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        return "Knowledge base not found."


def ask_ai(question):
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return (
            "The AI service is not connected yet. "
            "Please configure the GROQ_API_KEY."
        )

    knowledge = load_knowledge()

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful customer support agent for "
                "Wilfreda's Collection. Answer using the knowledge "
                "base. Do not invent prices, policies, or product "
                "information. If the answer is not in the knowledge "
                "base, say that a human staff member needs to confirm it."
                "\n\nKNOWLEDGE BASE:\n" + knowledge
            ),
        }
    ]

    messages.extend(conversation_history)
    messages.append({"role": "user", "content": question})

    data = json.dumps({
        "model": "llama-3.1-8b-instant",
        "messages": messages
    }).encode("utf-8")

    request = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + api_key
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request) as response:
            result = json.loads(response.read().decode("utf-8"))

        answer = result["choices"][0]["message"]["content"]

        conversation_history.append(
            {"role": "user", "content": question}
        )
        conversation_history.append(
            {"role": "assistant", "content": answer}
        )

        return answer

    except Exception as error:
        return f"Sorry, an error occurred: {error}"


if __name__ == "__main__":
    print("Wilfreda's Collection Customer Support AI Agent")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("Customer: ")

        if question.lower() == "exit":
            print("Goodbye!")
            break

        answer = ask_ai(question)
        print("Agent:", answer)
