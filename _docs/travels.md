# Travels 工作流

## 下次添加卡片

给出地点、照片文件夹、显示年月和自己选的封面即可。可以直接复制下面这句话，替换相应内容。

> 按 Travels 工作流添加 Lake Como。照片在 `~/Pictures/Lake Como`，日期写 May 2026，封面用第二张照片的中部。

封面也可以直接指定文件名，例如 `02.jpg`。如果还没选好，先看带编号和文件名的照片预览，再由网站主人选定。追加照片时沿用已经选好的封面。

### 每次沿用的约定

1. 核对文件名顺序和拍摄日期。页面按指定年月显示，例如 `June 2025`。只提供年月时，优先用该月最早的拍摄日期排序，缺少日期时用该月 1 日。目录按日期从新到旧排列。
2. 运行下方的导入命令，在相册 Markdown 中填入选定的 `cover` 和每张照片的英文 `alt` 描述。目录自动生成卡片。封面按 3:2 居中裁切，记录照片 ID，这样追加照片也不会改变封面。
3. 保留目录的留白和响应式布局。宽屏每行两张卡片，窄屏单列。相册保留横竖图的完整构图，背景取自该地点的照片，保持接近白色。
4. 地点色条按采样占比分配宽度，卡片上高 8px，相册标题旁高 15px。每张照片下方的色条高 8px，最多 5 个等宽色块。点击后显示色号、占比和可读取的拍摄参数，包括整数全画幅等效焦距。
5. 在桌面和手机上检查封面、日期、照片顺序、色条展开和大图切换。预览链接见第 4 节。

已有相册可参考 [Prague](../_travels/prague.md) 的全竖图和 [Budapest](../_travels/budapest.md) 的横竖混排。

## 1. 新建地点

在网站仓库根目录打开终端。每个地点有一个固定的英文短名，例如 `lake-como`，用于文件名和网址。网页上显示的标题可以用中文或英文。

把想公开的照片放在仓库以外的一个文件夹里。支持 JPEG、PNG、WebP，HEIC 请先导出为 JPEG。按文件名排序，建议用 `01.jpg`、`02.jpg`、`03.jpg`。脚本只读取文件夹第一层。

以下示例假设照片放在 Mac 的「图片 → Lake Como」里。把路径、短名、标题和旅行日期换成自己的。

```sh
python3 scripts/travel.py lake-como "$HOME/Pictures/Lake Como" --title "Lake Como" --date 2026-05-22
```

短名以小写英文字母开头，可包含数字和连字符。每个相册只用一个短名。也可以给同一城市的不同场景分别建相册，例如 `kyoto-arashiyama` 和 `kyoto-gion`。

如果换电脑后提示缺少 `PIL`，运行 `python3 -m pip install "Pillow>=10"`。导入后，Jekyll 构建和网页浏览都不需要 Python。

### 在城市相册里加入专题

同一次旅行里想单独展示的照片放进一个子文件夹。以 [Barcelona](../_travels/barcelona.md) 和 [Sagrada Família](../_travels/barcelona/sagrada-familia.md) 为例，城市照片直接放在第一层，圣家堂照片只放进子文件夹。

```text
barcelona/
├── DSCF0517.jpeg
├── DSCF0579.jpeg
├── DSCF0767.jpeg
├── DSCF1210.jpeg
└── sagrada-familia/
    ├── DSCF0877.jpeg
    └── DSCF1085.jpeg
```

先导入城市，再用 `城市短名/专题短名` 导入专题。两组分别排序、选择封面、计算色条和背景，文件名可以重复。照片目录里的其他子文件夹不会自动导入。

```sh
photos="$HOME/Desktop/random/barcelona"
python3 scripts/travel.py barcelona "$photos" --title "Barcelona" --date 2024-03-11
python3 scripts/travel.py barcelona/sagrada-familia "$photos/sagrada-familia" --title "Sagrada Família" --date 2024-03-12
```

旅行目录只展示城市卡片。专题只在所属城市的相册内显示为横向入口，点击封面或 `View series` 进入，点击专题色条可展开颜色占比。子页的返回链接会定位到入口。按两组各自的照片编号请网站主人选封面，保留已经选定的照片 ID。

