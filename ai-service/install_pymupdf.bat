@echo off
echo ======================================
echo 安装PyMuPDF以支持扫描PDF处理
echo ======================================
echo.

echo [1/2] 安装PyMuPDF...
pip install PyMuPDF==1.24.14

echo.
echo [2/2] 验证安装...
python -c "import fitz; print('✅ PyMuPDF安装成功，版本:', fitz.version)"

echo.
echo ======================================
echo 安装完成！
echo.
echo 提示：
echo 1. 如果处理扫描PDF，还需要安装Tesseract-OCR
echo 2. 下载地址：https://github.com/UB-Mannheim/tesseract/wiki
echo 3. 安装后记得添加到PATH环境变量
echo 4. 下载中文语言包chi_sim.traineddata到tessdata目录
echo ======================================
pause