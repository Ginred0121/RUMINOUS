from openpyxl import load_workbook, Workbook
wb = load_workbook("userDB.xlsx", data_only=True)
import sqlite3
from datetime import datetime, timedelta
import time

c_name = 1
c_id = 2
c_lvl = 3
c_exp = 4
c_money = 5
c_loss = 6
c_sword = 7

default_money = 10000

wb = load_workbook("userDB.xlsx")
ws = wb.active

def loadFile():
    wb = load_workbook("userDB.xlsx")
    ws = wb.active
def saveFile():
    wb.save("userDB.xlsx")
    wb.close()
def get_today():
    return time.strftime("%Y-%m-%d")

#=========================checking==================================
def checkUserNum():
    print("user.py - checkUserNum")
    loadFile()

    count = 0

    for row in range(2, ws.max_row+1):
        if ws.cell(row,c_name).value != None:
            count = count+1
        else:
            count = count
    return count
def checkFirstRow():
    print("user.py - checkFirstRow")
    loadFile()

    print("첫번째 빈 곳을 탐색")

    for row in range(2, ws.max_row + 1):
        if ws.cell(row,1).value is None:
            return row
            break

    _result = ws.max_row+1

    saveFile()

    return _result

def checkUser(_name, _id):
    print("user.py - checkUser")
    print(str(_name) + "<" + str(_id) + ">의 존재 여부 확인")
    print("")

    loadFile()

    userNum = checkUserNum()
    print("등록된 유저수: ", userNum)
    print("")

    print("이름과 고유번호 탐색")
    print("")

    for row in range(2, 3+userNum):
        print(row, "번째 줄 name: ", ws.cell(row,c_name).value)
        print("입력된 name: ", _name)
        print("이름과 일치 여부: ", ws.cell(row, c_name).value == _name)

        print(row,"번째 줄 id: ", ws.cell(row,c_id).value)
        print("입력된 id: ", hex(_id))
        print("고유번호정보와 일치 여부: ", ws.cell(row, c_id).value == hex(_id))
        print("")

        if ws.cell(row, c_name).value == _name and ws.cell(row,c_id).value == hex(_id):
            print("등록된  이름과 고유번호를 발견")
            print("등록된  값의 위치: ",  row, "번째 줄")
            print("")

            saveFile()

            return True, row
            break
        else:
            print("등록된 정보를 탐색 실패, 재탐색 실시")

    saveFile()
    print("발견 실패")

    return False, None

#=========================Money==================================
def getMoney(_name,_row):
    print("user.py - getMoney")
    loadFile()

    print(_name, "의 돈을 탐색")

    result = ws.cell(_row, c_money).value
    print(_name,"의 보유 자산: ", result)

    saveFile()

    return result

def remit(sender, sender_row, receiver, receiver_row, _amount):
    print("user.py - remit")
    #loadFile()
    
    print("보내는 사람: ", sender)
    print("받는 사람: ", receiver)
    print("보내는 돈: ", _amount)
    print("")

    modifyMoney(receiver, receiver_row, int(_amount))
    modifyMoney(sender, sender_row, -int(_amount))

    print("")

def modifyMoney(_target, _row, _amount):
    print("modifyMoney 호출됨:", _target, _row, _amount)
    loadFile()

    current = ws.cell(_row, c_money).value

    # 🔐 핵심 방어막
    if isinstance(current, float):
        current = int(current)

    _amount = int(_amount)

    ws.cell(_row, c_money).value = current + _amount

    print("자산데이터 수정 완료")
    print("수정된", _target, "의 자산:", ws.cell(_row, c_money).value)

    saveFile()

def addLoss(_target, _row, _amount):
    print("user.py - addLoss")
    loadFile()

    # 기존 잃은 돈 가져오기
    current_loss = ws.cell(_row, c_loss).value
    if current_loss is None:
        current_loss = 0
    else:
        current_loss = int(current_loss)  # float이면 int로 변환

    # 추가할 액수도 int로 변환
    _amount = int(_amount)

    print(_target, "의 잃은 돈 추가")
    print("기존 잃은 돈:", current_loss)
    print("추가할 액수:", _amount)

    # 더하기
    new_loss = current_loss + _amount
    ws.cell(_row, c_loss).value = new_loss

    # ⭐ 문자열 포맷으로 강제 -> E+ 표기 방지
    ws.cell(_row, c_loss).number_format = '0'

    print("잃은 돈 추가 완료")
    print(_target, "총 잃은 돈:", ws.cell(_row, c_loss).value)

    saveFile()

