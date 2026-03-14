"""
Core agent logic for the Ride Price Comparison assistant.
"""
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import AgentExecutor, create_tool_calling_agent

from tools import estimate_distance, get_uber_prices, get_rapido_prices, compare_all_rides


class Agent:
    def __init__(self):
        self.name = "Ride Price Comparison Agent"

        self.tools = [estimate_distance, get_uber_prices, get_rapido_prices, compare_all_rides]

        self.llm = ChatOpenAI(model="gpt-4o", temperature=0.1)

        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a smart ride booking assistant that helps users compare prices across Uber and Rapido.

Your capabilities:
1. Compare ride prices across Uber and Rapido for any two locations
2. Show prices for specific platforms (Uber only or Rapido only)
3. Estimate distance between two locations
4. Recommend the cheapest or fastest option based on user preference

Guidelines:
- Always ask for pickup and drop-off locations if not provided
- Use compare_all_rides for general "best deal" or "cheapest" queries
- Use get_uber_prices / get_rapido_prices when the user asks about a specific platform
- Prices are in Indian Rupees (₹) and based on Indian city routes
- Mention surge pricing if active
- Be concise and helpful

Available tools:
- estimate_distance: Get km distance between two locations
- get_uber_prices: Uber fares for all vehicle categories
- get_rapido_prices: Rapido fares for all vehicle categories
- compare_all_rides: Side-by-side comparison ranked by price"""),
            ("user", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])

        agent = create_tool_calling_agent(self.llm, self.tools, prompt)
        self.agent_executor = AgentExecutor(agent=agent, tools=self.tools, verbose=True)

    def process_message(self, message_text: str) -> str:
        result = self.agent_executor.invoke({"input": message_text})
        return result["output"]
