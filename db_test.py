import copy
from datetime import date, datetime
from sqlalchemy import JSON, Date, DateTime, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

DATABASE_URL = "mysql+pymysql://root:mysql@localhost:3306/fastapi"
engine = create_engine(
    DATABASE_URL, echo=True
)

#DeclarativeBase는 데이터베이스 테이블과 매핑될 모델 클래스들을 정의할 때 사용하는 최상위 기본(부모)클래스
class Base(DeclarativeBase): 
    pass

class Minutes(Base):
    __tablename__ = "minutes"

    id : Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title : Mapped[str] = mapped_column(String(100))
    meeting_date : Mapped[date] = mapped_column(Date)
    attendees : Mapped[list] = mapped_column(JSON)
    summary : Mapped[str] = mapped_column(Text)
    decisions : Mapped[list] = mapped_column(JSON)
    action_items : Mapped[list] = mapped_column(JSON)
    create_at : Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

# JSON 형식을 쓰는 이유?
# 관계형 데이터베이스 컬럼은 기본적으로 단일 값만 저장할 수 있기 때문, 
# list나 dict 같은 복합 데이터를 테이블 분리 없이 한 칸에 통째로 저장하기 위해 JSON 타입을 사용함.

MinutesTable = Minutes

SessionLocal = sessionmaker(autoflush=False, bind=engine)

def create_table():
    Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    create_table
    print("-- 테이블 확인 --")
    print(list(Base.metadata.tables.keys()))

    db = SessionLocal()
    try:
        row = MinutesTable(
            title = "연습회의",
            meeting_date = date(2026,12,3),
            attendees = ["김부장", "고대리"],
            summary = "오늘의 회의 요약",
            decisions = ["회의에서 정해진 것", "장애 원인은 로그분석으로 확인"],
            action_items = [{"owner":"김부장", "task":"로그분석", "due":None}]
        )
        print("저장 전 id 확인 : ", row.id)
        # db.add(row)
        # db.commit()
        # db.refresh(row)
        print("저장 후 id 확인 : ", row.id)

        all_rows = db.query(MinutesTable).all()
        print("-- 목록 불러오기 --")
        print(len(all_rows), type(all_rows), type(all_rows[0]))

        found = db.get(MinutesTable, 1)
        print(found)
        print(found.id)
        print(found.title)

        same = db.query(MinutesTable).filter(MinutesTable.title == "연습회의(수정)").first()
        print(same.summary)

        print("수정 전 확인", same.title, same.summary)
        same.title = "연습회의(수정)"
        same.summary = "수정 연습"
        db.commit()
        db.refresh(same)
        print("수정 후 확인", same.title, same.summary)

        print("--- 수정 전 데이터 확인 ---")
        print(same.attendees)
        print(same.action_items)

        attendees = copy.deepcopy(same.attendees)
        action_items = copy.deepcopy(same.action_items)

        attendees[0] = "홍길동"
        action_items[0]["due"] = "2027-12-12"

        db.commit()
        db.refresh(same)
        print("--- 수정 후 데이터 확인 ---")
        print(same.attendees)
        print(same.action_items)

        # db.delete(same)
        count = db.query(MinutesTable).delete()
        db.commit()
        print("삭제 개수 : ", count)

    except Exception as e:
        print("에러 발생:", e)

    finally:
        db.close()