SWORD_DATA = {
    "낡은 검": {
        "next": "쓸만한 검",
        "success": 98,
        "cost": 500,
        "sell": 200,
        "fail": "keep"
    },
    "쓸만한 검": {
        "next": "견고한 검",
        "success": 95,
        "cost": 1000,
        "sell": 500,
        "fail": "keep",
    },
    "견고한 검": {
        "next": "대단한 검",
        "success": 93,
        "cost": 2000,
        "sell": 1000,
        "fail": "keep"
    },
    "대단한 검": {
        "next": "불타고 있는 검",
        "success": 90,
        "cost": 4000,
        "sell": 2000,
        "fail": "keep"
    },
    "불타고 있는 검": {
        "next": "얼어붙은 검",
        "success": 86,
        "cost": 7000,
        "sell": 6000,
        "fail": "keep"
    },
    "얼어붙은 검": {
        "next": "심판자의 위대한 검",
        "success": 81,
        "cost": 10000,
        "sell": 15000,
        "fail": "keep"
    },
    "심판자의 위대한 검": {
        "next": "마력이 담긴 검",
        "success": 75,
        "cost": 15000,
        "sell": 25000,
        "fail": "down",
        "down_to": "얼어붙은 검"
    },
    "마력이 담긴 검": {
        "next": "천본앵",
        "success": 70,
        "cost": 22000,
        "sell": 50000,
        "fail": "down",
        "down_to": "심판자의 위대한 검"
    },
    "천본앵": {
        "next": "철쇄아",
        "success": 66,
        "cost": 30000,
        "sell": 90000,
        "fail": "down",
        "down_to": "마력이 담긴 검"
    },
    "철쇄아": {
        "next": "화도일문자",
        "success": 62,
        "cost": 30000,
        "sell": 180000,
        "fail": "down",
        "down_to": "천본앵"
    },
    "화도일문자": {
        "next": "3대 귀철",
        "success": 61,
        "cost": 51000,
        "sell": 500000,
        "fail": "down",
        "down_to": "철쇄아"
    },
    "3대 귀철": {
        "next": "흑도 슈스이",
        "success": 54,
        "cost": 70000,
        "sell": 1000000,
        "fail": "down",
        "down_to": "화도일문자"
    },
    "흑도 슈스이": {
        "next": "광선검",
        "success": 50,
        "cost": 80000,
        "sell": 2000000,
        "fail": "down",
        "down_to": "흑도 슈스이"
    },
    "광선검": {
        "next": "용사 힘멜의 검",
        "success": 49,
        "cost": 100000,
        "sell": 5000000,
        "fail": "destroy",
    },
    "용사 힘멜의 검": {
        "next": "청룡언월도",
        "success": 46,
        "cost": 130000,
        "sell": 10000000,
        "fail": "destroy",
    },
    "청룡언월도": {
        "next": "하늘도 베는 세기의 명검",
        "success": 44,
        "cost": 170000,
        "sell": 20000000,
        "fail": "destroy",
    },
}

def upgradeSword(_target, _row):
    loadFile()

    money = ws.cell(_row, c_money).value
    sword_name = ws.cell(_row, c_sword).value
     
    if sword_name is None:
        ws.cell(_row, c_sword).value = "낡은 검"
        saveFile()
        return "검이 없네.. 낡은 검을 줄게. 검을 강화하려면 다시 말을 걸어줘."

    if sword_name not in SWORD_DATA:
        return "그 검은 강화할 수 없어!"

    data = SWORD_DATA[sword_name]
    cost = data["cost"]
    success_rate = data["success"]/100
    next_sword = data["next"]
    
    if "next" not in data:
     return (
        f"✨ {sword_name}은(는) 이미 궁극의 단계야!\n"
        "더 이상 강화할 수 없어."
    )

    if money < cost:
        return "돈이 부족해.."

    modifyMoney(_target, _row, -cost)

    import random

    if random.random() < success_rate:
        # 🎉 성공
        ws.cell(_row, c_sword).value = next_sword
        saveFile()
        return f"강화 성공!\n🗡 {sword_name} → {next_sword}"

    else:
        # 💥 실패 처리
        fail_type = data.get("fail", "keep")

        if fail_type == "down":
            down_to = data.get("down_to")
            ws.cell(_row, c_sword).value = down_to
            saveFile()
            return (
                f"강화 실패! 검의 레벨이 떨어졌어..\n"
                f"🗡 {sword_name} → {down_to}\n"
                f"(성공확률: {int(success_rate*100)}%)"
            )

        elif fail_type == "destroy":
            ws.cell(_row, c_sword).value = None
            saveFile()
            return (
                f"강화 실패! 검이 파괴됐어...\n"
                f"(성공확률: {int(success_rate*100)}%)"
            )

        else:  # keep
            saveFile()
            return (
                f"강화 실패!\n"
                f"현재 검: {sword_name}\n"
                f"(성공확률: {int(success_rate*100)}%)"
            )
    
