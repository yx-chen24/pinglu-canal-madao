# 平陆运河 · 马道枢纽

从下游交通桥望向双线船闸，跟随船舶完成一次升降，再沿地下廊道看一闸水如何进入三级省水池、回到闸室。工程包含 6 个可编辑场景、40 个静态机位和 3 段动画。

**[下载 v2.0.0](https://github.com/yx-chen24/pinglu-canal-madao/releases/tag/v2.0.0)**　·　[30 秒晨雾至夜航](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v2.0.0/Madao-cinema.mp4)　·　[一闸水的去向](references/输水考证/模型说明.md)　·　[核对工程依据](references/输水考证/核对依据.md)

![同一全景机位在晨雾、晴昼、夕照与夜景下的渲染对照](references/核验/静态光影/静态全景.jpg)

## 下载成果

从 [Releases 的 Assets](https://github.com/yx-chen24/pinglu-canal-madao/releases/tag/v2.0.0) 下载模型与影片。仓库的 **Code → Download ZIP** 提供源码、机位、基础素材、核验记录和启动器。

| 文件 | 内容 |
| --- | --- |
| [Madao.blend](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v2.0.0/Madao.blend) | Blender 4.5 LTS 主工程，已打包 9 张纹理及场景 06 的 3 分钟环境声 |
| [Madao-plugin-2.0.zip](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v2.0.0/Madao-plugin-2.0.zip) | 可选插件，提供机位、静态光影和通航控制 |
| [Madao.glb](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v2.0.0/Madao.glb) | 供其他软件查看的静态外景，植被和材质经过简化 |
| [Madao-cycle.mp4](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v2.0.0/Madao-cycle.mp4) | 3 分 45 秒《一闸水的去向》，38 个章节，展示地下构造、下行蓄水和上行回灌 |
| [Madao-cinema.mp4](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v2.0.0/Madao-cinema.mp4) | 30 秒外景精选，含船机、闸门与水流声。1280 × 720，每秒渲染 10 帧，在每个镜头内以光流补至 30 帧 |
| [女声解说版](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v2.0.0/Madao-passage-narrated.mp4) · [轻音乐版](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v2.0.0/Madao-passage-music.mp4) · [无声版](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v1.0.0/Madao-passage.mp4) | 同一段 90 秒下行演示，1920 × 1080，16 个章节。无声版沿用 v1.0.0 |
| [Madao-renders.zip](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v2.0.0/Madao-renders.zip) | 解压后打开 `index.html`，查看 40 张原图、静态光影、双向通航和水面反射对照 |
| [Madao-audio.zip](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v2.0.0/Madao-audio.zip) | 配乐、解说混音和环境声的 WAV 与 MP3，以及 [中文字幕](audio/Madao-narration.srt) |
| [SHA256SUMS.txt](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v2.0.0/SHA256SUMS.txt) | 本版 9 个附件的 SHA-256 校验值 |

## 在 Blender 里看

直接打开 `Madao.blend`，在顶部场景列表选择 01 至 06。按 **小键盘 0** 切换相机视角，**Z → 渲染** 看实时光影，**F12** 看含合成效果的单帧。动画可用 **Shift + ←** 回到起点，**空格** 播放或暂停。

使用自定义菜单时，任选一种打开方式即可。

- **Windows 启动器**　将工程放在源码的 `output/Madao.blend`，双击 `打开马道枢纽.cmd`。首次使用可选择 Blender 程序，也可设置 `BLENDER_EXE`。
- **Blender 插件**　在编辑 → 偏好设置 → 插件的下拉菜单选「从磁盘安装」，选择插件 ZIP 并启用。保留工程名 `Madao.blend`，文件夹可自选。

在场景 **01** 的三维视图中按 **N → 马道 → 静态光影**，试试晨雾、晴昼、夕照和夜景。选「原日光」恢复。用「核对视角」选 **A** 看全景、**W** 看桥下汇流区、**H** 看闸内船舶。切换机位后再按 **F12** 可以对比同一时段不同位置的画面。

| 场景 | 适合查看的内容 |
| --- | --- |
| 01 马道枢纽 | 双线船闸、省水池、桥梁、岸坡和引航道 |
| 02 闸室与三级省水池剖段 | E 机位。一级池最高，二级池居中，三级池最低 |
| 03 闸底出水孔与消能盖板分解 | [P 机位](docs/P.png)。逐孔横置的消能盖板及其支脚 |
| 04 一线通航 · 下行演示 | 90 秒，船、闸门、水位及相机均可编辑。[查看分镜](references/核验/过闸分镜.png) |
| 05 地下输水 · 双向透视 | 225 秒，观察阀门选通、四区八支与单线 96 个出水孔 |
| 06 一线通航 · 下行与上行 | 180 秒，5,400 帧，双向过闸外景与环境声。30 秒短片选自此场景 |

![地下输水系统，省水池与闸室的连接](references/核验/双向通航/水路.jpg)

## 源码和核验

仓库按米制局部坐标组织。重建使用 Blender 4.5 LTS 和支持中文的字体，可用 `MADAO_FONT` 指定字体。以下命令在仓库根目录的 PowerShell 中运行。若 Blender 未加入 PATH，请把第一行换成实际的程序路径。重建输出在 `references/核验/调试/`，不会覆盖下载的工程。

~~~powershell
$blender = (Get-Command blender.exe).Source
& $blender --factory-startup --disable-autoexec -b --python-exit-code 1 -P src/build.py -- --staging --mute
& $blender --factory-startup --disable-autoexec -b --python-exit-code 1 -P src/verify.py -- --staging
python src/passage_water.py
python src/cycle_state.py
~~~

若要在重建时打包环境声，先把音频包解压到仓库根目录，确认有 `audio/Madao-ambience.wav`，再去掉 `--mute`。使用已发布的 Blender 工程可直接听到场景 06 的环境声。源音频分轨与合成音色数据未随包分发。

- [过闸水位依据](references/过闸水位依据.md) · [尺寸依据](references/尺寸依据.md) · [地形与材质来源](references/实拍与材质.md)
- [地下输水说明与视频复现](references/输水考证/模型说明.md) · [工程图表和现场依据](references/输水考证/核对依据.md)
- [结构核验](references/核验/checks.json) · [盖板量测](references/核验/measured.json) · [场景 05](references/核验/cycle_engineering.json) · [场景 06](references/核验/cycle_surface.json) · [环境声与机位](references/核验/cine_verified.json)
- [发布副本校验](references/核验/release.json) · [光影短片](references/核验/cine_movie.json) · [输水影片](references/核验/cycle_movie.json) · [解说版](references/核验/passage_narrated.json) · [配乐版](references/核验/passage_music.json)

普通下行影片的重制需把工程放入 `output/`，并准备 Python、NumPy、带 libass 的 FFmpeg、ffprobe 和微软雅黑。用空的工作目录避免复用旧帧。

~~~powershell
python src/passage_movie.py $blender --work movie-export
python src/passage_titles.py --work movie-export
python src/check_passage_video.py movie-export/Madao-passage.mp4
~~~

## 资料与精度

演示工况采用上游 62.10 米、下游 35.00 米，落差 27.10 米。下行依次向一、二、三级池蓄水，上行按三、二、一级回灌。船速、换水与启闭时间经过压缩。阀井布局、隐蔽交口、地形和运维布置包含推定，水面扰动与流向箭头只作示意，不能用于施工、调度或通航决策。

第三方实拍照片和论文仅链接来源。发布副本清理了本机路径，历史记录中的哈希对应各次制作时的源文件。核对下载内容请使用发布页的 `SHA256SUMS.txt`。
