# 长明戏院 · 成员 04 声音交付
下载并解压整个 member-04 分支。打开 member-04/index.html 试听，打开 member-01/index.html 游玩。点击后浏览器解锁声音。离线播放使用内嵌 OGG，audio 目录另提供逐条 OGG 和 PCM WAV。使用耳机可分辨左右。在暂停菜单调整总音量，弱化惊吓设置降低捕获提示音量。

## 音乐依据
孝义纸窗以麻纸为幕，皮腔以唢呐为主要伴奏。纱窗碗碗腔的弦乐包括胡胡、月琴、二弦。京剧另有文武场的器乐分工，京胡、笛与板鼓、大锣各有使用场合。三个传统分别登记。本包没有引用历史演出录音或传统唱段，远台排练和演出旋律均为游戏原创合成器乐。

- [吕梁市政府 · 孝义皮影](https://www.lvliang.gov.cn/zjll/mlll/fqtc/201607/t20160729_233733.html)
- [吕梁市政府 · 孝义碗碗腔](https://www.lvliang.gov.cn/zjll/mlll/fqtc/201607/t20160729_233734.html)
- [联合国教科文组织 · 京剧](https://ich.unesco.org/en/RL/peking-opera-00418)

## 素材与授权
木、石与踏阶脚步选自 TinyWorlds 的 CC0 音效。门、纸、皮件、锁扣等选自 Kenney 的 CC0 RPG Sounds，压缩包附带的许可见 Kenney-license.txt。按游戏用途进行单声道转换、电平处理和首尾淡化。抽屉借用木轴响动，木箱落地借用重物放下声。这些是现代游戏拟音，原作者未标明采录地点或年代。原创段落由 build_audio.py 合成，无对白。各条文件、原始素材名、用途和时长见声音素材表.csv。

- [TinyWorlds 原始发布及许可](https://opengameart.org/content/different-steps-on-wood-stone-leaves-gravel-and-mud)
- [Kenney 原始发布及许可](https://opengameart.org/content/50-rpg-sound-effects)
- [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)

## 声音流程
入场以稀疏低音留出空间；探索中木石脚步提示地面变化，远台旋律引导玩家留意戏台。进入影窗后改用间隔较长的试签节奏。巡影靠近时增加脉冲，抓捕及挣脱给予短促反馈，幕架另用下坠音型。修复后奏完整乐句。玩家操作手签获得的音高反馈是游戏设计。戏单、影窗轮廓、操作提示和可见巡影保留视觉线索。

engine.js 的 rooms 表按总计划第 4–6 页建立 R01–R33。x、z 为相对听者的预设试听位置（米），wall 启用低通，echo 控制短延迟回声，距离降低音量。正式建筑坐标待灰盒提交后校准。现版接通 R02、R06、R09 与戏台交互。非整栋建筑的声学实测。

## 接口与分镜交接
首次用户手势调用 TheatreSound.unlock()。场景可调用 TheatreSound.room('R07')。通过 window 派发 theatre:event，detail.id 可取 video.opening、video.memory、video.history、video.truth、video.finale、threat.fail，分别触发开场、物品、历史、真相、终演及失败提示。成员 01 已有 clue.bill、clue.head、history.enter、history.exit、threat.caught、threat.curtain、puzzle.performance 的绑定见 game.js。声音总线换曲短淡出，影片播放降低配乐电平；暂停/结束清理视频总线。实际使用字幕时间码须由成员 02 的定剪提供。现交五类可剪辑配乐，不虚构对白或最终时码。

可用 Node 与 Playwright 运行 node verify.cjs 检查浏览器解码、播放启停和游戏入口。完整交互测试在 member-01/验收.cjs。发布前仍需成员在目标耳机/扬声器试听、核对正式影片混音及整栋地图声源。

