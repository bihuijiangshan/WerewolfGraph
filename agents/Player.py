from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_openai import ChatOpenAI
from langchain_core.runnables import ConfigurableField
from langchain_core.output_parsers import PydanticOutputParser
from prompts.PlayerPrompt import PlayerPrompt
from Memory import MemoryClass
from output.Output import PlayerOutput

class Player:
    """
    玩家类，对裁判的指令做出响应
    """
    def __init__(self, name, model=ChatOpenAI(model="gpt-4o-mini")):
        self.name = name
        # 主模型
        self.model = model
        # 工具列表
        self.tools = []
        # 记忆的key
        self.memoryKey = "chat_history"
        # 输出格式
        self.parser = PydanticOutputParser(pydantic_object=PlayerOutput)
        # 提示词结构
        self.prompt = PlayerPrompt(memoryKey=self.memoryKey).promptStructure(parser=self.parser)
        # 初始化记忆
        self.memory = MemoryClass(systemPrompt=self.prompt, memoryKey=self.memoryKey, model=self.model)
        # 创建工具调用agent
        self.agent = create_tool_calling_agent(
            llm=self.model,
            tools=self.tools,
            prompt=self.prompt
        )
        # agent 执行器
        self.agent_chain = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            memory=self.memory.setMemory("player" + str(self.name)),
            verbose=True
        ).configurable_fields(
            # 设置可配置的记忆字段，允许在运行时修改记忆系统
            memory=ConfigurableField(
                id=f"Player_{self.name}_memory",
                name=f"Player_{self.name} Memory",
                description=f"Player_{self.name}的记忆"
            )
        )

    def run_agent(self, input):
        """
        运行agent处理用户输入
        :param input: 用户输入的文本
        :return: 包含AI回复的字典
        """
        # agent链
        # 根据用户ID设置记忆
        res = self.agent_chain.with_config({
            "agent_memory": self.memory.setMemory("player" + str(self.name))
        }).invoke({"input": input})

        return res

