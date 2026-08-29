# -*- coding: utf-8 -*- 
import discord
from discord.ext import commands
import yt_dlp as youtube_dl
from bs4 import BeautifulSoup
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from discord.utils import get
from dice import *
from discord.ext import commands
import random
import Calculator as clac
import googletrans
from user import *
from game import *
import time
from discord.ext import commands, tasks
import re
import asyncio

intents = discord.Intents.default()
intents.message_content = True  
intents.guilds = True
intents.members = True
intents.messages = True 
wb = load_workbook("userDB.xlsx", data_only=True)

bot = commands.Bot(command_prefix="=", intents=intents)

def normalize_money():
    loadFile()
    for row in range(2, ws.max_row + 1):
        val = ws.cell(row, c_money).value
        if isinstance(val, float):
            ws.cell(row, c_money).value = int(val)
    saveFile()

@bot.event
async def on_ready():
    normalize_money()
    print('다음으로 로그인할게.')
    print(bot.user.name)
    print('연결이 완료됐어. 오랜만이야')
    await bot.change_presence(status=discord.Status.online, activity=None)

    await bot.change_presence(activity=discord.Game("=명령어 대기중이야."))

insurance_users = {}

# 손실 방지권 보유자
loss_guard_users = {}  
# user_id: {"rate": 0.4, "date": "2026-01-25"}

LOSS_GUARD_DAILY_LIMIT = 7
LOSS_GUARD_PRICE = 10_000_000_000_000  # 2억 (조절 가능)
LOSS_GUARD_RATE = 1         

def get_today():
    return time.strftime("%Y-%m-%d")

def get_today_guard_count():
    today = get_today()
    return sum(1 for v in loss_guard_users.values() if v["date"] == today)

def apply_loss_guard(user_id, loss_amount):
    today = get_today()
    data = loss_guard_users.get(user_id)

    if not data:
        return loss_amount

    # 날짜 지난 건 자동 폐기
    if data["date"] != today:
        del loss_guard_users[user_id]
        return loss_amount

    rate = data["rate"]
    prevented = loss_amount * rate
    actual_loss = loss_amount - prevented

    # 1회용 → 즉시 소멸
    del loss_guard_users[user_id]

    return int(actual_loss)

def format_money_ko(amount):
    try:
        amount = int(amount)  # float / 문자열 대비
    except:
        return "0"

    # 🔒 0 / 음수 안전 처리
    if amount <= 0:
        return "0"

    units = [
        (10**448, "최승"),
        (10**224, "아가라"),
        (10**112, "긍갈라"),
        (10**108, "억구골"),
        (10**104, "만구골"),
        (10**100, "구골"),
        (10**96, "해업"),
        (10**92, "경업"),
        (10**88, "조업"),
        (10**84, "억업"),
        (10**80, "만업"),
        (10**76, "업"),
        (10**72, "대수"),
        (10**68, "무량대수"),
        (10**64, "불가사의"),
        (10**60, "나유타"),
        (10**56, "아승기"),
        (10**52, "항하사"),
        (10**48, "극"),
        (10**44, "재"),
        (10**40, "정"),
        (10**36, "간"),
        (10**32, "구"),
        (10**28, "양"),
        (10**24, "자"),
        (10**20, "해"),
        (10**16, "경"),
        (10**12, "조"),
        (10**8, "억"),
        (10**4, "만"),
        (1, "")
    ]

    result_parts = []
    for value, name in units:
        if amount >= value:
            count = amount // value
            if count > 0:
                result_parts.append(f"{count}{name}")
                amount -= count * value

    return " ".join(result_parts)

import re

def parse_money_ko(text: str) -> int:
    text = re.sub(r"\s+", "", text)
    text = text.replace(",", "")

    units = [
        (10**448, "최승"),
        (10**224, "아가라"),
        (10**112, "긍갈라"),
        (10**108, "억구골"),
        (10**104, "만구골"),
        (10**100, "구골"),
        (10**94, "경업"),
        (10**90, "조업"),
        (10**84, "억업"),
        (10**80, "만업"),
        (10**76, "업"),
        (10**72, "대수"),
        (10**68, "무량대수"),
        (10**64, "불가사의"),
        (10**60, "나유타"),
        (10**56, "아승기"),
        (10**52, "항하사"),
        (10**48, "극"),
        (10**44, "재"),
        (10**40, "정"),
        (10**36, "간"),
        (10**32, "구"),
        (10**28, "양"),
        (10**24, "자"),
        (10**20, "해"),
        (10**16, "경"),
        (10**12, "조"),
        (10**8, "억"),
        (10**4, "만"),
        (1, "")
    ]

    total = 0
    pos = 0

    # 단위 문자열만 뽑아서 정규식 생성 (길이 긴 것 우선)
    unit_names = sorted(
        [u[1] for u in units if u[1]],
        key=len,
        reverse=True
    )
    unit_pattern = "|".join(unit_names)

    pattern = re.compile(rf"(\d+)({unit_pattern})?")

    for match in pattern.finditer(text):
        number = int(match.group(1))
        unit = match.group(2) or ""

        for value, name in units:
            if name == unit:
                total += number * value
                break

        pos = match.end()

    if pos != len(text):
        raise ValueError("금액 형식 오류")

    return total

@bot.command()
async def 명령어(ctx):
    await ctx.send(embed = discord.Embed(title = "명령어", description = '''명령어는 이것들이다!
**일반 명령어**
=인사 - 인사 한 번 해줄게.
=따라하기 (할 말) - 네 말 한번 따라해주지.
=시발 - 욕하지 말라고..!
=식객민우 - 뭔가 알 수 없는 단어지만 웃기지..
=보기 - 뭔가를 응시하는 행동이군.
=닥쳐 - 욕하지 마..
=사회가 - 세상이 참 각박해..
=루미너스 - 내 소개를 해주지.
=노래 - 노래 추천이다. 근데 제작자 맘이다.
=오미쿠지 - 내 최고 인기 기능이야. 오늘의 운세 한번 보고 가도 나쁘지 않지.
=오미쿠지설명 - 운세의 내용을 알려주지.
=업데이트 - 업데이트 내용이야. 한번 보고 가.
=제작 - 제작자 소개야.
=봇치 - 제작자가 봇치에 미쳐서 넣었어..
=비밀 - 태초마을 사람들의 비밀이야.
                                         
**TRPG용 명령어**
=스탯 - TRPG에서 스탯을 정하는 명령어야. 수정은 제작자가 진행해.
=주사위 (최대한도) - 최대한도 안에서 TRPG의 공격 수치를 랜덤하게 정해.
                                         
**우마무스메용 명령어**
=타카라즈카 - 진짜 왜 넣은걸까.. 
=진홍균 - 진홍균 본인 자랑용 우마무스메 스탯이야. 쓸모없군.
=레이스 (G1 경기) - 우마무스메 G1 경기에 대한 정보를 알려줄게.
=땅끝 - 내 어딘가에서 알 수 없는 기억인데..
                                         
**게임 명령어**
=주사위게임 - 나랑 주사위 게임 한판 하는거야.  
=뽑기 - 추억의 순위 뽑기야. 
=러시안 (발사 수) (총 탄창 수) - 니가 아는 그 운 게임인 러시안 룰렛이야.
=가챠 - 태초마을 관련 아이템을 가챠로 뽑아보자.

**회원가입 및 정보 명령어**
=회원가입 - 회원가입을 진행하는 명령어야.
=탈퇴 - 회원 탈퇴를 진행하는 명령어야.
=내정보 - 내 정보를 확인하는 명령어야.
=정보 (@ 다른 사람) - 남의 정보를 확인하는 명령어야.

**도박 및 자금 명령어**
=홀짝 (홀 or 짝) (돈) - 도박을 진행해.
=송금 (@ 다른 사람) (돈) - 남에게 돈을 보내.
=채광 - 광물을 뽑아서 돈을 벌어
=로또구매(쉼표 없이 6자리 띄워서) - 로또를 구매하는 명령어야. 
=자동로또 - 수동보단 비싸지만 자동으로 번호를 구매할 수 있어
=로또당첨번호 - 관리자 전용이야. 로또 당첨을 공개해.
=로또당첨금 - 로또 당첨금을 확인할 수 있어.
=직업구매 - 특수 직업들을 구매할 수 있어.
=직업목록 - 직업 목록을 확인할 수 있어
=목재운반 - 간단한 일을 해서 돈을 벌어.
=과일포장 - 간단한 일을 해서 돈을 벌어.
=출주마 - 경마에 나오는 말과 그 배당을 알 수 있어.
=단승마권 (베팅금) (경주마) - 단승마권을 구매해서 베팅할 수 있어.
=복승마권 (베팅금) (경주마1) (경주마2) - 복승마권을 구매해서 베팅할 수 있어.
=연승마권 (베팅금) (경주마) - 연승마권을 구매해서 베팅할 수 있어.                    
=파칭코 (베팅금) - 단순한 파칭코야.
=요트 (베팅금) - 요트게임과 비슷한 도박이야.
=요트배당 - 요트의 배당률에 대해 알아볼 수 있어.
=파칭코배당 - 파칭코의 배당률에 대해 알아볼 수 있어.
=음반정렬 - 음반을 정렬하여 돈을 벌 수 있어.
=음반정렬안내 - 음반의 순서에 대해 알 수 있어.
=문제 - 문제 난이도에 대해 알아볼 수 있어.
=문제선택 (난이도) - 문제 난이도를 선택하고 랜덤한 문제를 받아.
=경매 (물건) (경매 시간) - 경매를 진행할 수 있어.
=입찰 (물건id) (입찰가) - 경매 물품에 입찰 할 수 있어.
=보험가입 (보험 종류) - 보험에 가입할 수 있어.
=폭죽 (태울 금액) - 그냥 돈 날리는 컨텐츠야.. 엄청난 거금이 필요할걸?
=보험안내 - 보험 종류에 대해 물을 수 있어.
=까방권 - 단 1회 막아주는 까방권을 구매할 수 있어. 근데 엄청 비싸고, 하루 20개 한정이라네. 
=검강화 - 검을 강화할 수 있어. 돈을 조금 소모해.
=검판매 - 검을 판매할 수 있어.
                                        
                                    

''', color = 0xFF0000))

def apply_insurance(user_id, loss_amount):
    data = insurance_users.get(user_id)
    if not data:
        return 0

    if time.time() > data["expire"]:
        del insurance_users[user_id]
        return 0

    tier = data["tier"]
    tier_data = INSURANCE_TIERS[tier]

    refund = loss_amount * tier_data["rate_num"] // tier_data["rate_den"]

    # ✅ 최대 환급금 50만원 제한
    return refund

@bot.command()
async def 인사(ctx):
    await ctx.send('안녕. 나는 루미너스다.')

@bot.command()
async def 따라하기(ctx, *, text):
    await ctx.send(text)

@bot.command()
async def 시발(ctx):
    await ctx.send('욕은 하지말자..')

@bot.command()
async def 식객민우(ctx):
    await ctx.send('''식객ㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋ
ㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋ민웈ㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋㅋ''')
    embed = discord.Embed(title = None, description = None, color = 0xFFFFFF)
    embed.set_image(url="https://cdn.discordapp.com/attachments/966219576729808936/1191930805426081862/d5a628055de50ac8.jpg?ex=65a73b11&is=6594c611&hm=6d2a883714d40faed570b9a9735c8feb6f3660dda7491cbafcc4d1bd321a7877&")
    await ctx.send(embed=embed)
    
@bot.command()
async def 보기(ctx):
    await ctx.send('그만 봐...')
    
@bot.command()
async def 닥쳐(ctx):
    await ctx.send('그.. 아무말도 안했는데 닥치라니..')

@bot.command()
async def 사회가(ctx):
    await ctx.send('무너지고.. 가정이 무너지고.. 사회가 황폐화되고...')

@bot.command()
async def 땅끝(ctx):
    await ctx.send('그럼 우리는 하늘까지 올라간다^^..? 이런 대사가 왜 내장되어 있는 거야?')

@bot.command()
async def 새해(ctx):
    await ctx.send('병오년 새해복 많이 받아라.')

@bot.command()
async def 주사위게임(ctx):
    result, _color, bot, user = dice()
    embed = discord.Embed(title = "주사위 게임 결과", description = None, color = _color)
    embed.add_field(name = "루미너스의 숫자", value = ":game_die: " + bot, inline = True)
    embed.add_field(name = ctx.author.name+"의 숫자", value = ":game_die: " + user, inline = True)
    embed.set_footer(text="결과: " + result)
    await ctx.send(embed=embed)

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        await ctx.send("명령어를 못찾았어. 잘못 입력했는지 확인해봐.")


def dice():
    a = random.randrange(1,7)
    b = random.randrange(1,7)
    if a > b:
        return "내 승리다!", 0xFF0000, str(a), str(b)
    elif a == b:
        return "무승부네.. 다음에 다시 한판 해보자고.", 0xFAFA00, str(a), str(b)
    elif a < b:
        return "크윽.. 이번엔 내가 졌지만, 다음엔 지지 않을거야.", 0x00ff56, str(a), str(b)

@bot.command()
async def 망토(ctx):
   await ctx.send("기억해둬. 이 자는 신이야. 그리고 난 부통령 후보로 망토를 지지할거야")

@bot.command()
async def 뽑기(ctx):
    minerals = ["1등","2등", "3등", "꽝"]
    weights = [1,3, 17, 79]
    results = random.choices(minerals, weights=weights, k=1) 
    await ctx.send(', '.join(results) + '이 당첨되었군.')

@bot.command()
async def 갑종배당이자소득세(ctx):
   await ctx.send("아니.. 이 이스터 에그를 찾았단 말이야? 도대체 네 머리엔 뭐가 든거냐..?")

@bot.command()
async def 조작(ctx):
   await ctx.send("안했다고 씨1발들아")

@bot.command()
async def 전능하신아카르트여(ctx):
   await ctx.send("""전능하신아카르트여영원한빛으로날보호하소서
전능하신아카르트여영원한빛으로날보호하소서                  
전능하신아카르트여영원한빛으로날보호하소서                
전능하신아카르트여영원한빛으로날보호하소서""")
   
@bot.command()
async def 제3사도사키엘(ctx):
  await ctx.send("""시바 아무도 날 막을수 없으셈 ㅋㅋㅋㅋㅋ
                 
                 
                 
               
근데 이걸 왜 시키는 거지?""") 
  
@bot.command()
async def 환각제(ctx):
   await ctx.send("예전에 뮤지션들은 '퍼플 헤이즈'라는 환각제를 피워댔다... 어? 이거 어디서 많이 본 내용인데?")
  
@bot.command()
async def 퍼플헤이즈(ctx):
   await ctx.send("헛다리 집었네. 다른 명령어야.")

@bot.command()
async def 도시(ctx):
   await ctx.send("정글에 어서와라, 애송아.")

@bot.command()
async def 웰컴투더정글(ctx):
   await ctx.send("어서와라, 애송이. 다른 명령어라고.")

@bot.command()
async def 애송이(ctx):
   await ctx.send("정글에 어서와라, 애송아.")

@bot.command()
async def 무지개(ctx):
   await ctx.send("맞아. 나한테 색이 하나 있지. :orange_heart:")  

