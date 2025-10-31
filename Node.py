import json
from models.Phase import Phase
from utils import clean_json_text, next_phase
from models.State import State

def init_game(state: State, players, roles) -> State:
    """
    初始化，告知玩家各自的身份
    :param state:
    :param players:
    :param roles:
    :return:
    """
    state.phase = Phase.INIT
    state.logs.append("游戏开始，身份分配完成，进入第一夜。")
    for i, player in enumerate(players):
        identity_text = f"你是Player_{i+1}，身份是【{roles[i]}】，请保密并回复‘我已确认身份’。"
        # 告知玩家各自的身份
        response = player.run_agent(identity_text)["output"]
        print(f"Player_{i+1}：{response}")
        state.players_messages.append(f"Player_{i+1}:{response}")
    return state


def judge_node(state: State, judge, JUDGE_PHASE_PROMPTS) -> State:
    """
    裁判节点
    :param state:
    :param judge:
    :param JUDGE_PHASE_PROMPTS:
    :return:
    """
    # 下一个阶段
    state.phase = next_phase(state)
    # 根据阶段获取提示词
    phase_name = state.phase.name.lower()
    prompt = JUDGE_PHASE_PROMPTS.get(phase_name, "请根据当前局势推进游戏。")
    # 玩家们的回复
    players_msg_text = "\n".join(state.players_messages) if state.players_messages else "暂无玩家消息。"
    # 给裁判的输入
    input_text = (
        f"【系统提示】{prompt}\n\n"
        f"【当前阶段】{state.phase.name}\n"
        f"【轮次】{state.round}\n"
        f"【存活玩家】{[i+1 for i,a in enumerate(state.alive) if a]}\n"
        f"【死亡玩家】{state.dead}\n"
        f"【玩家发言】{players_msg_text}"
        f"【玩家身份】{state.roles}"
    )
    # 提取纯json
    raw = judge.run_agent(input_text)["output"]
    clean = clean_json_text(raw)

    try:
        result = json.loads(clean)
    except Exception:
        print("裁判输出解析失败：", raw)
        result = {}
    # 更新状态
    state.judge_message = result.get("message", "")
    state.alive = result.get("alive", state.alive)
    state.dead = result.get("dead", state.dead)
    state.logs.append(f"[裁判阶段] {state.phase.name}: {state.judge_message}")
    if state.phase == Phase.DAY:
        state.round += 1
    return state


def next_players(state: State, wolves, witch, seer):
    """
    裁判下达指令结束后，根据当前的阶段，判断下面应该找哪个玩家
    :param state:
    :param wolves:
    :param witch:
    :param seer:
    :return:
    """
    # 夜晚或白天的开始找全体玩家
    if state.phase == Phase.NIGHT or state.phase == Phase.DAY:
        state.to_players = [i+1 for i in range(6)]
    # 狼人阶段
    elif state.phase == Phase.WOLVES_OPEN or state.phase == Phase.WOLVES_KILL or state.phase == Phase.WOLVES_CLOSE:
        state.to_players = wolves
    # 女巫阶段
    elif state.phase == Phase.WITCH_OPEN or state.phase == Phase.WITCH_SAVE or state.phase == Phase.WITCH_KILL or state.phase == Phase.WITCH_CLOSE:
        state.to_players = witch
    # 预言家阶段
    elif state.phase == Phase.SEER_SEE or state.phase == Phase.SEER_KNOWN or state.phase == Phase.SEER_OPEN or state.phase == Phase.SEER_CLOSE:
        state.to_players = seer
    else:
        state.to_players = [i+1 for i in range(6)]

    return state


def player_node(state: State, players) -> State:
    state.players_messages = []

    for pid in state.to_players:
        # 先判断是否存活
        if not state.alive[pid - 1]:
            state.players_messages.append(f"Player_{pid}：已淘汰")
            continue
        # 向各个玩家传递裁判的消息
        response = players[pid - 1].run_agent(state.judge_message)["output"]
        print(f"Player_{pid}：{response}")
        # 记录玩家的回复
        state.players_messages.append(f"Player_{pid}：{response}")
    return state


