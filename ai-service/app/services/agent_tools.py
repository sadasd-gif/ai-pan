"""
Agent工具链 - 基于装饰器的Function Calling实现
使用装饰器模式自动生成LangChain工具，保持类型安全和参数校验
"""
from typing import List, Dict, Any, Optional, Callable
try:
    from langchain_core.tools import StructuredTool
except ImportError:
    from langchain.tools import StructuredTool
from pydantic import BaseModel, Field, create_model
import logging
import inspect
import json
import pymysql

from app.services.milvus_service import milvus_service
from app.services.embedding_service import embedding_service
from app.services.llm_service import llm_service
from app.config import settings

logger = logging.getLogger(__name__)

# 全局工具注册表
_TOOLS_REGISTRY = []


def agent_function(
    name: str,
    description: str,
    return_direct: bool = False
):
    """
    Agent工具装饰器 - 自动生成LangChain StructuredTool
    
    Args:
        name: 工具名称
        description: 工具描述
        return_direct: 是否直接返回结果
    """
    def decorator(func: Callable) -> StructuredTool:
        # 提取函数签名
        sig = inspect.signature(func)
        
        # 构建Pydantic模型字段
        fields = {}
        for param_name, param in sig.parameters.items():
            # 获取类型注解
            param_type = param.annotation if param.annotation != inspect.Parameter.empty else str
            
            # 获取默认值
            default = param.default if param.default != inspect.Parameter.empty else ...
            
            # 提取Field描述（如果有）
            if isinstance(default, type(Field())):
                fields[param_name] = (param_type, default)
            else:
                fields[param_name] = (param_type, Field(default=default))
        
        # 动态创建Pydantic模型
        args_schema = create_model(
            f"{name}_input",
            **fields
        )
        
        # 创建LangChain StructuredTool
        tool = StructuredTool.from_function(
            func=lambda **kwargs: _execute_tool(func, kwargs),
            name=name,
            description=description,
            args_schema=args_schema,
            return_direct=return_direct
        )
        
        # 注册工具
        _TOOLS_REGISTRY.append(tool)
        
        logger.info(f"✅ 注册工具: {name}")
        return tool
    
    return decorator


def _execute_tool(func: Callable, kwargs: Dict) -> str:
    """执行工具函数并处理异常"""
    try:
        # account_id应该已经在kwargs中，直接调用
        result = func(**kwargs)
        return json.dumps(result, ensure_ascii=False) if isinstance(result, dict) else str(result)
    except Exception as e:
        logger.error(f"❌ 工具执行失败: {func.__name__}, 错误: {e}", exc_info=True)
        return f"执行失败: {str(e)}"


# ==================== 工具定义 ====================

