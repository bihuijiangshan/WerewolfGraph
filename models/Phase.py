from enum import Enum

class Phase(Enum):
    """
    游戏各个阶段的枚举类。
    为了节省token，最开始用的4o-mini，不够智能，因此只能手动推进游戏阶段。
    """
    INIT = 0
    NIGHT = 1
    WOLVES_OPEN = 2
    WOLVES_KILL = 3
    WOLVES_CLOSE = 4

    WITCH_OPEN = 5
    WITCH_SAVE = 6
    WITCH_KILL = 7
    WITCH_CLOSE = 8

    SEER_OPEN = 9
    SEER_SEE = 10
    SEER_KNOWN = 11
    SEER_CLOSE = 12

    DAY = 13

    KILL_LAST_WORDS_START = 14
    KILL_LAST_WORDS_END = 15

    SPEAK_START = 16
    SPEAK_END = 17
    VOTE_START = 18
    VOTE_END = 19
    LAST_WORD_START = 20
    LAST_WORD_END = 21

    END = 22