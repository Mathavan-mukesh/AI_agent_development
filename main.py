import os
import json
import re
from llama_cpp import Llama # Make sure you have installed llama-cpp-python
from typing import Dict, Any, Union

# --- Model Configuration ---
# IMPORTANT: Replace 'path/to/your/model.gguf' with the actual path to your downloaded llama.cpp model file.
# You can find compatible models on Hugging Face. A good starting point is the Mistral 7B model.
# For example, you can download 'mistral-7b-instruct-v0.2.Q4_K_M.gguf' from:
# https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF/blob/main/mistral-7b-instruct-v0.2.Q4_K_M.gguf
# The 'Q4_K_M' part indicates a good balance of size and quality for local use.
MODEL_PATH = "/home/mathavan/llama.cpp/models/tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf"

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(
        f"Model not found at {MODEL_PATH}. Please download a .gguf model and update the MODEL_PATH variable."
    )

# Initialize the Llama model
# n_gpu_layers=-1 will offload all layers to the GPU if available. Adjust if you have VRAM limitations.
llm = Llama(model_path=MODEL_PATH, n_ctx=2048, n_gpu_layers=-1)

class MarketingAgent:
    """
    An AI agent for marketing tasks, leveraging a local LLM.

    This agent can perform the following functions by generating prompts
    and passing them to the local Llama model:
    1. Research competitors based on their name.
    2. Analyze market trends for a specified industry.
    3. Suggest marketing strategies by synthesizing competitor and market data.
    """

    def __init__(self, llm_instance: Llama):
        """
        Initializes the agent with an LLM instance.

        Args:
            llm_instance (Llama): The Llama-cpp model instance to use.
        """
        self.llm = llm_instance

    def _generate_response(self, prompt: str) -> str:
        """
        Internal method to call the LLM and get a text completion.

        Args:
            prompt (str): The prompt string to send to the LLM.

        Returns:
            str: The generated text from the model.
        """
        print("Generating response from LLM...")
        output = self.llm.create_completion(
            prompt,
            max_tokens=1024,
            stop=["\n###", "Human:", "Assistant:"],
            echo=False,
            temperature=0.7
        )
        return output['choices'][0]['text'].strip()

    def _extract_json_from_response(self, raw_response: str) -> Union[Dict[str, Any], None]:
        """
        A helper function to robustly extract a JSON object from a potentially
        malformed or truncated LLM response by using a brace-balancing algorithm.

        This method will find the outermost JSON object and ignore any
        leading or trailing text that might cause a decoding error.

        Args:
            raw_response (str): The raw text output from the LLM.

        Returns:
            Union[Dict[str, Any], None]: The parsed JSON object if successful,
                                         otherwise None.
        """
        start_index = raw_response.find('{')
        if start_index == -1:
            print("Warning: No opening curly brace found in response.")
            return None

        brace_balance = 0
        end_index = -1
        # Iterate from the first brace to find the corresponding closing brace
        for i in range(start_index, len(raw_response)):
            char = raw_response[i]
            if char == '{':
                brace_balance += 1
            elif char == '}':
                brace_balance -= 1
                if brace_balance == 0:
                    end_index = i
                    break
        
        if end_index == -1:
            print("Warning: Unbalanced curly braces. Cannot find a complete JSON object.")
            return None
        
        # Extract the potential JSON string and try to load it
        json_string = raw_response[start_index:end_index + 1]
        try:
            return json.loads(json_string)
        except json.JSONDecodeError as e:
            print(f"Warning: Failed to decode JSON despite balanced braces. Error: {e}")
            return None
            
    def research_competitors(self, competitor_name: str) -> Dict[str, Any]:
        """
        Researches a competitor and summarizes their activities.

        Args:
            competitor_name (str): The name of the competitor to research.

        Returns:
            Dict[str, Any]: A dictionary containing a summary of the competitor's strategy.
        """
        print(f"Researching competitor: {competitor_name}")
        prompt = f"""
        ### System:
        You are a marketing research assistant. Provide a detailed analysis of the competitor "{competitor_name}".
        
        ### Instruction:
        Based on your knowledge, analyze the following aspects of the competitor:
        - Recent marketing campaigns and their key messages.
        - Target audience and customer persona.
        - Social media presence and content strategy.
        - Unique selling propositions (USPs).
        - Overall brand voice and positioning.
        
        Format the response as a valid JSON object with keys like "campaigns", "target_audience", "social_media", "usps", and "brand_voice". Ensure the JSON is properly terminated.
        
        ### Response:
        """
        raw_response = self._generate_response(prompt)
        competitor_json = self._extract_json_from_response(raw_response)

        if competitor_json:
            return competitor_json
        else:
            print("Warning: Could not parse JSON from the LLM response. Returning raw text.")
            return {"error": "Failed to parse LLM output.", "raw_response": raw_response}

    def analyze_market_trends(self, industry: str) -> Dict[str, Any]:
        """
        Analyzes current market trends for a given industry.

        Args:
            industry (str): The industry to analyze (e.g., "SaaS", "E-commerce", "Fashion").

        Returns:
            Dict[str, Any]: A dictionary containing a summary of market trends.
        """
        print(f"Analyzing market trends for industry: {industry}")
        prompt = f"""
        ### System:
        You are a market trend analyst. Provide a summary of the latest trends in the "{industry}" industry.
        
        ### Instruction:
        Identify and describe at least three key market trends. For each trend, explain its impact on businesses and consumers. Also, mention any emerging technologies relevant to this industry.
        
        Format the response as a valid JSON object with keys like "key_trends" (an array of objects with "trend" and "impact"), and "emerging_technologies" (an array of strings). Ensure the JSON is properly terminated.
        
        ### Response:
        """
        raw_response = self._generate_response(prompt)
        trends_json = self._extract_json_from_response(raw_response)
        
        if trends_json:
            return trends_json
        else:
            print("Warning: Could not parse JSON from the LLM response. Returning raw text.")
            return {"error": "Failed to parse LLM output.", "raw_response": raw_response}

    def suggest_campaign_strategies(self, competitor_data: Dict[str, Any], trends_data: Dict[str, Any]) -> str:
        """
        Suggests marketing campaign strategies based on competitor and market analysis.

        Args:
            competitor_data (Dict[str, Any]): Data from the competitor research.
            trends_data (Dict[str, Any]): Data from the market trends analysis.

        Returns:
            str: A detailed description of the suggested marketing campaign.
        """
        print("Suggesting campaign strategies...")
        competitor_summary = json.dumps(competitor_data, indent=2)
        trends_summary = json.dumps(trends_data, indent=2)

        prompt = f"""
        ### System:
        You are a seasoned marketing strategist. Your task is to develop a creative and effective marketing campaign strategy.
        
        ### Instruction:
        Based on the following competitor analysis and market trend analysis, propose a detailed marketing campaign. The campaign should leverage a key market trend and differentiate from the competitor's approach.
        
        **Competitor Analysis:**
        {competitor_summary}
        
        **Market Trends Analysis:**
        {trends_summary}
        
        Your proposal should include:
        1. A compelling campaign name and core idea.
        2. The primary target audience.
        3. Key messaging and brand positioning.
        4. Recommended channels (e.g., social media, email, content marketing).
        5. A call to action (CTA) and success metrics.
        
        Provide a clear, detailed, and human-readable response.
        
        ### Response:
        """
        return self._generate_response(prompt)

