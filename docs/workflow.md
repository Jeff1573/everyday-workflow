# 调度顺序

1. 只读请求保持只读。初步需求交给 Wish 3.0，简单的直接起草，复杂的先做可控的只读探索。影响选择的事实缺失时先说明证据缺口与下一步，不请求确认。先用一句话说清建议，按内容和显示能力选择一张关键示意图或短表；无法渲染就用短箭头或分行文字，简单问题不强行作图。用户确认并要求细化后才按需用 idea-to-spec。明确工作跳过构思。
2. [开发原则](../everyday-init/references/principles.md)贯穿始终。按[风险分级](../everyday-init/references/risk-levels.md)取最高级，范围扩大再判断。只增加已有批量弹窗的快捷键可以是 L2，首次允许一次修改多条记录至少 L3。
3. [页面规则](../everyday-init/references/ui-design.md)独立判断是否预览。交付前完成团队规定的测试、审查和验收，在最终汇报前用 Done 2.1 补齐演示证据并只汇报一次。不会自行提交、发布或发送。
4. [完整指南](../everyday-init/references/workflow.md)内的名称可代表说明章节，不能据此声称调用了独立技能。

## 功能完成

- 功能收尾必须自动归档。Understand 4.0 按完整业务能力判断，先列出已有主题。按业务选择演示，默认自动播放、轻量立体运镜、聚焦关键变化，每幕一个结论。复杂分支、计算或跨步骤功能在交接 JSON 附 lesson、逐场景动画 animations 和正常、反例，播放并核对结果，复用同一主题键更新动手理解。简单操作只汇总。每次完成功能（含独立小功能）或行为修复且尝试验证后，先实际读取 understand/SKILL.md 并执行其中的 center.py publish，再由 done 统一汇报一次并附本地产品知识中心链接，无需用户点名或另行提醒。Claude 读取 ~/.claude/skills/understand，Codex 读取 ~/.agents/skills/understand，项目同名优先。在允许本地写入时授权此步骤仅写入个人 ~/.local/share/everyday/knowledge/，多个会话独立提交并自动合并。只读问答、未实施、纯展示调整或禁止写入时不归档。无权限、执行失败如实说明，不冒报成功。
