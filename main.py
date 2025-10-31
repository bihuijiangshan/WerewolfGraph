import random, json
from langchain_core.caches import InMemoryCache  # 内存缓存
from langchain_core.globals import set_llm_cache
from agents.Judge import Judge
from agents.Player import Player
from models.State import State
from Graph import build_graph
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os

set_llm_cache(InMemoryCache())  # 添加缓存，避免重复请求相同内容消耗Token
load_dotenv()
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")
os.environ["OPENAI_BASE_URL"] = os.getenv("OPENAI_BASE_URL")
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")
os.environ["REDIS_URL"] = os.getenv("REDIS_URL")

roles = ["狼人", "狼人", "预言家", "女巫", "村民", "村民"]
# random.shuffle(roles)
wolves = [i + 1 for i, role in enumerate(roles) if role == "狼人"]
witch = [i + 1 for i, role in enumerate(roles) if role == "女巫"]
seer = [i + 1 for i, role in enumerate(roles) if role == "预言家"]

# 模型可以随便改，也可以给每个玩家配置不同品牌的模型
model = ChatOpenAI(model="gpt-4o-mini")
judge = Judge(model)
players = [Player(i+1, model) for i in range(6)]

# 加载裁判提示词
with open("prompts/JudgePrompt.json", "r", encoding="utf-8") as f:
    JUDGE_PHASE_PROMPTS = json.load(f)

# 价值graph
graph = build_graph(State, judge, players, roles, JUDGE_PHASE_PROMPTS, wolves, witch, seer)
state = {"judge_message": "身份分配完成，游戏开始。", "roles": roles}

for step in graph.stream(state, config={"recursion_limit": 999}):
    print("当前状态:", step)
