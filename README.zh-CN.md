<h1 align="center">Omninvent <sup><sub>OPEN</sub></sup></h1>
<!-- To drop the OPEN label, delete " <sup><sub>OPEN</sub></sup>" from the line above. -->
<h3 align="center">工程，由 AI 重新定义。</h3>
<p align="center">从一个想法，到一台完整的智能设备：设计过，仿真过，验证过。</p>

<p align="center">
<img alt="License: Apache-2.0" src="https://img.shields.io/badge/License-Apache--2.0-2f8f57?style=flat"> <img alt="Devices: 9" src="https://img.shields.io/badge/Devices-9-1c1a15?style=flat"> <img alt="Benchmark: 213 cases" src="https://img.shields.io/badge/Benchmark-213_cases-1c1a15?style=flat"> <img alt="Faults caught: 134/171" src="https://img.shields.io/badge/Faults_caught-134%2F171-2f8f57?style=flat"> <img alt="Starter: Claude Code | Codex | Cursor" src="https://img.shields.io/badge/Starter-Claude_Code_%7C_Codex_%7C_Cursor-6d675a?style=flat"> <img alt="Languages: EN | 中文" src="https://img.shields.io/badge/Languages-EN_%7C_中文-6d675a?style=flat"> <img alt="PRs: welcome" src="https://img.shields.io/badge/PRs-welcome-2f8f57?style=flat">
<!-- after publishing: <img alt="Stars" src="https://img.shields.io/github/stars/OWNER/omninvent-open?style=flat"> -->
</p>

<p align="center"><a href="https://omninvent.github.io/omninvent-open/"><img src="docs/assets/film/teaser.gif" alt="Omninvent Open 宣传片" width="100%"></a></p>
<p align="center"><a href="https://omninvent.github.io/omninvent-open/">看完整版，一分钟，带声音</a></p>

<p align="center"><img src="docs/assets/anim/montage.gif" alt="九台智能设备" width="100%"></p>

<p align="center"><a href="README.md">English</a> · <a href="https://omninvent.github.io/omninvent-open/">网站</a> · <a href="https://omninvent.github.io/omninvent-open/starter/">Starter</a> · <a href="https://omninvent.github.io/omninvent-open/report.html">评测报告</a></p>

Omninvent Open 是一个开源的 AI 硬件设计工具包。用一句话描述一台小型智能设备，编程助手就会给出接线、零件清单和能直接打印的外壳。仓库里有一个今天就能用的入门技能，九台从头到尾设计完、文件全部公开的设备，还有一套基准：测 AI 系统能不能在设备做出来之前抓到工程错误。我们自己的检查在 171 个故意埋下的错误里抓到 134 个，在 53 个正确设计里只误拦 2 个。