@agent_function(
    name="file_search",
    description="搜索用户的文件内容。当用户询问'我有哪些关于XX的文件'、'帮我找XX文档'时使用此工具"
)
def file_search(
    account_id: int,
    query: str = Field(description="搜索查询文本"),
    top_k: int = Field(default=5, description="返回结果数量", ge=1, le=20)
) -> Dict:
    """文件搜索工具 - 基于向量检索"""
    try:
        logger.info(f"🔍 [file_search] 查询: {query}, 用户: {account_id}, top_k: {top_k}")
        
        # 生成查询向量
        query_vector = embedding_service.encode_text(query)
        
        # 向量检索
        results = milvus_service.search(
            collection_name=settings.MILVUS_COLLECTION,
            query_vectors=[query_vector],
            limit=top_k,
            expr=f"account_id == {account_id}"
        )
        
        if not results or not results[0]:
            return {"success": False, "message": "未找到相关文件", "files": []}
        
        # 格式化结果
        files = []
        for hit in results[0]:
            files.append({
                "file_id": hit.entity.get("file_id"),
                "file_name": hit.entity.get("file_name"),
                "content": hit.entity.get("content")[:200] + "...",
                "score": float(hit.score)
            })
        
        logger.info(f"✅ [file_search] 找到 {len(files)} 个文件")
        return {"success": True, "count": len(files), "files": files}
        
    except Exception as e:
        logger.error(f"❌ [file_search] 失败: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


@agent_function(
    name="file_analysis",
    description="分析文件内容，提取摘要、关键词或进行情感分析。当用户询问'这个文件讲了什么'、'总结一下XX文档'时使用"
)
def file_analysis(
    account_id: int,
    file_id: str = Field(description="文件ID"),
    analysis_type: str = Field(
        default="summary",
        description="分析类型: summary(摘要), keywords(关键词), sentiment(情感)"
    )
) -> Dict:
    """文件分析工具"""
    try:
        logger.info(f"📊 [file_analysis] 文件: {file_id}, 类型: {analysis_type}")
        
        # 从Milvus获取文件内容
        results = milvus_service.query(
            expr=f"file_id == '{file_id}' and account_id == {account_id}",
            output_fields=["chunk_text", "file_name"]
        )
        
        if not results:
            return {"success": False, "error": f"未找到文件ID: {file_id}"}
        
        # 合并内容
        content = "\n".join([r.get("chunk_text", "") for r in results])
        file_name = results[0].get("file_name", "未知文件")
        
        # 生成提示词
        prompts = {
            "summary": f"请为以下文档生成简洁的摘要（200字以内）：\n\n{content[:2000]}",
            "keywords": f"请提取以下文档的5-10个关键词：\n\n{content[:2000]}",
            "sentiment": f"请分析以下文档的情感倾向（积极/中性/消极）：\n\n{content[:2000]}"
        }
        
        if analysis_type not in prompts:
            return {"success": False, "error": f"不支持的分析类型: {analysis_type}"}
        
        # 调用LLM
        import asyncio
        response = asyncio.run(llm_service.generate(prompts[analysis_type]))
        
        logger.info(f"✅ [file_analysis] 分析完成")
        return {
            "success": True,
            "file_name": file_name,
            "analysis_type": analysis_type,
            "result": response
        }
        
    except Exception as e:
        logger.error(f"❌ [file_analysis] 失败: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


@agent_function(
    name="file_compare",
    description="比较两个文件的内容差异和相似点。当用户询问'比较这两个文件'、'XX和YY有什么不同'时使用"
)
def file_compare(
    account_id: int,
    file_id1: str = Field(description="第一个文件ID"),
    file_id2: str = Field(description="第二个文件ID")
) -> Dict:
    """文件对比工具"""
    try:
        logger.info(f"🔄 [file_compare] 对比: {file_id1} vs {file_id2}")
        
        # 获取两个文件内容
        files_content = {}
        for fid in [file_id1, file_id2]:
            results = milvus_service.query(
                expr=f"file_id == '{fid}' and account_id == {account_id}",
                output_fields=["chunk_text", "file_name"]
            )
            
            if not results:
                return {"success": False, "error": f"未找到文件ID: {fid}"}
            
            files_content[fid] = {
                "name": results[0].get("file_name", "未知"),
                "content": "\n".join([r.get("chunk_text", "") for r in results])[:2000]
            }
        
        # 构建对比提示词
        prompt = f"""请比较以下两个文件：

文件1: {files_content[file_id1]['name']}
内容: {files_content[file_id1]['content']}

文件2: {files_content[file_id2]['name']}
内容: {files_content[file_id2]['content']}

从以下方面对比：1.主题相似度 2.主要差异 3.各自特点"""
        
        # 调用LLM
        import asyncio
        response = asyncio.run(llm_service.generate(prompt))
        
        logger.info(f"✅ [file_compare] 对比完成")
        return {
            "success": True,
            "file1": files_content[file_id1]['name'],
            "file2": files_content[file_id2]['name'],
            "comparison": response
        }
        
    except Exception as e:
        logger.error(f"❌ [file_compare] 失败: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


@agent_function(
    name="file_statistics",
    description="统计用户的文件信息，如文件数量、分类分布。当用户询问'我有多少个文件'、'文件分类情况'时使用"
)
def file_statistics(
    account_id: int,
    stat_type: str = Field(
        default="count",
        description="统计类型: count(数量), category(分类), size(大小)"
    )
) -> Dict:
    """文件统计工具"""
    try:
        logger.info(f"📊 [file_statistics] 用户: {account_id}, 类型: {stat_type}")
        
        # 查询MySQL数据库
        conn = pymysql.connect(
            host=settings.MYSQL_HOST,
            port=settings.MYSQL_PORT,
            user=settings.MYSQL_USER,
            password=settings.MYSQL_PASSWORD,
            database=settings.MYSQL_DATABASE,
            charset='utf8mb4'
        )
        
        try:
            with conn.cursor(pymysql.cursors.DictCursor) as cursor:
                sql = """
                    SELECT file_id, file_name, file_type, file_size 
                    FROM account_file 
                    WHERE account_id = %s AND is_dir = 0 AND del = 0
                """
                cursor.execute(sql, (account_id,))
                files = cursor.fetchall()
                
                if not files:
                    return {"success": True, "message": "您还没有上传任何文件", "count": 0}
                
                result = {"success": True, "count": len(files)}
                
                if stat_type == "count":
                    result["message"] = f"您共有 {len(files)} 个文件"
                    
                elif stat_type == "category":
                    file_types = {}
                    for f in files:
                        ft = f.get("file_type") or "未知"
                        file_types[ft] = file_types.get(ft, 0) + 1
                    result["categories"] = file_types
                    result["message"] = f"共{len(files)}个文件，包含{len(file_types)}种类型"
                    
                elif stat_type == "size":
                    total_size = sum(f.get("file_size") or 0 for f in files)
                    size_mb = total_size / (1024 * 1024)
                    result["total_size_mb"] = round(size_mb, 2)
                    result["message"] = f"文件总大小：{size_mb:.2f} MB"
                
                logger.info(f"✅ [file_statistics] 统计完成: {len(files)}个文件")
                return result
                
        finally:
            conn.close()
            
    except Exception as e:
        logger.error(f"❌ [file_statistics] 失败: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


@agent_function(
    name="question_answer",
    description="基于用户的文档内容回答问题。当用户询问具体问题如'XX文档中提到了什么'、'关于YY的内容是什么'时使用"
)
def question_answer(
    account_id: int,
    question: str = Field(description="用户问题"),
    file_ids: Optional[str] = Field(default=None, description="指定文件ID，多个用逗号分隔（可选）")
) -> Dict:
    """问答工具 - RAG"""
    try:
        logger.info(f"💬 [question_answer] 问题: {question}")
        
        # 生成查询向量
        query_vector = embedding_service.encode_text(question)
        
        # 构建过滤表达式
        if file_ids:
            fids = [fid.strip() for fid in file_ids.split(',')]
            file_filter = " or ".join([f"file_id == '{fid}'" for fid in fids])
            expr = f"account_id == {account_id} and ({file_filter})"
        else:
            expr = f"account_id == {account_id}"
        
        # 向量检索
        results = milvus_service.search(
            collection_name=settings.MILVUS_COLLECTION,
            query_vectors=[query_vector],
            limit=3,
            expr=expr
        )
        
        if not results or not results[0]:
            return {"success": False, "message": "未找到相关内容来回答您的问题"}
        
        # 构建上下文
        context = "\n\n".join([
            f"文档: {hit.entity.get('file_name')}\n内容: {hit.entity.get('content')}"
            for hit in results[0]
        ])
        
        # RAG提示词
        prompt = f"""基于以下文档内容回答问题：

{context}

问题: {question}

请根据上述文档内容给出准确、详细的回答。如果文档中没有相关信息，请明确说明。"""
        
        # 调用LLM
        import asyncio
        answer = asyncio.run(llm_service.generate(prompt))
        
        logger.info(f"✅ [question_answer] 回答完成")
        return {
            "success": True,
            "question": question,
            "answer": answer,
            "sources": [hit.entity.get('file_name') for hit in results[0]]
        }
        
    except Exception as e:
        logger.error(f"❌ [question_answer] 失败: {e}", exc_info=True)
        return {"success": False, "error": str(e)}


# ==================== 工具导出 ====================

def get_all_tools() -> List[StructuredTool]:
    """获取所有注册的工具"""
    logger.info(f"📦 加载 {len(_TOOLS_REGISTRY)} 个工具")
    return _TOOLS_REGISTRY


def get_tool_by_name(name: str) -> Optional[StructuredTool]:
    """根据名称获取工具"""
    for tool in _TOOLS_REGISTRY:
        if tool.name == name:
            return tool
    return None