import db_test
import copy
from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, Field

class ActionItem(BaseModel):
    owner : str = Field(description="담당자 이름. 메모에 없으면 '미정'")
    task : str = Field(description="해야 할 일")
    due : date | None = Field(None, description="마감일 YYYY-MM-DD. 없으면 null")

class Minutes(BaseModel):
    title : str = Field(description="회의 종류. 예: 주간회의, 고객사 미팅, 회고")
    meeting_date : date = Field(description="회의 날짜 YYYY-MM-DD. 연도가 없으면 올해")

    attendees : list[str] = Field(description="참석자 이름 목록. '전원'이면 ['팀원 전원']")
    summary : str = Field(description="회의 내용 한 문장 요약")

    decisions : list[str] = Field(description="확정된 결정 사항 목록")
    action_items : list[ActionItem] = Field(description="담당자별 할 일 목록")

class MinutesRead(Minutes):
    id : int
    create_at : datetime
    model_config = ConfigDict(from_attributes=True)

class ActionItemUpdate(BaseModel):
    id : int
    owner : str
    task : str
    due : date | None

db = db_test.SessionLocal()
def save_minutes_to_db(minutes: Minutes):
    print("--- save ---")
    # print(minutes)
    data = minutes.model_dump(mode="json")
    # data['meeting_date'] = minutes.meeting_date
    print(data)

    save_data = db_test.MinutesTable(**data)
    print("--- save_data ---")
    print(save_data)
    print(save_data.id)

    db.add(save_data)
    db.commit()
    db.refresh(save_data)

    print("--- 저장 후 save_data ---")
    print(save_data.id)

def update_action_item_to_db(update : ActionItemUpdate):
    """ 
    print("--- update ---")
    row = db.get(db_test.MinutesTable, update.id)
    changes = [update.model_dump(mode="json", exclude={"id"})]
    row.action_items = changes
    db.commit()
    db.refresh(row)
    print("--- 수정 후 확인 db ---")
    print(row.action_items)
    """

    print("--- update ---")
    # print(update)
    row = db.get(db_test.MinutesTable, update.id)
    # row = db.query(db_test.MinutesTable).filter(db_test.MinutesTable.title == "연습회의").first()
    print(row.action_items)


    """    
    [
            {'due': '2026-12-03', 'task':'1로그분석', 'owner':'김부장'},
            {'due': '2026-12-03', 'task':'다른업무', 'owner':'김부장'},
            {'due': '2026-12-03', 'task':'1로그분석', 'owner':'고이사'},
    ]
    """

    items = copy.deepcopy(row.action_items)
    targets = [a for a in items if a["owner"] == update.owner]


    """
    targets = []
    for a in items:
        if a["owner"] == update.owner:
            targets.append(a)
    """

    #print(targets)
    #print(update)

    changes = update.model_dump(mode="json", exclude={"id"})
    #print(changes)
    #print(row.action_items)

    print("--- 변경 전 targets ---")
    print(targets)
    for a in targets:
        a.update(changes)
    print("--- 변경 후 targets ---")
    print(targets)

    row.action_items = targets
    db.commit()
    db.refresh(row)
    print("--- 수정 후 확인 db ---")
    print(row.action_items)

def delete_minutes_to_db(id:int):
    row = db.get(db_test.MinutesTable, id)
    db.delete(row)
    db.commit()

if __name__ == "__main__":
    row = Minutes(
        title="연습회의",
        meeting_date=date(2026,12,3),
        attendees=["김부장", "고대리"],
        summary="오늘의 회의 요약",
        decisions=["회의에서 정해진 것", "장애 원인은 로그분석으로 확인"],
        action_items=[{"owner":"김부장", "task":"1로그분석", "due":"2026-12-03"}]
    )
    # print(row)
    save_minutes_to_db(row)

    print("--- 목록 불러오기 ---")
    same = db.query(db_test.MinutesTable).filter(db_test.MinutesTable.title=="연습회의").first()
    print(type(same))
    same_read = MinutesRead.model_validate(same)
    print(type(same_read))
    print(same_read)

    print("--- 모든 목록 확인 ---")
    all_rows = db.query(db_test.MinutesTable).all()
    read_rows = [MinutesRead.model_validate(r) for r in all_rows]

    """
    read_rows=[]
    for r in all_rows:
        read_rows.append(MinutesRead.model_validate(r))
    """

    print(type(read_rows), len(read_rows))
    print(type(read_rows[0]))
    print(read_rows[0])

    update = ActionItemUpdate(
        id=4, owner="김부장", due="2027-12-12", task="로그분석-22")
    update_action_item_to_db(update)
    # delete_minutes_to_db(5)