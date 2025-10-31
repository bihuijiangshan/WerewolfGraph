from pydantic import BaseModel, Field
from typing import List
from models.Phase import Phase

class State(BaseModel):
    """
    graph的节点间的状态
    """
    roles: List[str] = Field(description="玩家身份，只有裁判可见")
    round: int = Field(default=0, description="游戏轮次")
    phase: Phase = Field(default=Phase.NIGHT, description="当前游戏阶段")
    alive: List[bool] = Field(default=[True for _ in range(6)], description="存活状态")
    dead: List[int] = Field(default=[], description="死亡玩家")
    players_messages: List[str] = Field(default_factory=list, description="玩家消息")
    judge_message: str = Field(default=None, description="裁判指令")
    to_players: List[int] = Field(default=[i+1 for i in range(6)], description="需要通知的玩家ID")
    logs: List[str] = Field(default_factory=list, description="系统日志或状态变更记录")
