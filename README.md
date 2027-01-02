# 有样

![有样：把资料丢给它，拿到能改字的 PPT。147 套设计模板，免费开源，可商用](docs/images/hero.jpg)

**有样**是装在 [Claude Code](https://claude.com/claude-code) 里的 PPT 工具。把 Word、Excel、PDF、旧 PPT、网页链接或几句话丢给它，它先理清内容，再一页只讲一件事，最后导出 `.pptx`，里面的字都能改。

免费，开源，可以商用，公开使用时[写上来源](#授权)就行。

[看模板](#147-套模板) · [安装](#安装) · [怎么用](#怎么用) · [常见问题](#常见问题)

## 它能帮你做什么

### 字太多，变成一页一件事

![一份七条的会议纪要，变成四页各讲一件事的 PPT](docs/images/before-after.jpg)

### 图表难懂，换个东西来画

![日活掉了 9%，同一页的十二种画法](docs/images/same-page.jpg)

它还能：

- **先看样稿再动手**：按你的内容先出三种样子，你选定了，它才往下做整份。
- **套上公司的颜色和标志**：从旧 PPT 里读出来，你确认后再套到任意一套模板上。
- **带动画和讲稿**：动画是 PowerPoint 自带的那种，讲稿写在备注里。

## 147 套模板

![147 套模板的封面](docs/images/all-147.jpg)

不用自己挑，说清讲给谁听、讲什么，它会推荐合适的几套。想翻着看，每套都有 8 张以上的范例页，按名字放在[范例文件夹](skill/youyang-ppt/references/exemplars)里；各套适合什么材料，见[模板说明](skill/youyang-ppt/references/style-presets/README.md)。

图里的内容和数字都是虚构示例。

## 安装

先准备好这四样：

- [Claude Code](https://claude.com/claude-code)（它有自己的收费方式）
- [Git](https://git-scm.com/downloads)
- [uv](https://docs.astral.sh/uv/getting-started/installation/)，用来安装 Python 和依赖
- [Chrome](https://www.google.com/chrome/)，用来检查页面效果

### 省事的办法：让 Claude Code 自己装

打开 Claude Code，把这句话发给它：

```text
帮我安装 https://github.com/NanQiaoMi/youyang-ppt ，照着项目首页「自己动手装」的步骤来，装完运行自检给我看结果。
```

### 自己动手装

**Windows**，在 PowerShell 里依次运行。先进到你想放它的文件夹，路径短一点，比如 `D:\dev`：

```powershell
git clone --depth 1 https://github.com/NanQiaoMi/youyang-ppt.git
cd youyang-ppt
uv venv --python 3.11 .venv
.venv\Scripts\python.exe scripts\fetch_vendor.py
uv pip install --python .venv\Scripts\python.exe --only-binary=:all: -r vendor\ppt-master\requirements.txt jsonschema fonttools
.venv\Scripts\python.exe scripts\fetch_fonts.py
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
New-Item -ItemType Junction -Path "$HOME\.claude\skills\youyang-ppt" -Target "$PWD\skill\youyang-ppt"
.venv\Scripts\python.exe skill\youyang-ppt\scripts\engine.py check-env
```

**macOS / Linux**：

```bash
git clone --depth 1 https://github.com/NanQiaoMi/youyang-ppt.git
cd youyang-ppt
uv venv --python 3.11 .venv
.venv/bin/python scripts/fetch_vendor.py
uv pip install --python .venv/bin/python --only-binary=:all: -r vendor/ppt-master/requirements.txt jsonschema fonttools
.venv/bin/python scripts/fetch_fonts.py
mkdir -p ~/.claude/skills
ln -s "$PWD/skill/youyang-ppt" ~/.claude/skills/youyang-ppt
.venv/bin/python skill/youyang-ppt/scripts/engine.py check-env
```

最后一条是自检，看到 `RESULT: OK` 就是装好了。装完别移动或删掉 `youyang-ppt` 文件夹，Claude Code 用的就是它。

- 我们从零装过一遍，花了四五分钟，时间长短主要看网速。
- 下载要连 GitHub、Python 软件源和 Google 字体。卡在哪一步，换个网络重跑那一条就行。

最近一版在 Windows 11 上完整测过，macOS 和 Linux 上没有重新测。

## 怎么用

重新打开 Claude Code，像跟同事交代活儿一样说：

```text
把这几份资料做成 8 页的课程汇报，讲 10 分钟，给老师和同学听。
```

```text
把这周的会议纪要做成周报，5 页以内，老板只看结论。
```

中间它会停下来问你四次，你点头了才继续：

1. **大纲**：每页讲什么，结论对不对
2. **样子**：三种样稿里选一种
3. **动画**：在浏览器里先看一遍
4. **成品**：看总览图，哪页不满意就说哪页

上台前，记得自己核对一遍数字和引用。

## 常见问题

**做一份要多久？**
跟页数和你改几轮有关。我们测过一次：GPT-6.3 Astra mid 用它，约 30 分钟做出 4 份、共 26 页。那次材料是现成的，中间没有人反复确认，你自己用会久一些。

**只能在 Claude Code 里用吗？**
它是按 Claude Code 做的。上面那次测试用的是 Codex 桌面版，也跑通了，但没有专门适配。

**能直接下载 PPT 模板吗？**
不能，它不是一包现成的 PPT 文件，是按你的内容现做一份。

**WPS 和 Keynote 能打开吗？**
导出的是标准 `.pptx`。我们在 PowerPoint 里检查过，WPS 和 Keynote 没有逐套测，平滑切换这类动画在里面会变成普通淡入。

**资料会传到哪里？**
有样自己没有服务器。资料由你用的 Claude Code 处理，按它的隐私规则来。

想改代码、看原理或跑测试，见[开发说明](docs/development.md)。

## 授权

免费，可以商用，公开使用时请标注来源。照抄这句就行：

> 模板：有样 / NanQiaoMi，https://github.com/NanQiaoMi/youyang-ppt ，CC BY 4.0

- 设计模板（风格预设、说明、范例页和样例）：[CC BY 4.0](LICENSE-TEMPLATES)
- 代码和其余文件：[MIT](LICENSE)
- 什么时候要标注、第三方内容怎么算：见 [NOTICE.md](NOTICE.md)

读取文档和导出 PowerPoint 用的是 [ppt-master](https://github.com/hugohe3/ppt-master)，感谢作者。
