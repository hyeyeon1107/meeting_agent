import json

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware, SummarizationMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from db_test import create_table
from tools_test import TOOLS
from agent_test import SAMPLES, make_prompt
from llm_config import get_llm

INTERRUPT_ON = {
    "save_minutes":{"allowed_decisions":["approve", "edit", "reject"]}
}

def build_agent(checkpointer):
    return create_agent(
        model = get_llm(),
        tools = TOOLS,
        system_prompt = make_prompt(),
        middleware=[
            HumanInTheLoopMiddleware(
                interrupt_on = INTERRUPT_ON,
                description_prefix = "DB 변경 작업 승인 필요"
            ),
            SummarizationMiddleware(
                model = get_llm(),
                trigger = ("tokens", 4000),
                keep = ("messages", 10)
            ),
        ],
        checkpointer = checkpointer
    )

def ask_decision(req : dict):
    print("--- ask decision ---")
    print(req)
    print("=="*10)
    print(f"{req["name"]} 승인을 기다립니다.")
    print("=="*10)

    choice = input("승인(a) / 수정(e) / 거절(r) : ")
    if choice == "a":
        return {"type":"approve"}
    if choice == "e":
        print("--- 수정 ---")
        # req["args"]
        key = input("수정할 key 입력 : ")
        value = input(f"{key} 내용 입력 : ")
        req["args"][key] = value

        return {"type":"edit", "edited_action":{"name":req["name"], "args":req["args"]}}

    if choice == "r":
        reason = input("거절 이유 입력 : ")
        return {"type":"reject", "message": reason}

def run(agent, payload, config):
    result = agent.invoke(payload, config)
    # print("--- 최종 결과 ---")
    # print(result)
    print("--"*10)
    # print(result["messages"][-1].content)

    if "__interrupt__" in result:
        requests = result["__interrupt__"][0].value["action_requests"]
        print(requests)
        decisions = ask_decision(requests[0])
        result = agent.invoke(Command(resume={"decisions":[decisions]}), config)

    print("--- 최종 결과 ---")
    print(result)
    print("--"*10)
    print(result["messages"][-1].content)

if __name__ == "__main__":
    create_table()
    agent = build_agent(InMemorySaver())
    config = {"configurable":{"thread_id":"aaa"}}
    msg = "3번 내용 보여줘"
    run(agent, {"messages":[{"role":"user","content":msg}]},config)