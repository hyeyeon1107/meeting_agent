from datetime import date
from langchain.tools import tool
from sqlalchemy.orm import Session

from db_test import MinutesTable, SessionLocal
from schemas_test import Minutes, MinutesRead

def add_minutes(minutes: Minutes, db:Session):
    print("--- add minutes ---")
    data = minutes.model_dump(mode="json")
    print(data)

    minuteTable = MinutesTable(**data)
    db.add(minuteTable)
    db.commit()
    db.refresh(minuteTable)
    return MinutesRead.model_validate(minuteTable)

# **kwargs는 "이름=값" 형태로 넘어오는 인자를 개수 상관없이 dict로 한꺼번에 받는 방법 
# keyword arguments의 줄임말
@tool(args_schema=Minutes)
def save_minutes(**kwargs):
    """회의 메모를 정리한 내용을 회의록 DB에 새로 저장한다."""
    print("-- save tool ---")
    print(kwargs)
    #print(Minutes.model_validate(kwargs))
    #db=SessionLocal()
    #add_minutes()
    #db.close()
    with SessionLocal() as db:
        result = add_minutes(Minutes.model_validate(kwargs), db)
    return f"저장 완료 (id={result.id})"

def get_minutes_one(minutes_id : int, db: Session):
    row = db.get(MinutesTable, minutes_id)
    if not row:
        return None
    return MinutesRead.model_validate(row)

@tool
def get_minutes(minutes_id:int):
    """회의록 번호(minutes_id)로 회의록 하나의 전체 내용을 조회한다."""
    with SessionLocal() as db:
        result = get_minutes_one(minutes_id, db)
    if not result:
        return f"{minutes_id}번 회의록은 존재하지 않습니다."
    return result.model_dump_json()

# model_dump() -> dict => 파이썬 안에서 다룰 때
# model_dump(mode="json") -> dict(JSON에 넣을 수 있는 값) => DB JSON 컬럼에 저장할 때
# model_dump_json() -> 문자열 => 밖으로 내보낼 때(LLM, 웹 응답 등)

def search_minutes_all(db: Session):
    rows = db.query(MinutesTable).all()
    print("DB 저장 수 : ", len(rows))
    return [MinutesRead.model_validate(r) for r in rows] # 결과가 없으면 빈 리스트 돌려줌

@tool
def search_minutes() -> str:
    """저장된 회의록 목록 전체를 조회합니다."""
    print("--- search tool ---")
    with SessionLocal() as db:
        result = search_minutes_all(db)
    print("결과 : ", type(result), len(result))
    if not result:
        return "저장된 회의록이 존재하지 않습니다."

    return "\n".join(r.model_dump_json() for r in result)

    # lines = []
    # for r in result: lines.append(r.model_dump_json()) # 날짜를 표준 형식으로 바꿔줌
    # return "\n".join(lines)
    # 이렇게도 쓸 수 있다고 함.

def delete_minutes_one(minutes_id:int, db: Session):
    row = db.get(MinutesTable, minutes_id)
    if not row:
        return None
    db.delete(row)
    db.commit()
    return row

# 처음 만들 때 생긴 문제 -> 강사님과 했던 것처럼 db_test에 있는 db.query(MinutesTable).delete()로 넣었다가가 하나만 삭제하는 게 아니라 모든 DB 데이터를 삭제함.
# 수정할 때, minutes_id를 넣어 해당 번호의 회의록만 삭제되도록 변경.
    
@tool
def delete_minutes(minutes_id: int) -> str:
    """회의록 번호(minutes_id)에 있는 회의록 하나의 내용을 삭제합니다."""
    print("--- delete tool ---")
    with SessionLocal() as db:
        result = delete_minutes_one(minutes_id, db)
    print("삭제 결과 : ", result)
    if not result:
        return f"{minutes_id}번에 저장된 회의록이 존재하지 않습니다."
    return f"{minutes_id}번 회의록이 삭제되었습니다."

# update는 완성 못했음.

if __name__ == "__main__":
    print(delete_minutes.invoke({"minutes_id":6}))

    row = Minutes(
        title="연습회의",
        meeting_date=date(2026,12,3),
        attendees=["김부장", "고대리"],
        summary="오늘의 회의 요약",
        decisions=["회의에서 정해진 것", "장애 원인은 로그분석으로 확인"],
        action_items=[{"owner":"김부장", "task":"1로그분석", "due":"2026-12-03"}]
    )
    # result = save_minutes.invoke(row)
    # print("저장 번호 확인 : ", result)
    # print(search_minutes.invoke({}))

TOOLS = [save_minutes, get_minutes, search_minutes, delete_minutes]