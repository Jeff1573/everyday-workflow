# Everyday Workflow 3.2
@.everyday/workflow.md
@.everyday/project.md
@.everyday/principles.md
@.everyday/risk-levels.md
@.everyday/ui-design.md

初步想法或完善需求先通过 Skill 调用 wish，复杂需求先按 Wish 3.0 做只读调研。先用一句话说清建议，按内容和显示能力选择一张关键示意图或短表；无法渲染就用短箭头或分行文字，简单问题不强行作图。核实关键事实后才请确认整版，不提前实施。明确任务直接分级。每次功能或修复完成并尝试验证后，最终答复前通过 Skill 调用 done 一次。技能不可用时读取 .claude/skills 下对应的 SKILL.md 并说明实际方式。
Done 2.0 内含演示。默认只写「变化、怎么用、验证」三行，正文不超过 100 字，图片与链接另列。保留失败、风险与未测范围，尊重用户和项目的特定格式。界面改动用安全样例在真实运行页面走通关键操作，主动获取并附上结果截图；纯后端给脱敏实测输入输出。复用可信证据，无法截图说明原因及复验步骤，不伪造、不泄露敏感信息。

## 单一调度规则
用户要求和项目个性化规则优先。手动技能未列在自动列表时，按需读取项目或用户目录的 .claude/skills/<名称>/SKILL.md（Claude）或 .agents/skills/<名称>/SKILL.md（Codex），缺失才回退到工作流正文。一个阶段只有一个主技能，项目同名优先于全局。辅助技能只提供所需信息，不接管流程、不递归调度、不重复提问或汇报。冲突无法消解时停用有争议的自动调用，说明原因。
- 初步想法只由 wish 主持。Wish 3.0 静默核实，保留每个原始痛点。先在正文用自然短句和界面示意或流程图展示完整推荐，技术选择自行判断，不先弹选项。关键证据缺失先补证，仍有阻碍只问一个必要问题。否则只问一次是否确认整版并停下。局部选择不算定稿。reframe 仅辅助，grilling 仅按明确要求追问。确认整版不等于授权开发。
- 纯文案、间距且行为不变按 L1 直接修改并检查，跳过所有设计技能。新页面、整体重排、主路径或共享外观变化由 page-design 主持一次预览和选择，已批准不重复。Stark 和 UI UX Pro Max 仅作为可选参考。
- 跨模块设计由 architect 主持，按需参考 domain-modeling、codebase-design。明确授权后 implement 主持实施，tdd 辅助验证。to-tickets 仅按要求拆分。
- 验证尝试后只用 done 收尾一次，demo 合并在内。仅用户明确要求 /bro、$bro 或说人话时用 bro 改写上一条，不再调用 done。session-distill、weekly-report 仅按需手动调用。
