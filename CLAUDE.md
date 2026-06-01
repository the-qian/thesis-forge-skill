# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

Thesis Forge 是一个 Claude Code Skill，用于全流程自动生成计算机专业毕业设计源码和毕业论文。用户只需提供课题名称、技术栈偏好、功能模块方向，其余由 AI 自动完成。

## 常用命令

```bash
# 批量生成论文所需全部图片（需先在 config/image-generate.py 中填入 API Key）
python scripts/generate_image.py --batch

# 单张生成图片
python scripts/generate_image.py "提示词" 文件名

# 合并所有论文章节为完整版 Markdown 并转 Word
bash scripts/merge_thesis.sh
```

## 架构

### 三阶段工作流

1. **阶段一** — 在当前对话中逐文件生成完整毕设源码，保存到 `sql/` `backend/` `frontend/`
2. **阶段二** — 逐章生成毕业论文（8章 Markdown），保存到 `thesis/`，图片位置仅放占位符
3. **阶段三** — 论文完成后统一批量生图（`python scripts/generate_image.py --batch`），再合并转 Word

### 核心文件

| 文件 | 用途 |
|------|------|
| `SKILL.md` | 技能定义入口，包含完整工作流说明 |
| `config/project.yaml` | 课题参数（topic/tech_stack/modules），空则触发需求收集 |
| `config/api.yaml` | 生图方案 + 提示词模板 |
| `config/image-generate.example.py` | 生图模板（参考用，实际代码由用户项目提供） |
| `templates/prompts.md` | 阶段一/阶段二的提示词模板变量 |

### 关键约定

- **代码与论文必须自洽**：论文中引用的表名、接口、代码片段必须与阶段一实际生成的源码一致
- **架构决策由 AI 自行决定**：数据库表结构、API 设计、页面布局等不需要反复向用户确认
- **只有遇到真正无法判断的歧义时才问用户**（如"管理系统还是小程序"这类方向性问题）
- **技术栈自动推断**：管理系统类用 Spring Boot + Vue + MySQL，电商类加 Redis，数据分析类用 Python Flask + ECharts 等
- **生图功能可选**：`config/api.yaml` 中 `enabled: false` 时图表用文字描述替代
