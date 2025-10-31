from langgraph.graph import StateGraph, START, END
from Node import init_game, judge_node, next_players, player_node, wolves_node, speak_node, last_word_node, check_game_over
from Edge import phase_router

def build_graph(State, judge, players, roles, JUDGE_PHASE_PROMPTS, wolves, witch, seer):
    """
    该图的结构如下：
                                    START
                                        ↓
                                    初始化节点
                                        ↓
     -----------------------------> 裁判节点 -> 判断结束节点 -> END
     |                                   ↓           |
     |                               next节点  <------
     |                               /  / \  \
     |                          /     /    \     \
     |                      /        /       \       \
     |                  /           /          \         \
     |              /              /             \           \
     |           /              /                  \            \
     |      玩家节点        狼人节点                发言节点       遗言节点
     |        |           |                       |             |
      ----------------------------------------------------------
    数据流向如下：
    初始化 -> 裁判 -> next -> 狼人 -> 裁判 -> next -> 玩家（女巫） -> 裁判 -> next -> 玩家（预言家）
     -> 裁判 -> next -> 遗言 -> 裁判 -> next -> 发言 -> 裁判 -> next -> 玩家（投票） -> 裁判 -> next -> 遗言 -> 裁判
    :param State:
    :param judge:
    :param players:
    :param roles:
    :param JUDGE_PHASE_PROMPTS:
    :param wolves:
    :param witch:
    :param seer:
    :return:
    """
    workflow = StateGraph(State)

    workflow.add_node("init", lambda s: init_game(s, players, roles))
    workflow.add_node("judge", lambda s: judge_node(s, judge, JUDGE_PHASE_PROMPTS))
    workflow.add_node("next", lambda s: next_players(s, wolves, witch, seer))
    workflow.add_node("player", lambda s: player_node(s, players))
    workflow.add_node("wolves", lambda s: wolves_node(s, players, wolves))
    workflow.add_node("speak", lambda s: speak_node(s, players))
    workflow.add_node("last_word", lambda s: last_word_node(s, players))

    workflow.add_edge(START, "init")
    workflow.add_edge("init", "judge")
    workflow.add_edge("judge", "next")
    workflow.add_conditional_edges("next", phase_router, {
        "wolves": "wolves",
        "speak": "speak",
        "last_word": "last_word",
        "player": "player"
    })

    workflow.add_edge("wolves", "judge")
    workflow.add_edge("speak", "judge")
    workflow.add_edge("last_word", "judge")
    workflow.add_edge("player", "judge")

    workflow.add_conditional_edges("judge", lambda s: check_game_over(s, roles), {
        "END": END,
        "judge": "next"
    })

    return workflow.compile(debug=True)
