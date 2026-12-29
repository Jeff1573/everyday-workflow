# Understand 1.0 · 本地存储

Python 3.10+，无第三方依赖。把整个 understand 目录复制到客户端技能目录即可独立使用，自动触发还需要宿主工作流明确授权。默认从当前目录推断项目，可用 --project 指定根目录。Git worktree 共用 Git 公共目录标识，独立克隆分开，无 Git 按目录分开。

在 ~/.local/share/everyday/knowledge/<项目标识>/ 下，每条记录单独存放 records/<id>.json，索引 index.html 可离线使用。客户端、分支、提交基线及业务内容相同则幂等，内容改变另存一条。并发写入经操作系统锁串行化，索引原子替换。写入中断后如记录已保存可运行 python scripts/center.py rebuild --project <目录> 恢复。浏览器已打开时刷新一次。只展示成功交接过的记录，不能推断已部署版本。

fields 六格依次为名称、含义、来源、规则、影响、证据。questions 三格为问题、直接回答、边界或反例。checks 四格为场景、输入与动作、预期、实际及限制。evidence 两格为核对项和定位。每格非空，最长 3000 字符。私有项目可在本机项目知识目录使用自己信任的 center.local.html 覆盖展示，保留一个 __RECORDS__ JSON 数据槽。不要使用第三方不可信模板。独立分享仅复制技能目录，不带用户知识目录。
