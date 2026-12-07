from datetime import date
from langchain.agents import create_agent

from db_test import create_table
from tools_test import TOOLS

from llm_config import get_llm

SYSTEM_PROMPT = """
너는 회의록 정리 비서다. 오늘은 {today}이다.
사용자가 회의 메모를 주면 내용을 정리해 save_minutes로 저장한다.
날짜는 반드시 YYYY-MM-DD로 바꾼다. '금요일까지' 같은 표현도 오늘 기준으로 계산한다.
기존 회의록 수정 요청은 search_minutes로 id를 확인한 뒤 update_action_item을 호출한다.
단, 이 대화에서 이미 저장/조회한 회의록이면 그 id를 그대로 사용한다.
저장이 거절되면 거절 사유를 반영해 사용자에게 필요한 정보를 질문한다.
답변은 한국어로 짧게 한다.
"""

def make_prompt():
    return SYSTEM_PROMPT.format(today=date.today().isoformat())
# isoformat() => 날짜(date, datetime) 객체를 표준 형식의 문자열로 바꿔주는 메서드

agent = create_agent(
    model = get_llm(),
    tools = TOOLS,
    system_prompt = make_prompt(),
)

SAMPLES = [
    """
        12/2 주간회의, 김팀장 이대리 박사원
        신규 앱 출시 12/20로 확정
        로그인 버그는 이대리가 12/5까지 수정
        마케팅 배너는 박사원이 시안 2개 금요일까지
        다음 회의 12/28
    """,
    "6번 회의록 내용 확인해줘"
]

if __name__ == "__main__":
    create_table()
    result = agent.invoke({"messages":[{"role":"user", "content":SAMPLES[0]}]})
    print("--- agent 결과 ---")
    # print(result)
    for m in result["messages"]:
        print(m.type, ":", m.content)
        print("--"*10)

    print("--- 최종 답변 ---")
    print(result["messages"][-1].content)