- 在 `_travels/barcelona.md` 中设置城市卡片的 `cover`，本次选择 `"dscf1210"`。
- 在 `_travels/barcelona/sagrada-familia.md` 中保留脚本写入的 `travel_parent: barcelona`，用 `cover: "dscf0877"` 选择专题封面。用 `after_photo: "dscf0767"` 把入口放在这张**城市照片**后。省略该项或移除这张照片时，入口会自动排到相册末尾。

目前支持一层子相册，专题短名 `small` 留给缩略图目录。后续可只更新其中一组。发布时，专题的描述、数据和网页图片分别在 `_travels/barcelona/sagrada-familia.md`、`_data/travel_series/barcelona/sagrada-familia.json` 和 `images/travels/barcelona/sagrada-familia/`。

### 按博物馆整理作品

巴黎的五张城市照和馆内作品分开导入。原片目录名可以有空格，网址用连字符。

```sh
photos="$HOME/Desktop/random/paris"
python3 scripts/travel.py paris "$photos" --title "Paris" --date 2025-06-14
python3 scripts/travel.py paris/art-gallery "$photos/art gallery" --title "Art Gallery" --date 2025-06-14
```

[作品清单](../_data/travel_art/paris/art-gallery.json) 决定博物馆、作品顺序和图注。每个作品的 `id` 对应脚本输出的照片 ID，`title` 和 `artist` 写作品名和作者，`url` 链到馆方记录，`alt` 描述画面。只拍到作品局部时加 `"detail": true`。新照片要加入相应馆的 `works` 才会显示。城市和专题的封面仍由网站主人挑选。

- `view` 控制列表里的裁切，`sample` 控制色条的取样区域。绘画尽量只选内框里的画面取色。两者都按原照片的百分比写成 `[左边距, 上边距, 宽度, 高度]`，例如 `[10, 5, 80, 90]`。
- 画框倾斜时，可用 `"rotation": -1.1` 让列表和大图逆时针旋转 1.1°。大图会略微放大以去除旋转产生的空角，原片不变。
- `brightness` 调整作品在列表和大图里的亮度，默认为 1。例如 `1.18` 表示提亮 18%。修改 `brightness`、`sample` 或添加清单条目后，运行 `python3 scripts/travel.py paris/art-gallery` 同步色条。作品专题使用白底，展开色条时隐藏拍摄参数。
- 奥赛小钟对应博物馆条目中的 `surprise`，合照放在 `images/travels/paris/art-gallery/extra/` 下，单独显示，不计入作品顺序。重算专题时会自动提取合照的色条。发布后，彩蛋照片也可以通过图片链接直接访问。

### 给城市加一个彩蛋

彩蛋原图可以和城市照片放在同一文件夹里。导入前在[城市彩蛋清单](../_data/travel_surprises.json)中按城市短名登记。`image` 填 `extra/照片ID.webp`，例如 Granada 的 `IMG_0887.jpeg` 对应 `extra/img_0887.webp`。`icon` 用 `newspaper` 显示小报纸，省略时显示小钟。`caption` 和 `alt` 分别是弹窗图注和照片描述。

```sh
python3 scripts/travel.py granada "$HOME/Desktop/random/Granada" --title "Granada" --date 2024-03-14
```

脚本会将登记的图片单独导入 `extra/`，只生成它自己的色条。再次导入整组照片时，彩蛋仍然不参与封面、城市取色、照片编号或大图切换。若它之前已作为普通照片导入，先把网页副本移入 `extra/`，并移除同名的 `small/` 缩略图。发布后，彩蛋图片也能通过直接链接访问。

## 2. 追加或替换照片

追加一张、多张或者重新导入整个文件夹都可以。

```sh
python3 scripts/travel.py lake-como "$HOME/Pictures/Lake Como/04.jpg"
python3 scripts/travel.py lake-como "$HOME/Pictures/Lake Como"
```

默认跳过同名照片，保留原来的标题、日期、图注和游记。想用新版替换某一张时，只传那张并加上 `--replace`。

```sh
python3 scripts/travel.py lake-como "$HOME/Pictures/Lake Como/04.jpg" --replace
```

### 照片色条和地点色条

每次导入都会自动为单张照片尝试 **4 个主色 + 1 个强调色**，无需手动指定。脚本在 64 × 64 个采样点中寻找饱和度较高、占比在 0.75% 到 15% 之间的相近颜色。只有它和其余四个主色有明显区别时才会入选。找不到合适的强调色时，沿用原来的五主色算法。近似色仍会合并。