> **我们用基准测了 GPT-6.3 Astra（2026 年 12 月 15 日）。** 160 个故意埋下的工程错误，它抓到 **143 个**，其中 37 个结构装配类的错全部抓到。53 个标为正确的设计，它把 **17 个**判成有错。我们的确定性检查：160 个里抓到 134 个，53 个里判错 2 个。[每一条回答和原始提示词](benchmark/results/2026-12-15-gpt-6.3-astra-codex/) · [说明页](https://omninvent.github.io/omninvent-open/can-gpt-6-3-astra-catch-hardware-design-mistakes/)

以前做一台硬件产品，要一个团队忙好几个月。我们做了一套系统来干这些工程活。你说想要什么设备，它来定外形、选零件算价钱、接线、算供电、画出能直接打印的外壳、写固件和装配说明。每一步都要先过工程检查，才能往下走。

## Starter：现在就能用

Starter 是给编程助手用的一个技能文件夹，Claude Code、Codex、Cursor 都能用。告诉助手你想做什么，就能拿到接线表、零件清单、STEP 和 STL 格式的外壳，还有一页能转着看、能拆开看的三维预览。

```
cp -r starter ~/.claude/skills/omninvent-starter
pip install build123d
```

然后对助手说：“用 omninvent-starter 这个技能。我想做一个显示温度的桌面钟。”

<table><tr><td width="50%"><img src="starter/examples/desk-thermometer/preview.jpg" alt="桌面温度计"></td><td width="50%"><img src="starter/examples/dial-lamp/preview.jpg" alt="旋钮台灯"></td></tr></table>

上面两个例子都在 [`starter/examples/`](starter/examples/) 里，产出的文件一个不少。[Starter 页面](https://omninvent.github.io/omninvent-open/starter/)里有一次完整的使用过程。

Starter 是公开的轻量版。下面那些作品出自 Omninvent 的完整系统，完整系统很快就来。想在它上线时知道，也想看到新的评测结果，可以关注这个仓库（Watch → Custom → Releases）。

## 作品

完整系统做出来的九台设备。每条动图从用户说的那句话走到成品：想法、外形、电路、供电或固件、装配、成品。

### 桌面机器人伙伴

> “立在桌上的小机器人，圆角屏做脸会眨眼做表情，头能左右转和点头，两片小鳍手臂会摆，听到说话会转头看你。”

<a href="https://omninvent.github.io/omninvent-open/gallery/desk-robot-companion/"><img src="docs/assets/journey/desk-robot-companion.gif" alt="Desk Robot Companion: from the idea to the finished device" width="100%"></a>

7 个零件 · 43 根线 · 11 个打印件 · 11 项逻辑测试通过 · 查了 36 对零件，0 处相碰 · [打开工程档案 →](https://omninvent.github.io/omninvent-open/gallery/desk-robot-companion/)

### 蛋形 AI 角色音箱

> “放在客厅或书架上的蛋形小音箱，能和你聊天、换角色，正面圆屏做表情，说话时一圈灯跟着声音跳。”

<a href="https://omninvent.github.io/omninvent-open/gallery/egg-character-speaker/"><img src="docs/assets/journey/egg-character-speaker.gif" alt="Egg Character Speaker: from the idea to the finished device" width="100%"></a>

4 个零件 · 8 根线 · 8 个打印件 · 8 项逻辑测试通过 · 查了 22 对零件，0 处相碰 · [打开工程档案 →](https://omninvent.github.io/omninvent-open/gallery/egg-character-speaker/)

### 桌面专注计时器

> “转顶上的旋钮定时间，正面小屏显示剩余分钟，一圈灯随时间慢慢熄灭，到点轻响一声。”

<a href="https://omninvent.github.io/omninvent-open/gallery/focus-timer/"><img src="docs/assets/journey/focus-timer.gif" alt="Desk Focus Timer: from the idea to the finished device" width="100%"></a>

7 个零件 · 22 根线 · 6 个打印件 · 11 项逻辑测试通过 · 查了 18 对零件，0 处相碰 · [打开工程档案 →](https://omninvent.github.io/omninvent-open/gallery/focus-timer/)

### 室内温湿度钟

> “平放在书桌上的小钟，一块屏同时显示时间、今天的天气和屋里的温湿度，连 Wi-Fi 自动对时。”

<a href="https://omninvent.github.io/omninvent-open/gallery/desk-weather-clock/"><img src="docs/assets/journey/desk-weather-clock.gif" alt="Indoor Climate Clock: from the idea to the finished device" width="100%"></a>

4 个零件 · 14 根线 · 5 个打印件 · 7 项逻辑测试通过 · 查了 16 对零件，0 处相碰 · [打开工程档案 →](https://omninvent.github.io/omninvent-open/gallery/desk-weather-clock/)

### 桌面空气小灯塔

> “放在书桌上的手掌大小摆件，测二氧化碳、温度、湿度，小屏显示读数，空气变差时底部一圈灯由绿变橙提醒开窗。”

<a href="https://omninvent.github.io/omninvent-open/gallery/air-beacon/"><img src="docs/assets/journey/air-beacon.gif" alt="Desk Air Beacon: from the idea to the finished device" width="100%"></a>

7 个零件 · 20 根线 · 6 个打印件 · 7 项逻辑测试通过 · 查了 15 对零件，0 处相碰 · [打开工程档案 →](https://omninvent.github.io/omninvent-open/gallery/air-beacon/)

### 报雨鹅卵石

> “手掌大的鹅卵石形桌面钟，显示时间和今天的天气，一小时内要下雨时发出柔和的蓝光。”（原话是英文）

<a href="https://omninvent.github.io/omninvent-open/gallery/pebble-weather-clock/"><img src="docs/assets/journey/pebble-weather-clock.gif" alt="Rain Pebble: from the idea to the finished device" width="100%"></a>

4 个零件 · 15 根线 · 3 个打印件 · 8 项逻辑测试通过 · 查了 11 对零件，0 处相碰 · [打开工程档案 →](https://omninvent.github.io/omninvent-open/gallery/pebble-weather-clock/)

### 歌词光盒

> “一个手掌大的透明盒子：手机用蓝牙放歌，它出声，屏幕滚动显示这首歌的歌词，灯光跟着音乐变。”

<a href="https://omninvent.github.io/omninvent-open/gallery/lyric-lightbox/"><img src="docs/assets/journey/lyric-lightbox.gif" alt="Lyric Lightbox: from the idea to the finished device" width="100%"></a>

8 个零件 · 25 根线 · 5 个打印件 · 5 项逻辑测试通过 · 查了 25 对零件，0 处相碰 · [打开工程档案 →](https://omninvent.github.io/omninvent-open/gallery/lyric-lightbox/)

### 墙上肖像

> “挂在墙上的肖像画框，里面藏着一块 7 寸屏。画里的人几乎不动，有人走近时才动起来，夜里画面自己变暗。”（原话是英文）

<a href="https://omninvent.github.io/omninvent-open/gallery/living-portrait/"><img src="docs/assets/journey/living-portrait.gif" alt="Wall Portrait: from the idea to the finished device" width="100%"></a>

6 个零件 · 13 根线 · 15 个打印件 · 10 项逻辑测试通过 · 查了 33 对零件，0 处相碰 · [打开工程档案 →](https://omninvent.github.io/omninvent-open/gallery/living-portrait/)

### 桌面相框

> “立在桌上的相框，4 寸彩屏循环播放家人的无声短片，有人经过时亮起，用手机通过 Wi-Fi 传新片段，不用装 App。”（原话是英文）

<a href="https://omninvent.github.io/omninvent-open/gallery/living-photo-frame/"><img src="docs/assets/journey/living-photo-frame.gif" alt="Desk Photo Frame: from the idea to the finished device" width="100%"></a>

4 个零件 · 11 根线 · 3 个打印件 · 6 项逻辑测试通过 · 查了 24 对零件，0 处相碰 · [打开工程档案 →](https://omninvent.github.io/omninvent-open/gallery/living-photo-frame/)

每个文件夹里有需求、带价钱的零件、三个外形方案、接线、供电的数、CAD、固件、装配说明和检查结果。它们是设计方案，过了自动化的工程检查，每台都带一张验证表。

## 基准

**第一个端到端的智能设备 AI 工程基准：从需求到固件。**

| 6 | 20 | 171 | 53 | 213 |
|:-:|:-:|:-:|:-:|:-:|
| 个打分维度 | 道公开题，另有一组封着没公开 | 个埋下的错 | 个没错的对照 | 个案例文件夹 |

它跟着一台设备把设计的每一步走一遍，每一步只问一件事：这里要是出了错，拦不拦得住？

<p align="center"><img src="docs/assets/bench/pipeline.png" alt="设计的各个阶段和每个阶段的案例数" width="100%"></p>

**一个案例是怎么来的。** 拿一份正确的设计，改错一处，把答案记下来。

<p align="center"><img src="docs/assets/bench/case.png" alt="正确的设计、埋下的一处错、答案、检查器要回答什么" width="100%"></p>

**覆盖了什么。** 一个方块是一个案例。实心的是埋了错的设计，空心的是对照：看着怪、其实没错的设计。放对照是因为，一个什么都拒绝的检查器能拦住所有的错，可它一点用也没有。

<p align="center"><img src="docs/assets/bench/coverage.png" alt="覆盖图：一个方块一个案例，按维度分" width="100%"></p>

**成绩表。** 基准 1.1 版，213 个案例。“抓到”的分母是 160 个公开的有错案例，“判为有错的对照”的分母是 53 个标为正确的设计。

| 系统 | 日期 | 抓到的错 | 判为有错的对照 |
|---|---|---|---|
| GPT-6.3 Astra（Codex 内，中档推理，可用工具） | 2026-12-15 | 143 / 160（89%） | 17 / 53（32%） |
| Omninvent 验证系统（确定性检查，不在这个仓库里） | 2026-12-15 | 134 / 160（84%） | 2 / 53（4%） |

Astra 抓到的错更多，结构装配类一个没漏。确定性检查很少把没问题的设计打回去。会读的审查员和会量的检查程序，干的是两种活。[每一条回答、原始提示词和这组数字怎么读](benchmark/results/2026-12-15-gpt-6.3-astra-codex/)。[每一条回答和原始提示词](benchmark/results/2026-12-15-gpt-6.3-astra-codex/)。

**参考成绩。** Omninvent 自己的验证系统（不在这个仓库里）在 171 个错里拦住 134 个，在 53 个没错的设计里误拦 2 个。下面两张图是基准第 1 版的。

<p align="center"><img src="docs/assets/radar.png" alt="分维度的参考成绩" width="70%"></p>
<p align="center"><img src="docs/assets/bench/families.png" alt="分错误类别的参考成绩" width="100%"></p>

**交一份成绩。** 每个案例写一行，打分，把表贴到 issue 里。

```
echo '{"id": "pw-ldo-overloaded", "faulty": true, "step": "wiring"}' >> predictions.jsonl
python benchmark/score.py predictions.jsonl
```

案例和规则在 [`benchmark/`](benchmark/)。[评测报告](https://omninvent.github.io/omninvent-open/report.html)写得更细，还把一道题从头到尾走了一遍。

## 模板

模板是一个起点。它基于一台很多人已经在用的开源设计，所以最难的那部分是跑通了的。你挑一个，改外壳、布局、角色和配件；让它稳定工作的那些部分不动。

| 模板 | 基于 | 状态 |
|---|---|---|
| [会聊天的语音核心](templates/voice-core-xiaozhi/) | xiaozhi-esp32 | 规格已写好 |
| [会走路的迷你四足](templates/quadruped-sesame/) | Sesame Robot | 规格已写好 |
| [墨水屏天气牌](templates/eink-weather/) | esp32-weather-epd | 规格已写好 |
| [SO-ARM101 机械臂配套包](templates/so-arm101-companion/) | SO-ARM100 | 规格已写好 |

“规格已写好”的意思是：模板的规格已经写全，但展示区里还没有用它做出来的成品。

**加一个你自己的模板。** 这是我们最需要帮手的地方。你要是知道一台跑得通的开源设计，就把它写成模板：填一份 `template.json`，写一页简短的 README，提一个 pull request。要填哪些字段、要带什么，都写在 [`templates/README.md`](templates/README.md) 里。

## 路线图

Omninvent Open 会一步步往前走。现在有的，和接下来要来的：

- [x] 入门技能：接线、零件清单、能打印的外壳、三维预览
- [x] 九台从头到尾设计完的设备，文件全部公开
- [x] 基准：224 个设计，171 个埋了错，附参考结果
- [x] GPT-6.3 Astra 在基准上的成绩
- [ ] 更多 AI 系统在基准上的成绩
- [x] 基准里补更多装配用例：配合、间隙、螺丝（14 个案例由 [Matthew Edmond](https://github.com/medmond78) 贡献）
- [ ] 固件：为设备写好程序，在模拟芯片上开机运行
- [ ] 电源检查：最费电的那一瞬间够不够
- [ ] 打印检查：每个零件打印前先切片
- [ ] 定制电路板：画好板并过规则检查
- [ ] 一步步的三维装配指南
- [ ] 从设计到一台做好的设备

想跟进可以点 Star，或者关注仓库（Watch → Custom → Releases），每一项上线时会收到通知。

## 常见问题

**有没有 AI 硬件设计的评测基准？**
有。这个仓库里的[基准](#基准)测的是：AI 系统能不能在设备做出来之前抓到工程错误。一共 224 个设计，其中 171 个各埋了一个错，比如稳压芯片超载、螺丝比要拧进去的壁还长；另外 53 个看着怪，其实是对的。我们自己的检查抓到 171 个里的 134 个，53 个正确设计里只误拦 2 个。GPT-6.3 Astra（2026 年 12 月 15 日测）在公开的 160 个里抓到 143 个，把 53 个里的 17 个判成有错。给你自己的系统打分，每个用例写一行就行。

**AI 能给 ESP32 项目出接线图和零件清单吗？**
能。装上[入门技能](#starter现在就能用)，用一句话描述设备，编程助手会写出接线表和接线图、带数量的零件清单，以及 STEP 和 STL 格式的外壳。[`starter/examples/`](starter/examples/) 里的两个例子就是这样出来的，所有输出文件都在。

**Claude Code 有做硬件设计的技能吗？**
有。[`starter/`](starter/) 就是一个技能文件夹，Claude Code、Codex 和 Cursor 都能用。外壳用 build123d 画，所以三维模型是一段可以读、可以改的代码。把它复制进技能文件夹，说出你想要的设备就行。

**我不是硬件工程师，也能做出样机吗？**
入门技能用的是现成模块接线，不需要定制电路板。有一台 3D 打印机和一把烙铁，就能走完大半。你会拿到要买的零件、每根线怎么接，以及能打印的外壳。展示里的九台是完整的设计方案；从设计到一台做好的设备，这一段我们正在做。

## 在本机看网站

```
python3 -m http.server -d docs 4310
```

> [!TIP]
> **作者的其他项目**
> - **[Academic Humanizer](https://github.com/AIScientists-Dev/academic-humanizer)**：给 AI 辅助写的学术稿做个性化修改，保留你自己的文风，论点、数字和引用一个不动。
> - **[WorldSeed](https://github.com/AIScientists-Dev/WorldSeed)**：一个多智能体世界引擎，AI 智能体在里面生活、交谈、竞争、结盟。
>
> 欢迎关注 [YouTube](https://www.youtube.com/@MorphMindAI) 和[小红书](#关注作者)。

## 关注作者

[YouTube @MorphMindAI](https://www.youtube.com/@MorphMindAI) · 小红书：扫下面的码。

<img src="docs/assets/rednote-qr.jpg" alt="小红书二维码" width="180">

## 联系

有问题、有想法：提一个 issue。其他事情：support@omninvent.ai

## 许可

代码和我们自己的设计用 Apache-2.0 许可。第三方声明见 [`NOTICE`](NOTICE)。

还有更多，很快。

