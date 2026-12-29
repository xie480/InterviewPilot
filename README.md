# InterviewPilot

Windows 上的中文面试备战 Skill。告诉它“我周五有后端一面，今天能练 45 分钟”，它会按 JD、简历和已有训练证据分配时间。多个轮次可以共用一次知识训练，项目追问按场次保留。用户发起才运行，没有后台任务。

## 在 Codex 中使用

需要 Windows、Python 3.11+ 和支持 Skills 的 Codex。运行时仅依赖 Python 标准库和系统 DPAPI。在仓库内可直接让 Codex 阅读 [SKILL.md](SKILL.md) 并按它执行。要安装到个人 Skills 目录，在仓库根目录用 PowerShell 执行以下命令。目录已存在时先核对，避免覆盖。

```powershell
$target = Join-Path $HOME '.agents\skills\interview-pilot'
if (Test-Path -LiteralPath $target) { throw '目标已存在' }
New-Item -ItemType Directory -Path $target -Force | Out-Null
Copy-Item -Path SKILL.md,README.md,agents,references,scripts,tests -Destination $target -Recurse
```

在能发现该 Skill 的新会话里输入以下任一请求。

- “用 $interview-pilot 给我建两场面试档案，按 JD 找出需要源码佐证的经历。”
- “开始备战。我今天还有 40 分钟，先练两家公司都要问的内容。”
- “按第二轮做完整模拟。一次只问一题，结束后统一复盘。”
- “这是我的面试回忆，允许保存这些问答。哪些问题没预测到？”

公司面经搜索、阅读授权源码、分析和主持由 Agent 执行。CLI 负责约束证据、保存原答、排期和校验回执。只有原帖正文可核对才作为原帖记录。断网也可以基于 JD 做带标记的推断。

## 不安装也能验证

在仓库根目录用 PowerShell 7 运行。下面只操作随机生成的 D 盘合成库，结束后恢复当前终端原来的配置。

```powershell
$oldHome = $env:INTERVIEWPILOT_HOME
$oldEncoding = $OutputEncoding
try {
    $OutputEncoding = [Text.UTF8Encoding]::new($false)
    $env:INTERVIEWPILOT_HOME = "D:\Codex\InterviewPilot\demo-$(New-Guid)"
    '{"v":1,"request":"new","rev":0,"action":"init","data":{}}' | python -X utf8 -B scripts/pilot.py
    '{"v":1,"request":"a","rev":1,"action":"archive","data":{"id":"demo","company":"示例公司","department":null,"role":"后端","round":"一面","time":"2035-03-01T10:00:00+08:00","jd":"订单处理","resume":null,"daily":60}}' | python -X utf8 -B scripts/pilot.py
    '{"v":1,"request":"b","rev":2,"action":"analyze","data":{"id":"demo","points":[{"topic":"异步通知","jd":"订单处理","resume":null,"project":"待核实","gap":"未知","scope":"公共","owner":"InterviewPilot","difficulty":"中等","focus":"失败恢复","minutes":20,"sources":[{"kind":"推断","basis":"订单处理"}]}]}}' | python -X utf8 -B scripts/pilot.py
    '{"v":1,"request":"c","rev":3,"action":"plan","data":{"minutes":15}}' | python -X utf8 -B scripts/pilot.py
    '{"v":1,"action":"show","data":{"section":"training_tasks","id":"t1"}}' | python -X utf8 -B scripts/pilot.py
} finally {
    $env:INTERVIEWPILOT_HOME = $oldHome
    $OutputEncoding = $oldEncoding
}
```

预期修订号从 1 到 4，末次独立进程读到 t1 分配 15 分钟，原目标 20 分钟。继续使用时按 [完整协议](references/protocol.md) 传入对应 action 和 data。真实私有资料不要写进 shell 历史。

## 数据边界

默认库为 `%LOCALAPPDATA%\InterviewPilot\private.sqlite3`。可在启动 Codex 前设置 INTERVIEWPILOT_HOME 指向当前账户专用、非仓库、非云同步的绝对目录。变更路径不会迁移旧库。首次使用显式 init。每次写入串行更新整个加密快照，适用于个人文本资料。历史、回执和画像保留在同一库中。

使用 [Windows DPAPI](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata) 当前用户范围。相同账户下的进程可能解密，不能防止同账户恶意程序、历史快照回滚或屏幕泄露。复制数据库到另一台机器不保证能恢复。不自动备份或同步。授权录音只接收已转写文字。聊天、工具输出和其他 Skill 的数据不在该库保护范围内。

## 专项联动和验证

把 BAGU_DRILL_ROOT 设为可信 bagu-drill 根目录。原 Skill 沿用自己的数据路径和授权流程。InterviewPilot 通过 panel 检查场次，Agent 按交接包调用原 CLI，结束后经授权用 recap 回收匹配的答案与判分。没有可用安装时仍能独立建档、分析、模拟和复盘。AlgoDrill 只提供 [离线协议样例](tests/algo.json)，未接入。

```powershell
$env:BAGU_DRILL_ROOT = 'E:\YilenaCode\bagu-drill'
python -X utf8 -B -m unittest discover -s tests -v
```

测试在 D:\Codex\InterviewPilot\acceptance 下创建独立合成库，覆盖子进程重开、竞争写入、密文损坏、多场排期、模拟、复盘、跨域拒绝和专项协议。未设置 BAGU_DRILL_ROOT 会跳过真实联调。测试不依赖个人库，不代表容量验收。新会话发现、真实录音转写、真实用户训练和算法判题未验收。

## 机制参考

[Cracked](https://github.com/nishant-Tiwari24/cracked) 与 [Interview Skill](https://github.com/shengxuan-create/interview-skill) 仓库标示 MIT。[Prepare Interview Pack](https://github.com/qinkio/prepare-interview-pack) 与 [Interview Prep Skill](https://github.com/YadongWang-a/interview-prep-skill) 未确认明确授权。仅参考机制，未复制其代码、提示词或资料。