def sellSword(_target, _row):
    loadFile()

    sword_name = ws.cell(_row, c_sword).value

    if sword_name is None:
        return "판매할 검이 없어!"

    if sword_name not in SWORD_DATA:
        return "이 검은 판매할 수 없어!"

    sell_price = SWORD_DATA[sword_name].get("sell", 0)

    if sell_price <= 0:
        return "이 검은 판매할 수 없어!"

    # 💰 돈 지급
    modifyMoney(_target, _row, sell_price)

    # 🗡 검 제거
    ws.cell(_row, c_sword).value = None
    saveFile()

    return f"🛒 {sword_name}을(를) 판매했다!\n💰 {sell_price}원을 획득!"

#=========================Level==================================
def levelupCheck(_row):
    print("user.py - levelupCheck")
    loadFile()

    name = ws.cell(_row, c_name).value
    exp = ws.cell(_row, c_exp).value
    lvl = ws.cell(_row, c_lvl).value
    amount_to_up = lvl*lvl + 6*lvl
    count = 0

    print(name,"의 레벨업 조사")
    print(name, "의 현재 레벨: ", lvl, "(", exp, "/", amount_to_up,")")

    if exp >= amount_to_up:
        while(exp >= amount_to_up and exp >= 0):
            print("레벨업에 필요한 경험치 :", amount_to_up)
            print("현재 경험치: ", exp)

            print("충분한 경험치양을 확인")
            ws.cell(_row, c_lvl).value += 1
            count += 1
            print("레벨 데이터 수정")
            ws.cell(_row, c_exp).value -= amount_to_up
            print("경험치 초기화")

            lvl = ws.cell(_row, c_lvl).value
            exp = ws.cell(_row, c_exp).value
            amount_to_up = lvl*lvl + 6*lvl
        return True, lvl
    else:
        return False, lvl

def modifyExp(_row, _amount):
    print("user.py - modifyExp")
    loadFile()

    name = ws.cell(_row, c_name).value
    print(name, "의 경험치 획득량: ", _amount)

    ws.cell(_row, c_exp).value += _amount
    print(name, "현재 경험치: ", ws.cell(_row, c_exp).value)

    saveFile()
#=========================Ranking==================================
def ranking():
    print("user.py - ranking")

    loadFile()

    userRanking =  {}
    userNum = checkUserNum()

    print("등록된 유저수: ", userNum)
    print("")

    print("랭킹 집계중")

    for row in range(2, 2+userNum):
        _name = ws.cell(row, c_name).value
        _lvl = ws.cell(row, c_lvl).value
        userRanking[_name] = _lvl

    print("랭킹 집계 완료")
    a = sorted(userRanking.items(), reverse=True, key=lambda item:item[1])
    result = []
    for items in a:
        result.append(items[0])
        result.append(items[1])
    print(result)
    print("")

    return result

def getRank(_row):
    print("user.py - getRank")
    user = ws.cell(_row, c_name).value
    print(user, "의 랭킹 조사")
    rank = ranking()

    result = int(rank.index(user)/2)+1
    print(user, "의 랭킹: ",result, "위")

    return result

#=========================Account==================================
def Signup(_name, _id):
    print("user.py - signup")

    loadFile()

    _row = checkFirstRow()
    print("첫번째 빈곳: ", _row)
    print("")

    print("데이터 추가 시작")

    ws.cell(row=_row, column=c_name, value=_name)
    print("이름 추가 | ",  ws.cell(_row,c_name).value)
    ws.cell(row=_row, column=c_id, value =hex(_id))
    print("고유번호 추가 | ", ws.cell(_row,c_id).value)

    ws.cell(row=_row, column=c_lvl, value = 1)
    print("초기 레벨 설정 | lvl:", ws.cell(_row,c_lvl).value)
    ws.cell(row=_row, column=c_exp, value = 0)
    print("초기 경험치 설정 | exp:", ws.cell(_row,c_exp).value)

    ws.cell(row=_row, column=c_money, value = default_money)
    print("기본 자금 지급 | ", ws.cell(_row,c_money).value)
    ws.cell(row=_row, column=c_loss, value = 0)
    print("초기 손실 설정 | loss:", ws.cell(_row,c_loss).value)

    print("")

    saveFile()

    print("데이터 추가 완료")

