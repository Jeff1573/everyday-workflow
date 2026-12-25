# 技能与独立安装

| 目录 | 何时使用 |
| --- | --- |
| [wish](../wish/SKILL.md) | Wish 3.0 先核实再请确认，图文展示推荐后再问整版，无需绘图插件 |
| [idea-to-spec](../idea-to-spec/SKILL.md) | 方向确认后解决剩余歧义 |
| [page-design](../page-design/SKILL.md) | Page Design 2.0 明确的交互预览请求，运行、看图、修正、复验 |
| [done](../done/SKILL.md) | Done 2.1 交付汇总及演示，复用已有浏览器或测试工具，无需独立 demo 技能 |
| [everyday-init](../everyday-init/SKILL.md) | 初始化、检查、升级与卸载，需要完整发布目录 |

单独分享 Wish、Page Design 或 Done 时只需复制对应技能文件夹。个人全局安装可将选定文件夹放在 ~/.claude/skills/ 或 ~/.agents/skills/，已有同名文件请先比较，勿覆盖。重启会话后可手动输入 /wish、/done 或 $wish、$done。单独安装不包含完整调度入口。默认项目安装不改全局目录。
初始化本身在发布目录执行，不要求预先安装全局 everyday-init。

Page Design 2.0 仅需 page-design/SKILL.md。截图和操作复测需要可运行的浏览器及能查看图像的客户端。只安装技能时，自动发现取决于客户端设置。已有项目若固定了同名版本，请对照团队约束，在个人入口仅补入新版的视觉复核步骤。勿发布本地参考资料或项目截图。