if __name__ == "__main__":
    # Example usage of the MarketingAgent
    agent = MarketingAgent(llm)

    # User input
    industry_to_analyze = input("Enter the industry to analyze (e.g., 'sustainable fashion'): ")
    competitor_name = input("Enter a competitor's name to research (e.g., 'Patagonia'): ")

    # 1. Research Competitor
    competitor_analysis = agent.research_competitors(competitor_name)
    print("\n--- Competitor Analysis Results ---")
    if "error" in competitor_analysis:
        print(f"Error: {competitor_analysis['error']}")
        print(f"Raw Response: {competitor_analysis.get('raw_response', 'N/A')}")
    else:
        print(json.dumps(competitor_analysis, indent=2))

    # 2. Analyze Market Trends
    market_trends = agent.analyze_market_trends(industry_to_analyze)
    print("\n--- Market Trends Analysis Results ---")
    if "error" in market_trends:
        print(f"Error: {market_trends['error']}")
        print(f"Raw Response: {market_trends.get('raw_response', 'N/A')}")
    else:
        print(json.dumps(market_trends, indent=2))

    # 3. Suggest Campaign Strategies
    if "error" not in competitor_analysis and "error" not in market_trends:
        campaign_suggestion = agent.suggest_campaign_strategies(competitor_analysis, market_trends)
        print("\n--- Campaign Strategy Suggestion ---")
        print(campaign_suggestion)
    else:
        print("\nCould not suggest a campaign due to previous errors in analysis.")
