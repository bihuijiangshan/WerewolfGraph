from pydantic import BaseModel, Field
from typing import List
from models.Phase import Phase

class JudgeOutput(BaseModel):
    """
    裁判的输出格式，应该可以简化
    """
    alive: List[bool] = Field(default=[True for _ in range(6)], description="所有玩家的存活状态")
    dead: List[int] = Field(default=[], description="第一个夜晚死亡或者白天被投票淘汰的玩家列表，每次发表完遗言都重置")
    phase: Phase = Field(description="游戏所处的阶段")
    message: str = Field(description="裁判发出的指令，需要告知全体玩家或者对应的玩家以推进游戏的进行")
    vote: List[int] = Field(default=[], description="投票阶段，场上全体存活的玩家投票结束后，将投票结果整理为整型列表，用来决定投票结果。然后告知所有人投票的结果并让投出来的玩家出局。"
                                                    "以及阵亡的玩家和出现平票情况重新投票不是被投票对象的玩家的票数为-1。"
                                                    "非投票阶段时为默认值")
    event: List[str] = Field(default=[], description="用于记录这一天场上发生的情况，比如狼人刀了Player_x、女巫使用了解药等。")
    status: str = Field(default="", description="发言阶段和阵亡玩家遗言阶段，你需要记录所有玩家的发言并存储为一个字符串，"
                                                "他们全部发言结束后，你需要向所有人复述，你必须如实记录他们各自的发言，不能删改任何内容，"
                                                "记录格式为：Play_1: xxx \n Play_2: xxx \n ... ，没有发言的玩家不需要记录，"
                                                "非发言阶段为默认值")

class PlayerOutput(BaseModel):
    """
    玩家的输出格式
    """
    msg: str

