# 技能与独立安装

| 目录 | 何时使用 |
| --- | --- |
| [wish](../wish/SKILL.md) | Wish 3.0 先核实再请确认，图文展示推荐后再问整版，无需绘图插件 |
| [idea-to-spec](../idea-to-spec/SKILL.md) | 方向确认后解决剩余歧义 |
| [page-design](../page-design/SKILL.md) | Page Design 4.0 识别用户可见改动，对标、预览、看图与复验 |
| [done](../done/SKILL.md) | Done 2.1 交付汇总及演示，复用已有浏览器或测试工具，无需独立 demo 技能 |
| [everyday-init](../everyday-init/SKILL.md) | 初始化、检查、升级与卸载，需要完整发布目录 |

单独分享 Wish、Page Design 或 Done 时只需复制对应技能文件夹。个人全局安装可将选定文件夹放在 ~/.claude/skills/ 或 ~/.agents/skills/，已有同名文件请先比较，勿覆盖。重启会话后可手动输入 /wish、/done 或 $wish、$done。单独安装不包含完整调度入口。默认项目安装不改全局目录。
初始化本身在发布目录执行，不要求预先安装全局 everyday-init。

Page Design 4.0 单独分享请复制整个 page-design 目录。附带同目录的 check.py 可启用文件检查，需 Python 3.10+。截图和操作复测需要可运行的浏览器及能查看图像的客户端。只安装技能时，自动发现取决于客户端设置。已有项目若固定了同名版本，请对照团队约束，保留项目约束与审批，统一由 4.0 做设计判断，在个人入口补入产品对标和证据检查。勿发布本地参考资料或项目截图。

## Understand 4.0

可单独复制 understand 目录。离线生成深色科技风讲解，按业务选择镜头，支持录入旧版数据和手动回放。解释字段与反例。自动交接依赖宿主授权，脚本、离线页面和记录格式随包提供，私有记录保存在用户目录。