@bot.command()
async def 봇치(ctx):
   embed = discord.Embed(title = None, description = None, color = None)
   embed.set_image(url="https://media.discordapp.net/attachments/966219576729808936/1196449392060801025/image.png?ex=65b7ab54&is=65a53654&hm=c4cb218baeb3fcda471025fd7958966b73e58e534e604eba6b1b790fb1ff7bec&=&format=webp&quality=lossless")
   await ctx.send(embed=embed)
   await ctx.send("https://www.youtube.com/watch?v=Im7-2qRc38A")

@bot.command()
async def 타카라즈카(ctx):
   minerals = ["스페셜 위크","사일런스 스즈카","토카이 테이오","스페셜 위크","그래스 원더","뱀부 메모리","메지로 맥퀸이","마치카네 탄호이저","마야노 탑건이","마블러스 선데이"]
   weights = [10, 10, 10, 10, 10, 10, 10, 10, 10, 10]
   results = random.choices(minerals, weights=weights, k=1) 
   await ctx.send("너희들의 꿈은 뭐냐? 내 꿈은 " + ','.join(results) + '다!')
  
@bot.command()
async def 진홍균(ctx):
  await ctx.send(embed = discord.Embed(title = "진홍균 현재 스탯", description = """
팀 랭크 - S
단거리 에이스 - 사쿠라 바쿠신 오(UE)
마일 에이스 - 비블로스(UE)
중거리 에이스 - 젠틸돈나(UE)
장거리 에이스 - 할로윈 마야노 탑건(UE)
더트 에이스 - 스마트 팔콘(UE4)
                                       
팀레 4 ~ 5 상주중""", color = 0xFFB6C1))

@bot.command()
async def 스탯(ctx):
 a= random.randrange(1,21)
 b= random.randrange(1,21)
 c= random.randrange(1,21)
 d= random.randrange(1,21)
    
 embed = discord.Embed(title = ctx.message.author.name + "의 스탯 결과", description = None, color = 0x00FF00)
 embed.add_field(name = "체력 수치" + ":heart:", value = a, inline = False)
 embed.add_field(name = "공격력 수치" + ":crossed_swords:", value = b, inline = False)
 embed.add_field(name = "민첩 수치" + ":athletic_shoe:", value = c, inline = False)
 embed.add_field(name = "지능 수치" + ":star2:", value = d, inline = False)
 await ctx.send(embed=embed)


@bot.command()
async def 주사위(ctx, number1, number2):
    result_number = random.randrange(int(number1), int(number2)+1)
    await ctx.send('너의 ' + ":game_die:" + "주사위값은 {}이군. ".format(result_number))


@bot.command()
async def 오미쿠지(ctx):
    minerals = ["대길","중길","길","소길","길흉상반", "평", "흉", "소흉", "반흉", "대흉"]
    weights = [10,10,10,10,10,10,10,10,10,10]
    results = random.choices(minerals, weights = weights, k=1) 
    embed = discord.Embed(title = ctx.message.author.name + '의 운세 결과 :four_leaf_clover:', description = None, color = 0xFFCC21)
    embed.add_field(name = ' ', value = ','.join(results) + '!', inline = False)
    await ctx.send(embed=embed)

@bot.command()
async def 오미쿠지설명(ctx):
   await ctx.send(embed = discord.Embed(title = "오미쿠지 보는 법", description = """
대길 - 오늘 최고의 운세야. 뭐든지 잘 풀리겠네.
중길 - 매우 좋은 운세야. 오늘 뭔가 잘 될거야.
길 - 좋은 운세야. 일이 잘 되겠네.
소길 - 조금 좋은 운세야. 그럭저럭이네. 
길흉상반 - 운이 좋을 때도 있고, 나쁠 때도 있는 운세네. 
평 - 그냥 그런 운세야. 오늘은 평범하군.
소흉 - 조금 나쁜 운세야. 좀 나쁜 운세라고.
흉 -  나쁜 운세야. 오늘 일이 잘 안 풀리겠는걸.
반흉 - 매우 나쁜 운세야. 오늘 정말 운수가 나쁘네. 
대흉 - 최악의 운세야. 오늘 뭐든 잘 안될거 같아. 최악의 운이네.""", color = 0xFFCC21))

@bot.command()
async def 러시안(ctx, balsa, tanchang):
    b = int(balsa)
    if b < int(tanchang):
     a= random.randrange(1,int(tanchang))
     if a > b:
      await ctx.send("오. 불발됐어.")
     elif a <= b:
      await ctx.send("어이! 총에 맞아버렸어.")
    else:
       await ctx.send("발사 될 수가 탄창 수보다 같거나 많은 듯 하군. 다시 입력해보는게 어떤가.")



@bot.command()
async def 노래(ctx):
   a = random.randrange(1,6)
   if a == 1:
     await ctx.send("""이 노래는 어떤가?
                    
https://youtu.be/3NNhrqHZqlI?si=M8qzRL-siKMggXy1""")
     
   if a == 2:    
      await ctx.send("""이 노래는 어떤가?
                    
https://youtu.be/-4P4yso1tGw?si=02D4wntukB3Xrfrn""")
      
   if a == 3:    
      await ctx.send("""이 노래는 어떤가? 
                    
https://youtu.be/OjMmQXpVcIQ?si=7PB8cIXmoj40BpcK""")
      
   if a == 4:    
      await ctx.send("""이 노래는 어떤가? 
                    
https://youtu.be/y_8-ZFKGdEE?si=v8dBETBBiZXE0t09""")
      
   if a == 5:    
      await ctx.send("""이 노래는 어떤가?
                    
https://youtu.be/4sjk6m7kqoY?si=9xgYx67t1gr4UTFw""")
      

@bot.command()
async def 업데이트(ctx):
    await ctx.send(embed = discord.Embed(title = "업데이트 내용", description = """Beta 0.0.1 - 맥퀸봇이 활동을 시작했사와요!
Beta 0.0.2 - 맥퀸봇에게 검색이 생겼사와요!
Beta 0.0.3 - 맥퀸봇과 주사위 게임을 할수 있는 것이와요!
Beta 0.1.1 - 맥퀸봇이 TRPG 관련 기능을 지원하는 것이와요!
Beta 0.1.2 - 맥퀸봇이 우마무스메 레이스 정보를 지원하는 것이와요!
Beta 0.1.3 - 맥퀸봇이 광물, 뽑기를 지원하는 것이와요!
Beta 0.1.3.1 - 맥퀸봇에게 이스터에그가 생긴 것이와요!
Release 1.0.1 - 맥퀸봇이 이제부터는 정식 버전인 것이와요!
Release 1.1.0 - 맥퀸봇이 진홍균씨의 스탯을 뺏어 오는 것이와요!
Release 1.1.5 - 맥퀸봇이 약간 깔끔해졌답니다!
Release 1.2.0 - 맥퀸봇에게 오미쿠지 기능이 추가되었답니다!
Release 2.0.1 - 맥퀸은 이제 없어! 오직 나. 루미너스 뿐.
Release 3.0.1 - 회원가입, 자체 머니 기능이 생겼다.
Release 3.1.0 - 로또, 채광 기능이 생겼다.
Release 3.3.0 - 아르바이트 2개가 추가되었다.
Release 4.0.1 - 경마, 파칭코가 추가되었다.
Release 4.0.2 - 아르바이트 1개가 추가되었다.
Release 4.0.3 - 보험 제도, 경매 제도, 돈날리기가 추가되었다.
Release 4.0.4 - 단승, 연승, 복승마권, 아르바이트 2개가 더 추가되었어.
Release 4.0.5 - 숫자 표기가 한국어로 가능해졌어.
Release 4.0.6 - 오류 수정 및 버프/너프가 이뤄졌어.
Release 4.0.7 - 까방권이 업데이트 됐어. 또한, 파칭코에 추가 업데이트가 이뤄졌어.
Release 4.0.8 - 요트 기능이 추가됐어.
Release 5.0.1 - 검 강화가 추가됐어.""", color = 0xC8A2C8))
    
@bot.command()
async def 루미너스(ctx):
 embed = discord.Embed(title = "자기소개", description = None, color = 0x01b5be)
 embed.add_field(name = " ", value = "나를 소개하지!", inline = False)
 embed.add_field(name = "취미", value = "너희 말 받아주기" + ":grinning:", inline = True)
 embed.add_field(name = "사는 곳", value = "진홍균의 파이썬 파일" + ":desktop:", inline = True)
 embed.add_field(name = "특기", value = "TRPG." + ":athletic_shoe:", inline = True)
 embed.add_field(name = "좋아하는 것", value = "레드 와인." + ':wine_glass:', inline = False)
 embed.add_field(name = "생일", value = "4월 3일." + ":birthday:", inline = True)
 embed.add_field(name = "종족", value = "뱀파이어." + ":bat:", inline = False)
 await ctx.send(embed=embed)

@bot.command()
async def 제작(ctx):
    await ctx.send("제작자는 진홍균이야. ")


@bot.command()
async def 레이스(ctx, *, race):
    if race == "페브러리 스테이크스":
        await ctx.send(embed = discord.Embed(title = "페브러리 스테이크스", description = """거리 : 1800m(마일)
그라운드 : 더트
개최일 : 시니어 2월 말
경기장 : 도쿄
레이스 인원 : 16인
회전 : 좌회전
출전조건 : 팬수 12000 이상
보정 : 스피드, 스테미나
획득 가능 인자 : 파워 + 겨울 우마무스메◯
팬 획득 수 : 10000""", color = 0xDE9A4B))
        
    elif race == "가와사키 기념":
       await ctx.send(embed = discord.Embed(title = "가와사키 기념", description = """거리 : 2100m(중거리)
그라운드 : 더트
개최일 : 시니어 2월 초
경기장 : 가와사키
레이스 인원 : 14인
회전 : 좌회전
출전조건 : 팬수 12000 이상
보정 : 스테미나, 지능
획득 가능 인자 : 지능 + 가와사키 경기장◯
팬 획득 수 : 6000""", color = 0x8F6230)) 
       
    elif race == "타카마츠노미야 기념":
       await ctx.send(embed = discord.Embed(title = "타카마츠노미야 기념", description = """거리 : 1200m(단거리)
그라운드 : 잔디
개최일 : 시니어 3월 말
경기장 : 츄코
레이스 인원 : 18인
회전 : 좌회전
출전조건 : 팬수 15000 이상
보정 : 없음
획득 가능 인자 : 스피드 + 츄쿄 경기장◯
팬 획득 수 : 13000""", color = 0xB36DFA)) 
       
    elif race == "오사카배":
       await ctx.send(embed = discord.Embed(title = "오사카배", description = """거리 : 2000m(중거리)
그라운드 : 잔디
개최일 : 시니어 3월 말
경기장 : 한신
레이스 인원 : 16인
회전 : 우회전, 내측
출전조건 : 팬수 20000 이상
보정 : 근성
획득 가능 인자 : 근성 + 근간거리◯
팬 획득 수 : 13500""", color = 0xB8452E))
       
    elif race == "벚꽃상":
       await ctx.send(embed = discord.Embed(title = "벚꽃상", description = """거리 : 1600m(마일)
그라운드 : 잔디
개최일 : 클래식 4월 초
경기장 : 한신
레이스 인원 : 18인
회전 : 우회전, 외측
출전조건 : 팬수 4500 이상
보정 : 파워
획득 가능 인자 : 근성 + 한신 경기장◯
팬 획득 수 : 10500""", color = 0xFAB2EC))
       
    elif race == "사츠키상":
       await ctx.send(embed = discord.Embed(title = "사츠키상", description = """거리 : 2000m(중거리)
그라운드 : 잔디
개최일 : 클래식 4월 초
경기장 : 나카야마
레이스 인원 : 18인
회전 : 우회전, 내측
출전조건 : 팬수 4500 이상
보정 : 	스피드
획득 가능 인자 : 파워 + 나카야마 경기장◯
팬 획득 수 : 11000""", color = 0x54E06A))
       
    elif race == "텐노상(봄)":
       await ctx.send(embed = discord.Embed(title = "텐노상(봄)", description = """거리 : 3200m(장거리)
그라운드 : 잔디
개최일 : 시니어 4월 말
경기장 : 교토
레이스 인원 : 18인
회전 : 우회전, 외측
출전조건 : 팬수 20000 이상
보정 : 	없음
획득 가능 인자 : 스태미나 + 봄 우마무스메◯
팬 획득 수 : 15000""", color = 0xEE74FA))   
       
    elif race == "NHK 마일컵":
       await ctx.send(embed = discord.Embed(title = "NHK 마일컵", description = """거리 : 1600m(마일)
그라운드 : 잔디
개최일 : 클래식 5월 초
경기장 : 도쿄
레이스 인원 : 18인
회전 : 좌회전
출전조건 : 팬수 5000 이상
보정 : 	스태미나, 근성
획득 가능 인자 : 스피드 + 파워
팬 획득 수 : 10500""", color = 0x0F6331))
          
    elif race == "빅토리아 마일":
       await ctx.send(embed = discord.Embed(title = "빅토리아 마일", description = """거리 : 1600m(마일)
그라운드 : 잔디
개최일 : 시니어 5월 초
경기장 : 도쿄
레이스 인원 : 18인
회전 : 좌회전
출전조건 : 팬수 10000 이상
보정 : 	스태미나, 근성
획득 가능 인자 : 스피드 + 파워
팬 획득 수 : 10500""", color = 0x1F21B5))
       
    elif race == "카시와 기념":
       await ctx.send(embed = discord.Embed(title = "카시와 기념", description = """거리 : 1600m(마일)
그라운드 : 더트
개최일 : 시니어 5월 초
경기장 : 후나바시
레이스 인원 : 14인
회전 : 좌회전
출전조건 : 팬수 12000 이상
보정 : 	없음
획득 가능 인자 : 스피드 + 후나바시 경기장◯
팬 획득 수 : 8000""", color = 0x7AFFA4))
       
    elif race == "오크스":
       await ctx.send(embed = discord.Embed(title = "오크스", description = """거리 : 2400m(중거리)
그라운드 : 잔디
개최일 : 클래식 5월 말
경기장 : 도쿄
레이스 인원 : 18인
회전 : 좌회전
출전조건 : 팬수 6000 이상
보정 : 	없음
획득 가능 인자 : 스태미나 + 도쿄 경기장◯
팬 획득 수 : 11000""", color = 0x99221C))
       
    elif race == "일본 더비":
       await ctx.send(embed = discord.Embed(title = "일본 더비", description = """거리 : 2400m(중거리)
그라운드 : 잔디
개최일 : 클래식 5월 말
경기장 : 도쿄
레이스 인원 : 18인
회전 : 좌회전
출전조건 : 팬수 6000 이상
보정 : 	없음
획득 가능 인자 : 근성 + 도쿄 경기장◯
팬 획득 수 : 20000""", color = 0xB2000B))
       
    elif race == "야스다 기념":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 1600m(마일)
그라운드 : 잔디
개최일 : 클래식/시니어 6월 초
경기장 : 도쿄
레이스 인원 : 18인
회전 : 좌회전
출전조건 : 팬수 15000 이상
보정 : 	스태미나, 근성
획득 가능 인자 : 스피드 + 도쿄 경기장◯
팬 획득 수 : 13000""", color = 0x3136B7))
       
    elif race == "타카라즈카 기념":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 2200m(중거리)
그라운드 : 잔디
개최일 : 클래식/시니어 6월 말
경기장 : 한신
레이스 인원 : 18인
회전 : 우회전, 내측
출전조건 : 팬수 20000 이상
보정 : 	스피드
획득 가능 인자 : 근성 + 여름 우마무스메◯
팬 획득 수 : 13000""", color = 0x78001C))
       
    elif race == "제왕상":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 2000m(중거리)
