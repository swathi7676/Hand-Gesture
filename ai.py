import os


def check_ai_configuration():
    api_key = os.getenv("AI_API_KEY")
    model = os.getenv("AI_MODEL")

    if api_key and api_key.strip():
        if model and model.strip():
            return "AI configuration is set."
        return "AI configuration is partial: AI_MODEL is not set."

    return "AI configuration is not set."


def main():
    print(check_ai_configuration())


if __name__ == "__main__":
    main()