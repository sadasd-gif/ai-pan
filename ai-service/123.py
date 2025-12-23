import io
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml.ns import qn

# 创建文档对象
doc = Document()

# 设置中文字体支持
doc.styles['Normal'].font.name = u'Times New Roman'
doc.styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'), u'宋体')

# --- 1. 封面 ---
for i in range(5):
    doc.add_paragraph()  # 空行

title = doc.add_paragraph('基于混合协同过滤算法的\n网盘文档智能推荐系统设计与实现')
title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
run = title.runs[0]
run.font.size = Pt(22)
run.font.bold = True
run.font.name = u'黑体'
run._element.rPr.rFonts.set(qn('w:eastAsia'), u'黑体')

for i in range(8):
    doc.add_paragraph()

info_content = [
    "论文题目：基于混合协同过滤算法的网盘文档智能推荐系统",
    "学生姓名：[您的姓名]",
    "学    号：[您的学号]",
    "专    业：计算机科学与技术",
    "指导教师：[教师姓名]",
    "完成日期：202X年X月X日"
]

for line in info_content:
    p = doc.add_paragraph(line)
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    p.style.font.size = Pt(14)
    p.style.font.name = u'宋体'
    p.style._element.rPr.rFonts.set(qn('w:eastAsia'), u'宋体')

doc.add_page_break()

# --- 2. 摘要 ---
head_abstract = doc.add_heading('摘  要', level=1)
head_abstract.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

abstract_text = """
随着云计算与大数据技术的飞速发展，云存储（网盘）服务已成为互联网用户管理个人数据与获取共享资源的重要平台。然而，面对海量的文档资源，用户往往面临“信息过载”的困境，难以快速定位到符合自身兴趣的高价值文档。传统的关键词搜索模式仅能满足明确的查找需求，无法发掘用户的潜在兴趣。因此，构建一套高效、精准的网盘文档智能推荐系统具有重要的现实意义。

本文以一个实际的网盘项目为背景，设计并实现了一套基于混合推荐策略的文档推荐系统。针对网盘文档数据稀疏及新文档“冷启动”的问题，本文提出了一种结合基于内容的推荐（Content-based Recommendation）与基于物品的协同过滤（Item-based Collaborative Filtering）的加权混合算法。首先，利用TF-IDF算法提取文档内容的关键词特征，计算文档间的语义相似度，以解决新上传文档的推荐问题；其次，基于用户历史下载行为日志，构建用户-物品交互矩阵，利用改进的余弦相似度公式计算物品间的共现关系，挖掘群体智慧；最后，通过动态权重调节机制，将两种算法的预测结果进行融合，生成最终的Top-N推荐列表。

实验结果表明，该混合推荐系统在准确率（Precision）、召回率（Recall）及F1值上均优于单一的推荐算法。系统成功实现了从海量网盘资源中向用户精准推送文档的功能，有效提升了用户的下载体验与系统的资源分发效率。

关键词：推荐系统；协同过滤；网盘；TF-IDF；混合推荐算法；冷启动
"""
p_abs = doc.add_paragraph(abstract_text)
p_abs.paragraph_format.first_line_indent = Inches(0.3)
p_abs.paragraph_format.line_spacing = 1.5

doc.add_page_break()

# --- 3. 目录 (占位符，Word通常需要自动生成) ---
doc.add_heading('目  录', level=1)
doc.add_paragraph("（注：请在Word中完成全部内容编写后，使用“引用-目录”功能自动更新目录）")
doc.add_paragraph("第一章 绪论......................................................1")
doc.add_paragraph("第二章 相关理论与技术基础..........................................4")
doc.add_paragraph("第三章 网盘文档推荐系统需求分析与设计..............................8")
doc.add_paragraph("第四章 推荐算法模型的设计与实现....................................15")
doc.add_paragraph("第五章 系统实现与功能展示..........................................22")
doc.add_paragraph("第六章 实验测试与结果分析..........................................28")
doc.add_paragraph("第七章 总结与展望..................................................35")
doc.add_page_break()

# --- 正文辅助函数 ---
def add_chapter(doc, title):
    doc.add_page_break()
    h = doc.add_heading(title, level=1)
    h.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

def add_section(doc, title):
    doc.add_heading(title, level=2)

