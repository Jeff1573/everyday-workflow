# Everyday Workflow 3.12

给 Claude Code 和 Codex 的个人项目工作流。[Wish 3.0](wish/SKILL.md) 对简单想法直接起草，对复杂想法先做只读调研、比较复用和自建方案，用流程图、简表或短文字给出待确认草案。明确任务按影响选择步骤，[Done 2.1](done/SKILL.md) 在交付时说明使用方法、附上实测证据。无需另装第三方技能。

Wish 3.0 静默核实，保留每个原始痛点。先在正文用自然短句和界面示意或流程图展示完整推荐，技术选择自行判断，不先弹选项。关键证据缺失先补证，仍有阻碍只问一个必要问题。否则只问一次是否确认整版并停下。局部选择不算定稿。

[Bro 2.0](bro/SKILL.md) 可单独分享。可选项目层使用根目录 `.page-design.local.md`，先确认 Git 已忽略此文件。分享时仅复制 page-design 目录。跨页面审查附[覆盖检查器](page-design/cross.py)，按动作核对保存、恢复、重复录入和 Excel 依赖。手动 /bro、$bro 或说人话只读 bro 指南，改写上一条，跳过交付模板。首句给结论，最多三点，默认百字以内，保留关键风险和证据来源。Done 自动收尾只报一次，首句讲用户收益，定制字段各用短句，不重复背景。

[Page Design 4.0](page-design/SKILL.md) 可单独分享。按任务识别界面变化，先核对产品价值与成熟交互，再独立演示、看图与复测。配套[检查器](page-design/check.py)可核对预览记录及截图配对，详见[使用示例](docs/guide.md)。

按完整业务能力自动更新「动手理解」，自动播放轻量立体讲解，用传输、行变化、比对、数值或流程动画演示变化，可暂停、单步、重播，简单改动只汇总。详见 [Understand 4.0](understand/SKILL.md) 在功能完成并尝试验证后，由当前会话发布脱敏业务说明，再交 Done 附本地产品知识中心链接。多会话、同仓库 worktree 自动汇总。无需服务或插件。只读对话跳过，受限环境需有个人知识目录写入权限。详见[本地存储说明](understand/references/record.md)。

完整分享请复制整个 page-design 目录。先按用户范围和项目约束确定交付物，再做去重、替代比较、独立审查与本机经验检索。支持 [Understand 联动](docs/page-design.md)，不依赖外部插件。

## 完整版
全局运行 python global_install.py 预检，加 --apply 安装。已有扩展保留，核心技能如有差异需核对后加 --replace-core。单独维护某个技能时可加 --keep-skill 技能名跳过该目录。备份在用户目录 .local/share/everyday/backups。项目安装可单独使用。
[调度规则](everyday-init/references/workflow.md) 保证每阶段单一主导。扩展是本仓库的轻量指南，默认手动或由主流程读取。第三方 Stark 和 UI UX Pro Max 仅在已有安装时参考，不捆绑外部代码。旧版强制所有页面改动先预览的个人规则需自行核对。

## 在目标项目里对助手说

> 请从 https://github.com/Jeff1573/everyday-workflow 安装 Everyday 3.12 到当前项目，仅个人本地生效。先查看完整仓库里的 everyday-init/SKILL.md 和安装脚本，预检后再安装。保留我的规则和进度，遇到冲突先停止。不要改全局设置或提交。

也可把完整发布仓库放在项目外，在发布目录运行以下命令。需要 Python 3.10+ 和 Git。把路径换成目标项目根目录。

```sh
python everyday-init/scripts/install.py "/path/to/project" --check
python everyday-init/scripts/install.py "/path/to/project"
```

预检不写入。安装只写个人入口、项目内技能和规则。Git 项目先写本地 info/exclude，再验证目标文件已被忽略。已有团队 AGENTS.md 时用 AGENTS.override.md 引用它。已有同名定制文件会停止。非 Git 目录日后建仓必须在首次暂存前重新运行安装。旧版用户先看[升级与卸载](docs/upgrade.md)。

## 新会话怎么用

| 你说 | 预期行为 |
| --- | --- |
| 我想做个能提醒我给植物浇水的小工具，帮我完善想法 | Wish 用一句建议和必要的示意说明体验，等整版确认 |
| 把保存按钮文字改成保存草稿 | 确认不改变实际行为后按 L1 检查显示 |
| 一次改多行数据，允许覆盖已有内容 | 至少 L3，确认写入边界和验收条件 |
| 汇总本次开发 | Done 三行说明变化、怎么用、验证，界面有实图，后端有实测样例 |

重新打开目标项目会话，核对版本和实际使用的规则路径。用一次小改检查是否真的调用 Done。安装不等于自动执行保证，客户端权限、其他指令和技能冲突都可能改变行为。

[使用指南](docs/guide.md) · [分流说明](docs/workflow.md) · [技能清单](docs/skills.md) · [方法来源](docs/sources.md) · [更新记录](CHANGELOG.md)