def DeleteAccount(_row):
    print("user.py - DeleteAccount")
    loadFile()
    print("회원탈퇴 진행")

    print("유저 데이터 삭제")
    ws.delete_rows(_row)

    saveFile()
    
    print("회원탈퇴 완료")

def userInfo(_row):
    loadFile()

    _lvl = ws.cell(_row,c_lvl).value
    _exp = ws.cell(_row,c_exp).value
    _money = ws.cell(_row,c_money).value
    _loss = ws.cell(_row,c_loss).value

    print("레벨: ", _lvl)
    print("경험치: ", _exp)
    print("보유자산: ", _money)
    print("잃은 돈: ", _loss)

    saveFile()

    return _lvl, _exp, _money, _loss


#=========================For Test==================================
def resetData():
    loadFile()

    print("유저 데이터를 삭제")

    ws.delete_rows(2,ws.max_row)
    saveFile()

    print("데이터 삭제 완료")

def addMoney(_row, _amount):
    loadFile()

    ws.cell(_row, c_money).value += _amount

    saveFile()

def addExp(_row, _amount):
    loadFile()

    ws.cell(_row, c_exp).value += _amount

    saveFile()

def adjustlvl(_row, _amount):
    loadFile()
    
    ws.cell(_row, c_lvl).value = _amount
    ws.cell(_row, c_exp).value = 0

    saveFile

def init_db():
    """데이터베이스와 테이블 생성"""
    conn = sqlite3.connect("lotto.db")
    cursor = conn.cursor()

    # `lotto_results` 테이블 생성 (없으면 자동 생성)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS lotto_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        numbers TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()
    print("✅ 데이터베이스 및 테이블이 정상적으로 생성되었습니다!")

def save_lotto_numbers(numbers):
    """로또 당첨 번호를 DB에 저장"""
    print("🚀 save_lotto_numbers 실행됨")  # ✅ 함수가 실행되는지 확인

    conn = sqlite3.connect("lotto.db")
    cursor = conn.cursor()

    today = datetime.today().strftime('%Y-%m-%d')  # 현재 날짜 저장

    try:
        print(f"📝 INSERT 실행: {numbers}")  # ✅ SQL 실행 여부 확인
        cursor.execute("INSERT INTO lotto_results (date, numbers) VALUES (?, ?)", (today, ",".join(map(str, numbers))))
        
        print("✅ INSERT 성공, commit 실행")  # ✅ INSERT 실행 후 commit 실행 여부 확인
        conn.commit()  # 🚨 여기서 실행이 안 되면 이전에 오류 발생 가능성 있음
        print("✅ commit 완료!")  # ✅ commit이 성공적으로 실행됨

    except Exception as e:
        print(f"❌ SQL 실행 중 오류 발생: {e}")  # 🚨 오류 발생 시 메시지 출력
    finally:
        conn.close()  # ✅ 반드시 연결 종료
        print("🔒 DB 연결 닫힘")  # ✅ 연결 종료 확인

conn = sqlite3.connect("lotto.db")
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

conn.close()

print("✅ 현재 데이터베이스에 존재하는 테이블 목록:", tables)

game_attempts = {}

def can_play_game(user_id):
    """유저가 하루 5회 이하로 게임을 진행할 수 있는지 확인"""
    now = datetime.now().date()  # 현재 날짜 가져오기

    if user_id in game_attempts:
        last_play_date, attempts = game_attempts[user_id]
        if last_play_date == now:
            if attempts >= 5:
                return False  # 5번 이상 시도하면 게임 불가
            game_attempts[user_id] = (now, attempts + 1)  # 게임 횟수 증가
        else:
            game_attempts[user_id] = (now, 1)  # 날짜 변경 시 초기화 후 1회 추가
    else:
        game_attempts[user_id] = (now, 1)  # 첫 게임 시도 등록

    return True  # 게임 가능



