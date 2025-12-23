"""
Agent执行引擎 - 基于LangChain的ReAct Agent实现
"""
from typing import List, Dict, Any, Optional, AsyncIterator
from langchain.agents import AgentExecutor, create_react_agent
from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, AIMessage, SystemMessage
import logging
import json
import asyncio
from datetime import datetime

from app.services.agent_tools import get_all_tools
from app.services.agent_memory import agent_memory
from app.services.llm_service import llm_service
from app.config import settings

logger = logging.getLogger(__name__)


class AgentService:
    """Agent服务 - ReAct模式智能体"""
    
    def __init__(self):
        """初始化Agent服务"""
        self.tools = get_all_tools()
        self.agent_executor = None
        self._init_agent()
    
    def _init_agent(self):
        """初始化Agent执行器"""
        try:
            # 创建LLM实例
            if settings.LLM_PROVIDER == "openai":
                llm = ChatOpenAI(
                    model=settings.OPENAI_MODEL,
                    api_key=settings.OPENAI_API_KEY,
                    base_url=settings.OPENAI_BASE_URL,
                    temperature=0.7
                )
            else:
                # 使用通义千问（通过自定义LLM包装）
                llm = self._create_qwen_llm()
            
            # ReAct提示词模板
            react_prompt = PromptTemplate.from_template("""
你是一个智能文件管理助手，可以帮助用户管理和分析他们的文件。

你有以下工具可以使用：
{tools}

工具名称: {tool_names}

请使用以下格式回答：

Question: 用户的输入问题
Thought: 你应该思考要做什么
Action: 要使用的工具名称，必须是 [{tool_names}] 中的一个
Action Input: 工具的输入参数（JSON格式）
Observation: 工具返回的结果
... (这个 Thought/Action/Action Input/Observation 可以重复N次)
Thought: 我现在知道最终答案了
Final Answer: 对用户问题的最终回答

重要规则：
1. 必须使用工具来获取信息，不要凭空猜测
2. Action Input必须是有效的JSON格式
3. 如果工具返回错误，尝试调整参数或使用其他工具
4. 最终答案要清晰、准确、有帮助

历史对话：
{chat_history}

开始！

Question: {input}
Thought: {agent_scratchpad}
""")
            
            # 创建ReAct Agent
            agent = create_react_agent(
                llm=llm,
                tools=self.tools,
                prompt=react_prompt
            )
            
            # 创建Agent执行器
            self.agent_executor = AgentExecutor(
                agent=agent,
                tools=self.tools,
                verbose=True,
                max_iterations=5,
                max_execution_time=60,
                handle_parsing_errors=True,
                return_intermediate_steps=True
            )
            
            logger.info("✅ Agent执行器初始化成功")
            
        except Exception as e:
            logger.error(f"❌ Agent初始化失败: {e}")
            raise
    
    def _create_qwen_llm(self):
        """创建通义千问LLM包装器"""
        from langchain.llms.base import LLM
        from typing import Optional, List
        
        class QwenLLM(LLM):
            """通义千问LLM包装"""
            
            @property
            def _llm_type(self) -> str:
                return "qwen"
            
            def _call(self, prompt: str, stop: Optional[List[str]] = None) -> str:
                """调用通义千问"""
                try:
                    response = llm_service.generate(prompt)
                    return response
                except Exception as e:
                    logger.error(f"Qwen调用失败: {e}")
                    return f"Error: {str(e)}"
        
        return QwenLLM()
    
    async def chat(self, account_id: int, session_id: str, message: str,
                  stream: bool = False) -> Dict[str, Any]:
        """
        与Agent对话
        
        Args:
            account_id: 用户ID
            session_id: 会话ID
            message: 用户消息
            stream: 是否流式返回
        
        Returns:
            Agent响应结果
        """
        try:
            # 记录用户消息
            agent_memory.add_message(account_id, session_id, "user", message)
            
            # 获取对话历史
            chat_history = agent_memory.get_conversation_context(account_id, session_id)
            
            # 构建输入
            agent_input = {
                "input": message,
                "chat_history": chat_history
            }
            
            # 为所有工具注入account_id上下文
            for tool in self.tools:
                if hasattr(tool, 'func'):
                    # 包装工具函数，自动注入account_id
                    original_func = tool.func
                    tool.func = lambda **kwargs: original_func(account_id=account_id, **kwargs)
            
            # 执行Agent
            if stream:
                return await self._chat_stream(account_id, session_id, agent_input)
            else:
                return await self._chat_sync(account_id, session_id, agent_input)
            
        except Exception as e:
            logger.error(f"❌ Agent对话失败: {e}")
            error_msg = f"抱歉，处理您的请求时出错了: {str(e)}"
            agent_memory.add_message(account_id, session_id, "assistant", error_msg)
            return {
                "success": False,
                "message": error_msg,
                "error": str(e)
            }
    
    async def _chat_sync(self, account_id: int, session_id: str, 
                        agent_input: Dict) -> Dict[str, Any]:
        """同步对话"""
        try:
            # 在线程池中执行Agent（避免阻塞）
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                self.agent_executor.invoke,
                agent_input
            )
            
            # 提取结果
            output = result.get("output", "")
            intermediate_steps = result.get("intermediate_steps", [])
            
            # 记录助手回复
            agent_memory.add_message(account_id, session_id, "assistant", output)
            
            # 记录工具使用
            tools_used = []
            for step in intermediate_steps:
                action, observation = step
                tool_info = {
                    "tool": action.tool,
                    "input": action.tool_input,
                    "output": str(observation)[:200]
                }
                tools_used.append(tool_info)
                
                # 记录到记忆
                agent_memory.record_tool_usage(
                    account_id, session_id,
                    action.tool, action.tool_input, str(observation)
                )
            
            return {
                "success": True,
                "message": output,
                "tools_used": tools_used,
                "session_id": session_id,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"同步对话失败: {e}")
            raise
    
    async def _chat_stream(self, account_id: int, session_id: str,
                          agent_input: Dict) -> AsyncIterator[str]:
        """流式对话（简化实现）"""
        # 注意：LangChain的Agent流式支持有限，这里提供简化版本
        try:
            result = await self._chat_sync(account_id, session_id, agent_input)
            
            # 模拟流式输出
            message = result.get("message", "")
            chunk_size = 20
            
            for i in range(0, len(message), chunk_size):
                chunk = message[i:i + chunk_size]
                yield json.dumps({
                    "type": "content",
                    "content": chunk
                }, ensure_ascii=False) + "\n"
                await asyncio.sleep(0.05)
            
            # 发送完成信号
            yield json.dumps({
                "type": "done",
                "tools_used": result.get("tools_used", [])
            }, ensure_ascii=False) + "\n"
            
        except Exception as e:
            yield json.dumps({
                "type": "error",
                "error": str(e)
            }, ensure_ascii=False) + "\n"
    
    def get_session_history(self, account_id: int, session_id: str,
                           limit: int = 20) -> List[Dict]:
        """获取会话历史"""
        return agent_memory.get_session_messages(account_id, session_id, limit)
    
    def clear_session(self, account_id: int, session_id: str):
        """清除会话"""
        agent_memory.clear_session(account_id, session_id)
    
    def list_sessions(self, account_id: int) -> List[Dict]:
        """列出用户的所有会话"""
        return agent_memory.list_sessions(account_id)
    
    def get_session_summary(self, account_id: int, session_id: str) -> str:
        """获取会话摘要"""
        return agent_memory.get_session_summary(account_id, session_id)
    
    def get_tool_stats(self, account_id: int, session_id: str) -> Dict[str, int]:
        """获取工具使用统计"""
        return agent_memory.get_tool_usage_stats(account_id, session_id)
    
    def get_available_tools(self) -> List[Dict[str, str]]:
        """获取可用工具列表"""
        return [
            {
                "name": tool.name,
                "description": tool.description
            }
            for tool in self.tools
        ]
    
    async def execute_task(self, account_id: int, task: str,
                          context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        执行单个任务（无会话上下文）
        
        Args:
            account_id: 用户ID
            task: 任务描述
            context: 额外上下文信息
        
        Returns:
            执行结果
        """
        try:
            # 创建临时会话
            session_id = f"task_{datetime.now().timestamp()}"
            
            # 构建输入
            agent_input = {
                "input": task,
                "chat_history": ""
            }
            
            # 为所有工具注入account_id上下文
            for tool in self.tools:
                if hasattr(tool, 'func'):
                    original_func = tool.func
                    tool.func = lambda **kwargs: original_func(account_id=account_id, **kwargs)
            
            if context:
                agent_input.update(context)
            
            # 执行
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                self.agent_executor.invoke,
                agent_input
            )
            
            return {
                "success": True,
                "result": result.get("output", ""),
                "steps": len(result.get("intermediate_steps", []))
            }
            
        except Exception as e:
            logger.error(f"任务执行失败: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def batch_execute(self, account_id: int, tasks: List[str]) -> List[Dict]:
        """
        批量执行任务
        
        Args:
            account_id: 用户ID
            tasks: 任务列表
        
        Returns:
            执行结果列表
        """
        results = []
        
        for i, task in enumerate(tasks):
            logger.info(f"执行任务 {i+1}/{len(tasks)}: {task}")
            result = await self.execute_task(account_id, task)
            results.append({
                "task": task,
                "result": result
            })
        
        return results


# 全局Agent服务实例
agent_service = AgentService()