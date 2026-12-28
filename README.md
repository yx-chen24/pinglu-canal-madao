# 平陆运河 · 马道枢纽

用 Blender 复原双线船闸、三级省水池和桥下引航道。90 秒动画跟随一艘集装箱船下行，从上游待闸一直拍到船驶离交通桥、下闸门重新合拢。

**[下载模型、视频和离线图集](https://github.com/yx-chen24/pinglu-canal-madao/releases/tag/v1.0.0)**　·　[浏览过闸分镜](references/核验/过闸分镜.png)　·　[水位计算说明](references/过闸水位依据.md)

![马道枢纽全景，双线闸室、两侧省水池和下游交通桥](docs/Madao.png)

## 下载成果

在 [Releases](https://github.com/yx-chen24/pinglu-canal-madao/releases/latest) 的 **Assets** 中选择需要的文件。仓库的 Code → Download ZIP 包含源代码、基础素材、说明和核验记录，生成的模型和视频需单独下载。

| 用途 | 文件 | 内容 |
| --- | --- | --- |
| 看动画 | [Madao-passage.mp4](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v1.0.0/Madao-passage.mp4) | 1920 × 1080，30 帧/秒，16 个章节，中文图注，无声 |
| 预览、编辑和渲染 | [Madao.blend](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v1.0.0/Madao.blend) | Blender 4.5 LTS 工程，4 个场景，40 个静态机位，内嵌纹理 |
| 导入其他三维软件 | [Madao.glb](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v1.0.0/Madao.glb) | 静态主场景，简化植被和材质 |
| 逐个查看 40 个机位 | [Madao-renders.zip](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v1.0.0/Madao-renders.zip) | 解压后打开 `index.html`，原图在 `output/` |
| 核对下载文件 | [SHA256SUMS.txt](https://github.com/yx-chen24/pinglu-canal-madao/releases/download/v1.0.0/SHA256SUMS.txt) | 上述四份成果的 SHA-256 校验值 |

## 在 Blender 中查看

直接打开 `Madao.blend`，从顶部场景列表选 **04 ｜一线通航 · 下行演示**。按小键盘 **0** 进入相机视角，按 **Shift + ←** 回到第一帧，用 **空格** 播放或暂停。

想用机位菜单，可把工程放在源码目录的 `output/Madao.blend`，Windows 下双击 `打开马道枢纽.cmd`。启动器会尝试读取 `BLENDER_EXE`、标准安装位置和系统 PATH，也可手动选择 Blender。菜单仅在用启动器打开的 Blender 进程中加载。

- **核对视角 → 过闸演示** 使用材质色实体预览，便于播放和拖动时间轴。暂停后选 **当前帧 · 写实预览** 查看渲染效果。按 **F12** 查看含远景合成的单帧。
- **核对视角 → A** 返回全景，**W** 查看桥下水道，**E** 看省水池剖面，**P** 看闸底分解。
- 场景 01 是静态主体，02 和 03 分别是横剖段和分解图。场景 04 的船、闸门、水位和相机均可编辑。成片字幕与章节由 [合成脚本](src/passage_titles.py) 添加。

## 观察省水池

视频约 38 秒时切换至横剖面。黄色标注表示正在接水的水池，船与闸室水面一起下降。演示选用上游 62.10 米、下游 35.00 米的示例工况，落差 27.10 米。航速、换水及启闭时间经过压缩。

![船闸横剖面，闸室向二级省水池放水](references/核验/过闸横剖.jpg)

## 重建与核验

工程与素材按米制局部坐标组织。使用 Blender 4.5 LTS 和支持中文的字体，可用 `MADAO_FONT` 指定字体文件。已随仓库提供地形、机位参数和源纹理，常规重建无需重新采集数据。

以下命令在仓库根目录的 PowerShell 中运行。重建结果写入 `references/核验/调试/`，下载到 `output/` 的成品保持不变。

~~~powershell
$blender = (Get-Command blender.exe).Source
& $blender --factory-startup --disable-autoexec -b --python-exit-code 1 -P src/build.py -- --staging
& $blender --factory-startup --disable-autoexec -b --python-exit-code 1 -P src/verify.py -- --staging
python src/passage_water.py
~~~

重新制作影片时先将下载的工程放入 `output/`。以下步骤用到 Python、NumPy、带 libass 的 FFmpeg、ffprobe 和微软雅黑。每一帧都由 Cycles 渲染，请预留足够空间。修改动画后换用空目录，避免复用旧帧。

~~~powershell
python src/passage_movie.py $blender --work movie-export
python src/passage_titles.py --work movie-export
python src/check_passage_video.py movie-export/Madao-passage.mp4
~~~

[模型检查](references/核验/checks.json) · [过闸间距检查](references/核验/passage_clearance.json) · [水位与镜头检查](references/核验/passage_water.json) · [视频解码检查](references/核验/passage_movie.json)

## 资料与精度

依据公开工程资料和实拍影像进行展示性复原。地形、不可见结构及运行时序有近似处理，不能用于施工、调度或通航决策。详见 [尺寸依据](references/尺寸依据.md)、[地形与材质来源](references/实拍与材质.md)。

仓库仅提供复原所需的数据和成果，第三方现场照片和论文原件未随包分发。发布版工程清理了本机路径，保留原场景、模型、纹理和动画。视频核验记录中的模型摘要对应渲染时的本地源文件，下载校验请以随版本提供的 `SHA256SUMS.txt` 为准。
