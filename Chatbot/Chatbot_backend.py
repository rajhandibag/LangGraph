from langgraph.graph import StateGraph,START,END
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage,HumanMessage
from typing import TypedDict,Annotated
from dotenv import load_dotenv
import os
from langgraph.checkpoint.memory import InMemorySaver

from langgraph.graph.message import add_messages



class ChatState(TypedDict):
    message:Annotated[list[BaseMessage],add_messages]

load_dotenv()

llm=ChatGroq(model="openai/gpt-oss-120b",api_key=os.getenv("GROQ_API_KEY"),temperature=0.5)

def chat_node(state:ChatState):
    message = state['message']
    response=llm.invoke(message)
    return{'message':[response]}

checkpointer=InMemorySaver()


graph=StateGraph(ChatState)

graph.add_node('chat_node',chat_node)

graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)

chatbot=graph.compile(checkpointer=checkpointer)