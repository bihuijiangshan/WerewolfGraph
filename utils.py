import re
from models.Phase import Phase
from models.State import State

def clean_json_text(text: str) -> str:
    """去除模型输出中的 ```json ``` 包裹，并返回纯 JSON 字符串"""
    if not text:
        return "{}"
    # 匹配 ```json ... ``` 的内容
    match = re.search(r"```json\s*(.*?)\s*```", text, re.S)
    if match:
        return match.group(1)
    # 如果没有包裹，直接返回
    return text.strip()

def next_phase(state: State) -> Phase:
    """
    推进游戏阶段
    :param state:
    :return:
    """
    # 被投票的玩家说完遗言后 或者 没有玩家被投票淘汰 则进入新的夜晚
    if state.phase == Phase.LAST_WORD_END or (state.phase == Phase.VOTE_END and len(state.dead) == 0):
        return Phase.NIGHT
    # 如果是第一天夜晚有玩家死了，他可以发表遗言
    elif state.phase == Phase.DAY:
        return Phase.KILL_LAST_WORDS_START if state.round == 1 and state.dead else Phase.SPEAK_START
    else:
        return Phase(state.phase.value + 1)
