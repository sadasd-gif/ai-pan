"""
LLM服务 - 支持通义千问和OpenAI（优化版）
"""
import json
import logging
import httpx
from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI
import dashscope
from dashscope import Generation
from app.config import settings

logger = logging.getLogger(__name__)


class LLMService:
    """大语言模型服务（优化版）"""
    
    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        
        if self.provider == "qwen":
            # 通义千问
            dashscope.api_key = settings.DASHSCOPE_API_KEY
            self.model = settings.QWEN_MODEL
            logger.info(f"✅ 初始化通义千问: {self.model}")
            
        elif self.provider == "openai":
            # OpenAI - 使用异步客户端（支持代理）
            # 注意：httpx 0.24+ 使用 proxy 参数（单数），不是 proxies
            if settings.LLM_PROXY:
                # 使用LLM专用代理
                logger.info(f"🌐 LLM使用代理: {settings.LLM_PROXY}")
                http_client = httpx.AsyncClient(proxy=settings.LLM_PROXY)
                
                self.client = AsyncOpenAI(
                    api_key=settings.OPENAI_API_KEY,
                    base_url=settings.OPENAI_BASE_URL,
                    http_client=http_client
                )
            else:
                # 不使用代理
                logger.info("🌐 LLM直连，不使用代理")
                self.client = AsyncOpenAI(
                    api_key=settings.OPENAI_API_KEY,
                    base_url=settings.OPENAI_BASE_URL
                )
            
            # 优先使用LLM_MODEL，向后兼容OPENAI_MODEL
            self.model = settings.LLM_MODEL or settings.OPENAI_MODEL
            if not self.model:
                raise ValueError("LLM_MODEL配置未设置")
            logger.info(f"✅ 初始化OpenAI兼容API: {self.model}")
            logger.info(f"📍 API地址: {settings.OPENAI_BASE_URL}")
            logger.info(f"🔑 API Key: {settings.OPENAI_API_KEY[:15]}...")
        
        else:
            raise ValueError(f"不支持的LLM提供商: {self.provider}")
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        top_p: float = 0.9,
        stream: bool = False
    ) -> str:
        """
        通用文本生成方法（异步，优化版）
        
        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词
            temperature: 温度参数 (0-2)，控制随机性
            max_tokens: 最大token数
            top_p: 核采样参数 (0-1)，控制多样性
            stream: 是否流式返回（暂不支持，保留参数兼容性）
            
        Returns:
            生成的文本
        """
        try:
            logger.info(f"{'='*60}")
            logger.info(f"🤖 [LLMService] 开始生成文本")
            logger.info(f"  提供商: {self.provider}")
            logger.info(f"  模型: {self.model}")
            logger.info(f"  温度: {temperature}")
            logger.info(f"  最大tokens: {max_tokens}")
            logger.info(f"  提示词长度: {len(prompt)}字符")
            if system_prompt:
                logger.info(f"  系统提示词长度: {len(system_prompt)}字符")
            logger.info(f"{'='*60}")
            
            if self.provider == "qwen":
                result = await self._generate_qwen(prompt, system_prompt, temperature, max_tokens, top_p)
            else:
                result = await self._generate_openai(prompt, system_prompt, temperature, max_tokens, top_p)
            
            logger.info(f"✅ [LLMService] 文本生成完成，响应长度: {len(result)}字符")
            return result
            
        except Exception as e:
            logger.error(f"❌ [LLMService] LLM生成失败: {e}", exc_info=True)
            raise
    
    async def _generate_qwen(
        self, 
        prompt: str, 
        system_prompt: Optional[str], 
        temperature: float, 
        max_tokens: int,
        top_p: float
    ) -> str:
        """通义千问生成（异步，优化版）"""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # 通义千问的Generation.call是同步的，在异步上下文中直接调用
        response = Generation.call(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=top_p,  # 添加top_p参数
            result_format='message'
        )
        
        if response.status_code == 200:
            return response.output.choices[0].message.content.strip()
        else:
            raise Exception(f"通义千问调用失败: {response.message}")
    
    async def _generate_openai(
        self,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int,
        top_p: float
    ) -> str:
        """OpenAI生成（异步，优化版）"""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        logger.info(f"  [OpenAI] 构建消息列表，共{len(messages)}条消息")
        logger.info(f"  [OpenAI] 正在调用API...")
        
        # 使用异步客户端
        # 注意：某些API提供商可能不支持所有参数，只使用基本参数
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
            # top_p=top_p  # 某些提供商不支持此参数，已禁用
        )
        
        logger.info(f"  [OpenAI] API调用成功")
        logger.info(f"  [OpenAI] 使用tokens: {response.usage.total_tokens if response.usage else '未知'}")
        
        return response.choices[0].message.content.strip()
    
    async def generate_stream(
        self, 
        prompt: str, 
        system_prompt: Optional[str] = None,
        temperature: float = 0.7, 
        max_tokens: int = 2000,
        top_p: float = 0.9
    ):
        """
        流式文本生成方法（优化版）
        
        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词
            temperature: 温度参数
            max_tokens: 最大token数
            top_p: 核采样参数
            
        Yields:
            生成的文本片段
        """
        try:
            if self.provider == "qwen":
                async for chunk in self._generate_stream_qwen(prompt, system_prompt, temperature, max_tokens, top_p):
                    yield chunk
            else:
                async for chunk in self._generate_stream_openai(prompt, system_prompt, temperature, max_tokens, top_p):
                    yield chunk
        except Exception as e:
            logger.error(f"❌ LLM流式生成失败: {e}")
            raise
    
    async def _generate_stream_qwen(
        self, 
        prompt: str, 
        system_prompt: Optional[str],
        temperature: float, 
        max_tokens: int,
        top_p: float
    ):
        """通义千问流式生成（优化版）"""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # 通义千问流式调用
        responses = Generation.call(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=top_p,  # 添加top_p参数
            result_format='message',
            stream=True,
            incremental_output=True
        )
        
        for response in responses:
            if response.status_code == 200:
                content = response.output.choices[0].message.content
                if content:
                    yield content
            else:
                raise Exception(f"通义千问流式调用失败: {response.message}")
    
    async def _generate_stream_openai(
        self, 
        prompt: str, 
        system_prompt: Optional[str],
        temperature: float, 
        max_tokens: int,
        top_p: float
    ):
        """OpenAI流式生成（优化版）"""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # 使用异步流式客户端
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            # top_p=top_p,  # 某些提供商不支持此参数，已禁用
            stream=True
        )
        
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    
    def generate_tags(self, content: str, file_name: str, file_type: str,
                     max_tags: int = 5) -> List[str]:
        """
        生成文件标签
        
        Args:
            content: 文件内容摘要
            file_name: 文件名
            file_type: 文件类型
            max_tags: 最大标签数量
            
        Returns:
            标签列表
        """
        prompt = f"""请为以下文件生成{max_tags}个精准的分类标签。

文件名: {file_name}
文件类型: {file_type}
内容摘要: {content[:500]}

要求:
1. 标签要简洁明了，2-4个字
2. 涵盖主题、领域、用途等维度
3. 只返回标签列表，用逗号分隔
4. 不要解释，直接返回标签

标签:"""

        try:
            if self.provider == "qwen":
                return self._generate_tags_qwen(prompt)
            else:
                return self._generate_tags_openai(prompt)
        except Exception as e:
            logger.error(f"❌ 标签生成失败: {e}")
            # 返回基于文件类型的默认标签
            return self._get_default_tags(file_type)
    
    def _generate_tags_qwen(self, prompt: str) -> List[str]:
        """通义千问生成标签"""
        response = Generation.call(
            model=self.model,
            prompt=prompt,
            temperature=0.7,
            max_tokens=100
        )
        
        if response.status_code == 200:
            tags_text = response.output.text.strip()
            tags = [tag.strip() for tag in tags_text.split(',')]
            return tags[:5]
        else:
            raise Exception(f"通义千问调用失败: {response.message}")
    
    def _generate_tags_openai(self, prompt: str) -> List[str]:
        """OpenAI生成标签（同步版本，用于非异步上下文）"""
        from openai import OpenAI
        
        try:
            # 验证配置
            logger.info(f"🔧 [标签生成] 模型: {self.model}")
            logger.info(f"🔧 [标签生成] API Base: {settings.OPENAI_BASE_URL}")
            logger.info(f"🔧 [标签生成] API Key前缀: {settings.OPENAI_API_KEY[:10]}...")
            
            # 注意：httpx 0.24+ 使用 proxy 参数（单数），不是 proxies
            if settings.LLM_PROXY:
                http_client = httpx.Client(proxy=settings.LLM_PROXY, timeout=30.0)
                sync_client = OpenAI(
                    api_key=settings.OPENAI_API_KEY,
                    base_url=settings.OPENAI_BASE_URL,
                    http_client=http_client
                )
            else:
                sync_client = OpenAI(
                    api_key=settings.OPENAI_API_KEY,
                    base_url=settings.OPENAI_BASE_URL,
                    timeout=30.0
                )
            
            # 确保参数类型正确
            temperature_val = float(0.7)
            max_tokens_val = int(100)
            
            # 构建消息
            messages = [
                {"role": "system", "content": "你是一个专业的文件分类助手。"},
                {"role": "user", "content": str(prompt)}
            ]
            
            logger.info(f"🔧 [标签生成] 参数 - temperature: {temperature_val} (type: {type(temperature_val).__name__})")
            logger.info(f"🔧 [标签生成] 参数 - max_tokens: {max_tokens_val} (type: {type(max_tokens_val).__name__})")
            logger.info(f"🔧 [标签生成] 消息数量: {len(messages)}")
            
            # 只使用硅基流动API支持的基本参数
            response = sync_client.chat.completions.create(
                model=str(self.model),
                messages=messages,
                temperature=temperature_val,
                max_tokens=max_tokens_val
            )
            
            tags_text = response.choices[0].message.content.strip()
            tags = [tag.strip() for tag in tags_text.split(',')]
            logger.info(f"✅ [标签生成] 成功生成{len(tags)}个标签")
            return tags[:5]
        except Exception as e:
            logger.error(f"❌ OpenAI标签生成失败: {e}", exc_info=True)
            raise
    
    def classify_file(self, content: str, file_name: str, file_type: str) -> Dict[str, Any]:
        """
        智能分类文件
        
        Returns:
            {
                "category": "工作文档",
                "sub_category": "项目方案",
                "tags": ["技术", "方案", "AI"],
                "confidence": 0.95
            }
        """
        prompt = f"""请对以下文件进行智能分类。

文件名: {file_name}
文件类型: {file_type}
内容摘要: {content[:500]}

请返回JSON格式:
{{
    "category": "主分类(如:工作文档/学习资料/生活娱乐/其他)",
    "sub_category": "子分类(如:项目方案/技术文档/会议记录等)",
    "tags": ["标签1", "标签2", "标签3"],
    "confidence": 0.95
}}

只返回JSON，不要其他内容:"""

        try:
            if self.provider == "qwen":
                result = self._classify_qwen(prompt)
            else:
                result = self._classify_openai(prompt)
            
            # 验证结果
            if not all(k in result for k in ["category", "sub_category", "tags"]):
                raise ValueError("分类结果格式不正确")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ 文件分类失败: {e}")
            return self._get_default_classification(file_type)
    
    def _classify_qwen(self, prompt: str) -> Dict[str, Any]:
        """通义千问分类"""
        response = Generation.call(
            model=self.model,
            prompt=prompt,
            temperature=0.3,
            max_tokens=200,
            result_format='message'
        )
        
        if response.status_code == 200:
            content = response.output.choices[0].message.content
            # 提取JSON
            json_start = content.find('{')
            json_end = content.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                json_str = content[json_start:json_end]
                return json.loads(json_str)
            else:
                raise ValueError("无法解析JSON响应")
        else:
            raise Exception(f"通义千问调用失败: {response.message}")
    
    def _classify_openai(self, prompt: str) -> Dict[str, Any]:
        """OpenAI分类（同步版本）"""
        from openai import OpenAI
        
        try:
            # 验证配置
            logger.info(f"🔧 [文件分类] 模型: {self.model}")
            logger.info(f"🔧 [文件分类] API Base: {settings.OPENAI_BASE_URL}")
            
            # 注意：httpx 0.24+ 使用 proxy 参数（单数），不是 proxies
            if settings.LLM_PROXY:
                http_client = httpx.Client(proxy=settings.LLM_PROXY, timeout=30.0)
                sync_client = OpenAI(
                    api_key=settings.OPENAI_API_KEY,
                    base_url=settings.OPENAI_BASE_URL,
                    http_client=http_client
                )
            else:
                sync_client = OpenAI(
                    api_key=settings.OPENAI_API_KEY,
                    base_url=settings.OPENAI_BASE_URL,
                    timeout=30.0
                )
            
            # 确保参数类型正确
            temperature_val = float(0.3)
            max_tokens_val = int(200)
            
            # 构建消息
            messages = [
                {"role": "system", "content": "你是一个专业的文件分类助手，只返回JSON格式结果。"},
                {"role": "user", "content": str(prompt)}
            ]
            
            logger.info(f"🔧 [文件分类] 参数 - temperature: {temperature_val} (type: {type(temperature_val).__name__})")
            logger.info(f"🔧 [文件分类] 参数 - max_tokens: {max_tokens_val} (type: {type(max_tokens_val).__name__})")
            logger.info(f"🔧 [文件分类] 消息数量: {len(messages)}")
            
            # 只使用硅基流动API支持的基本参数
            response = sync_client.chat.completions.create(
                model=str(self.model),
                messages=messages,
                temperature=temperature_val,
                max_tokens=max_tokens_val
            )
            
            content = response.choices[0].message.content
            # 提取JSON（如果有markdown包裹）
            json_start = content.find('{')
            json_end = content.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                json_str = content[json_start:json_end]
                result = json.loads(json_str)
            else:
                result = json.loads(content)
            
            logger.info(f"✅ [文件分类] 成功: {result.get('category')}/{result.get('sub_category')}")
            return result
        except Exception as e:
            logger.error(f"❌ OpenAI分类失败: {e}", exc_info=True)
            raise
    
    def generate_summary(self, content: str, max_length: int = 200) -> str:
        """生成文档摘要"""
        prompt = f"""请为以下内容生成一个{max_length}字以内的摘要，要求简洁准确，突出重点。

内容:
{content[:2000]}

摘要:"""

        try:
            if self.provider == "qwen":
                response = Generation.call(
                    model=self.model,
                    prompt=prompt,
                    temperature=0.5,
                    max_tokens=max_length
                )
                if response.status_code == 200:
                    return response.output.text.strip()
                    
            else:
                from openai import OpenAI
                
                logger.info(f"🔧 [摘要生成] 模型: {self.model}")
                
                # 注意：httpx 0.24+ 使用 proxy 参数（单数），不是 proxies
                if settings.LLM_PROXY:
                    http_client = httpx.Client(proxy=settings.LLM_PROXY, timeout=30.0)
                    sync_client = OpenAI(
                        api_key=settings.OPENAI_API_KEY,
                        base_url=settings.OPENAI_BASE_URL,
                        http_client=http_client
                    )
                else:
                    sync_client = OpenAI(
                        api_key=settings.OPENAI_API_KEY,
                        base_url=settings.OPENAI_BASE_URL,
                        timeout=30.0
                    )
                
                # 确保参数类型正确
                temperature_val = float(0.5)
                max_tokens_val = int(max_length)
                
                # 构建消息
                messages = [
                    {"role": "system", "content": "你是一个专业的文档摘要助手。"},
                    {"role": "user", "content": str(prompt)}
                ]
                
                logger.info(f"🔧 [摘要生成] 参数 - temperature: {temperature_val}, max_tokens: {max_tokens_val}")
                
                # 只使用硅基流动API支持的基本参数
                response = sync_client.chat.completions.create(
                    model=str(self.model),
                    messages=messages,
                    temperature=temperature_val,
                    max_tokens=max_tokens_val
                )
                
                result = response.choices[0].message.content.strip()
                logger.info(f"✅ [摘要生成] 成功生成{len(result)}字符")
                return result
                
        except Exception as e:
            logger.error(f"❌ 摘要生成失败: {e}")
            return content[:max_length] + "..."
    
    def _get_default_tags(self, file_type: str) -> List[str]:
        """获取默认标签"""
        default_tags = {
            "pdf": ["文档", "PDF"],
            "docx": ["文档", "Word"],
            "xlsx": ["表格", "Excel"],
            "pptx": ["演示", "PPT"],
            "txt": ["文本"],
            "md": ["文档", "Markdown"],
            "jpg": ["图片"],
            "png": ["图片"],
            "mp4": ["视频"],
            "mp3": ["音频"]
        }
        return default_tags.get(file_type.lower(), ["文件"])
    
    def _get_default_classification(self, file_type: str) -> Dict[str, Any]:
        """获取默认分类"""
        type_mapping = {
            "pdf": ("工作文档", "PDF文档"),
            "docx": ("工作文档", "Word文档"),
            "xlsx": ("工作文档", "Excel表格"),
            "pptx": ("工作文档", "PPT演示"),
            "txt": ("其他", "文本文件"),
            "md": ("学习资料", "Markdown文档"),
            "jpg": ("生活娱乐", "图片"),
            "png": ("生活娱乐", "图片"),
            "mp4": ("生活娱乐", "视频"),
            "mp3": ("生活娱乐", "音频")
        }
        
        category, sub_category = type_mapping.get(
            file_type.lower(), 
            ("其他", "未分类")
        )
        
        return {
            "category": category,
            "sub_category": sub_category,
            "tags": self._get_default_tags(file_type),
            "confidence": 0.5
        }


# 全局实例
llm_service = LLMService()