def wolves_node(state: State, players, wolves) -> State:
    """
    狼人节点，本来的设想是狼人出刀时，他们能相互交流，参考队友的选择出刀，最后达成一致。
    实际没有实现，当选择有分歧时，由裁判选择序号小的目标。
    :param state:
    :param players:
    :param wolves:
    :return:
    """
    state.players_messages = []
    msg = state.judge_message
    if state.phase == Phase.WOLVES_OPEN:
        state.logs.append("狼人睁眼阶段开始。")
        for wid in wolves:
            if not state.alive[wid - 1]:
                state.players_messages.append(f"Player_{wid}：已淘汰")
                continue
            response = players[wid - 1].run_agent(msg)["output"]
            print(f"狼人 Player_{wid}：{response}")
            state.players_messages.append(f"Player_{wid}：{response}")

    elif state.phase == Phase.WOLVES_KILL:
        state.logs.append("狼人选择击杀目标阶段。")
        discussion_log = []
        for wid in wolves:
            if not state.alive[wid - 1]:
                discussion_log.append(f"Player_{wid}：已淘汰")
                continue
            response = players[wid - 1].run_agent(msg)["output"]
            discussion_log.append(f"Player_{wid}：{response}")
            print(f"狼人 Player_{wid} 决策：{response}")

        state.players_messages = discussion_log

    return state


def speak_node(state: State, players) -> State:
    """
    为了能更好地模拟人类游玩的流程，定义了几个特殊的节点
    例如人类发言时，后面的玩家是知道前面玩家发言的内容的，可以做出针对。
    因此发言节点会将前面玩家的发言一同输入到后面的agent中。
    :param state:
    :param players:
    :return:
    """
    state.players_messages = []
    alive_ids = [i + 1 for i, alive in enumerate(state.alive) if alive]

    # 奇偶轮决定发言顺序
    speak_order = alive_ids if state.round % 2 == 1 else list(reversed(alive_ids))
    state.logs.append(f"第 {state.round} 轮发言开始，发言顺序：{speak_order}")

    context = ""
    for pid in speak_order:
        if not state.alive[pid - 1]:
            msg = f"Player_{pid}：已淘汰"
            print(msg)
            state.players_messages.append(msg)
            continue

        prompt = f"现在轮到你发言。请根据前面玩家的发言、场上局势、你的身份等信息发表看法。\n前面玩家发言的内容：{context}"
        response = players[pid - 1].run_agent(prompt)["output"]
        msg = f"Player_{pid}：{response}"
        print(msg)
        state.players_messages.append(msg)
        context += "\n" + msg

    return state


def last_word_node(state: State, players) -> State:
    """
    遗言节点，只有第一晚死亡或者被投票淘汰的玩家才发表遗言
    :param state:
    :param players:
    :return:
    """
    state.players_messages = []
    dead_list = state.dead.copy()

    if not dead_list:
        state.logs.append("没有玩家需要发表遗言。")
        return state

    state.logs.append(f"进入遗言阶段：淘汰玩家为 {dead_list}")

    for pid in dead_list:
        if not state.alive[pid - 1]:
            prompt = state.judge_message
            player = players[pid - 1]
            response = player.run_agent(prompt)["output"]
            state.players_messages.append(f"Player_{pid}：{response}")
            print(f"Player_{pid}（遗言）：{response}")
        else:
            state.players_messages.append(f"Player_{pid}：已淘汰")

    # 遗言结束后清空 dead 列表
    state.dead = []
    return state


def check_game_over(state, roles):
    alive_roles = [roles[i] for i, alive in enumerate(state.alive) if alive]
    if all(r != "狼人" for r in alive_roles):
        print("好人阵营获胜！")
        return "END"
    elif all(r == "狼人" for r in alive_roles):
        print("狼人阵营获胜！")
        return "END"
    return "judge"
