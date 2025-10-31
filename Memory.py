from langchain.memory import ConversationBufferMemory
from langchain_community.chat_message_histories import RedisChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

class MemoryClass:
    """
    记忆
    """
    def __init__(self, systemPrompt, memoryKey: str="chat_history", model: ChatOpenAI = ChatOpenAI(model="gpt-4o-mini")):
        self.memoryKey = memoryKey
        self.memory = []
        self.model = model
        self.systemPrompt = systemPrompt

    def summaryChain(self, store_message):
        """
        对话记录总结的chain
        :param store_message:
        :return:
        """
        try:
            prompt = ChatPromptTemplate.from_messages(
                [
                    ("system", self.systemPrompt + "\n这是一段你和用户的对话记忆，对其进行总结摘要，摘要使用第一人称‘我’，并且提取其中的关键信息，"
                                              "以如下格式返回：\n 总结摘要 | 过去对话关键信息\n例如 用户张三问候我好，我礼貌回复，"),
                    ("human", "{input}")
                ]
            )
            chain = prompt | self.model
            summary = chain.invoke({"input": store_message})
            return summary
        except KeyError as e:
            print("总结出错", e)

    def getMemory(self, session_id: str = "session1"):
        """
        获取聊天记录
        :param session_id:
        :return:
        """
        if session_id is None:
            session_id = "session1"

        try:
            chat_message_history = RedisChatMessageHistory(
                session_id=session_id
            )
            # 对超长的聊天记录进行摘要
            store_message = chat_message_history.messages
            # 更好的方法：判断上下文窗口，如果窗口快满了，则进行摘要
            if len(store_message) > 100:
                str_message = ""
                for message in store_message:
                    str_message += f"{type(message).__name__}: {message.content}"
                summary = self.summaryChain(str_message)
                # 清空原有对话
                chat_message_history.clear()
                # 保存总结
                chat_message_history.add_message(summary)
                return chat_message_history
            else:
                return chat_message_history
        except Exception as e:
            print("获取聊天记录出错", e)
            return None

    def setMemory(self, session_id: str = "session1"):
        if session_id is None:
            session_id = "session1"
        chat_memory = self.getMemory(session_id)
        if chat_memory is None:
            chat_memory = RedisChatMessageHistory(
                session_id=session_id
            )
        self.memory = ConversationBufferMemory(
            memory_key=self.memoryKey,
            output_key="output",
            return_messages=True,
            chat_memory=chat_memory,
        )
        return self.memory

