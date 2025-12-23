"""
简化版Agent执行引擎 - 不依赖LangChain
使用ReAct模式但通过简单的提示词工程实现
"""
from typing import List, Dict, Any, Optional
import logging
import json
import asyncio
import re
from datetime import datetime

from app.services.agent_tools import get_all_tools
from app.services.agent_memory import agent_memory
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)


class SimpleAgentService:
    """简化的Agent服务 - ReAct模式"""
    
    def __init__(self):
        """初始化Agent服务"""
        self.tools = get_all_tools()
        self.tool_dict = {tool.name: tool for tool in self.tools}
        self.max_iterations = 5
        logger.info("✅ 简化Agent服务初始化成功")
    
    def _build_tool_descriptions(self) -> str:
        """构建工具描述"""
        descriptions = []
        for tool in self.tools:
            descriptions.append(f"- {tool.name}: {tool.description}")
        return "\n".join(descriptions)
    
    def _build_react_prompt(self, user_message: str, chat_history: str, account_id: int) -> str:
        """构建ReAct提示词"""
        tool_descriptions = self._build_tool_descriptions()
        
        prompt = f"""你是一个智能文件管理助手，可以帮助用户管理和分析他们的文件。

可用工具：
{tool_descriptions}

使用ReAct格式回答：
Thought: 你的思考过程
Action: 工具名称（从上面选择一个）
Action Input: 工具输入的JSON格式参数
Observation: 工具返回的结果
... (重复Thought/Action/Action Input/Observation直到有足够信息)
Thought: 根据Observation的结果进行最终推理
Final Answer: 最终答案

重要规则：
1. 第一次必须使用工具来获取信息，不要猜测或编造Observation
2. Action Input必须是有效的JSON格式，包含account_id={account_id}
3. 看到Observation结果后，立即进行Thought推理，然后给出Final Answer
4. 不要重复调用同一个工具获取相同的信息
5. Observation是真实的工具返回结果，不要再次调用相同工具验证

历史对话：
{chat_history}

用户问题: {user_message}

开始回答："""
        return prompt
    
    def _parse_response(self, response: str) -> Dict[str, Any]:
        """解析LLM响应，提取Action和Action Input"""
        # 查找Action和Action Input
        action_match = re.search(r'Action:\s*(\w+)', response)
        action_input_match = re.search(r'Action Input:\s*(\{[^}]+\})', response)
        final_answer_match = re.search(r'Final Answer:\s*(.+?)(?=\n\n|\Z)', response, re.DOTALL)
        
        result = {
            "thought": "",
            "action": None,
            "action_input": None,
            "final_answer": None,
            "raw_response": response
        }
        
        # 提取Thought
        thought_match = re.search(r'Thought:\s*(.+?)(?=\n(?:Action|Final Answer)|$)', response, re.DOTALL)
        if thought_match:
            result["thought"] = thought_match.group(1).strip()
        
        # 提取Action
        if action_match:
            result["action"] = action_match.group(1).strip()
        
        # 提取Action Input
        if action_input_match:
            try:
                result["action_input"] = json.loads(action_input_match.group(1))
            except json.JSONDecodeError:
                logger.error(f"无法解析Action Input: {action_input_match.group(1)}")
        
        # 提取Final Answer
        if final_answer_match:
            result["final_answer"] = final_answer_match.group(1).strip()
        
        return result
    
    async def chat(self, account_id: int, session_id: str, message: str,
                  stream: bool = False) -> Dict[str, Any]:
        """与Agent对话"""
        try:
            logger.info(f"{'='*60}")
            logger.info(f"🎯 开始Agent对话处理")
            logger.info(f"用户ID: {account_id}, 会话ID: {session_id}")
            logger.info(f"用户消息: {message}")
            logger.info(f"{'='*60}")
            
            # 记录用户消息
            agent_memory.add_message(account_id, session_id, "user", message)
            logger.info("✅ 用户消息已记录到记忆")
            
            # 获取对话历史
            chat_history = agent_memory.get_conversation_context(account_id, session_id)
            logger.info(f"📜 获取到对话历史: {len(chat_history)}字符")
            
            # 迭代执行ReAct循环
            conversation_log = []
            tools_used = []
            
            for iteration in range(self.max_iterations):
                logger.info(f"\n{'='*60}")
                logger.info(f"🔄 Agent迭代 {iteration + 1}/{self.max_iterations}")
                logger.info(f"{'='*60}")
                
                # 构建提示词
                prompt = self._build_react_prompt(message, chat_history, account_id)
                if conversation_log:
                    prompt += "\n\n之前的执行记录：\n" + "\n".join(conversation_log)
                    prompt += "\n\n根据上述Observation结果，请继续推理或给出Final Answer："
                
                logger.info(f"📝 构建的提示词长度: {len(prompt)}字符")
                logger.info(f"提示词预览:\n{prompt[:500]}...")
                
                # 调用LLM
                logger.info("🤖 正在调用LLM生成响应...")
                response = await llm_service.generate(prompt)
                logger.info(f"✅ LLM响应完成，长度: {len(response)}字符")
                logger.info(f"LLM响应:\n{response}")
                
                parsed = self._parse_response(response)
                logger.info(f"📋 解析结果:")
                logger.info(f"  - Thought: {parsed['thought']}")
                logger.info(f"  - Action: {parsed['action']}")
                logger.info(f"  - Action Input: {parsed['action_input']}")
                logger.info(f"  - Final Answer: {parsed['final_answer']}")
                
                # 优先执行工具（修复幻觉问题）
                if parsed["action"] and parsed["action"] in self.tool_dict:
                    tool = self.tool_dict[parsed["action"]]
                    logger.info(f"\n🔧 开始执行工具: {parsed['action']}")
                    logger.info(f"工具描述: {tool.description}")
                    
                    try:
                        # 确保包含account_id
                        if parsed["action_input"]:
                            if "account_id" not in parsed["action_input"]:
                                parsed["action_input"]["account_id"] = account_id
                            
                            logger.info(f"工具输入参数: {json.dumps(parsed['action_input'], ensure_ascii=False, indent=2)}")
                            
                            # 执行工具
                            logger.info("⚙️ 正在执行工具...")
                            observation = tool.run(parsed["action_input"])
                            logger.info(f"✅ 工具执行成功")
                            logger.info(f"工具返回结果:\n{observation[:500]}{'...' if len(observation) > 500 else ''}")
                            
                            # 记录工具使用
                            tools_used.append({
                                "tool": parsed["action"],
                                "input": parsed["action_input"],
                                "output": observation[:200]
                            })
                            
                            agent_memory.record_tool_usage(
                                account_id, session_id,
                                parsed["action"], parsed["action_input"], observation
                            )
                            logger.info("📝 工具使用已记录到记忆")
                            
                            # 添加完整的执行记录到对话日志（包含Thought、Action、Observation）
                            conversation_log.append(f"Thought: {parsed['thought']}")
                            conversation_log.append(f"Action: {parsed['action']}")
                            conversation_log.append(f"Action Input: {json.dumps(parsed['action_input'], ensure_ascii=False)}")
                            conversation_log.append(f"Observation: {observation}")
                            
                            # 工具执行后，继续下一轮迭代（忽略LLM可能幻觉的final_answer）
                            logger.info("🔄 工具执行完毕，进入下一轮迭代让LLM基于真实结果推理...")
                            continue
                            
                        else:
                            logger.warning("⚠️ 工具参数缺失")
                            conversation_log.append("Observation: 工具参数缺失")
                    except Exception as e:
                        error_msg = f"工具执行失败: {str(e)}"
                        logger.error(f"❌ {error_msg}", exc_info=True)
                        conversation_log.append(f"Observation: {error_msg}")
                
                # 如果有Final Answer且没有Action，结束循环
                elif parsed["final_answer"]:
                    logger.info(f"✅ 得到最终答案（无需执行工具）")
                    agent_memory.add_message(account_id, session_id, "assistant", parsed["final_answer"])
                    
                    return {
                        "success": True,
                        "message": parsed["final_answer"],
                        "tools_used": tools_used,
                        "iterations": iteration + 1,
                        "session_id": session_id,
                        "timestamp": datetime.now().isoformat()
                    }
                
                # 既没有Action也没有Final Answer
                else:
                    logger.warning("⚠️ 未识别到有效的Action或Final Answer")
                    # 尝试直接提取答案
                    if "最终" in response or "答案" in response or message in response:
                        logger.info("✅ 检测到最终答案关键词，直接返回响应")
                        # 直接返回响应作为答案
                        agent_memory.add_message(account_id, session_id, "assistant", response)
                        return {
                            "success": True,
                            "message": response,
                            "tools_used": tools_used,
                            "iterations": iteration + 1,
                            "session_id": session_id,
                            "timestamp": datetime.now().isoformat()
                        }
                    
                    logger.warning("未找到最终答案关键词")
                    conversation_log.append("Observation: 未能识别有效的Action")
            
            # 达到最大迭代次数
            logger.warning(f"⚠️ 达到最大迭代次数 {self.max_iterations}")
            logger.info(f"已使用工具: {[t['tool'] for t in tools_used]}")
            fallback_message = "抱歉，我无法在规定步骤内完成任务。请尝试简化您的问题。"
            agent_memory.add_message(account_id, session_id, "assistant", fallback_message)
            
            return {
                "success": False,
                "message": fallback_message,
                "tools_used": tools_used,
                "iterations": self.max_iterations,
                "session_id": session_id,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"{'='*60}")
            logger.error(f"❌ Agent对话失败")
            logger.error(f"错误类型: {type(e).__name__}")
            logger.error(f"错误信息: {str(e)}")
            logger.error(f"{'='*60}", exc_info=True)
            error_msg = f"抱歉，处理您的请求时出错了: {str(e)}"
            agent_memory.add_message(account_id, session_id, "assistant", error_msg)
            return {
                "success": False,
                "message": error_msg,
                "error": str(e)
            }
    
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
        """执行单个任务（无会话上下文）"""
        session_id = f"task_{datetime.now().timestamp()}"
        return await self.chat(account_id, session_id, task, False)


# 全局Agent服务实例
agent_service = SimpleAgentService()