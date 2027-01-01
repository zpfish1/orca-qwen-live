# Orca Qwen Live

在 Orca 侧栏和千问实时对话，向当前项目的 Codex、Antigravity 与 Hermes 聊天派发任务。支持按名称读取结果和分批汇总。

**预览版。** 本仓库使用 [Hermes Qwen Live](https://github.com/zpfish1/hermes-qwen-live) 的 Python 语音模块与已保存的凭据。请先完成该项目的安装和首次通话，随后可关闭 Hermes 桌面。Windows 原生 CLI 和真实语音尚未实机验证。

[下载预览包](https://github.com/zpfish1/orca-qwen-live/releases/download/v0.3.4-beta.2/orca-qwen-live.zip) · [MIT 许可](LICENSE) · [版本记录](CHANGELOG.md) · [音频调优](TUNING.md) · [隐私](SECURITY.md) · [上游声明](NOTICE.md)

## 安装

准备支持开发插件、trusted-worker 和原生聊天的 Orca，插件声明最低版本 1.4.300。先在 Windows 安装需要的 Agent 并分别登录。打开 Orca 和测试项目，确认能手动给对应聊天发送消息。此处需要支持 agent 子命令的 Orca **命令行程序**，不要随意选同名桌面程序。


将本仓库下载解压，在含 configure.py 的目录打开终端。配置脚本会检查 CLI，运行离线测试，写入仅含本机路径的 orca-live/runtime.json。请勿分享此文件。Windows 需真实 .exe，不支持 .cmd 或 WSL 包装器。

### Windows PowerShell

~~~powershell
$repo = 'C:\QwenLive\hermes-src'
& "$repo\venv\Scripts\python.exe" .\configure.py $repo (Get-Command orca.exe).Source
~~~

### macOS

根据实际位置调整已打补丁的 Hermes 源码路径与解释器。

~~~sh
repo="$HOME/.hermes/hermes-agent"
"$repo/venv/bin/python" configure.py "$repo" "$(command -v orca)"
~~~

1. 看到 Orca CLI ready 后，在 Orca 设置 → 插件 → 开发文件夹，加载 `本仓库下的 orca-live 目录`（含 orca-plugin.json）。确认来源后授权并启用。此插件能运行本机进程和给 Agent 派发任务。
2. 点底部「实时通话」，打开右侧「千问实时通话」。先选「仅对话」，测试听说和打断。勿让两个客户端同时占用麦克风。
3. 选择当前项目的聊天，刷新会话，核对目标。多会话时手动选定。更换项目后重新打开通话并复核。Windows 要用同一系统用户和 Hermes 默认配置，其他配置档的密钥可能无法读到。
4. 建议先用「每次确认」，再试「只读自动」。后者按文字规则判断，可能误判。「直接派发」可授权同句任务，「确认执行」可放行当前待办。共享空间注意外放误触发。「全部自动」只涉及派发，各 Agent 内部权限独立，保留文件和命令审批。

## 5　验收和故障处理

| 测试 | 预期 |
|---|---|
| 仅对话，连续讲 30 秒，中途插话三次 | 无明显反复清队列，外放时未说话不会频繁误停 |
| 让 Codex、Antigravity、Hermes 分别总结测试项目结构 | 三个可用的原生聊天各有一条新任务。未安装的 Agent 不会出现在列表 |
| 两家完成时说「汇总播报已经完成的结果」 | 先报已有结果。再说「只读 Hermes 的结果」应只读该路，不重新派发 |
| 第一批仍有一家忙时，向空闲两家派新查询 | 两家独立接单。分别要求播报第一批、第二批，检查内容不串批。先在同一通话里验证，不假定跨通话保存历史 |


若配置失败，核实 Orca 的 CLI 支持 agent list 和 agent installed 的本地 JSON 输出，并确认相同系统用户已保存语音凭据。移动目录后重新运行配置脚本。

## 回退

挂断通话，在插件设置里禁用并移除开发文件夹。原听写功能不受影响。卸载插件不会删除 Hermes 凭据。