그라운드 : 더트
개최일 : 시니어 6월 말
경기장 : 오이
레이스 인원 : 16인
회전 : 우회전
출전조건 : 팬수 12000 이상
보정 : 	스태미나
획득 가능 인자 : 파워 + 오이 경기장◯
팬 획득 수 : 6000""", color = 0xE69150))
       
    elif race == "재팬 더트 더비":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 2000m(중거리)
그라운드 : 더트
개최일 : 클래식 7월 초
경기장 : 오이
레이스 인원 : 16인
회전 : 우회전
출전조건 : 팬수 4000 이상
보정 : 	스태미나
획득 가능 인자 : 파워 + 오이 경기장◯
팬 획득 수 : 4500""", color = 0x4D01B8))
       
    elif race == "스프린터즈 스테이크스":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 1200m(단거리)
그라운드 : 잔디
개최일 : 클래식/시니어 9월 말
경기장 : 나카야마
레이스 인원 : 16인
회전 : 우회전, 외측
출전조건 : 팬수 15000 이상
보정 : 	없음
획득 가능 인자 : 스피드 + 근간거리◯
팬 획득 수 : 13000""", color = 0x9CE8FF))
       
    elif race == "마일 챔피언십 남부배":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 1600m(마일)
그라운드 : 더트
개최일 : 클래식/시니어 10월 초
경기장 : 모리오카
레이스 인원 : 16인
회전 : 좌회전
출전조건 : 팬수 12000 이상
보정 : 	스태미나, 지능
획득 가능 인자 : 지능 + 모리오카 경기장◯
팬 획득 수 : 6000""", color = 0x67008C))
       
    elif race == "추화상":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 2000m(중거리)
그라운드 : 잔디
개최일 : 클래식 10월 말
경기장 : 교토
레이스 인원 : 18인
회전 : 우회전, 내측
출전조건 : 팬수 7500 이상
보정 : 	파워
획득 가능 인자 : 지능 + 교토 경기장◯
팬 획득 수 : 10000""", color = 0xFF8400))
        
    elif race == "국화상":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 3000m(장거리)
그라운드 : 잔디
개최일 : 클래식 10월 말
경기장 : 교토
레이스 인원 : 18인
회전 : 우회전, 내측
출전조건 : 팬수 7500 이상
보정 : 	파워, 지능
획득 가능 인자 : 스태미나 + 교토 경기장◯
팬 획득 수 : 12000""", color = 0xFFD715))
       
    elif race == "텐노상(가을)":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 2000m(중거리)
그라운드 : 잔디
개최일 : 클래식 10월 말
경기장 : 도쿄
레이스 인원 : 18인
회전 : 좌회전
출전조건 : 팬수 20000 이상
보정 : 	없음
획득 가능 인자 : 스피드 + 가을 우마무스메◯
팬 획득 수 : 15000""", color = 0x82340A))
       
    elif race == "엘리자베스 여왕배":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 2200m(중거리)
그라운드 : 잔디
개최일 : 클래식/시니어 11월 초
경기장 : 교토
레이스 인원 : 18인
회전 : 우회전, 외측
출전조건 : 팬수 10000 이상
보정 : 	스피드
획득 가능 인자 : 스테미나 + 비근간거리◯
팬 획득 수 : 10500""", color = 0x3A004F))
       
    elif race == "JBC 레이디스 클래식":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 1800m(마일, 오이/모리오카), 1600m(마일, 가와사키/후나바시)
그라운드 : 더트
개최일 : 클래식/시니어 11월 초
경기장 : 오이, 모리오카, 후나바시, 가와사키
레이스 인원 : 14인(가와사키, 후나바시), 16인(오이, 모리오카)
회전 : 우회전
출전조건 : 팬수 12000 이상
보정 : 	파워(오이), 지능(가와사키), 없음(후나바시), 스태미나, 지능(모리오카)
획득 가능 인자 : 스피드 + 근성
팬 획득 수 : 4100""", color = 0xF031FF))
       
    elif race == "JBC 스프린트":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 1000m(단거리, 후나바시 ), 1200m(오이, 모리오카), 1400m(가와사키)
그라운드 : 더트
개최일 : 클래식/시니어 11월 초
경기장 : 오이, 모리오카, 후나바시, 가와사키
레이스 인원 : 12인(가와사키), 14인(후나바시), 16인(오이, 모리오카)
회전 : 우회전
출전조건 : 팬수 12000 이상
보정 : 	근성,지능(오이), 지능(가와사키), 스피드(후나바시), 스태미나(모리오카)
획득 가능 인자 : 파워 + 근성
팬 획득 수 : 6000""", color = 0x4BB3FF))
       
    elif race == "JBC 클래식":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 1800m(마일, 후나바시), 2000m(중거리, 오이/모리오카), 2100m(중거리, 가와사키)
그라운드 : 더트
개최일 : 클래식/시니어 11월 초
경기장 : 오이, 모리오카, 후나바시, 가와사키
레이스 인원 : 14인(가와사키, 후나바시), 16인(오이, 모리오카)
회전 : 우회전
출전조건 : 팬수 12000 이상
보정 : 	스테미나(오이), 스태미나, 지능(가와사키), 없음(후나바시), 스태미나(모리오카)
획득 가능 인자 : 스태미나 + 근성
팬 획득 수 : 8000""", color = 0xD1B217))
       
    elif race == "마일 챔피언십":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 1600m(마일)
그라운드 : 잔디
개최일 : 클래식/시니어 11월 말
경기장 : 교토
레이스 인원 : 18인
회전 : 우회전, 외측
출전조건 : 팬수 15000 이상
보정 : 	스피드
획득 가능 인자 : 스피드 + 근간거리◯
팬 획득 수 : 11000""", color = 0x217520))
       
    elif race == "재팬컵":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 2400m(중거리)
그라운드 : 잔디
개최일 : 클래식/시니어 11월 말
경기장 : 도쿄
레이스 인원 : 18인
회전 : 좌회전
출전조건 : 팬수 25000 이상
보정 : 	없음
획득 가능 인자 : 스태미나 + 도쿄 경기장◯
팬 획득 수 : 30000""", color = 0xD1A231))
       
    elif race == "챔피언스컵":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 1800m(마일)
그라운드 : 더트
개최일 : 클래식/시니어 12월 초
경기장 : 츄코
레이스 인원 : 16인
회전 : 좌회전
출전조건 : 팬수 12000 이상
보정 : 스태미나
획득 가능 인자 : 파워 + 츄쿄 경기장◯
팬 획득 수 : 10000""", color = 0x9E4B08))
       
    elif race == "한신 쥬브나일 필리스":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 1600m(마일)
그라운드 : 잔디
개최일 : 주니어 12월 초
경기장 : 한신
레이스 인원 : 18인
회전 : 우회전, 외측
출전조건 : 팬수 1000 이상
보정 : 파워
획득 가능 인자 : 스피드 + 파워
팬 획득 수 : 6500""", color = 0xE77BFF)) 
       
    elif race == "아사히배 퓨쳐리티 스테이크스":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 1600m(마일)
그라운드 : 잔디
개최일 : 주니어 12월 초
경기장 : 한신
레이스 인원 : 18인
회전 : 우회전, 외측
출전조건 : 팬수 1000 이상
보정 : 파워
획득 가능 인자 : 스피드 + 근성
팬 획득 수 : 7000""", color = 0x3489FF))
       
    elif race == "아리마 기념":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 2500m(장거리)
그라운드 : 잔디
개최일 : 클래식/시니어 12월 말
경기장 : 나카야마
레이스 인원 : 16인
회전 : 우회전, 내측
출전조건 : 팬수 25000 이상
보정 : 스태미나, 근성
획득 가능 인자 : 근성 + 나카야마 경기장◯
팬 획득 수 : 30000""", color = 0x5E0500))
       
    elif race == "호프풀 스테이크스":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 2000m(중거리)
그라운드 : 잔디
개최일 : 주니어 12월 말
경기장 : 나카야마
레이스 인원 : 18인
회전 : 우회전, 내측
출전조건 : 팬수 1000 이상
보정 : 스피드
획득 가능 인자 : 스피드 + 스태미나
팬 획득 수 : 7000""", color = 0x000447))
       
    elif race == "도쿄 대상전":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 2000m(중거리)
그라운드 : 더트
개최일 : 클래식/시니어 12월 말
경기장 : 오이
레이스 인원 : 16인
회전 : 우회전
출전조건 : 팬수 12000 이상
보정 : 스태미나
획득 가능 인자 : 파워 + 오이 경기장◯
팬 획득 수 : 8000""", color = 0xFF4F6F))
       
    elif race == "전 일본 주니어 우준":
       await ctx.send(embed = discord.Embed(title = race, description = """거리 : 1600m(마일)