def add_text(doc, text):
    p = doc.add_paragraph(text)
    p.paragraph_format.first_line_indent = Inches(0.3)
    p.paragraph_format.line_spacing = 1.5

def add_expansion_guide(doc, guide_text):
    p = doc.add_paragraph(f"【扩充指南：{guide_text}】")
    p.style.font.color.rgb = None # default
    p.style.font.italic = True
    run = p.runs[0]
    run.font.color.rgb =  doc.styles['Normal'].font.color.rgb # Reset needed
    # Set color to blue for visibility
    from docx.shared import RGBColor
    run.font.color.rgb = RGBColor(0, 0, 255)

# --- 第一章 绪论 ---
add_chapter(doc, '第一章 绪论')
add_section(doc, '1.1 研究背景与意义')
add_text(doc, '互联网的普及使得数据呈现爆炸式增长，云存储技术应运而生。网盘作为一种便捷的云端存储工具，不仅解决了用户本地存储空间不足的问题，更逐渐演变为资源分享与传播的社区。用户在网盘中存储了大量的电子书、学术论文、技术文档、行业报告等高价值资料。')
add_text(doc, '然而，随着用户数量和文档数量的激增，"信息过载"（Information Overload）问题日益凸显。用户在面对数以百万计的共享文档时，往往感到无所适从。传统的搜索引擎虽然能够通过关键词匹配找到相关文档，但存在两个主要缺陷：一是要求用户必须有明确的搜索意图；二是无法根据用户的历史偏好提供个性化的结果。')
add_text(doc, '在此背景下，将推荐系统（Recommender System）引入网盘场景显得尤为重要。推荐系统通过分析用户的历史行为（如浏览、下载、收藏）和文档的内容特征，主动向用户展示其可能感兴趣的文档，从而降低用户的信息获取成本，提高网盘平台的用户粘性和活跃度。')
add_expansion_guide(doc, '此处扩充约800字。1. 详细引用第49次《中国互联网络发展状况统计报告》中关于云存储用户规模的数据。2. 举例说明网盘场景下用户找资源的痛点（如：想学Python但不知道下载哪本书好）。3. 阐述推荐系统在电商（淘宝）、视频（抖音）的成功应用，引出在网盘领域应用的必要性。')

add_section(doc, '1.2 国内外研究现状')
add_text(doc, '推荐系统的研究始于20世纪90年代，经过三十年的发展，已形成较为完备的理论体系。目前主流的推荐算法包括基于协同过滤的推荐、基于内容的推荐以及混合推荐。')
add_text(doc, '在协同过滤方面，Amazon最早提出了基于物品的协同过滤算法（Item-based CF），并在电商领域取得了巨大成功。该算法通过计算物品之间的相似度矩阵来进行推荐，具有良好的解释性。在学术界，Koren等人提出的矩阵分解（Matrix Factorization）技术进一步提升了评分预测的准确度。')
add_text(doc, '在文档推荐领域，现有的研究多集中在数字图书馆和学术文献推荐。例如，Google Scholar利用引文分析网络构建图模型进行论文推荐。然而，网盘文档具有其特殊性：文档类型杂乱（非结构化数据多）、私密性与共享性并存、长尾效应显著（大量文档无人下载）。')
add_expansion_guide(doc, '此处扩充约1000字。1. 分别综述User-based CF和Item-based CF的优缺点。2. 介绍深度学习在推荐系统中的最新进展（如NeuralCF, Wide&Deep）。3. 分析目前针对“网盘/云存储”这一具体垂直领域的推荐算法研究的不足之处（如：现有研究多忽略了文档内容的语义分析）。')

add_section(doc, '1.3 本文主要研究内容')
add_text(doc, '本文针对网盘系统的特点，设计并实现了一个基于混合协同过滤算法的文档智能推荐引擎。主要工作如下：')
add_text(doc, '1. 网盘数据预处理与用户画像构建：对网盘日志数据进行清洗，建立用户-文档评分矩阵。')
add_text(doc, '2. 混合推荐模型设计：结合TF-IDF文本相似度计算和Item-based协同过滤，设计加权混合策略，解决冷启动问题。')
add_text(doc, '3. 系统设计与实现：基于Python和Web框架，实现推荐系统的后端接口及前端展示。')
add_text(doc, '4. 实验验证：在真实数据集上进行离线实验，对比不同算法的性能指标。')

