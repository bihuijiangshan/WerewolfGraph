from models.Phase import Phase

def phase_router(state):
    """
    条件边，根据游戏流程判断下面该前往哪个节点
    :param state:
    :return:
    """
    # 遗言阶段前往遗言节点
    if state.phase in [Phase.KILL_LAST_WORDS_START, Phase.LAST_WORD_START]:
        return "last_word"
    # 狼人阶段前往狼人节点
    elif state.phase in [Phase.WOLVES_OPEN, Phase.WOLVES_KILL, Phase.WOLVES_CLOSE]:
        return "wolves"
    # 发言阶段前往发言节点
    elif state.phase == Phase.SPEAK_START:
        return "speak"
    else:
        return "player"

