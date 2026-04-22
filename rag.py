import json

def load_knowledge_base():
    with open("knowledge_base.json", "r") as f:
        return json.load(f)

def retrieve_knowledge(query):
    kb = load_knowledge_base()
    query = query.lower()
    results = []

    if any(word in query for word in ["price", "plan", "cost", "basic", "pro", "how much"]):
        for plan in kb["plans"]:
            results.append(
                f"{plan['name']}: {plan['price']}, {plan['videos']}, "
                f"{plan['resolution']} resolution. Features: {', '.join(plan['features'])}."
            )

    if any(word in query for word in ["refund", "support", "cancel", "policy"]):
        results.extend(kb["policies"])

    if not results:
        for plan in kb["plans"]:
            results.append(f"{plan['name']}: {plan['price']}")
        results.extend(kb["policies"])

    return "\n".join(results)