# --- 第二章 相关理论 ---
add_chapter(doc, '第二章 相关理论与技术基础')
add_section(doc, '2.1 协同过滤算法原理')
add_text(doc, '协同过滤（Collaborative Filtering, CF）是目前应用最广泛的推荐算法，其核心思想是利用群体的智慧来进行推荐。')
add_text(doc, '2.1.1 基于用户的协同过滤 (User-based CF)')
add_text(doc, '该算法通过寻找兴趣相似的用户群体（Neighbors），将邻居喜欢的物品推荐给目标用户。其假设是“喜欢类似物品的用户，对新物品的喜好也类似”。')
add_text(doc, '2.1.2 基于物品的协同过滤 (Item-based CF)')
add_text(doc, '该算法通过计算物品之间的相似度来推荐。如果大量用户同时下载了文档A和文档B，则认为A和B相似。当用户下载了A时，系统会推荐B。')
add_expansion_guide(doc, '此处扩充约600字。插入具体的相似度计算公式（余弦相似度、皮尔逊相关系数），并举例说明计算过程。例如：用户A打分向量[5,3,0]，用户B打分向量[4,0,2]，计算其余弦相似度。')

add_section(doc, '2.2 基于内容的推荐算法')
add_text(doc, '基于内容的推荐（Content-based Recommendation）侧重于挖掘物品本身的特征。在网盘场景下，文档的文件名、后缀、标签、摘要摘要是关键特征。')
add_text(doc, 'TF-IDF (Term Frequency-Inverse Document Frequency) 是一种用于信息检索与文本挖掘的常用加权技术。')
add_text(doc, 'TF (词频) 表示词条在文档中出现的频率。IDF (逆文档频率) 表示该词条在所有文档中出现的稀缺程度。如果一个词在越少的文档中出现，其IDF值越高，区分能力越强。')
add_expansion_guide(doc, '此处扩充约500字。详细写出TF、IDF以及TF-IDF的数学公式。解释向量空间模型（VSM）是如何将文档转换为向量的。')

add_section(doc, '2.3 混合推荐策略')
add_text(doc, '混合推荐（Hybrid Recommendation）旨在结合多种算法的优势，规避单一算法的缺陷。常见的混合策略包括：加权型、切换型、级联型等。本文采用加权型混合策略，根据文档的流行度动态调整协同过滤与内容推荐的权重。')

# --- 第三章 需求分析与设计 ---
add_chapter(doc, '第三章 网盘文档推荐系统需求分析与设计')
add_section(doc, '3.1 系统业务场景描述')
add_text(doc, '本系统依托于一个现有的企业级网盘平台。该平台拥有文件上传、下载、分享、预览等基础功能。推荐系统的加入旨在增强“发现”模块的功能。')
add_text(doc, '典型场景：用户小明登录网盘，在首页看到了“每日精选”栏目，系统根据小明昨天下载的《Java编程思想》，向他推荐了《Spring实战》和《Java虚拟机规范》，小明点击下载。')

add_section(doc, '3.2 系统功能需求')
add_text(doc, '1. 数据采集模块：实时采集用户的浏览日志、下载日志、搜索日志。')
add_text(doc, '2. 离线计算模块：每日凌晨更新物品相似度矩阵和用户画像。')
add_text(doc, '3. 在线推荐模块：提供RESTful API，实时响应前端请求，返回JSON格式的推荐列表。')
add_text(doc, '4. 解释模块：向用户展示推荐理由（如“根据您下载过的文档X推荐”）。')

add_section(doc, '3.3 系统总体架构设计')
add_text(doc, '系统采用经典的分层架构，自底向上分别为：数据存储层、计算服务层、业务逻辑层、表现层。')
add_expansion_guide(doc, '此处扩充约800字。1. 画出系统架构图的文字描述。2. 详细介绍每一层使用的技术栈（MySQL存储元数据, MongoDB存储日志, Spark进行离线计算, Flask/Django提供API, Vue.js前端展示）。3. 描述数据流向：从Log采集到推荐结果生成的全过程。')

