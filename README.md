# Everyday Workflow

## 一句话安装（推荐）

在 AI 编程助手中打开**你要开发的项目**，复制下面这一句发给它，无需自己下载或解压。

```text
请帮我在当前项目安装并初始化这个工作流 https://github.com/Jeff1573/everyday-workflow ，保留已有规则，不改业务代码，完成后告诉我怎么验证。
```

助手需要能访问 GitHub 并读写当前项目。安装仅对当前项目生效。若工具要求授权，请先核对项目目录。无法联网时可用下方的[手动安装](#手动安装)。

**给执行安装的 AI**　收到明确的安装请求后，直接获取[初始化说明](https://raw.githubusercontent.com/Jeff1573/everyday-workflow/main/everyday-init/SKILL.md)和[工作流原文](https://raw.githubusercontent.com/Jeff1573/everyday-workflow/main/everyday-init/references/workflow.md)。后者就是说明中的 `references/workflow.md`。先确认两个文件完整可读，再按说明接入当前项目。不要运行远程脚本、覆盖已有配置或修改全局设置。完成后检查入口和交接记录，报告实际改动。若缺少权限或文件，说明卡在哪一步。

**验证**　新开对话问「当前工作流版本和项目下一步是什么？」。应能读到 Everyday Workflow 1.0 和本项目进度。

## 这个工作流能做什么

让 AI 编程助手按任务大小安排工作，用你能亲自验证的结果汇报进度。适合从零开始的新项目，也适合长期维护的老项目。

> **试着说**「导出表格后，带零开头的编号变短了。帮我修好，用一个例子告诉我怎么验收。」
>
> 助手应先复现，再修复和复测。交付时应告诉你编号 `00123` 导出后是否仍为 `00123`、在哪种软件里验证过，以及哪些情况还没测。没有运行过的检查不能写成已通过。

## 手动安装

1. [下载 ZIP](https://github.com/Jeff1573/everyday-workflow/archive/refs/heads/main.zip)，解压到要开发的项目**之外**。也可以用 Git 克隆本仓库。
2. 在编程助手里打开**你自己的项目**。将解压后的 [everyday-init/SKILL.md](everyday-init/SKILL.md) 拖进对话，确保助手也能读取同目录下的 `references` 文件夹。
3. 发送下面这段话。如果工具不支持拖入文件，请在消息中附上 `SKILL.md` 的完整路径。

> 请按这份 SKILL.md 为当前项目初始化 Everyday Workflow。保留已有规则，只做初始化，不改业务代码。结束后告诉我写入了哪些文件，以及下一步怎么试。

如果团队同时使用 Codex 和 Claude Code，请补充「同时接入 Codex 和 Claude Code」。

**验证是否生效**　新开一个对话，问「当前工作流版本和项目下一步是什么？」。预期能读到 Everyday Workflow 1.0 和本项目的进度。若没有，直接说「先读项目根目录的 .everyday/workflow.md 和现有交接记录，再继续」。

## 日常怎么用

| 你说 | 助手应当做什么 |
| --- | --- |
| 先出方案，别改文件 | 梳理需求、关键取舍和验收方式 |
| 把按钮改成“保存” | 小改直接处理，检查结果 |
| 帮我增加会员积分 | 先确认关键业务规则，再拆分、开发、测试和审查 |
| 给我看效果 | 优先展示真实截图、预览或输入输出对比 |
| 说人话 | 简述上条消息，保留风险和未验证项 |
| 检查项目 | 只读检查，按影响说明问题 |
| 保存进度 | 更新交接记录，记录完成项、未测项和下一步 |
| 继续上次工作 | 读取交接记录，对照实际项目状态继续 |

## 支持哪些工具

| 工具 | 如何接入 |
| --- | --- |
| Codex | 使用项目根目录的 AGENTS.md，已有非空 AGENTS.override.md 时优先使用它 |
| Claude Code | 在 CLAUDE.md 中引用共享指南，兼容已有的 .claude/CLAUDE.md |
| DeepSeek 等模型接入的编程工具 | 根据实际客户端支持的规则文件选择入口 |
| 纯聊天工具 | 上传[协作指南](everyday-init/references/workflow.md)和脱敏项目说明，要求本次对话遵循。换对话后可能需要重新上传 |

仓库包含 **1 个初始化技能和 16 节协作指南**。无需运行安装脚本。实际文件读写、自动加载、测试和多模型能力取决于所用客户端和权限。发布前已检查 Codex 技能识别，其他客户端尚未逐一实测。

## 项目里会增加什么

- `.everyday/workflow.md` 保存共享指南，多个工具可以引用同一份。
- `.everyday/STATUS.md` 保存进度。已有交接文档时优先沿用。
- 工具入口文件中增加一段带标记的引用。遇到已有不同版本时应保留原内容并报告冲突。

初始化只针对当前项目。提交前请检查变更，尤其是交接记录中的内部信息。请勿把密钥、客户数据或私人对话写入其中。

**更新**　下载新版后先比较两份指南，确认保留项目定制内容再替换。仓库更新不会自动改动已接入的项目。

**退出**　让助手读取初始化技能，告诉它「移除 Everyday Workflow 入口，保留项目进度和其他规则」。项目之外另行安装的全局技能不受影响。

## 致谢与方法来源

| 作者与原始项目 | 本项目参考的方法 |
| --- | --- |
| [Matt Pocock](https://github.com/mattpocock) · [Skills](https://github.com/mattpocock/skills) | `grill-with-docs`、`to-tickets`、`implement`、`tdd`、`code-review`、`improve-codebase-architecture` |
| [Lauren Tan（poteto）](https://github.com/poteto) · [pstack](https://github.com/cursor/plugins/tree/main/pstack) | `bro`、`reframe`、`architect`、`why`、`interrogate` |

Everyday Workflow 独立整理了中文说明、跨工具初始化和任务分流，并补充决策、演示、项目体检和进度交接。上表列出方法来源，具体行为以本项目的简化指南为准。
