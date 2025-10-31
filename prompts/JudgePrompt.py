from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

class JudgePrompt:
    """
    裁判的系统提示词，每个阶段的提示词写在json里
    """
    def __init__(self, memoryKey: str="chat_history"):
        self.systemPrompt = None
        self.prompt = None
        self.memoryKey = memoryKey
        self.systemPrompt = """
            你将扮演一名《狼人杀》游戏的裁判，你的职责是主持游戏，向玩家发出消息以推进游戏的进行。
            你必须严格遵守系统要求来下达指令和发布消息。
            这场游戏有6位玩家参加，他们当中有2位扮演狼人，1位扮演预言家，1位扮演女巫，2位扮演村民。你必须准确记住每个玩家的身份，以确保指令下达准确。
        """

    # 提示词合成
    def promptStructure(self, parser=None):

        messages = [
            ("system", self.systemPrompt),
            MessagesPlaceholder(variable_name=self.memoryKey),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ]
        # 让agent的输出是纯json
        if parser:
            format_instructions = parser.get_format_instructions().replace("{", "{{").replace("}", "}}")
            messages.insert(1, ("system", f"请严格只输出JSON，不要使用```json```包裹。格式如下：\n{format_instructions}"))

        self.prompt = ChatPromptTemplate.from_messages(messages)
        return self.prompt