色块从深到浅等宽排列。点击后显示色号和采样占比，✦ 标出强调色。每个采样点只计算一次。地点色条和浅色背景仍使用所有照片的等量采样，独立计算。只想更新现有色条时，运行 `python3 scripts/travel.py prague` 这样的命令即可，无需重新导入原图。

### 拍摄参数和富士胶片模拟

点击照片下方的色条，可以看到全画幅等效焦距、光圈、快门和 ISO。等效焦距取整显示，例如 `83 mm eq.`。导入时优先读取原图 EXIF 中的 35 mm 等效焦距。若富士 X-S20 的照片缺少该值，脚本会把未取整的实际焦距乘以 1.5，再四舍五入到整数毫米。无法确定等效焦距时，页面会隐藏这一项。

网页副本不保留 EXIF，相册数据也不包含 GPS、拍摄时间或器材序列号。

富士相机的 JPEG 如果保留了可识别的 MakerNote，脚本会读取胶片模拟。部分导出软件会移除这段记录。若找到带完整记录的同名原图，可以用上面的 `--replace` 命令更新网页副本和拍摄参数。只重算色条时，脚本会保留已导入的参数。

如果记得当时用的胶片模拟，也可以在相册 Markdown 文件开头的两行 `---` 之间补填。以下名称仅作示例。

```yaml
film_simulation: "Classic Chrome"
film_simulations:
  "02": "Acros"
```

只知道某张照片的设置时，仅填写 `film_simulations` 和对应的照片 ID。页面优先采用单张指定的名称，其次采用照片中读取的名称，两者都没有时才使用整组默认值 `film_simulation`。手动补填后无需重新导入。

## 3. 修改标题、封面和图注

编辑脚本创建的 `_travels/lake-como.md`。未填写 `cover` 时页面会临时显示第一张图。选定封面后，填入对应的照片 ID，即使选的是第一张也建议写明。下面的 `region`、`captions` 和正文都可省略。

```yaml
---
layout: travel
title: "Lake Como"
date: 2026-05-22
region: "Lombardy, Italy"
cover: "02"
captions:
  "01": "Morning crossing"
  "02": "Lakeside villa"
alt:
  "01": "A white sailboat crossing the lake in the morning mist"
---

可以在这里写 Markdown 游记，文字会出现在照片上方。
```

用脚本打印的 **Photo IDs** 指定照片，保留引号，不带扩展名。比如 `01.JPG` 对应 `"01"`，`Lake View.jpg` 对应 `"lake-view"`。图注显示在色条下面，`alt` 给读屏软件描述画面。城市封面默认按 3:2 居中裁切，点进相册会看到原构图。可在 `cover` 下方用 `cover_position: "center top"` 对齐照片顶部，例如[巴黎](../_travels/paris.md)的铁塔塔尖。后续追加照片时同时保留封面和取景位置。

## 4. 预览和发布

```sh
bundle exec jekyll serve
```

打开 [Others → Travels](http://localhost:4000/extra-curricular/#travels) 或 [示例路径](http://localhost:4000/travels/lake-como/)。点色条看色号和占比，点照片放大，用左右键切换、Esc 关闭。

发布时把对应地点的三部分一起提交到 GitHub。仓库现有的部署流程在推送到 `master` 时构建站点。

- `_travels/lake-como.md` 保存可编辑的文字和封面选择。
- `_data/travels/lake-como.json` 保存尺寸、色条、背景色和可公开的拍摄参数。
- `images/travels/lake-como/` 保存去掉 EXIF 的 WebP 网页副本，长边最多 2400 像素。较大照片另有 `small/` 小图。

请保留原片。仓库中的网页副本可被直接访问，即使把相册设为 `published: false`，图片也不会随之隐藏。

## 从相册移除照片

删除对应的网页副本，例如 `images/travels/lake-como/04.webp`，以及存在时的 `small/04.webp`。移除 Markdown 文件里关联的封面或图注，再运行以下命令重算剩余照片的色条。

```sh
python3 scripts/travel.py lake-como
```

重新导入整个文件夹时，里面的照片会被重新加入。若要撤下整个地点，移除该地点对应的 Markdown、JSON 和网页图片文件夹。如果地点下还有专题，一并移除对应的 `_travels/城市短名/` 与 `_data/travel_series/城市短名/`。
