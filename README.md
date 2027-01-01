# Orca Qwen Live

在 Orca 侧栏和千问实时对话。可以只聊天，也可以在当前项目里点名 Codex、Antigravity 或 Hermes 分工，按批次查看进度和播报结果。

**v0.3.4-beta.3** · [下载最新源码 ZIP](https://github.com/zpfish1/orca-qwen-live/archive/refs/heads/main.zip) · [版本记录](CHANGELOG.md) · [Windows 配置](#windows) · [macOS 配置](#macos) · [已安装用户](#upgrade)

## 先准备 Hermes

1. 在同一台电脑、同一系统用户下安装 [Hermes Qwen Live](https://github.com/zpfish1/hermes-qwen-live)。先在 Hermes 保存语音凭据并成功通话一次，挂断后可以退出 Hermes 桌面。保留打过补丁的源码和 Python 环境。
2. 安装支持开发插件和原生聊天的 Orca。插件声明最低版本为 1.4.300，Windows 验证版本为 1.4.329。打开 Orca 和测试项目，再按平台运行下面的命令。派发任务前，先让要使用的智能体分别登录并能在 Orca 内访问。
3. 克隆本仓库，或将 ZIP 内含 `configure.py` 的文件夹改名为 `orca-qwen-live`。示例将它和 `hermes-qwen-live` 并排放在 `QwenLive` 目录中。

**先选对语音配置。** 密钥存在名为 `ali` 的本机智能体时，在配置命令末尾加 `--profile ali`。使用其他智能体就换成实际配置档名称。使用 Hermes 默认配置时省略这个参数。它只决定从哪里读取语音凭据。任务发给谁，由侧栏的「当前项目 · 默认目标」和你的指令决定。

<a id="upgrade"></a>
## 已安装用户怎么更新

先挂断通话并等已派发任务结束。使用 Git 时，在插件仓库根目录执行 `git status --short`，确认本地修改已妥善保留后执行 `git pull --ff-only`。使用 ZIP 时先解压到新目录，保留旧版。

- 若原有默认配置已能通话，原格式的 `runtime.json` 仍然可用。使用指定配置档、切换系统或移动目录时，按下方命令重新运行配置脚本。
- 在 Orca 中重新加载该开发插件。若换了路径，移除旧开发文件夹的注册，再选择新目录。重开通话面板并点「刷新会话」。不要从其他电脑复制凭据、虚拟环境或运行配置。

<a id="windows"></a>
## Windows

打开 PowerShell 7。示例使用名为 `ali` 的本机配置档。路径要指向打过补丁的 Hermes 源码。

~~~powershell
Set-Location C:\QwenLive\orca-qwen-live
$repo = 'C:\QwenLive\hermes-qwen-live\hermes-src'
$cli = (Get-Command orca.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
& "$repo\venv\Scripts\python.exe" .\configure.py $repo $cli --profile ali
~~~

**Windows 排错**　若找不到 `orca.exe`，确认 Orca 原生 CLI 已安装并在 PATH 中，或把 `$cli` 改成它的完整路径。需要支持 `agent installed` 和 `agent list` 的原生可执行文件。脚本不接受 `.cmd` 或 WSL 包装器。若输入设备打不开，检查 Windows 的「隐私和安全性 → 麦克风」与默认录音设备。

<a id="macos"></a>
## macOS

打开终端。以下示例使用默认配置。若语音凭据保存在指定智能体里，在最后一行加上相应的 `--profile` 参数。

~~~sh
cd "$HOME/QwenLive/orca-qwen-live"
repo="$HOME/QwenLive/hermes-qwen-live/hermes-src"
"$repo/venv/bin/python" ./configure.py "$repo" "$(command -v orca)"
~~~

**macOS 排错**　已调通的 Mac 可以继续使用原有路径，只需将 `repo` 指向当前已打补丁的源码。若 CLI 找不到，检查 `command -v orca` 是否返回真实文件路径。若无法录音，检查「系统设置 → 隐私与安全性 → 麦克风」，并检查默认输入设备和 PortAudio。

## 两个平台共用的启动步骤

1. 看到 `Orca CLI ready` 后，在 Orca 打开 **设置 → 插件 → 开发文件夹**，选择仓库内含 `orca-plugin.json` 的 **orca-live** 子目录。此插件使用本机进程、读取当前工作区并可派发任务，核实来源和权限后再启用。
2. 在底部点 **实时通话** 打开「千问实时通话」。先选 **仅对话 · 不派发**，点「刷新会话」再开始通话。试着让千问简短问候，然后在它回复时插话。避免两个客户端同时使用麦克风。
3. 需要派发时选中当前项目的目标聊天，建议先选 **每次确认**。有多个会话时手动选定目标。切换项目后重开面板并核对新目标，挂断不会撤销已经派发的任务。
4. 如果提示检查本机千问语音配置，确认填写密钥的 Hermes 智能体、配置命令和系统用户一致。只看到「未添加」时，回到 Hermes 的智能体详情，点 **⋯ → 在新窗口中打开智能体 → 语音**，在 Qwen Live 下保存后刷新 Orca。

### 凭据和任务权限

- 脚本先验证 CLI、音频和配置档隔离，再生成 `orca-live/runtime.json`。其中只有本机路径和可选的配置档名。每次检测和通话都向同一个 Hermes 配置档读取语音凭据，指定的配置档缺失或未设置时请修正配置。
- 「只读自动」依赖文字判断，可能误判。「直接派发」会授权同一句话中的任务，单独说「确认执行」可以放行当前待办。「全部自动」只针对本次通话的派发，保留各智能体自己的权限审批。
- 音频、相关对话和播报需要的任务结果会发送给百炼，语音及智能体可能分别计费。请使用无敏感资料的测试项目。不要分享 `runtime.json`、聊天缓存、密钥或完整日志。

## 复测与回退

Windows 上已验证原生 CLI、三种智能体的识别、指定配置档读取与「仅对话」连接。维护者在 Windows 和 Mac 上都已完成实际通话。以下是按需复测的场景，未逐项记录的结果和限制见[调优与复测](TUNING.md)。

| 场景 | 怎么确认 |
|---|---|
| 对话 30 秒，中途插话三次 | 听到回复，能继续对话，检查是否有明显的误停或断音 |
| 指定多个智能体分别概括测试项目 | 核对每个目标聊天和任务数量，只给已选目标派发 |
| 先汇总，再点名读取 | 只播报已经完成或点名的结果，检查是否误发新任务 |
| 第一个批次还有任务运行时，给空闲目标新任务 | 在同一通话内分别请求两个批次的结果，核对内容和归属 |

回退时结束通话，在插件设置里禁用并移除新开发文件夹，按需重新加载旧目录。移除插件不会删除 Hermes 的凭据。

[MIT 许可](LICENSE) · [上游声明](NOTICE.md) · [隐私与故障报告](SECURITY.md)
