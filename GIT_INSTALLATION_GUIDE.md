# Git 安装和配置指南

## 1. 下载 Git

### 官方下载地址
- **官方网站**: https://git-scm.com/download/win
- **直接下载链接**: https://github.com/git-for-windows/git/releases/latest

### 推荐版本
下载最新的 64-bit Git for Windows Setup 版本

## 2. 安装步骤

### 2.1 运行安装程序
1. 双击下载的 `.exe` 文件
2. 点击 "Next" 开始安装

### 2.2 选择安装位置
- 默认位置: `C:\Program Files\Git`
- 或选择自定义位置

### 2.3 选择组件（推荐默认选项）
- ✅ Windows Explorer integration
- ✅ Git Bash Here
- ✅ Git GUI Here
- ✅ Associate .git* configuration files with the default text editor
- ✅ Associate .sh files to be run with Bash

### 2.4 选择默认编辑器
- 推荐选择 "Use Visual Studio Code as Git's default editor"
- 或选择其他你熟悉的编辑器

### 2.5 调整 PATH 环境（重要！）
- ✅ **选择**: "Git from the command line and also from 3rd-party software"
- 这样可以在 CMD、PowerShell 和其他终端中使用 Git

### 2.6 选择 HTTPS 传输后端
- 推荐: "Use the OpenSSL library"

### 2.7 配置行尾转换
- 推荐: "Checkout Windows-style, commit Unix-style line endings"

### 2.8 配置终端模拟器
- 推荐: "Use MinTTY (the default terminal of MSYS2)"

### 2.9 其他选项（使用默认值）
- Default (fast-forward or merge)
- Git Credential Manager
- Enable file system caching
- Enable symbolic links

### 2.10 完成安装
点击 "Install" 开始安装，完成后点击 "Finish"

## 3. 验证安装

### 3.1 打开新的命令提示符（CMD）
**重要**: 必须打开新的 CMD 窗口，旧窗口不会识别新安装的 Git

### 3.2 检查 Git 版本
```bash
git --version
```

应该显示类似: `git version 2.43.0.windows.1`

## 4. 配置 Git

### 4.1 设置用户名和邮箱
```bash
git config --global user.name "你的名字"
git config --global user.email "你的邮箱@example.com"
```

### 4.2 配置中文显示（可选）
```bash
git config --global core.quotepath false
git config --global gui.encoding utf-8
git config --global i18n.commit.encoding utf-8
git config --global i18n.logoutputencoding utf-8
```

### 4.3 验证配置
```bash
git config --list
```

## 5. 推送项目到 GitHub

安装完成后，在 VSCode 中打开新的终端，然后执行以下命令：

### 5.1 初始化 Git 仓库
```bash
git init
```

### 5.2 添加远程仓库
```bash
git remote add origin https://github.com/sadasd-gif/ai-pan.git
```

### 5.3 添加所有文件
```bash
git add .
```

### 5.4 创建提交
```bash
git commit -m "Initial commit: AI-powered cloud storage system"
```

### 5.5 推送到 GitHub
```bash
git branch -M main
git push -u origin main
```

## 6. 可能遇到的问题

### 问题 1: 推送时需要认证
**解决方案**: 使用 Personal Access Token (PAT)

1. 访问 GitHub: https://github.com/settings/tokens
2. 点击 "Generate new token (classic)"
3. 选择权限: `repo` (完整仓库访问权限)
4. 生成并复制 token
5. 推送时使用 token 作为密码

### 问题 2: 文件太大无法推送
**解决方案**: 创建 `.gitignore` 文件排除大文件

```bash
# 排除常见的大文件和临时文件
node_modules/
target/
*.log
*.class
.idea/
.vscode/
```

### 问题 3: 远程仓库已存在内容
**解决方案**: 先拉取再推送

```bash
git pull origin main --allow-unrelated-histories
git push -u origin main
```

## 7. 创建 .gitignore 文件

建议在项目根目录创建 `.gitignore` 文件：

```gitignore
# Java
target/
*.class
*.jar
*.war
*.ear
.mvn/

# IDE
.idea/
.vscode/
*.iml

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
.env

# Node
node_modules/
npm-debug.log*

# Logs
*.log
logs/

# OS
.DS_Store
Thumbs.db

# Temporary files
*.tmp
*.bak
*.swp
*~
```

## 8. 下一步

安装完成后，请在 VSCode 中：
1. 关闭当前终端
2. 打开新终端（Ctrl + `）
3. 告诉我已准备好，我将继续帮你推送项目到 GitHub

## 快速参考

### 常用 Git 命令
```bash
git status              # 查看状态
git add .               # 添加所有文件
git commit -m "消息"    # 提交更改
git push                # 推送到远程
git pull                # 拉取远程更改
git log                 # 查看提交历史
git branch              # 查看分支
```

### 紧急情况
如果遇到问题，可以使用：
```bash
git reset --hard        # 重置所有更改（谨慎使用）
git clean -fd           # 清理未跟踪的文件