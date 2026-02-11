from app import app
from ai_engine import generate_ai_response

def test():
    with app.app_context():
        question = "ما هي مميزات خدمة بيس؟"
        print(f"Question: {question}")
        response = generate_ai_response(question)
        print("-" * 20)
        print(f"AI Response: {response}")
        print("-" * 20)

if __name__ == "__main__":
    test()
