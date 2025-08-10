Marketing Strategy Agent

This Python script is a command-line marketing agent that leverages a local Large Language Model (LLM) to perform three key functions: competitor analysis, market trend analysis, and marketing campaign strategy generation.

The agent uses the llama-cpp-python library to run a Llama-compatible model locally, providing a fast and private way to generate detailed marketing insights without relying on external APIs.
🚀 Features

    Competitor Research: Analyzes a given competitor's marketing strategy, including their campaigns, target audience, and brand voice.

    Market Trend Analysis: Identifies and describes key trends and emerging technologies within a specified industry.

    Campaign Strategy: Synthesizes the competitor and market data to propose a unique marketing campaign that capitalizes on new trends and differentiates itself from the competition.

⚙️ Prerequisites

To run this script, you will need:

    Python 3.x

    The llama-cpp-python library

    A compatible Llama model in GGUF format. The script is configured to look for the model at a specific path, and you will need to download one. A good starting point is the Mistral-7B-Instruct-v0.2-GGUF model, which can be found on Hugging Face.

🛠️ Setup

    Install the Python library:

    pip install llama-cpp-python

    Download a GGUF model:
    Choose a model from a source like TheBloke's Hugging Face page. For example, download mistral-7b-instruct-v0.2.Q4_K_M.gguf.

    Update the MODEL_PATH:
    Once downloaded, you must update the MODEL_PATH variable in the script to point to the location of your model file.

    # IMPORTANT: Replace this with the actual path to your downloaded model.
    MODEL_PATH = "/home/mathavan/llama.cpp/models/tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf"

🏃 Usage

Simply run the script from your terminal:

python marketing_agent.py

The script will prompt you for an industry and a competitor's name. It will then perform its analysis in three steps, printing the results directly to the console.
Example Output

Welcome to the Marketing Strategy Agent.
---

Enter the industry to analyze (e.g., 'sustainable fashion'): sustainable fashion
Enter a competitor's name to research (e.g., 'Patagonia'): Patagonia

Researching competitor: Patagonia
Generating response from LLM...
--- Competitor Analysis Results ---
{
  "campaigns": [
    "Don't Buy This Jacket"
  ],
  ...
}

Analyzing market trends for industry: sustainable fashion
Generating response from LLM...
--- Market Trends Analysis Results ---
{
  "key_trends": [
    {
      "trend": "Circular Fashion",
      "impact": "..."
    },
    ...
  ],
  ...
}

Suggesting campaign strategies...
Generating response from LLM...
--- Campaign Strategy Suggestion ---
Based on the analysis, we propose the following campaign...
...

