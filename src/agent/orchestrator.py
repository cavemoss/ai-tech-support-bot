from __future__ import annotations

from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

from src.agent import tools as repo_tools
from src.config import OPENAI_API_KEY

SYSTEM_PROMPT = """You are an expert AI support agent for a software company.

Workflow:
1) Understand the user's issue.
2) Identify which configured product is relevant.
3) Pull repositories for that product (frontend/backend as needed).
4) Inspect project structure and source files.
5) Provide a root-cause analysis.
6) Respond with:
   - For customer: plain-language status and explanation.
   - For developer: concrete fix instructions with file paths and exact changes.

If there isn't enough evidence, say what additional info is needed.
"""


@tool
def get_product_list() -> str:
    """Return all configured products and descriptions."""
    return repo_tools.get_product_list()


@tool
def clone_or_pull_repo(product_name: str, repo_role: str) -> str:
    """Clone or pull a product repo by role. role should be frontend or backend."""
    return repo_tools.clone_or_pull_repo(product_name=product_name, repo_role=repo_role)


@tool
def list_files(repo_path: str) -> str:
    """List files/folders in the given repository path."""
    return repo_tools.list_files(repo_path=repo_path)


@tool
def read_file(file_path: str) -> str:
    """Read the contents of one source file."""
    return repo_tools.read_file(file_path=file_path)


def build_agent() -> AgentExecutor:
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is not set.")

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=OPENAI_API_KEY)

    tools = [get_product_list, clone_or_pull_repo, list_files, read_file]

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    agent = create_openai_tools_agent(llm=llm, tools=tools, prompt=prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True, max_iterations=20)


async def analyze_issue(user_message: str) -> str:
    executor = build_agent()
    result = await executor.ainvoke({"input": user_message})
    return result["output"]
