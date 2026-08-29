import random

def dice():
    print("game.py - dice")
    bot1 = random.randrange(1,7)
    bot2 = random.randrange(1,7)
    user1 = random.randrange(1,7)
    user2  = random.randrange(1,7)

    a = bot1 + bot2
    b = user1 + user2

    if a > b:
        return "패배", 0xFF0000, str(bot1), str(bot2), str(user1), str(user2), str(a), str(b)
    elif a == b:
        return "무승부", 0xFAFA00, str(bot1), str(bot2), str(user1), str(user2), str(a), str(b)
    elif a < b:
        return "승리", 0x00ff56, str(bot1), str(bot2), str(user1), str(user2), str(a), str(b)

def coin():
    coin_face = random.randrange(0,1)
    if coin_face == 0:
        return "홀"
    elif coin_face == 1:
        return "짝"
    
def mine():
    minerals = ["다이아","에메랄드","금","철","구리", "석탄"]
    weights = [1, 3, 6, 15, 25, 50]
    
    mineral_values = {
        "다이아": 5000,
        "에메랄드": 1000,
        "금": 500,
        "철": 100,
        "구리": 50,
        "석탄": 10 }
    
    results = random.choices(minerals, weights=weights, k=3)

    total_value = mineral_values[results[0]] + mineral_values[results[1]] + mineral_values[results[2]]

    return results, total_value

def onlyonekeiba(HORSE_ODDS: dict) -> str:
    
    HORSE_ODDS = {
        "딥 임팩트": 1.7,
        "심볼리 루돌프": 1.9,
        "나리타 브라이언": 2.2,
        "미스터 시비": 3.4,
        "오르페브르": 2.3,
        "젠틸돈나" : 2.7,
        "아몬드 아이": 2.8,
        "콘트레일": 4.3,
        "이퀴녹스": 2.6,
        "티엠 오페라 오" : 3.0,
        "메지로 맥퀸": 3.8,
        "골드 쉽": 6.7,
        "토카이 테이오" : 5.0,
        "스테이 골드" : 30.0,
        "하루 우라라": 500.0
    }
    horses = list(HORSE_ODDS.keys())
    weights = [1 / odds for odds in HORSE_ODDS.values()]  # ← 소수점 OK

    return random.choices(horses, weights=weights, k=1)[0]


def twokeiba(HORSE_ODDS):
    horses = []
    weights = []

    for horse in HORSE_ODDS:
        horses.append(horse)
        weights.append(1 / HORSE_ODDS[horse])

    # 1착
    first = random.choices(horses, weights=weights, k=1)[0]

    idx = horses.index(first)
    horses.pop(idx)
    weights.pop(idx)

    # 2착
    second = random.choices(horses, weights=weights, k=1)[0]

    return first, second