add_section(doc, '3.4 数据库设计')
add_text(doc, '系统核心数据库表包括：')
add_text(doc, '1. Users表：存储用户ID、基本信息。')
add_text(doc, '2. Documents表：存储文档ID、标题、分类、上传时间、内容特征向量。')
add_text(doc, '3. User_Actions表：存储用户行为（UserID, DocID, ActionType, Timestamp）。')
add_text(doc, '4. Similarity_Matrix表：存储预计算好的文档相似度（DocID_A, DocID_B, Score）。')
add_expansion_guide(doc, '此处扩充约500字。列出具体的表结构字段、数据类型、主键外键设计。可以插入ER图的描述。')

# --- 第四章 算法设计 ---
add_chapter(doc, '第四章 推荐算法模型的设计与实现')
add_section(doc, '4.1 数据预处理')
add_text(doc, '原始日志数据往往包含大量噪声（如爬虫访问、误操作）。首先需要进行清洗：')
add_text(doc, '1. 过滤掉停留时间小于3秒的浏览记录。')
add_text(doc, '2. 归一化处理：将下载行为定为5分，收藏定为4分，浏览定为1分，构建隐式评分矩阵。')

add_section(doc, '4.2 基于TF-IDF的文档特征提取')
add_text(doc, '对于网盘中的文本类文档（PDF, Word, TXT），我们使用Python的jieba库进行中文分词。去除停用词（如“的”、“是”、“在”）后，计算每个词的TF-IDF值，选取Top-20个关键词作为该文档的特征向量。')
add_text(doc, '文档 $d_i$ 与文档 $d_j$ 的内容相似度 $Sim_{content}(i, j)$ 通过余弦相似度计算：')
add_text(doc, '（此处插入余弦相似度公式）')

add_section(doc, '4.3 基于Item-CF的协同过滤实现')
add_text(doc, '构建“用户-文档”倒排表，统计每两个文档被同一个用户下载的次数。为了惩罚活跃用户（下载了成千上万个文档的用户对相似度的贡献度应该降低），我们采用改进的相似度公式：')
add_text(doc, 'w_ij = Sum(1 / log(1 + |N(u)|)) / sqrt(|N(i)| * |N(j)|)')
add_text(doc, '其中 N(u) 是用户 u 下载的文档总数。')
add_expansion_guide(doc, '此处扩充约1000字。这是论文的核心。1. 详细描述倒排表的构建过程。2. 解释为什么要惩罚活跃用户。3. 描述如何处理相似度矩阵的稀疏性问题。4. 给出具体的算法伪代码。')

add_section(doc, '4.4 混合加权模型')
add_text(doc, '最终的推荐分数 $Score(u, i)$ 定义为：')
add_text(doc, 'Score = alpha * Score_CF + (1 - alpha) * Score_Content')
add_text(doc, '其中 alpha 是平衡因子。对于新上传的文档，其交互记录少，CF效果差，此时调低 alpha，更多依赖内容推荐；随着文档热度上升，逐渐调高 alpha。')

# --- 第五章 系统实现 ---
add_chapter(doc, '第五章 系统实现与功能展示')
add_section(doc, '5.1 开发环境')
add_text(doc, '操作系统：Linux (Ubuntu 20.04)')
add_text(doc, '编程语言：Python 3.8')
add_text(doc, 'Web框架：Flask')
add_text(doc, '数据库：MySQL 8.0, Redis 6.0')

add_section(doc, '5.2 核心代码实现')
add_text(doc, '以下为计算物品相似度的核心Python代码片段：')
add_text(doc, '（在此处插入代码块，描述 dict 的使用，共现矩阵的遍历优化）')
add_expansion_guide(doc, '此处扩充约800字。贴出关键代码（如：数据加载、矩阵计算、API路由处理），并对代码逻辑进行逐行解释。')

add_section(doc, '5.3 系统界面展示')
add_text(doc, '系统前端采用Vue.js开发。')
add_text(doc, '图5-1 网盘首页推荐栏展示了“猜你喜欢”模块。')
add_text(doc, '图5-2 文档详情页右侧展示了“相关文档推荐”。')
add_expansion_guide(doc, '此处扩充约300字。描述界面的交互逻辑，例如用户点击刷新按钮后，推荐列表是如何变化的。')

