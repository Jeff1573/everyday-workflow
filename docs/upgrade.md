# 更新与移除

在项目之外获取目标版本，先备份个人配置到工作区外。查看 VERSION、CHANGELOG.md 和安装脚本。以下命令从发行目录执行。

```sh
python everyday-init/scripts/install.py "/path/to/project" --check
python everyday-init/scripts/install.py "/path/to/project"
python tests/test_install.py
```

第一条检查版本与冲突，第二条安装或更新，第三条在临时项目测试。2.0 用 .everyday/managed.json 校验原有受管文件，重复运行不会反复追加排除项。个人偏好写入 .everyday/project.md，安装器原样保留。不要把密钥放入这些文件。安装器不应对不可信项目或来历不明的清单执行。

## 从 1.1 迁移

1. 原入口、交接记录和工作流先留副本。比对旧 workflow.md 与新版，提取个人差异到 project.md。保留团队原文。
2. 预检如报冲突，只手动迁出已备份且确认属于个人的冲突文件。若原文件由团队跟踪，勿移除或取消跟踪，改由人工合并到本地入口，避免重复加载旧版。已有 AGENTS.md 可保留，检查是否含旧版引导。
3. 再预检和安装。重开会话检查版本、权限、技能和团队原规则。需要回退时，先按下文卸载，恢复备份。安装中断时先核对残留文件再重试。

## 卸载

```sh
python everyday-init/scripts/install.py "/path/to/project" --uninstall --check
python everyday-init/scripts/install.py "/path/to/project" --uninstall
```

只移除清单中未修改的受管文件和清单，保留个人偏好、进度、空目录与本地 Git 排除项。已修改的文件会阻止卸载，先备份和比对。若以后要把这些路径转为团队文件，另行检查本地排除项。Git worktree 可共享排除文件，规则只隐藏对应路径，不能阻止强制暂存。

## 升至 3.8

预检 global_install.py 列出的所有目标。确认定制内容位于托管块外，备份后安装。旧项目保持原规则，禁止落盘时跳过归档。回退全局入口与变更文件时使用该次安装备份，保留个人知识目录。
