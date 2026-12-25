
from llm.nvidia_model import llm

# Send a question to NVIDIA Nemotron
response = llm.invoke(
    "Explain what profit margin means in simple terms."
)

# Display the model's response
print("\nNVIDIA Nemotron Response:\n")
print(response.content)