그라운드 : 더트
개최일 : 주니어 12월 말
경기장 : 가와사키
레이스 인원 : 14인
회전 : 좌회전
출전조건 : 팬수 1000 이상
보정 : 지능
획득 가능 인자 : 파워 + 야간◯
팬 획득 수 : 4200""", color = 0xFF3030)) 
           
    else:
        await ctx.send("그런 레이스는 없어. 입력을 잘못한거 같아.")

@bot.command()
async def 비밀(ctx): 
   minerals = ["망토는 220v에 감전되어 에넬이 된 적이 있다","망토는 적에게 물린적이 있다","망토는 통산 3가출을 했다","망토는 날개뼈가 튀어나온다","망토는 덕질 사진만 천장을 넘게 가지고 있다","진홍균이 가장 좋아했던 애니는 케로로이다","진홍균은 진짜로 G1 경마 실황을 보고 다닌다","진홍균은 역사 대회에 나가 준우승을 차지한 적이 있다","진홍균의 유래는 진짜로 별 의미가 없다","웅이는 4인조에서 미친새끼를 맡고 있다","이름이 웅이가 된 건 그냥 포켓몬을 좋아해서이다", "웅이는 소드때 랭전만 돌려서 마스터볼을 찍은 적 있다", "웅이는 원래 태초마을에 실험용으로 잠시 나갔다 들어오기만 해달라고 했는데 정착한 케이스다", "공육은 4인조중 간잽이를 맡고 있다", "이름이 공육이 된 이유는 그냥 숫자 두개 합쳐서 만든거라고 한다", """공육은 대가리는 좋은데, 이벤트 성적이 안좋기로 유명하다. 태초마을 이벤트 통산 준우승 1회에 불과하다""", "공육은 초등학생 때 숨바꼭질을 하는데 숨으라 했더니 혼자 집으로 가버린 일화가 있다", "연쇄는 원래 태초마을에 콩트용으로 들어온 사람인데 정착했다", "연쇄는 4인조중 손목절단기를 맡고 있다", "연쇄는 나름 운동을 잘한다", "연쇄는 디코를 안쳐봐서 약속 시간에 매일 늦는다", "병운은 사실 웅이 친구라서 4인조에 제일 늦게 들어왔다", "병운이 된 이유는 '운이 워낙 병신같다'고 해서 줄여서 만들었다", "병운은 사실 공육이랑 실제로 만난적이 없다", "병운은 어린 시절 야구를 하곤 했지만, 존나 못해서 그만뒀다", "오리는 원래 체리,호랑이,지렁이로 살았었다", "오리의 닉네임의 의미는 '오리의 자유시간은 한계가 없다'라는 의미다", "오리의 자캐는 오리 후드티를 입고 초능력을 쓴다고 한다", """오리는 태초마을에 가장 먼저 온 개국공신 중 하나다. 하지만 원 계정은 지금 폭파당했다""", "좋은 키무게 밸런스를 가지고 있는 적이지만, 본인은 모른다","적은 망토와 12년 지기 부랄친구다","적은 마음에 안드는 낮선 이는 떨어지려고 하지만, 마음에 안드는 친구는 죽이려고 한다","적은 장난기 넘치는 성격이지만, 본인이 말하길 감정 조절이 안되서 급발진을 많이 한다고 한다","진홍균은 병신이다"]
   weights = [3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,3,1]
   results = random.choices(minerals, weights=weights, k=1) 
   embed = discord.Embed(title = '태초마을 사람들의 비밀 :shushing_face:', description = None, color = 0xFFCC21)
   embed.add_field(name = ' ', value = ','.join(results) + '!', inline = False)
   await ctx.send(embed=embed)

@bot.command()
async def 가챠(ctx):
    minerals = ["어떤 장군의 칼", "윌슨", "마왕의 투구", "강마술사의 마법봉", "호무릴리의 자폭용 폭탄", "발푸르기스의 크크크치킨", "웅이의 사기용 카드", "윈도우의 스톱워치", "아포피스의 긴 나사","오시리스의 수정구슬", "휘몰아치는 바람의 츠바이의 성경책", "공육의 거대한 마법봉", "연쇄의 72억짜리 고-급 밴", "병운의 알루미늄 빠따", "아누비스의 심장통", "망토의 쥬얼주머니(희귀)", "오리의 오리 후드티(희귀)", "적의 GLOCK34(희귀)", "진홍균의 일렉기타(희귀)", "태초마을 시초의 씨앗(전설)", "태초마을 최후의 심판(전설)"]
    weights = [6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,2,2,2,2,1,1]
    results = random.choices(minerals, weights = weights, k=1) 
    embed = discord.Embed(title = ctx.message.author.name + '의 뽑기 결과 :trident:', description = None, color = 0x4B0082)
    embed.add_field(name = ' ', value = ','.join(results) + " 당첨!", inline = False)
    await ctx.send(embed=embed)
     
@bot.command()
async def 뭐해(ctx): 
   await ctx.send("자네 말을 듣고 있네만.")

@bot.command()
async def 공지작성(ctx, *, notice):
    i = ctx.message.author.guild_permissions.administrator
    channel = ctx.guild.get_channel(941233279858778142)  

    if i is True:
        embed = discord.Embed(title="**태초마을 공지사항**", description="\n\n\n{}\n\n".format(notice), color=0x2EFEF7)
        embed.set_footer(text="담당 관리자: {}".format(ctx.author))
        await channel.send("@everyone", embed=embed)
        await ctx.send("```**[ BOT 자동 알림 ]** | 정상적으로 공지가 채널에 작성이 완료됐어 : )\n\n[ 기본 작성 설정 채널 ] : {}\n[ 공지 발신자 ] : {}\n\n[ 내용 ]\n{}```".format(channel, ctx.author, notice))

    if i is False:
        await ctx.send("{}, 넌 관리자가 아닌데.".format(ctx.author.mention))
 
@bot.command()
async def 궁시렁(ctx): 
   minerals = ["하루노히 들어! 명곡이래!", "비트코인을 지금 사야할까?", "제작자가 이상한 기능을 많이 넣어놨어.", "이상의 대표색은 #d4e1e8!", "이 컴퓨터 배경화면은 몇개월째 봇치다..", "항상 오미쿠지 조작있다 뭐다하는데 조작없다고", "그으대 기억이ㅣㅣ 지난 사랑이ㅣㅣ", "내아아안을 파아고드는 가시ㅣ가 되어ㅓ", "제에발 가라고오오 아아주 가라아고오오", "애써도 나를 괴롭히는데에", "사회문화 최고 극혐문제 1티어는 인구부양비다 ㅇㅈ?", "제작자 메이플 본캐는 엔젤릭버스터..", "숨겨진 짱구 명작은 10기다, ㄹㅇ", "제작자 수특은 진짜 로쟈가 붙어있다.", "이퀴녹스 시1발새2끼", "케로로 재밌어", "패왕 시절 한카리아스를 잊을 수가 없구나..", "김유정의 동백꽃 속 동백꽃은 생강나무꽃이네.", "모평균을 95% 값으로 추정하려면 공식에 k=1.96 대입!","디스코드 봇은 파이썬으로 만들 수 있어","이쿠노 딕터스는 워낙 많은 경기에 쉬지 않고 나와서 별명이 철의 여인이라지.", "마거릿 대처의 별명도 철의 여인이였어.", "Hide 노래 참 좋아하는데 말이지..", "태초마을 최초의 TRPG는 2023년 3월 12일이래.", "이게 마지막 궁시렁이야. 25호 궁시렁이지."]   
   weights = [4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4,4]
   results = random.choices(minerals, weights=weights, k=1) 
   embed = discord.Embed(title = '오늘의 쓸데없는 이야기! :woozy_face:', description = None, color = 0xFFCC21)
   embed.add_field(name = ' ', value = '그거 아나? ' + ','.join(results), inline = False)
   await ctx.send(embed=embed)


@bot.command()
async def 홀짝(ctx, face, money):
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    forecast = coin()
    result = ""
    betting = 0
    _color = 0x000000
    
    if userExistance:
        cur_money = getMoney(ctx.author.name, userRow)
        print(f"userRow 데이터: {userRow}") 
        if betting == "올인":
         betting = getMoney(ctx.author.name, userRow)
         if betting <= 0:
            await ctx.send("💸 올인할 돈이 없어!")
            return
        else:
         if int(money) >= 10:
            if cur_money >= int(money):
                if face == "홀" or face == "짝":
                    if forecast == face:
                        result = "성공"
                        _color = 0x00ff56

                        betting = parse_money_ko(money)

                        modifyMoney(ctx.author.name, userRow, betting)
                    else:
                        result = "실패"
                        _color = 0xFF0000

                        loss = int(betting)

                         # 손실 방지권 먼저
                        loss_after_guard = apply_loss_guard(ctx.author.id, loss)

                        # 보험은 방지권이 없을 때만
                        if loss_after_guard == loss:
                         refund = apply_insurance(ctx.author.id, loss)
                         actual_loss = loss - refund
                        else:
                         actual_loss = loss_after_guard
                
                        modifyMoney(ctx.author.name, userRow, -actual_loss)
                        addLoss(ctx.author.name, userRow, actual_loss)

                    embed = discord.Embed(title="홀짝게임 결과", description=result, color=_color)
                    embed.add_field(name="배팅금액", value=format_money_ko(betting) + "태초달러", inline=False)
                    embed.add_field(name="현재 자산", value=format_money_ko(getMoney(ctx.author.name, userRow)) + "태초달러", inline=False)
                    await ctx.send(embed=embed)

                else:
                    await ctx.send("홀 또는 짝을 입력해.")
            else:
                await ctx.send("돈이 없는데?. 현재자산: " + str(cur_money))
         else:
            await ctx.send("10원 이상만 배팅 가능하라고.")
    else:
        await ctx.send("홀짝게임은 회원가입 후 이용 가능해.")

@bot.command()
async def 랭킹(ctx):
    rank = ranking()
    embed = discord.Embed(title = "레벨 랭킹", description = None, color = 0x4A44FF)

    for i in range(0,len(rank)):
        if i%2 == 0:
            name = rank[i]
            lvl = rank[i+1]
            embed.add_field(name = str(int(i/2+1))+"위 "+name, value ="레벨: "+str(lvl), inline=False)

    await ctx.send(embed=embed) 

@bot.command()
async def 회원가입(ctx):
    print("회원가입이 가능한지 확인해볼게...")
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    if userExistance:
        print("DB에서 ", ctx.author.name, "을 찾았어.")
        print("------------------------------\n")
        await ctx.send("이미 가입했는걸?")
    else:
        print("DB에서 ", ctx.author.name, "을 찾을 수 없어.")
        print("")

        Signup(ctx.author.name, ctx.author.id)

        print("회원가입이 완료되었어!.")
        print("------------------------------\n")
        await ctx.send("회원가입이 완료되었어!")

@bot.command()
async def 탈퇴(ctx):
    print("탈퇴가 가능한지 확인해볼게")
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    if userExistance:
        DeleteAccount(userRow)
        print("탈퇴가 완료됐어")
        print("------------------------------\n")

        await ctx.send("탈퇴가 완료됐어")
    else:
        print("DB에서 ", ctx.author.name, "을 찾을 수 없는걸")
        print("------------------------------\n")

        await ctx.send("등록되지 않은 사용자인거 같아.")

@bot.command()
async def 내정보(ctx):
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)

    if not userExistance:
        print("데이터베이스에서 ", ctx.author.name, "을 찾을 수 없어")
        print("------------------------------\n")
        await ctx.send("회원가입 후 니 정보를 확인할 수 있어.")
    else:
        level, exp, money, loss = userInfo(userRow)
        rank = getRank(userRow)
        userNum = checkUserNum()
        expToUP = level*level + 6*level
        boxes = int(exp/expToUP*20)
        print("------------------------------\n")
        embed = discord.Embed(title="유저 정보", description = ctx.author.name, color = 0x62D0F6)
        embed.add_field(name = "레벨", value = level)
        embed.add_field(name = "순위", value = str(rank) + "/" + str(userNum))
        embed.add_field(name = "XP: " + str(exp) + "/" + str(expToUP), value = boxes * ":blue_square:" + (20-boxes) * ":white_large_square:", inline = False)
        embed.add_field(name="보유 자산", value=format_money_ko(money) + "태초달러", inline=False)
        embed.add_field(name="도박으로 날린 돈", value=format_money_ko(loss) + "태초달러", inline=False)

        await ctx.send(embed=embed)

@bot.command()
async def 정보(ctx, user: discord.User):
    userExistance, userRow = checkUser(user.name, user.id)

    if not userExistance:
        print("데이터베이스에서 ", user.name, "을 찾을 수 없어")
        print("------------------------------\n")
        await ctx.send(user.name  + " 은(는) 등록되지 않은 사용자인거 같은데.")
    else:
        level, exp, money, loss = userInfo(userRow)
        rank = getRank(userRow)
        userNum = checkUserNum()
        print("------------------------------\n")
        embed = discord.Embed(title="유저 정보", description = user.name, color = 0x62D0F6)
        embed.add_field(name = "레벨", value = level)
        embed.add_field(name = "경험치", value = str(exp) + "/" + str(level*level + 6*level))
        embed.add_field(name = "순위", value = str(rank) + "/" + str(userNum))
        embed.add_field(name="보유 자산", value=format_money_ko(money) + "태초달러", inline=False)
        embed.add_field(name="도박으로 날린 돈", value=format_money_ko(loss) + "태초달러", inline=False)

        await ctx.send(embed=embed)

@bot.command()
async def 송금(ctx, user: discord.User, money):
    print("송금이 가능한지 확인합니다.")
    senderExistance, senderRow = checkUser(ctx.author.name, ctx.author.id)
    receiverExistance, receiverRow = checkUser(user.name, user.id)

    if not senderExistance:
        await ctx.send("회원가입 후 송금이 가능해.")
        return
    if not receiverExistance:
        await ctx.send(user.name + " 은(는) 등록되지 않은거 같은데?")
        return

    print("송금하려는 돈(원본):", money)

    # 🔥 여기 추가
    try:
        money = parse_money_ko(money)
    except:
        await ctx.send("금액 형식이 이상해. 예: 1만, 5억, 2천만")
        return

    s_money = getMoney(ctx.author.name, senderRow)
    r_money = getMoney(user.name, receiverRow)

    if money <= 0:
        await ctx.send("0원이나 음수는 보낼 수 없어.")
        return

    if s_money < money:
        await ctx.send(
            f"돈이 모자란걸.. 현재 자산: {format_money_ko(s_money)} 태초달러"
        )
        return

    # 송금 실행
    remit(ctx.author.name, senderRow, user.name, receiverRow, money)

    embed = discord.Embed(
        title="송금 완료",
        description=f"송금된 돈: {format_money_ko(money)} 태초달러",
        color=0x77ff00
    )
    embed.add_field(
        name=f"보낸 사람: {ctx.author.name}",
        value=f"현재 자산: {format_money_ko(getMoney(ctx.author.name, senderRow))} 태초달러"
    )
    embed.add_field(name="→", value=":moneybag:")
    embed.add_field(
        name=f"받은 사람: {user.name}",
        value=f"현재 자산: {format_money_ko(getMoney(user.name, receiverRow))} 태초달러"
    )

    await ctx.send(embed=embed)

@bot.command()
async def 채광(ctx):
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    mine_result, money = mine()
    _color = 0x00ff56
    
    if userExistance:
        modifyMoney(ctx.author.name, userRow, int(money)) 
        embed = discord.Embed(title = "채광 결과", description = f"{', '.join(mine_result)} 채광 성공!" , color = _color)
        embed.add_field(
        name="현재 자산",
        value=format_money_ko(getMoney(ctx.author.name, userRow)) + "태초달러",
        inline=False
        )
        await ctx.send(embed=embed)
        
    else:
        await ctx.send("채광은 회원가입 후 이용 가능해.")       

user_tickets = {}

@bot.command()
async def 로또구매(ctx, *numbers):
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    cur_money = getMoney(ctx.author.name, userRow)
    if userExistance:
     if ctx.author.id in user_tickets:  # 이미 로또를 구매한 경우
        await ctx.send(f"🚨 {ctx.author.name}, 이미 로또를 구매했는데? 같은 회차에서는 두번 사지 못해.")
        return  # 함수 종료 (더 이상 진행되지 않음)

     if len(numbers) != 6:
        await ctx.send("로또 번호는 6개를 적어야해. 예: `=로또구매 1 5 10 20 30 45`")
        return
    
     try:
        ticket = set(map(int, numbers))
     except ValueError:
        await ctx.send("숫자만 입력해!")
        return

     if len(ticket) != 6 or any(n < 1 or n > 45 for n in ticket):
        await ctx.send("🚨 1부터 45 사이의 **서로 다른** 6개의 숫자를 입력해야해.")
        return
     if cur_money < 1000 :
        await ctx.send("돈이 모자란걸.")
        return

     else:    
      user_tickets[ctx.author.id] = ticket
      modifyMoney(ctx.author.name, userRow, -1000)
      embed = discord.Embed(title = "구매 완료!", description = None, color = 0x2DB400)
      embed.add_field(name = "구매한 로또 번호", value = sorted(ticket), inline = False)
      embed.add_field(name = "남은 돈", value = f"{getMoney(ctx.author.name, userRow):,}태초달러", inline = True) 
      await ctx.send(embed=embed)

    else:
     await ctx.send("로또는 회원가입 후 이용 가능해.")  
   

@bot.command()  # 관리자 권한이 있어야 실행 가능
async def 로또공개(ctx):
    if not user_tickets:
        await ctx.send("🎟️ 아직 로또를 구매한 사람이 없어!")
        return
    
    winning_numbers = set(random.sample(range(1, 46), 6))  # 랜덤 당첨 번호 생성
    prize_money = {6: 10_000_000_000, 5: 10_000_000, 4: 1_000_000, 3: 50_000, 2: 5_000}  # 당첨금
    prize_table = {
        6: "🏆 **1등 (10억 원)** 🏆",
        5: "🥈 **2등 (1천만 원)**",
        4: "🥉 **3등 (100만 원)**",
        3: "🎁 **4등 (5만 원)**",
        2: "🎫 **5등 (5천 원)**",
        1: "😢 **꽝! 다음 기회에!**",
        0: "😭 **꽝! 다시 도전해!**"
    }
    
    embed = discord.Embed(title="🎊 로또 당첨 결과 🎊", color=discord.Color.gold())
    embed.add_field(name="💰 이번 당첨 번호", value=f"`{sorted(winning_numbers)}`", inline=False)
    
    for user_id, ticket in user_tickets.items():
        matched = len(ticket & winning_numbers)  # 맞춘 개수 계산
        rank = prize_table.get(matched, " **꽝! 다시 도전해**")  # 당첨 등급 설정
        reward = prize_money.get(matched, 0)  # 당첨금 계산 (꽝이면 0원)

        if reward > 0:
            userRow = checkUser(ctx.author.name, ctx.author.id)
            modifyMoney(ctx.author.name, userRow, reward)  # 돈 지급"

        embed.add_field(
            name=f"👤 <@{ctx.author.name}>",
            value=f"🎟️ 번호: `{sorted(ticket)}`\n🎯 맞춘 개수: `{matched}`\n🏅 결과: {rank}\n 당첨금: {format_money_ko(reward)} 태초달러",
            inline=False
        )

    await ctx.send(embed=embed)
    user_tickets.clear()  # 로또 티켓 초기화


    # 6️⃣ 다음 회차를 위해 로또 티켓 초기화
    user_tickets.clear()
    
@bot.command()
async def 자동로또(ctx):
    """유저가 랜덤으로 로또 번호를 구매하는 기능"""
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)

    if not userExistance:
        await ctx.send("🚨 로또는 회원가입 후 이용 가능해.")
        return

    # 이미 로또를 구매한 경우 차단
    if ctx.author.id in user_tickets:
        await ctx.send(f"🚨 {ctx.author.name}, 이미 로또를 구매했어! 같은 회차에서는 한 번만 살 수 있어.")
        return  

    # 유저의 현재 잔액 확인
    cur_money = getMoney(ctx.author.name, userRow)
    if cur_money < 1000:
        await ctx.send("🚨 돈이 모자란걸. 로또 구매에는 1000원이 필요해!")
        return

    # 랜덤한 로또 번호 자동 생성
    ticket = set(random.sample(range(1, 46), 6))  # 1~45 중 랜덤 6개 선택

    # 로또 구매 성공: 돈 차감 & 티켓 등록
    user_tickets[ctx.author.id] = ticket
    modifyMoney(ctx.author.name, userRow, -1500)  # 1000원 차감

    # 구매 완료 메시지
    embed = discord.Embed(title="✅ 자동 로또 구매 완료!", color=0x2DB400)
    embed.add_field(name="🎟️ 자동 선택된 로또 번호", value=f"{', '.join(map(str, sorted(ticket)))}", inline=False)
    embed.add_field(name="💰 남은 돈", value=f"{getMoney(ctx.author.name, userRow):,} 태초달러", inline=True)

    await ctx.send(embed=embed)

@bot.command()
async def 로또당첨금(ctx):
   embed = discord.Embed(title = '로또당첨금 안내', description = None, color = 0xFFCC21)
   embed.add_field(name = ' ', value = '''1등 - 10억 태초달러
   2등 - 1000만 태초달러
   3등 - 100만 태초달러
   4등 - 5만 태초달러
   5등 - 5천 태초달러
   그 이외 없음''', inline = False)
   await ctx.send(embed=embed)

job_prices = {
    "워랜 버핏": 100000,
    "천리안": 500000,
    "억만장자": 1000000,
    "JOKER": 430000,
    "SIX COLORS BOY" : 999999
    }

@bot.command()
async def 직업목록(ctx):
    embed = discord.Embed(title="판매 중인 직업 목록", color=discord.Color.blue())
    for job, price in job_prices.items():
        embed.add_field(name=f"🔹 {job}", value=f"💰 가격: `{format_money_ko(price)} 태초달러`", inline=False)
    await ctx.send(embed=embed)

@bot.command()
async def 직업구매(ctx, *job_name):
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    job_name = " ".join(job_name)
    print(job_name[0])
    role = discord.utils.get(ctx.guild.roles, name=job_name)  # 역할 찾기
    
    if not userExistance :
       await ctx.send("직업구매는 회원가입 후 이용 가능해.")   

    # 1. 직업이 존재하는지 확인
    if job_name not in job_prices:
        await ctx.send(f"🚨 `{job_name}` 직업은 없는걸! `=직업목록`으로 확인해봐.")
        return

    # 2. 역할이 서버에 있는지 확인
    if not role:
        await ctx.send(f"🚨 `{job_name}` 역할이 서버에 없어! 관리자가 안 만든거 같은데?.")
        return

    # 3. 유저가 이미 해당 역할을 가지고 있는지 확인
    if role in ctx.author.roles:
        await ctx.send(f"넌 이미 `{job_name}` 직업을 가지고 있잖아.")
        return

    # 4. 유저가 돈이 충분한지 확인
    job_price = job_prices[job_name]
    user_balance = getMoney(ctx.author.name, userRow)

    if user_balance < job_price:
        await ctx.send(f"잔액이 부족해. (`현재 잔액: {format_money_ko(user_balance)} 태초달러` / 필요 금액: `{format_money_ko(job_price)} 태초달러`)")
        return


    # 5. 돈 차감 및 역할 부여
    modifyMoney(ctx.author.name, userRow, -job_price )  # 돈 차감
    await ctx.author.add_roles(role)  # 역할 부여

    await ctx.send(f"✅ {ctx.author.name}이 `{job_name}` 직업을 구매했어!")

game_count = {}
game_limit = 5

from discord.ext import commands

class ButtonSpamGame(discord.ui.View):
    def __init__(self, user):
        super().__init__(timeout=60)  # 버튼 클릭 제한 시간 (30초)
        self.user = user
        self.click_count = 0  # 버튼 클릭 횟수

    @discord.ui.button(label="목재 옮기기", style=discord.ButtonStyle.primary)
    async def button_click(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user != self.user:
            await interaction.response.send_message("이미 다른 사람이 진행중이야", ephemeral=True)
            return

        self.click_count += 1  # 클릭 수 증가

        # 20번 클릭하면 성공!
        if self.click_count >= 20:
            reward = random.randint(10000, 50000)  # 랜덤 보상
            result_text = f"🎉 축하해! 아르바이트에 성공하여 {format_money_ko(reward)}태초달러를 획득했어!"

            # 유저 잔액 수정
            userExistance, userRow = checkUser(self.user.name, self.user.id)
            if userExistance:
                modifyMoney(self.user.name, userRow, reward)

            # 버튼 비활성화
            for button in self.children:
                button.disabled = True

            await interaction.response.edit_message(content=result_text, view=self)
        else:
            await interaction.response.edit_message(content=f"🔥 목재 {self.click_count}/20번 옮김! 계속 눌러!", view=self)



@bot.command()
async def 목재운반(ctx):
    """버튼을 20번 누르면 돈을 주는 미니게임"""
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    if not userExistance:
        await ctx.send("🚨 일을 하려면 회원가입이 필요해!")
        return
    if not can_play_game(ctx.author.id):
        await ctx.send(f"🚨 {ctx.author.name}, 오늘의 알바 기회를 모두 사용했어! 내일 다시 도전해!")
        return


    view = ButtonSpamGame(ctx.author)
    embed = discord.Embed(title="🎮 목재 옮기기 시작!", description="60초 안에 버튼을 20번 누르면 보상을 받을 수 있어!", color=0x3498db)
    await ctx.send(embed=embed, view=view)



class EmojiQuizGame(discord.ui.View):
    def __init__(self, user):
        super().__init__(timeout=30)  # 버튼 유효 시간 (30초)
        self.user = user
        self.correct_emojis = sorted(random.sample(["🍎", "🍌", "🍇", "🍉", "🥝", "🍓"], 4))  # 랜덤 4개 선택 후 정렬
        self.selected_emojis = set()  # 유저가 선택한 이모지

    async def check_answer(self, interaction: discord.Interaction):
        """정답 확인"""
        await interaction.response.defer()  # ✅ 응답 대기 상태 유지

        # 선택한 이모지를 정렬한 후 비교해야 정확한 판정 가능
        if sorted(self.selected_emojis) == self.correct_emojis:
            reward = random.randint(5000, 10000)  # 랜덤 보상
            result_text = f"🎉 아르바이트 성공! {format_money_ko(reward)}태초달러를 획득했어!"

            # 유저 잔액 수정
            userExistance, userRow = checkUser(self.user.name, self.user.id)
            if userExistance:
                modifyMoney(self.user.name, userRow, reward)

            # 버튼 비활성화
            for button in self.children:
                button.disabled = True

            # ✅ 메시지 수정 방법 변경 (`edit_message()` → `message.edit()`)
            await interaction.message.edit(content=result_text, view=self)

        elif len(self.selected_emojis) >= len(self.correct_emojis):
            self.selected_emojis.clear()  # 입력 초기화 (틀리면 다시 도전 가능)
            await interaction.message.edit(content="❌ 틀렸어! 다시 도전해!", view=self)

    async def process_click(self, interaction: discord.Interaction, emoji: str):
        """버튼 클릭 처리 (중복 클릭 방지 & 정답 체크)"""
        if interaction.user != self.user:
            await interaction.response.send_message("🚨 너의 아르바이트가 아니야!", ephemeral=True)
            return

        if emoji in self.selected_emojis:
            await interaction.response.send_message("⚠️ 이미 선택한 과일이야!", ephemeral=True)
            return

        self.selected_emojis.add(emoji)
        await self.check_answer(interaction)

    # 🍎 사과 버튼
    @discord.ui.button(label="🍎", style=discord.ButtonStyle.primary)
    async def apple(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.process_click(interaction, "🍎")

    # 🍌 바나나 버튼
    @discord.ui.button(label="🍌", style=discord.ButtonStyle.primary)
    async def banana(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.process_click(interaction, "🍌")

    # 🍇 포도 버튼
    @discord.ui.button(label="🍇", style=discord.ButtonStyle.primary)
    async def grape(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.process_click(interaction, "🍇")

    # 🍉 수박 버튼
    @discord.ui.button(label="🍉", style=discord.ButtonStyle.primary)
    async def watermelon(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.process_click(interaction, "🍉")

    # 🥝 키위 버튼
    @discord.ui.button(label="🥝", style=discord.ButtonStyle.primary)
    async def kiwi(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.process_click(interaction, "🥝")

    # 🍓 딸기 버튼
    @discord.ui.button(label="🍓", style=discord.ButtonStyle.primary)
    async def strawberry(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.process_click(interaction, "🍓")

@bot.command()
async def 과일포장(ctx):
    """순서와 관계없이 정해진 이모지를 모두 클릭하면 승리하는 게임 (정답 판정 수정)"""
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    if not userExistance:
        await ctx.send("🚨 일을 하려면 회원가입이 필요해!")
        return
        
    if not can_play_game(ctx.author.id):
        await ctx.send(f"🚨 {ctx.author.name}, 오늘의 아르바이트 기회를 모두 사용했어! 내일 다시 도전해!")
        return

    view = EmojiQuizGame(ctx.author)
    embed = discord.Embed(title="🎮 과일 포장!", description="아래 버튼 중 정답 과일을 모두 클릭해!", color=0xf1c40f)
    embed.add_field(name="✅ 과일 포장 목록", value=f"`{', '.join(view.correct_emojis)}` (진홍균씨 배달)", inline=False)
    await ctx.send(embed=embed, view=view)


@bot.command()
async def 단승마권(ctx, *, args: str):
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    if not userExistance:
        await ctx.send("🚨 마권을 사려면 회원가입이 필요해!")
        return

    parts = args.split()
    if len(parts) < 2:
        await ctx.send("🚨 사용법: =단승마권 <금액|올인> <말 이름>")
        return

    HORSE_ODDS = {
        "딥 임팩트": 17,
        "심볼리 루돌프": 19,
        "나리타 브라이언": 22,
        "미스터 시비": 34,
        "오르페브르": 23,
        "젠틸돈나": 27,
        "아몬드 아이": 28,
        "콘트레일": 43,
        "이퀴녹스": 26,
        "티엠 오페라 오": 30,
        "메지로 맥퀸": 38,
        "골드 쉽": 67,
        "토카이 테이오": 50,
        "스테이 골드": 300,
        "하루 우라라": 5000
    }

    betting_text = None
    horse = None

    # 🐎 말 이름 뒤에서부터 탐색
    for i in range(1, len(parts)):
        candidate = " ".join(parts[i:])
        if candidate in HORSE_ODDS:
            betting_text = " ".join(parts[:i])
            horse = candidate
            break

    if not horse:
        await ctx.send("🚨 없는 말이야!")
        return

    # 💰 베팅 금액 처리
    if betting_text == "올인":
        betting = getMoney(ctx.author.name, userRow)
        if betting <= 0:
            await ctx.send("💸 올인할 돈이 없어!")
            return
    else:
        try:
            betting = parse_money_ko(betting_text)
        except:
            await ctx.send("🚨 금액 형식이 이상해. 예: 1만, 1억 7000만, 올인")
            return

        if betting <= 0:
            await ctx.send("🚨 베팅 금액이 이상해")
            return

        if getMoney(ctx.author.name, userRow) < betting:
            await ctx.send(
                f"🚨 잔액 부족! 현재 자산: {format_money_ko(getMoney(ctx.author.name, userRow))} 태초달러"
            )
            return

    # 🏇 레이스 결과
    keiba_result = onlyonekeiba(HORSE_ODDS)
    odds = HORSE_ODDS[horse]

    if horse == keiba_result:
        payout = betting * odds // 10
        modifyMoney(ctx.author.name, userRow, payout)

        embed = discord.Embed(
            title="레이스 결과🏇",
            description=f"{keiba_result} 승리!",
            color=0x3498db
        )
        embed.add_field(
            name="🎉 적중!",
            value=f"{format_money_ko(betting)} → {format_money_ko(payout)} 태초달러",
            inline=False
        )
        await ctx.send(embed=embed)

    else:
        loss = betting

        loss_after_guard = apply_loss_guard(ctx.author.id, loss)
        if loss_after_guard == loss:
            refund = apply_insurance(ctx.author.id, loss)
            actual_loss = loss - refund
        else:
            actual_loss = loss_after_guard

        modifyMoney(ctx.author.name, userRow, -actual_loss)
        addLoss(ctx.author.name, userRow, actual_loss)

        embed = discord.Embed(
            title="레이스 결과🏇",
            description=f"{keiba_result} 승리!",
            color=0xff0000
        )
        embed.add_field(
            name="❌ 실패",
            value=f"{format_money_ko(actual_loss)} 태초달러를 날렸다..",
            inline=False
        )
        await ctx.send(embed=embed)


def parse_bokseung_args(args: str, HORSE_ODDS: dict):
    tokens = args.split()

    if len(tokens) < 3:
        raise ValueError("인자 부족")

    betting_text = tokens[0]
    rest = args[len(betting_text):].strip()

    horses = list(HORSE_ODDS.keys())

    first_pick = None
    second_pick = None

    for h1 in horses:
        if rest.startswith(h1):
            remaining = rest[len(h1):].strip()
            for h2 in horses:
                if remaining == h2:
                    first_pick = h1
                    second_pick = h2
                    break
        if first_pick:
            break

    if not first_pick or not second_pick:
        raise ValueError("말 파싱 실패")

    return betting_text, first_pick, second_pick


@bot.command()
async def 복승마권(ctx, *, args: str):
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    if not userExistance:
        await ctx.send("🚨 회원가입이 필요해!")
        return

    HORSE_ODDS = {
        "딥 임팩트": 17,
        "심볼리 루돌프": 19,
        "나리타 브라이언": 22,
        "미스터 시비": 34,
        "오르페브르": 23,
        "젠틸돈나": 27,
        "아몬드 아이": 28,
        "콘트레일": 43,
        "이퀴녹스": 26,
        "티엠 오페라 오": 30,
        "메지로 맥퀸": 38,
        "골드 쉽": 67,
        "토카이 테이오": 50,
        "스테이 골드": 300,
        "하루 우라라": 5000
    }

    # 🔹 파싱
    try:
        betting_text, first_pick, second_pick = parse_bokseung_args(args, HORSE_ODDS)
    except:
        await ctx.send("🚨 사용법: =복승마권 <금액|올인> <말1> <말2>")
        return

    # 🔹 올인 처리
    if betting_text == "올인":
        betting = getMoney(ctx.author.name, userRow)
        if betting <= 0:
            await ctx.send("💸 올인할 돈이 없어!")
            return
    else:
        try:
            betting = parse_money_ko(betting_text)
        except:
            await ctx.send("🚨 금액 형식 오류 (예: 7만, 1억, 올인)")
            return

    if betting <= 0:
        await ctx.send("🚨 베팅 금액이 이상해")
        return

    if getMoney(ctx.author.name, userRow) < betting:
        await ctx.send("🚨 잔액이 부족해!")
        return

    if first_pick == second_pick:
        await ctx.send("🚨 같은 말 두 번은 안 돼!")
        return

    # 🎲 레이스
    first, second = twokeiba(HORSE_ODDS)

    if {first_pick, second_pick} == {first, second}:
        avg_odds = (HORSE_ODDS[first_pick] // 10) * (HORSE_ODDS[second_pick] // 10)
        odds = avg_odds * 12 // 10
        payout = betting * odds

        modifyMoney(ctx.author.name, userRow, payout)

        result_text = (
            f"🎉 적중!\n"
            f"{format_money_ko(betting)} → {format_money_ko(payout)} 태초달러"
        )
        color = 0x2ecc71
    else:
        loss = betting
        loss_after_guard = apply_loss_guard(ctx.author.id, loss)

        if loss_after_guard == loss:
            refund = apply_insurance(ctx.author.id, loss)
            actual_loss = loss - refund
        else:
            actual_loss = loss_after_guard

        modifyMoney(ctx.author.name, userRow, -actual_loss)
        addLoss(ctx.author.name, userRow, actual_loss)

        result_text = (
            f"❌ 실패!\n"
            f"{format_money_ko(actual_loss)} 태초달러 손실"
        )
        color = 0xe74c3c

    embed = discord.Embed(
        title="🏇 복승마권 결과",
        description=(
            f"1착: **{first}**\n"
            f"2착: **{second}**\n\n"
            f"{result_text}"
        ),
        color=color
    )
    embed.add_field(
        name="현재 자산",
        value=f"{format_money_ko(getMoney(ctx.author.name, userRow))} 태초달러",
        inline=False
    )

    await ctx.send(embed=embed)




def parse_yeonseung_args(args, HORSE_ODDS):
    parts = args.split()

    if len(parts) < 2:
        raise ValueError("인자 부족")

    horse_names = list(HORSE_ODDS.keys())

    horse = None
    betting_text = None

    # 🔁 뒤에서부터 말 이름 찾기
    for i in range(len(parts)):
        candidate = " ".join(parts[i:])
        if candidate in horse_names:
            horse = candidate
            betting_text = " ".join(parts[:i])
            break

    if not horse:
        raise ValueError("없는 말")

    betting = parse_money_ko(betting_text)

    return horse, betting

@bot.command()
async def 연승마권(ctx, *, args: str):
    userExist, userRow = checkUser(ctx.author.name, ctx.author.id)
    if not userExist:
        await ctx.send("🚨 회원가입이 필요해!")
        return

    HORSE_ODDS = {
        "딥 임팩트": 17,
        "심볼리 루돌프": 19,
        "나리타 브라이언": 22,
        "미스터 시비": 34,
        "오르페브르": 23,
        "젠틸돈나": 27,
        "아몬드 아이": 28,
        "콘트레일": 43,
        "이퀴녹스": 26,
        "티엠 오페라 오": 30,
        "메지로 맥퀸": 38,
        "골드 쉽": 67,
        "토카이 테이오": 50,
        "스테이 골드": 300,
        "하루 우라라": 5000
    }

    parts = args.split()

    betting_text = None
    pick = None

    # 뒤에서부터 말 이름 찾기
    for i in range(1, len(parts)):
        candidate = " ".join(parts[i:])
        if candidate in HORSE_ODDS:
            betting_text = "".join(parts[:i])
            pick = candidate
            break

    if not pick:
        await ctx.send("🚨 없는 말이야!")
        return

    # 💰 베팅 금액
    if betting_text == "올인":
        betting = getMoney(ctx.author.name, userRow)
        if betting <= 0:
            await ctx.send("💸 올인할 돈이 없어!")
            return
    else:
        try:
            betting = parse_money_ko(betting_text)
        except:
            await ctx.send("🚨 금액 형식이 이상해. 예: 1만, 1억, 올인")
            return

    if betting <= 0:
        await ctx.send("🚨 베팅 금액이 이상해")
        return

    if getMoney(ctx.author.name, userRow) < betting:
        await ctx.send("🚨 잔액이 부족해!")
        return

    # 🏇 레이스 결과 (1, 2착)
    first, second = twokeiba(HORSE_ODDS)

    if pick == first or pick == second:
        odds_x10 = max(11, HORSE_ODDS[pick] * 65 // 100)
        payout = betting * odds_x10 // 10

        modifyMoney(ctx.author.name, userRow, payout)
        result_text = f"🎉 적중!\n{format_money_ko(betting)} → {format_money_ko(payout)} 태초달러"
        color = 0x2ecc71
    else:
        loss = betting

        loss_after_guard = apply_loss_guard(ctx.author.id, loss)
        if loss_after_guard == loss:
            refund = apply_insurance(ctx.author.id, loss)
            actual_loss = loss - refund
        else:
            actual_loss = loss_after_guard

        modifyMoney(ctx.author.name, userRow, -actual_loss)
        addLoss(ctx.author.name, userRow, actual_loss)

        result_text = f"❌ 실패!\n{format_money_ko(actual_loss)} 태초달러를 날렸어..."
        color = 0xe74c3c

    embed = discord.Embed(
        title="🏇 연승마권 결과",
        description=(
            f"1착: **{first}**\n"
            f"2착: **{second}**\n\n"
            f"선택한 말: **{pick}**\n\n"
            f"{result_text}"
        ),
        color=color
    )
    embed.add_field(
        name="현재 자산",
        value=f"{format_money_ko(getMoney(ctx.author.name, userRow))} 태초달러",
        inline=False
    )

    await ctx.send(embed=embed)


@bot.command()
async def 출주마(ctx):
 embed = discord.Embed(title="출주마 안내", description=None, color=0xc9eedc)
 embed.add_field(name= "딥 임팩트", value= """일본 근대 경마의 정점. '영웅'으로 불리는 무패의 삼관마.
                 단승배당 1.7배""", inline=False)
 embed.add_field(name= "심볼리 루돌프", value= """안정적인 주행으로 다른 말들을 압도하는 '황제'라 불린 무패의 삼관마.
                 단승배당 1.9배""", inline=False)
 embed.add_field(name= "나리타 브라이언", value= """다른 말들 조차 압도하는 강력한 힘을 가진 '괴물'이라 불린 삼관마.
                 단승배당 2.2배""", inline=False)
 embed.add_field(name= "오르페브르", value= """황금의 갈기를 휘날리며 다른 말들을 압도했던 삼관마.
                 단승배당 2.3배""", inline=False)
 embed.add_field(name= "이퀴녹스", value= """어느 곳에서든 완벽한 주행을 선보이며 '천재소년'이라 불렸던 말.
                 단승배당 2.6배""", inline=False)
 embed.add_field(name= "젠틸돈나", value= """'귀부인'이라 불리며, G1 7승을 달성한 암말 삼관마.
                 단승배당 2.7배""", inline=False)
 embed.add_field(name= "아몬드 아이", value= """일본 암말 최강이라 불리며, G1 9승을 올린 암말 삼관마. 
                 단승배당 2.8배""", inline=False)
 embed.add_field(name= "티엠 오페라 오", value= """2000년 고마 G1을 모두 제패한 G1 7승을 달성한 최고의 명마.
                 단승배당 3.0배""", inline=False)
 embed.add_field(name= "미스터 시비", value= """롱 스퍼트를 장점으로, 단숨에 뒤에서 쫒아오는 위대한 삼관마.
                 단승배당 3.4배""", inline=False)
 embed.add_field(name= "메지로 맥퀸", value= """엄청난 안정성을 보였던 역사상 최강의 스테이어.
                 단승배당 3.8배""", inline=False)
 embed.add_field(name= "콘트레일", value= """아비 딥 임팩트에 이은 부자 삼관을 달성한 명마.
                 단승배당 4.3배""", inline=False)
 embed.add_field(name= "토카이 테이오", value= """아비 심볼리 루돌프의 피를 이은 "제왕"이라 불린 명마. 
                 단승배당 5.0배""", inline=False)
 embed.add_field(name= "골드 쉽", value= """엄청난 마이페이스 말이지만, 그 힘은 진짜?
                 단승배당 6.7배""", inline=False)
 embed.add_field(name= "스테이 골드", value= """사랑하지 않고는 배길 수 없는, 통산 50경기를 뛴 베테랑 of 베테랑.
                 단승배당 30배""", inline=False)
 embed.add_field(name= "하루 우라라", value= """고치의 아이돌, 하지만 최약체.
                 단승배당 500배""", inline=False)
 await ctx.send(embed=embed)


SYMBOLS = {
    "🍒": 40,
    "🍋": 30,
    "🍉": 15,
    "🔔": 10,
    "⭐": 4,
    "💎": 1
}

PAIR_PAYOUT = {
    "💎": 300,   # 다이아 2개 → 50배
    "⭐": 50,   # 별 2개 → 15배
    "🔔": 50,    # 종 2개 → 8배
    "🍉": 11,
    "🍋": 11,
    "🍒": 11
}

def spin_slot():
    pool = []
    for symbol, weight in SYMBOLS.items():
        pool.extend([symbol] * weight)
    return random.choices(pool, k=3)

@bot.command()
async def 파칭코(ctx, betting):
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    if not userExistance:
        await ctx.send("🚨 회원가입이 필요해!")
        return
    
    if betting == "올인":
        betting = getMoney(ctx.author.name, userRow)
        if betting <= 0:
            await ctx.send("💸 올인할 돈이 없어!")
            return
    else:
     try:
        betting = parse_money_ko(betting)   # ⭐ 여기 핵심
     except:
        await ctx.send("🚨 베팅 금액 형식이 이상해 (예: 10000, 1만, 5억)")
        return

     if betting <= 0:
        await ctx.send("🚨 베팅 금액이 이상해")
        return

     if getMoney(ctx.author.name, userRow) < betting:
        await ctx.send("🚨 잔액이 부족해!")
        return

    # 🎰 슬롯 회전
    a, b, c = spin_slot()

    payout = 0
# 🎯 3개 일치
    if a == b == c:
      if a == "💎":
        payout = betting * 999
      elif a in ("🔔", "⭐"):
        payout = betting * 30
      else:
        payout = betting * 10

# 🎯 2개 일치
    elif a == b or b == c or a == c:
     if a == b or a == c:
        symbol = a
     else:
        symbol = b

     multiplier = PAIR_PAYOUT.get(symbol, 0)
     payout = betting * multiplier // 10

    if payout > 0:
        modifyMoney(ctx.author.name, userRow, payout)
        modifyMoney(ctx.author.name, userRow, -betting)
        result_text = (
            f"🎉 당첨!\n"
            f"{format_money_ko(betting)} 태초달러 → {format_money_ko(payout)} 태초달러"
        )
    else:
        loss = int(betting)

         # 손실 방지권 먼저
        loss_after_guard = apply_loss_guard(ctx.author.id, loss)

         # 보험은 방지권이 없을 때만
        if loss_after_guard == loss:
         refund = apply_insurance(ctx.author.id, loss)
         actual_loss = loss - refund
        else:
         actual_loss = loss_after_guard
         
        modifyMoney(ctx.author.name, userRow, -actual_loss)
        addLoss(ctx.author.name, userRow, actual_loss)
        result_text = f"❌ 꽝! {format_money_ko(actual_loss)} 태초달러 잃음"

    embed = discord.Embed(
        title="🎰 파칭코",
        description=f"| {a} | {b} | {c} |\n\n{result_text}",
        color=0xf1c40f
    )
    embed.add_field(
        name="현재 자산",
        value=f"{format_money_ko(getMoney(ctx.author.name, userRow))} 태초달러",
        inline=False
    )

    await ctx.send(embed=embed)

@bot.command()
async def 파칭코배당(ctx):
 embed = discord.Embed(title="배당 안내", description=None, color=0xc9eedc)
 embed.add_field(name= "💎", value= """x3 : 999배, x2 : 30배""", inline=False)
 embed.add_field(name= "🔔,⭐", value= """x3 : 30배, x2 : 5배""", inline=False)
 embed.add_field(name= "🍒,🍋,🍉", value= """x3 : 10배, x2 : 1.1배""", inline=False)
 embed.add_field(name= "일치 없음", value= """국물도 없음""", inline=False)
 await ctx.send(embed=embed)

@bot.command()
async def 음반정렬안내(ctx):
 embed = discord.Embed(title="음반 순서", description=None, color=0xc9eedc)
 embed.add_field(name= "Purple haze - The Jimi Hendrix Experience", value= "1967년 발매", inline=False)
 embed.add_field(name= "Hey Jude - The Beatles", value= "1968년 발매", inline=False)
 embed.add_field(name= "Bohemian Rhapsody - Queen", value= "1975년 발매", inline=False)
 embed.add_field(name= "God Save the Queen - Sex Pistols", value= "1977년 발매", inline=False)
 embed.add_field(name= "Thriller - Michael Jackson", value= "1982년 발매", inline=False)
 embed.add_field(name= "Welcome to the Jungle - Guns N' Roses", value= "1987년 발매", inline=False)
 embed.add_field(name= "Endless Rain - X japan", value= "1989년 발매", inline=False)
 embed.add_field(name= "Painkiller - Judas Priest", value= "1990년 발매", inline=False)
 embed.add_field(name= "Nevermind - Nirvana", value= "1991년 발매", inline=False)
 embed.add_field(name= "EYES LOVE YOU - hide", value= "1993년 발매", inline=False)
 embed.add_field(name= "Tomorrow Never Knows - Mr'children", value= "1994년 발매", inline=False)
 embed.add_field(name= "Love PHANTOM - B'z", value= "1995년 발매", inline=False)
 embed.add_field(name= "몽키매직 - 신바람 이박사", value= "1996년 발매", inline=False)
 embed.add_field(name= "HOWEVER - GLAY", value= "1997년 발매", inline=False)
 embed.add_field(name= "Neo universe - L'Arc~en~Ciel", value= "2000년 발매", inline=False)
 embed.add_field(name= "天体観測 - BUMP OF CHICKEN", value= "2001년 발매", inline=False)
 embed.add_field(name= "RPG - SEKAI NO OWARI", value= "2013년 발매", inline=False)
 embed.add_field(name= "ヒロイン - Back Number", value= "2015년 발매", inline=False)
 embed.add_field(name= "Pretender - Official髭男dism", value= "2019년 발매", inline=False)
 embed.add_field(name= "Kick Back - Kenshi Yonezu", value= "2022년 발매", inline=False)
 await ctx.send(embed=embed)

user_sort_games = {}

RECORDS = [
    ("Purple haze - The Jimi Hendrix Experience", 1967),
    ("Thriller - Michael Jackson", 1982),
    ("Welcome to the Jungle - Guns N' Roses", 1987),
    ("Nevermind - Nirvana", 1991),
    ("Hey Jude - The Beatles", 1968),
    ("God Save the Queen - Sex Pistols",1977),
    ("Bohemian Rhapsody - Queen",1975),
    ("Endless Rain - X japan",1989),
    ("Love PHANTOM - B'z", 1995),
    ("Tomorrow Never Knows - Mr'children",1994),
    ("Neo universe - L'Arc~en~Ciel", 2000),
    ("EYES LOVE YOU - hide", 1993),
    ("天体観測 - BUMP OF CHICKEN", 2001),
    ("ヒロイン - Back Number", 2015),
    ("RPG - SEKAI NO OWARI", 2013),
    ("Pretender - Official髭男dism",2019),
    ("Kick Back - Kenshi Yonezu", 2022),
    ("HOWEVER - GLAY",1997),
    ("Painkiller - Judas Priest",1990),
    ("몽키매직 - 신바람 이박사",1996)
    
]

def generate_record_problem(pick_count=5):
    # 전체에서 5개 뽑기
    selected = random.sample(RECORDS, pick_count)

    # 셔플
    random.shuffle(selected)

    shuffled = [r[0] for r in selected]
    correct = [r[0] for r in sorted(selected, key=lambda x: x[1])]

    return shuffled, correct

@bot.command()
async def 음반정렬(ctx):
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    if not userExistance:
        await ctx.send("🚨 회원가입이 필요해!")
        return

    shuffled, correct = generate_record_problem()

    user_sort_games[ctx.author.id] = {
        "shuffled": shuffled,
        "correct": correct
    }

    embed = discord.Embed(
        title="💿 음반 정렬 작업",
        description="발매 연도 **오래된 순**으로 정렬해!\n\n" +
        "\n".join([f"{i+1}. {title}" for i, title in enumerate(shuffled)]),
        color=0x3498db
    )
    embed.set_footer(text="예시: =정렬정답 3 1 2 5 4")

    await ctx.send(embed=embed)

@bot.command()
async def 정렬정답(ctx, *args):
    if ctx.author.id not in user_sort_games:
        await ctx.send("🚨 진행 중인 정렬 작업이 없어!")
        return

    game = user_sort_games[ctx.author.id]
    shuffled = game["shuffled"]
    correct = game["correct"]

    if len(args) != len(shuffled):
        await ctx.send("🚨 번호 개수가 맞지 않아!")
        return

    try:
        order = [int(x) - 1 for x in args]
    except ValueError:
        await ctx.send("🚨 숫자로만 입력해!")
        return

    if any(i < 0 or i >= len(shuffled) for i in order):
        await ctx.send("🚨 범위를 벗어난 숫자가 있어!")
        return

    user_result = [shuffled[i] for i in order]

    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)

    if user_result == correct:
        reward = random.randint(35000, 85000)
        modifyMoney(ctx.author.name, userRow, reward)
        embed = discord.Embed(title="아르바이트에 성공했어!", description=None, color=0x7FFF00)
        embed.add_field(name= "성공 보상", value= f"{format_money_ko(reward)}태초달러를 벌었어!", inline=False)
        await ctx.send(embed=embed)
    else:
        embed = discord.Embed(title="정렬 실패....", description=None, color=0xFF0000)
        await ctx.send(embed=embed)

    del user_sort_games[ctx.author.id]


auctions = {}  
auction_counter = 1

@bot.command()
async def 경매시작(ctx, item_name: str, duration_sec: int = 60):
    global auction_counter

    auction_id = auction_counter
    auction_counter += 1

    end_time = time.time() + duration_sec

    auctions[auction_id] = {
        "item": item_name,
        "end_time": end_time,
        "bids": {},                 # user_id: amount
        "channel_id": ctx.channel.id,
        "seller_id": ctx.author.id  # ✅ 출품자
    }

    embed = discord.Embed(
        title="📢 경매 시작!",
        color=0x7FFF00
    )
    embed.add_field(name="경매 ID", value=auction_id, inline=False)
    embed.add_field(name="경매 물품", value=item_name, inline=False)
    embed.add_field(name="제한 시간", value=f"{duration_sec}초", inline=False)

    await ctx.send(embed=embed)

    if not check_auction.is_running():
        check_auction.start()

@bot.command()
async def 입찰(ctx, auction_id: int, amount: str):
    if auction_id not in auctions:
        await ctx.send("🚨 해당 경매가 없어")
        return

    user_id = ctx.author.id
    user_name = ctx.author.name
    auction = auctions[auction_id]

    # 💰 금액 파싱 (1만 / 10000 / 3억5천 전부 가능)
    try:
        amount = parse_money_ko(amount)
    except ValueError:
        await ctx.send("🚨 금액 형식이 이상해 (예: 1만, 10000, 3억5천)")
        return

    if amount <= 0:
        await ctx.send("🚨 입찰 금액은 0보다 커야 해")
        return

    current_bids = auction["bids"]
    max_bid = max(current_bids.values()) if current_bids else 0

    if amount <= max_bid:
        await ctx.send(
            f"🚨 현재 최고가 ({format_money_ko(max_bid)} 태초달러)보다 높아야 해"
        )
        return

    userExist, userRow = checkUser(user_name, user_id)
    if not userExist or getMoney(user_name, userRow) < amount:
        await ctx.send("🚨 돈이 부족해")
        return

    # 🔄 기존 최고 입찰자 환불
    for uid, bid in current_bids.items():
        if bid == max_bid:
            prev_user = bot.get_user(uid)
            if prev_user:
                exist, row = checkUser(prev_user.name, uid)
                if exist:
                    modifyMoney(prev_user.name, row, bid)

    # 💰 돈 잠금
    modifyMoney(user_name, userRow, -amount)
    current_bids[user_id] = amount

    await ctx.send(
        f"✅ 입찰 완료: {ctx.author.mention} → {format_money_ko(amount)} 태초달러"
    )

@tasks.loop(seconds=5)
async def check_auction():
    now = time.time()
    ended = []

    for auction_id, data in auctions.items():
        if now < data["end_time"]:
            continue

        channel = bot.get_channel(data["channel_id"])
        bids = data["bids"]

        if not bids:
            await channel.send(f"📭 경매 종료: **{data['item']}** (입찰 없음)")
            ended.append(auction_id)
            continue

        # 🏆 낙찰자
        winner_id = max(bids, key=bids.get)
        amount = bids[winner_id]
        winner = bot.get_user(winner_id)

        # 💸 출품자에게 돈 지급
        seller_id = data["seller_id"]
        seller = bot.get_user(seller_id)

        if seller:
            sellerExist, sellerRow = checkUser(seller.name, seller.id)
            if sellerExist:
                modifyMoney(seller.name, sellerRow, amount)

        embed = discord.Embed(
            title="🏁 경매 종료!",
            description=(
                f"**{data['item']}**\n\n"
                f"🏆 낙찰자: {winner.mention}\n"
                f"💰 낙찰가: *{format_money_ko(amount)} 태초달러**\n"
                f"📦 출품자: {seller.mention}"
            ),
            color=0xf1c40f
        )

        await channel.send(embed=embed)
        ended.append(auction_id)

    for aid in ended:
        del auctions[aid]


INSURANCE_TIERS = {
    "초급": {"cost": 30000, "rate_num": 5, "rate_den": 100},  # 30%
    "일반": {"cost": 50000, "rate_num": 10, "rate_den": 100},  # 50%
    "고급": {"cost": 80000, "rate_num": 20, "rate_den": 100},  # 70%
}

@bot.command()
async def 보험가입(ctx, tier: str):
    tier = tier.lower()
    if tier not in INSURANCE_TIERS:
        await ctx.send("❌ 보험 등급: 초급 / 일반 / 고급")
        return

    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    cost = INSURANCE_TIERS[tier]["cost"]

    if getMoney(ctx.author.name, userRow) < cost:
        await ctx.send("보험료가 부족해")
        return

    modifyMoney(ctx.author.name, userRow, -cost)

    insurance_users[ctx.author.id] = {
        "tier": tier,
        "expire": time.time() + 86400  # 24시간
    }

    await ctx.send(f"🛡️ {tier.upper()} 보험 가입 완료 (24시간)")


MIN_FIREWORK_AMOUNT = 10_000_000

@bot.command()
async def 폭죽(ctx, amount: str):
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    if not userExistance:
        await ctx.send("🚨 회원가입이 필요해!")
        return

    # 💰 금액 파싱 (혼용 지원)
    try:
        amount = parse_money_ko(amount)
    except ValueError:
        await ctx.send("🚨 금액 형식이 이상해! (예: 1만, 10000, 3억5천)")
        return

    if amount < MIN_FIREWORK_AMOUNT:
        await ctx.send(
            f"이 폭죽은 최소 **{format_money_ko(MIN_FIREWORK_AMOUNT)} 태초달러**부터야."
        )
        return

    current_money = getMoney(ctx.author.name, userRow)
    if current_money < amount:
        await ctx.send("🚨 잔액이 부족해!")
        return

    # 💸 돈 소각
    modifyMoney(ctx.author.name, userRow, -amount)

    def get_firework_title(amount: int):
        if amount >= 1_000_000_000:
            return "🌌 우 주 역 대 급 폭 죽 파 티 🌌", 0x8e44ad
        elif amount >= 500_000_000:
            return "🔥 차 르 봄 바 급 폭 죽 🔥", 0xc0392b
        elif amount >= 100_000_000:
            return "💥 리 틀 보 이 급 폭 죽 💥", 0xe74c3c
        elif amount >= 50_000_000:
            return "🎆 초 대 형 폭 죽 🎆", 0xf39c12
        else:
            return "🎇 대 형 폭 죽 🎇", 0xff3366

    # 🎆 연출
    ANNOUNCE_CHANNEL_ID = 941233279858778142
    channel = ctx.guild.get_channel(ANNOUNCE_CHANNEL_ID)

    title, color = get_firework_title(amount)

    embed = discord.Embed(
        title=title,
        description=(
            f"**{ctx.author.display_name}** 님이\n\n"
            f"💸 **{format_money_ko(amount)} 태초달러**를 태웠습니다.\n\n"
            f"🎆 서버의 하늘에 아름다운 폭죽이 터집니다! 🎆"
        ),
        color=color
    )
    embed.set_footer(text="아무 일도 일어나지 않았습니다.")
    await channel.send(embed=embed)

@bot.command()
async def 보험안내(ctx):
     embed = discord.Embed(title="보험 안내", description=None, color=0xc9eedc)
     embed.add_field(name= "초급 보험", value= "가장 저렴한 보험 형태, 24시간 동안 도박을 해도 5% 보장! 단돈 30000 태초달러.", inline=False)
     embed.add_field(name= "일반 보험", value= "평범한 보험 형태. 24시간 도박을 해도 10% 보장! 단돈 50000 태초달러", inline=False)
     embed.add_field(name= "고급 보험", value= "비싼 보험 형태. 24시간 도박을 해도 20% 보장! 단돈 80000 태초달러", inline=False)
     await ctx.send(embed=embed)


active_quiz = {
    # user_id: {
    #   "answer": str,
    #   "reward": int,
    #   "start_time": float
    # }
}

QUIZZES = {
    "쉬움": [
        {"q": "[사자성어]'하나의 돌로 두 마리 새를 잡는다'는 의미의 사자성어는?", "a": "일석이조"},
        {"q": "[역사] 1592년 일본의 도요토미 히데요시가 조선을 침공한 사건을 뭐라고 하는가?", "a": "임진왜란"},
        {"q": "[예술] '엘리제를 위하여', '운명 교향곡' 등을 작곡한 '악성'이라 불린 작곡가의 이름은?", "a": "베토벤"},
        {"q": "[수학] 5 + 3 x 2는?", "a": "30"},
        {"q": "[영어] 기린은 영어로 무엇이라고 하는가? (소문자로만 작성)", "a": "giraffe"},
        {"q": "[세계] 러시아의 수도는 어디인가?", "a": "모스크바"},
        {"q": "[문화] MBC에서 2005년부터 2018년까지 방송한 예능으로, 유재석, 박명수, 노홍철 등이 출연한 것으로 유명한 예능은?", "a": "무한도전"},
        {"q": "[과학] 원소기호 O는 무엇을 의미하는가?", "a": "산소"},
        {"q": "[지리] 대한민국의 광역시로, 국내 최고의 항구도시 중 하나이며 해운대, 돼지국밥 등이 유명한 곳은?", "a": "부산"},
        {"q": "[종교] 세계에서 두번째로 신도가 많은 종교로, 돼지고기를 먹지 않고 쿠란에 적힌대로 생활할 것을 주장하는 종교는?", "a": "이슬람교"},
    ],
    "보통": [
        {"q": "[사자성어] '같은 병을 앓는 사람이 서로를 가여워함'을 의미하는 사자성어는?", "a": "동병상련"},
        {"q": "[역사] 몽골의 갈라진 부족들을 통일하여, 중국을 정복하고 유럽까지 정복한 군주의 이름은?", "a": "칭기즈 칸"},
        {"q": "[예술] 영국의 밴드로, 'yesterday', 'let it be', 'hey jude'등을 발매하며 세계 음악 역사상 가장 위대한 밴드로 불리는 밴드는?", "a": "비틀즈"},
        {"q": "[세계] 싱가포르의 수도는 어디인가?", "a": "싱가포르"},
        {"q": "[과학] 유전학의 아버지로 불리며, 완두콩 교배 실험으로 유전학을 설명한 것으로 유명한 사람은?", "a": "멘델"},
        {"q": "[지리] 대한민국에서 해가 가장 빨리 뜨는 곳은?", "a": "독도"},
        {"q": "[윤리] '실존은 본질에 앞선다'로 유명한 실존주의를 처음으로 주장한 사람으로 알려졌던 프랑스의 철학자는?", "a": "샤르트르"},
        {"q": "[문학] 한국의 작가로, '소나기', '카인의 후예' 등을 지필한 작가의 이름은?", "a": "황순원"},
        {"q": "[스포츠] 야구에서 타자가 친 공이 담장을 넘은 상황을 뭐라고 하는가?", "a": "홈런"},
        {"q": "[수학] 수학에서, 두쌍의 대변이 서로 평행한 사각형을 무엇이라고 하는가?", "a": "평행사변형"},
    ],

    "어려움": [
        {"q": "[사자성어] '입술이 없으면 이가 시리다'라는 뜻으로, 공생하던 관계 중 하나가 없어지면 다른 하나가 곤란해진다는 의미의 사자성어는?", "a": "순망치한"},
        {"q": "[역사] 일본의 무사 출신의 정치가로, 사쓰마번과 조슈번의 삿초동맹을 이끌어 대정봉환때 큰 공헌을 했다고 평가받는 인물은?", "a": "사카모토 료마"},
        {"q": "[예술] 로큰롤의 왕으로 불리며, 세계에서 가장 많은 앨범을 판매한 세계 최초의 슈퍼스타로 불리는 이 인물은?", "a": "엘비스 프레슬리"},
        {"q": "[세계] 수리남의 수도는 어디인가?", "a": "파라마리보"},
        {"q": "[과학] 세상에 모든건 0차원인 점이 아니라, 1차원인 선으로 이루어져있다는 것을 골자로 하는 물리학 이론은?", "a": "초끈 이론"},
        {"q": "[지리] 대한민국 영토의 최남단 지역으로, 해물 짜장면집이 많은 것으로 유명한 이 곳은?", "a": "마라도"},
        {"q": "[윤리] 일 평생 정의론에 대해 연구하며, 무지의 베일, 정의의 원칙 등을 주장한 것으로 유명한 철학자는?", "a": "롤스"},
        {"q": "[문학] '변신', '성'등을 지필한 작가로, 위대한 체코인 작가 겸 독일문학에서 가장 큰 영향을 준 사람으로 알려진 이 작가는?", "a": "프란츠 카프카"},
        {"q": "[스포츠] 경마의 단위로, 달리는 말의 코끝부터 꼬리 끝까지의 상대적인 거리, 약 2.4m를 의미하는 단위는?", "a": "마신"},
        {"q": "[정치] 의회에서 다수당이 수적 우세를 이용하여 법안을 통과시키는 것을 막기 위해, 소수당이 합법적인 절차 내에서 의사 진행을 방해하는 것을 무엇이라고 하는가?", "a": "필리버스터"}, 
    ],
}

@bot.command()
async def 문제(ctx):
    embed = discord.Embed(
        title="퀴즈 난이도 선택",
        description=(
            "난이도를 골라줘!\n\n"
            "🟢 쉬움 (보상 10,000 태초달러)\n"
            "🟡 보통 (보상 30,000 태초달러)\n"
            "🔴 어려움 (보상 70,000 태초달러)\n\n"
            "**입력:** `=문제선택 쉬움/보통/어려움`"
        ),
        color=0x3498db
    )
    await ctx.send(embed=embed)

@bot.command()
async def 문제선택(ctx, difficulty: str):
    if difficulty not in QUIZZES:
        await ctx.send("🚨 난이도는 쉬움 / 보통 / 어려움 중 하나야!")
        return

    quiz = random.choice(QUIZZES[difficulty])

    reward_map = {
        "쉬움": 10000,
        "보통": 30000,
        "어려움": 70000
    }

    active_quiz[ctx.author.id] = {
        "answer": quiz["a"].lower(),
        "reward": reward_map[difficulty],
        "start_time": time.time()
    }

    embed = discord.Embed(
        title=f"퀴즈 ({difficulty})",
        description=quiz["q"],
        color=0x2ecc71
    )
    embed.set_footer(text="⏱️ 60초 안에 =정답 <답> 을 입력해!")

    await ctx.send(embed=embed)

@bot.command()
async def 정답(ctx, *, user_answer: str):
    if ctx.author.id not in active_quiz:
        await ctx.send("🚨 진행 중인 퀴즈가 없어!")
        return

    quiz = active_quiz[ctx.author.id]
    elapsed = time.time() - quiz["start_time"]

    # ⏱️ 시간 초과
    if elapsed > 60:
        del active_quiz[ctx.author.id]
        await ctx.send("⏰ 시간 초과! 퀴즈 실패야.")
        return

    correct = quiz["answer"]
    reward = quiz["reward"]

    del active_quiz[ctx.author.id]

    if user_answer.lower().strip() == correct:
        userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
        modifyMoney(ctx.author.name, userRow, reward)
        embed = discord.Embed(
        title="정답!",
        description=f"{format_money_ko(reward)}태초달러를 벌었어!",
        color=0x7FFF00)
        await ctx.send(embed=embed)
    else:
        embed = discord.Embed(
        title="오답!",
        description=f"정답은 {correct}! 다음에 다시 도전해!",
        color=0xFF0000)
        await ctx.send(embed=embed)


HORSE_PERSONALITIES = [
    {
        "name": "스페셜 위크",
        "success": 0.85,
        "reward_success": (30000, 35000),
        "reward_fail": (2000, 3000)
    },
    {
        "name": "마테리얼",
        "success": 0.65,
        "reward_success": (35000, 40000),
        "reward_fail": (3000, 3500)
    },
    {
        "name": "드림 저니",
        "success": 0.4,
        "reward_success": (40000, 50000),
        "reward_fail": (3500, 5000)
    },
    {
        "name": "골드 쉽",
        "success": 0.15,
        "reward_success": (50000, 80000),
        "reward_fail": (5000, 7500)
    }
]


@bot.command()
async def 말조교(ctx):
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    if not userExistance:
        await ctx.send("🚨 회원가입이 필요해!")
        return

    horse = random.choice(HORSE_PERSONALITIES)
    roll = random.random()

    if roll <= horse["success"]:
        reward = random.randint(*horse["reward_success"])
        title = "🐎 조교 대성공!"
        color = 0x2ecc71
        result_text = "말을 완벽하게 조교해냈다!"
    else:
        reward = random.randint(*horse["reward_fail"])
        title = "🐎 조교 실패…"
        color = 0xf39c12
        result_text = "말 조교에 실패했다..."

    modifyMoney(ctx.author.name, userRow, reward)

    embed = discord.Embed(
        title=title,
        description=(
            f"조교 대상: **{horse['name']}**\n\n"
            f"{result_text}\n\n"
            f"💰 **+{format_money_ko(reward)} 태초달러**"
        ),
        color=color
    )
    embed.set_footer(text="말 성격은 무작위로 등장해!")
    await ctx.send(embed=embed)

loss_guard_daily_sales = {
    "date": None,
    "count": 0
}

@bot.command()
async def 까방권(ctx):
    user_id = ctx.author.id
    user_name = ctx.author.name

    userExist, userRow = checkUser(user_name, user_id)
    if not userExist:
        await ctx.send("🚨 회원가입이 필요해!")
        return

    today = get_today()

    # 🔄 날짜 바뀌면 초기화
    if loss_guard_daily_sales["date"] != today:
        loss_guard_daily_sales["date"] = today
        loss_guard_daily_sales["count"] = 0

    # 이미 보유 중
    if user_id in loss_guard_users and loss_guard_users[user_id]["date"] == today:
        await ctx.send("🚫 이미 오늘 사용할 까방권을 보유 중이야 (1회용)")
        return

    # 🔥 일일 한정 체크 (진짜 핵심)
    if loss_guard_daily_sales["count"] >= LOSS_GUARD_DAILY_LIMIT:
        await ctx.send("🚫 오늘 판매분 20장은 모두 소진됐어")
        return
    
    if getMoney(user_name, userRow) < LOSS_GUARD_PRICE:
        await ctx.send(
            f"🚨 돈이 부족해! {format_money_ko(LOSS_GUARD_PRICE)} 태초달러가 필요해!"
        )
        return

    # 💰 구매 처리
    modifyMoney(user_name, userRow, -LOSS_GUARD_PRICE)

    loss_guard_users[user_id] = {
        "rate": LOSS_GUARD_RATE,
        "date": today
    }

    # ✅ 여기서 반드시 증가
    loss_guard_daily_sales["count"] += 1

    embed = discord.Embed(
        title="🎫 까방권 구매 완료!",
        description=f"다음 패배 1회 손실 {int(LOSS_GUARD_RATE*100)}% 방지",
        color=0x808080
    )
    embed.add_field(
        name="📦 오늘 남은 수량",
        value=f"{LOSS_GUARD_DAILY_LIMIT - loss_guard_daily_sales['count']} / {LOSS_GUARD_DAILY_LIMIT}",
        inline=False
    )
    embed.add_field(
        name="💰 현재 자산",
        value=format_money_ko(getMoney(user_name, userRow)),
        inline=False
    )

    await ctx.send(embed=embed)



from collections import Counter



def check_yacht_hand(dice):
    c = Counter(dice)
    counts = sorted(c.values(), reverse=True)
    unique = sorted(c.keys())

    # 🎯 요트 (5 of a kind)
    if counts == [5]:
        return "요트"

    # 🎯 포카드
    if counts == [4,1]:
        return "포카드"

    # 🎯 풀하우스
    if counts == [3,2]:
        return "풀하우스"
    
    # 🎯 라지 스트레이트 (5연속)
    if unique == [1,2,3,4,5] or unique == [2,3,4,5,6]:
        return "라지 스트레이트"
    
    # 🎯 스몰 스트레이트 (4연속)
    straights4 = [
        {1,2,3,4},
        {2,3,4,5},
        {3,4,5,6}
    ]
    if any(s.issubset(unique) for s in straights4):
        return "스몰 스트레이트"

    # 🎯 라지 스트레이트 (5연속)
    if unique == [1,2,3,4,5] or unique == [2,3,4,5,6]:
        return "라지 스트레이트"

    # 🎯 트리플
    if counts == [3,1,1]:
        return "트리플"

    # 🎯 투페어
    if counts == [2,2,1]:
        return "투페어"

    # 🎯 원페어
    if counts == [2,1,1,1]:
        return "원페어"

    return "일치 없음"

YACHT_PAYOUT = {
    "요트": 2000,
    "포카드": 400,
    "풀하우스": 250,
    "라지 스트레이트": 170,
    "스몰 스트레이트": 150,
    "트리플": 0,
    "투페어": 0,
    "원페어": 0,
    "일치 없음": 0
}

DICE_EMOJI = {
    1: "1",
    2: "2",
    3: "3",
    4: "4",
    5: "5",
    6: "6"
}

yacht_games = {}

def roll_dice_with_lock(dice, locked):
    new_dice = dice[:]
    for i in range(5):
        if not locked[i]:
            new_dice[i] = random.randint(1, 6)
    return new_dice

def render_dice_big(dice, locked):
    parts = []
    for i, d in enumerate(dice):
        emoji = DICE_EMOJI[d]
        if locked[i]:
            emoji += "🔒"
        parts.append(emoji)
    return "   ".join(parts)

class YachtView(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=60)
        self.user_id = user_id

    async def interaction_check(self, interaction):
        return interaction.user.id == self.user_id

    def game(self):
        return yacht_games.get(self.user_id)

    async def update(self, interaction):
     g = self.game()

     dice_text = render_dice_big(g["dice"], g["locked"])

     embed = discord.Embed(
      title="🎲 요트 도박",
      description=f"**{dice_text}**",
      color=0x3498db
     )

     embed.add_field(
      name="🔁 재굴림 남음",
      value=f"**{g['rerolls']}**",
      inline=False
     )

     embed.set_footer(text="🔒 = 고정됨 | 버튼으로 토글 가능") 
     await interaction.response.edit_message( embed=embed, view=self )

    # 🔒 고정 버튼들
    @discord.ui.button(label="1번 고정", style=discord.ButtonStyle.secondary)
    async def lock1(self, interaction, button):
        g = self.game()
        g["locked"][0] = not g["locked"][0]
        await self.update(interaction)

    @discord.ui.button(label="2번 고정", style=discord.ButtonStyle.secondary)
    async def lock2(self, interaction, button):
        g = self.game()
        g["locked"][1] = not g["locked"][1]
        await self.update(interaction)

    @discord.ui.button(label="3번 고정", style=discord.ButtonStyle.secondary)
    async def lock3(self, interaction, button):
        g = self.game()
        g["locked"][2] = not g["locked"][2]
        await self.update(interaction)

    @discord.ui.button(label="4번 고정", style=discord.ButtonStyle.secondary)
    async def lock4(self, interaction, button):
        g = self.game()
        g["locked"][3] = not g["locked"][3]
        await self.update(interaction)

    @discord.ui.button(label="5번 고정", style=discord.ButtonStyle.secondary)
    async def lock5(self, interaction, button):
        g = self.game()
        g["locked"][4] = not g["locked"][4]
        await self.update(interaction)

    # 🔄 리롤
    @discord.ui.button(label="리롤", style=discord.ButtonStyle.primary)
    async def reroll(self, interaction, button):
        g = self.game()
        if g["rerolls"] <= 0:
            await interaction.response.send_message(
                "재굴림 기회 없음!", ephemeral=True
            )
            return

        g["dice"] = roll_dice_with_lock(g["dice"], g["locked"])
        g["rerolls"] -= 1
        await self.update(interaction)

    @discord.ui.button(label="확정", style=discord.ButtonStyle.success)
    async def confirm(self, interaction, button):
     g = yacht_games.pop(self.user_id, None)
     if not g:
        return

     dice = g["dice"]
     betting = g["betting"]
     dice_text = " ".join(DICE_EMOJI[d] for d in dice)

     hand = check_yacht_hand(dice)
     mul = YACHT_PAYOUT.get(hand, 0)/100

     if mul > 0:
        profit = int(betting * mul)
        modifyMoney(interaction.user.name, g["row"], -betting)
        modifyMoney(interaction.user.name, g["row"], profit)
        result = f"🎉 {hand} 성공!\n" f"{format_money_ko(profit)} 태초달러를 벌었어!"
     else:
        loss = betting

        loss_after_guard = apply_loss_guard(interaction.user.id, loss)

        if loss_after_guard == loss:
            refund = apply_insurance(interaction.user.id, loss)
            actual_loss = loss - refund
        else:
            actual_loss = loss_after_guard

        modifyMoney(interaction.user.name, g["row"], -actual_loss)
        addLoss(interaction.user.name, g["row"], actual_loss)
        result = f"❌ {hand}!\n" f"{format_money_ko(actual_loss)} 태초달러를 잃었어!"

     embed = discord.Embed(
        title="🎲 최종 주사위",
        description=render_dice_big(g["dice"], g["locked"]),
        color=0x3498db
     )

     embed.add_field(
        name="🔁 결과",
        value=f"{result}",
        inline=False
     )

     await interaction.response.edit_message(
        embed=embed,
        view=self
     )


@bot.command()
async def 요트(ctx, betting):
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)
    if not userExistance:
        await ctx.send("회원가입이 필요해!")
        return

    # 🔥 올인 처리
    if betting == "올인":
        betting = getMoney(ctx.author.name, userRow)
        if betting <= 0:
            await ctx.send("💸 올인할 돈이 없어!")
            return
    else:
        try:
            betting = parse_money_ko(betting)
        except:
            await ctx.send("🚨 베팅 금액 형식 오류 (예: 1만, 5억, 올인)")
            return

    if betting <= 0:
        await ctx.send("베팅 오류")
        return

    if getMoney(ctx.author.name, userRow) < betting:
        await ctx.send("잔액 부족")
        return

    yacht_games[ctx.author.id] = {
        "dice": [random.randint(1,6) for _ in range(5)],
        "locked": [False]*5,
        "rerolls": 2,
        "betting": betting,
        "row": userRow
    }

    g = yacht_games[ctx.author.id]
    dice_text = render_dice_big(g["dice"], g["locked"])

    embed = discord.Embed(
        title="🎲 요트 시작!",
        description=(
            f"주사위\n **{dice_text}**\n\n"
            f"🔁 재굴림 남음: 2\n"
            f"💰 베팅: {format_money_ko(betting)} 태초달러"
        ),
        color=0x7FFF00
    )

    await ctx.send(
        embed=embed,
        view=YachtView(ctx.author.id)
    )

@bot.command()
async def 요트배당(ctx):
 embed = discord.Embed(title="배당 안내", description=None, color=0xc9eedc)
 embed.add_field(name= "요트", value= """5개가 모두 같은 수가 나오면 성공, 배당 20배""", inline=False)
 embed.add_field(name= "포카드", value= """4개가 모두 같은 수가 나오면 성공, 배당 4배""", inline=False)
 embed.add_field(name= "풀하우스", value= """3개가 다 같은 카드면서, 남은 두개의 카드의 수도 일치하면 성공, 배당 2.5배""", inline=False)
 embed.add_field(name= "라지 스트레이트", value= """5개의 숫자가 모두 이어지면 성공, 배당 1.7배""", inline=False)
 embed.add_field(name= "스몰 스트레이트", value= """4개의 숫자가 모두 이어지면 성공, 배당 1.5배""", inline=False)
 embed.add_field(name= "트리플", value= """3개의 카드가 모두 같은 수면 성공, 배당 0배""", inline=False)
 embed.add_field(name= "투 페어", value= """2개가 같은 수가 나오고, 남은 3개 중 2개가 또 같은 수가 나오면 성공, 배당 0배""", inline=False)
 embed.add_field(name= "원 페어", value= """한쌍이 같은 수가 나오면 성공, 배당 0배""", inline=False)
 embed.add_field(name= "족보 없음", value= """배당도 없음""", inline=False)
 await ctx.send(embed=embed)

@bot.command()
async def 검강화(ctx):
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)

    if not userExistance:
        await ctx.send("회원가입이 필요해!")
        return

    # 🔨 강화 중 Embed
    embed = discord.Embed(
        title="🔨 강화 진행 중...",
        description="검에 엄청난 기운이 들어가고 있어...",
        color=discord.Color.orange()
    )
    embed.set_footer(text=f"{ctx.author.name}의 강화")

    msg = await ctx.send(embed=embed)

    await asyncio.sleep(1.5)

    # 결과 실행
    result = upgradeSword(ctx.author.name, userRow)

    # 🎉 성공 / 💥 실패 색상 구분
    if "성공" in result:
        color = discord.Color.green()
    elif "파괴" in result:
        color = discord.Color.dark_red()
    else:
        color = discord.Color.red()

    result_embed = discord.Embed(
        title="⚔ 강화 결과",
        description=result,
        color=color
    )
    result_embed.set_footer(text=f"{ctx.author.name}의 강화 결과")

    await msg.edit(embed=result_embed)

@bot.command()
async def 검판매(ctx):
    userExistance, userRow = checkUser(ctx.author.name, ctx.author.id)

    if not userExistance:
        await ctx.send("회원가입이 필요해!")
        return

    result = sellSword(ctx.author.name, userRow)

    embed = discord.Embed(
        title="검 판매",
        description=result,
        color=discord.Color.gold()
    )

    await ctx.send(embed=embed)

@bot.command()
async def reset(ctx):
    resetData()

@bot.command()
async def add(ctx, money):
    user, row = checkUser(ctx.author.name, ctx.author.id)
    addMoney(row, int(money))
    print("money")

@bot.command()
async def exp(ctx, exp):
    user, row = checkUser(ctx.author.name, ctx.author.id)
    addExp(row, int(exp))
    print("exp")

@bot.command()
async def lvl(ctx, lvl):
    user, row = checkUser(ctx.author.name, ctx.author.id)
    adjustlvl(row, int(lvl))
    print("lvl")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    if message.content == "!reset":
        await bot.process_commands(message)
        return
    else:
        userExistance, userRow = checkUser(message.author.name, message.author.id)
        channel = message.channel
        if userExistance:
            levelUp, lvl = levelupCheck(userRow)
            if levelUp:
                print(message.author, "가 레벨업 했어!")
                print("")
            else:
                modifyExp(userRow, 1)
                print("------------------------------\n")

        await bot.process_commands(message)

bot.run('MTE5MTU0NzI3Mjk2NjcyMTU1Ng.GyVsKQ.pk4n29G8qsrtofUQr8x0Yg8aZ1AO3lvPS4oH0E')