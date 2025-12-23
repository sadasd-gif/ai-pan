"""
文档处理服务
支持PDF、Word、Excel、TXT、Markdown、图片OCR等格式
"""
import os
from typing import List, Dict, Optional
from pathlib import Path
import PyPDF2
from docx import Document
import openpyxl
from PIL import Image
import pytesseract
from loguru import logger

from app.config import settings


class DocumentProcessor:
    """文档处理器类"""
    
    def __init__(self):
        self.supported_formats = {
            'pdf': self._process_pdf,
            'docx': self._process_docx,
            'doc': self._process_docx,
            'xlsx': self._process_excel,
            'xls': self._process_excel,
            'txt': self._process_txt,
            'md': self._process_txt,
            'jpg': self._process_image,
            'jpeg': self._process_image,
            'png': self._process_image,
        }
    
    async def extract_text(self, file_url: str, file_type: str) -> str:
        """
        从文件URL提取文本内容（用于分类、摘要等功能）
        
        Args:
            file_url: 文件URL或路径
            file_type: 文件类型
        
        Returns:
            提取的文本内容
        """
        import httpx
        import tempfile
        
        file_type = file_type.lower().replace('.', '')
        
        if file_type not in self.supported_formats:
            raise ValueError(f"不支持的文件类型: {file_type}")
        
        try:
            # 下载文件到临时目录
            logger.info(f"📥 下载文件: {file_url}")
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(file_url)
                response.raise_for_status()
            
            # 保存到临时文件
            with tempfile.NamedTemporaryFile(delete=False, suffix=f'.{file_type}') as tmp_file:
                tmp_file.write(response.content)
                tmp_path = tmp_file.name
            
            # 提取文本
            processor = self.supported_formats[file_type]
            text_content = await processor(tmp_path)
            
            # 删除临时文件
            os.unlink(tmp_path)
            
            logger.success(f"✅ 文本提取完成: {len(text_content)} 字符")
            return text_content
            
        except Exception as e:
            logger.error(f"❌ 文本提取失败: {e}")
            raise
    
    async def process_file(self, file_path: str, file_type: str) -> Dict:
        """
        处理文件并提取文本
        
        Args:
            file_path: 文件路径
            file_type: 文件类型
        
        Returns:
            处理结果字典
        """
        file_type = file_type.lower().replace('.', '')
        
        if file_type not in self.supported_formats:
            raise ValueError(f"不支持的文件类型: {file_type}")
        
        try:
            logger.info(f"📄 开始处理文件: {file_path} (类型: {file_type})")
            
            # 调用对应的处理函数
            processor = self.supported_formats[file_type]
            text_content = await processor(file_path)
            
            # 分块处理
            chunks = self._split_text(text_content)
            
            result = {
                "success": True,
                "file_path": file_path,
                "file_type": file_type,
                "text_content": text_content,
                "text_length": len(text_content),
                "chunks": chunks,
                "chunk_count": len(chunks)
            }
            
            logger.success(f"✅ 文件处理完成: {len(chunks)} 个文本块")
            return result
            
        except Exception as e:
            logger.error(f"❌ 文件处理失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "file_path": file_path,
                "file_type": file_type
            }
    
    async def _process_pdf(self, file_path: str) -> str:
        """处理PDF文件（支持文字PDF和扫描PDF）"""
        import fitz  # PyMuPDF
        text_content = []
        
        try:
            # 先尝试使用PyMuPDF提取文字（比PyPDF2更强大）
            doc = fitz.open(file_path)
            total_pages = len(doc)
            
            logger.info(f"📖 PDF总页数: {total_pages}")
            
            # 提取文字
            for page_num in range(total_pages):
                page = doc[page_num]
                text = page.get_text()
                if text.strip():
                    text_content.append(text.strip())
            
            doc.close()
            
            # 如果提取到文字，直接返回
            if text_content:
                result = "\n\n".join(text_content)
                logger.info(f"✅ 文字PDF提取成功: {len(result)} 字符")
                return result
            
            # 如果没有提取到文字，说明是扫描PDF，尝试OCR
            logger.warning("⚠️ 未提取到文字，尝试OCR识别（扫描PDF）")
            
            # 使用PyMuPDF将PDF转为图片并OCR
            doc = fitz.open(file_path)
            ocr_text = []
            
            # 只处理前5页（避免处理太慢）
            max_pages = min(5, total_pages)
            logger.info(f"🔍 开始OCR识别前{max_pages}页...")
            
            for page_num in range(max_pages):
                try:
                    page = doc[page_num]
                    # 转为图片（300 DPI）
                    pix = page.get_pixmap(matrix=fitz.Matrix(300/72, 300/72))
                    img_data = pix.tobytes("png")
                    
                    # 保存临时图片
                    import tempfile
                    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_img:
                        tmp_img.write(img_data)
                        tmp_img_path = tmp_img.name
                    
                    # OCR识别
                    from PIL import Image
                    import pytesseract
                    image = Image.open(tmp_img_path)
                    page_text = pytesseract.image_to_string(image, lang='chi_sim+eng')
                    
                    if page_text.strip():
                        ocr_text.append(f"=== 第{page_num + 1}页 ===\n{page_text.strip()}")
                        logger.info(f"  📄 第{page_num + 1}页 OCR完成: {len(page_text)} 字符")
                    
                    # 删除临时文件
                    import os
                    os.unlink(tmp_img_path)
                    
                except Exception as e:
                    logger.warning(f"  ⚠️ 第{page_num + 1}页 OCR失败: {e}")
                    continue
            
            doc.close()
            
            if ocr_text:
                result = "\n\n".join(ocr_text)
                logger.success(f"✅ OCR识别完成: {len(result)} 字符")
                return result
            else:
                logger.error("❌ PDF无法提取文字（既不是文字PDF也无法OCR）")
                return ""
                
        except Exception as e:
            logger.error(f"❌ PDF处理失败: {e}")
            # 降级：尝试使用PyPDF2
            try:
                logger.info("🔄 降级使用PyPDF2...")
                text_content = []
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page_num in range(len(pdf_reader.pages)):
                        page = pdf_reader.pages[page_num]
                        text = page.extract_text()
                        if text.strip():
                            text_content.append(text)
                
                if text_content:
                    return "\n\n".join(text_content)
                else:
                    logger.error("❌ PyPDF2也无法提取文字")
                    return ""
            except Exception as e2:
                logger.error(f"❌ PyPDF2降级也失败: {e2}")
                return ""
    
    async def _process_docx(self, file_path: str) -> str:
        """处理Word文档"""
        doc = Document(file_path)
        text_content = []
        
        # 提取段落文本
        for para in doc.paragraphs:
            if para.text.strip():
                text_content.append(para.text)
        
        # 提取表格文本
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_text:
                    text_content.append(" | ".join(row_text))
        
        logger.info(f"📝 提取了 {len(doc.paragraphs)} 个段落和 {len(doc.tables)} 个表格")
        return "\n\n".join(text_content)
    
    async def _process_excel(self, file_path: str) -> str:
        """处理Excel文件"""
        workbook = openpyxl.load_workbook(file_path, data_only=True)
        text_content = []
        
        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            text_content.append(f"=== {sheet_name} ===")
            
            for row in sheet.iter_rows(values_only=True):
                row_text = [str(cell) for cell in row if cell is not None]
                if row_text:
                    text_content.append(" | ".join(row_text))
        
        logger.info(f"📊 处理了 {len(workbook.sheetnames)} 个工作表")
        return "\n".join(text_content)
    
    async def _process_txt(self, file_path: str) -> str:
        """处理文本文件"""
        encodings = ['utf-8', 'gbk', 'gb2312', 'utf-16']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as file:
                    content = file.read()
                logger.info(f"📄 使用编码 {encoding} 读取文本文件")
                return content
            except UnicodeDecodeError:
                continue
        
        raise ValueError("无法识别文件编码")
    
    async def _process_image(self, file_path: str) -> str:
        """处理图片文件(OCR)"""
        try:
            image = Image.open(file_path)
            
            # 使用Tesseract OCR
            # 注意: 需要安装Tesseract-OCR并配置环境变量
            text = pytesseract.image_to_string(image, lang='chi_sim+eng')
            
            logger.info(f"🖼️ OCR识别完成，提取了 {len(text)} 个字符")
            return text
            
        except Exception as e:
            logger.warning(f"⚠️ OCR处理失败: {e}")
            logger.info("💡 提示: 请确保已安装Tesseract-OCR")
            return ""
    
    def _split_text(self, text: str, chunk_size: int = None, overlap: int = None) -> List[str]:
        """
        将文本分块
        
        Args:
            text: 原始文本
            chunk_size: 块大小
            overlap: 重叠大小
        
        Returns:
            文本块列表
        """
        if chunk_size is None:
            chunk_size = settings.CHUNK_SIZE
        if overlap is None:
            overlap = settings.CHUNK_OVERLAP
        
        if not text or not text.strip():
            return []
        
        # 按段落分割
        paragraphs = [p.strip() for p in text.split('\n') if p.strip()]
        
        chunks = []
        current_chunk = ""
        
        for para in paragraphs:
            # 如果当前块加上新段落不超过限制
            if len(current_chunk) + len(para) + 1 <= chunk_size:
                current_chunk += para + "\n"
            else:
                # 保存当前块
                if current_chunk:
                    chunks.append(current_chunk.strip())
                
                # 如果单个段落超过chunk_size，需要进一步分割
                if len(para) > chunk_size:
                    # 按句子分割
                    sentences = para.replace('。', '。\n').replace('！', '！\n').replace('？', '？\n').split('\n')
                    temp_chunk = ""
                    for sent in sentences:
                        if len(temp_chunk) + len(sent) <= chunk_size:
                            temp_chunk += sent
                        else:
                            if temp_chunk:
                                chunks.append(temp_chunk.strip())
                            temp_chunk = sent
                    if temp_chunk:
                        current_chunk = temp_chunk
                else:
                    current_chunk = para + "\n"
        
        # 添加最后一块
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        logger.info(f"✂️ 文本分块完成: {len(chunks)} 块")
        return chunks
    
    def get_supported_formats(self) -> List[str]:
        """获取支持的文件格式列表"""
        return list(self.supported_formats.keys())


# 全局文档处理器实例
document_processor = DocumentProcessor()