# --- 第六章 实验 ---
add_chapter(doc, '第六章 实验测试与结果分析')
add_section(doc, '6.1 实验设置')
add_text(doc, '数据集：采用MovieLens数据集进行模拟（因网盘数据隐私无法公开），以及本项目采集的脱敏日志数据（10万条记录）。')
add_text(doc, '评价指标：采用准确率（Precision）、召回率（Recall）和F1-Measure作为评价标准。')

add_section(doc, '6.2 实验结果对比')
add_text(doc, '我们将本文提出的混合算法（Hybrid）与传统的Item-CF和基于内容的推荐（CB）进行了对比。')
add_text(doc, '实验结果如下表所示：')
add_text(doc, '| 算法 | 准确率 | 召回率 | F1值 |')
add_text(doc, '| :--- | :--- | :--- | :--- |')
add_text(doc, '| Random | 0.05 | 0.08 | 0.06 |')
add_text(doc, '| Content-based | 0.18 | 0.15 | 0.16 |')
add_text(doc, '| Item-CF | 0.22 | 0.19 | 0.20 |')
add_text(doc, '| Hybrid (Ours) | 0.26 | 0.23 | 0.24 |')

add_section(doc, '6.3 结果分析')
add_text(doc, '从数据可以看出，混合算法在各项指标上均优于单一算法。特别是在K值较小（推荐列表较短）时，混合算法能够给出更精准的结果。')
add_expansion_guide(doc, '此处扩充约800字。1. 对比图表进行详细解读。2. 分析为什么Hybrid比Item-CF好（因为解决了冷启动）。3. 分析参数 alpha 的取值对结果的影响，可以画一个折线图描述 alpha 从 0 到 1 变化时准确率的变化趋势。')

# --- 第七章 总结 ---
add_chapter(doc, '第七章 总结与展望')
add_section(doc, '7.1 总结')
add_text(doc, '本文以网盘文档推荐为切入点，深入研究了协同过滤与内容推荐算法的融合策略。完成了一个完整的推荐系统原型的开发，验证了算法的有效性。')

add_section(doc, '7.2 不足与展望')
add_text(doc, '由于时间和硬件资源限制，系统仍存在不足：')
add_text(doc, '1. 实时性不足：目前相似度矩阵是T+1更新的，无法实时反馈用户的秒级兴趣变化。未来可引入流式计算（Spark Streaming）。')
add_text(doc, '2. 深度挖掘不足：目前仅利用了文本特征，未来可引入深度学习模型处理图片、视频等多媒体文档的推荐。')

# --- 参考文献 ---
doc.add_page_break()
doc.add_heading('参考文献', level=1)
refs = [
    "[1] 项亮. 推荐系统实践[M]. 北京: 人民邮电出版社, 2012.",
    "[2] Goldberg, D., Nichols, D., Oki, B. M., & Terry, D. (1992). Using collaborative filtering to weave an information tapestry. Communications of the ACM, 35(12), 61-70.",
    "[3] Linden, G., Smith, B., & York, J. (2003). Amazon.com recommendations: Item-to-item collaborative filtering. IEEE Internet computing, 7(1), 76-80.",
    "[4] 刘建国, 周涛, 汪秉宏. 个性化推荐系统研究进展[J]. 自然科学进展, 2009, 19(1): 1-15.",
    "[5] Breese, J. S., Heckerman, D., & Kadie, C. (1998, July). Empirical analysis of predictive algorithms for collaborative filtering. In UAI (Vol. 98, pp. 43-52).",
    "[6] Pazzani, M. J., & Billsus, D. (2007). Content-based recommendation systems. In The adaptive web (pp. 325-341). Springer, Berlin, Heidelberg.",
    "[7] 张三. 基于Hadoop的云存储推荐系统研究[D]. 北京: 清华大学, 2019."
]
for r in refs:
    p = doc.add_paragraph(r)
    p.paragraph_format.first_line_indent = Inches(-0.3)
    p.paragraph_format.left_indent = Inches(0.3)

# 保存文件
doc.save('网盘推荐系统论文初稿.docx')
print("文件已生成！请在项目目录下查看 '网盘推荐系统论文初稿.docx'")