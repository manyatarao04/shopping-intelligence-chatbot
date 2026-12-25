
from dotenv import load_dotenv
from langchain_nvidia_ai_endpoints import ChatNVIDIA

load_dotenv()

print("\nChecking NVIDIA models for tool-calling support...\n")

try:
    models = ChatNVIDIA.get_available_models()

    for model in models:
        if "nemotron" in model.id.lower():
            print("Model:", model.id)
            print("Supports tools:", model.supports_tools)
            print("-" * 40)

except Exception as error:
    print("Error checking models:", error)
