# 动作意图索引与参考图选用

本技能随包仅内置 **2 张** 脱敏基准参考图（位于技能根 `assets/references/`），既保持独立安装轻量化，又能稳住细腻哑光圆润软陶画风与 32 px 圆形安全构图。完整仓库主页 `gallery/` 中保留的 7 张匿名大头图继续可供浏览和按需指定，无需全部复制进技能目录。许可与图像边界详见 [许可与使用边界](license.md) 及随包 [`LICENSE`](../LICENSE)。

## 1. 随包内置基准参考（独立安装始终可用，仅限非商用本地参考）

| 文件（相对技能根） | 兼顾用途 | 核心标杆特征 |
| --- | --- | --- |
| [`assets/references/style-matte-clay.png`](../assets/references/style-matte-clay.png) | **画风/材质总基准** + 胸前持物（复用仓库匿名企鹅图） | 细腻哑光圆润软陶、简化低光圆珠眼、平滑圆润块面、左上方宽柔光、无底座无阴影、32 px 圆裁完整安全 |
| [`assets/references/pose-chest-hold.png`](../assets/references/pose-chest-hold.png) | **捧物/轻微前倾基准** + 15–30° 自然微侧（复用仓库匿名红松鼠图） | 大头近景、15–30° 自然微侧微前倾、前胸与道具朝向观者、双耳、蓬尾与胸前道具完整留在 32 px 圆形安全区 |

## 2. 按意图组织的动作索引（不凑数、按需选用）

以下按常见头像动作意图归类。在完整仓库中，可通过本地相对路径按需选用对应 `gallery/` 样图；**脱离仓库独立安装时没有 `gallery/` 也不会报错**，直接使用随包 2 张基准图或纯文字即可；不贴合的意图绝不硬塞图。

| 动作意图 | 32 px 圆裁构图要点 | 独立安装随包首选 | 完整仓库可选图库（本地相对路径，仅在有 `gallery/` 时选用） |
| --- | --- | --- | --- |
| **捧物**（双爪/双翅在胸前托持） | 道具置于下巴下方与胸前中线偏侧，相机、小果或书杯完整入圆 | [`assets/references/pose-chest-hold.png`](../assets/references/pose-chest-hold.png) 或 [`assets/references/style-matte-clay.png`](../assets/references/style-matte-clay.png) | `gallery/penguin.png`、`gallery/squirrel-pear.png`、`gallery/red-panda.png` |
| **单手持物**（道具举在脸侧或胸前偏侧） | 单爪将道具贴近脸颊/胸侧，避免伸出画外被圆裁切掉 | [`assets/references/style-matte-clay.png`](../assets/references/style-matte-clay.png) + 文字写清手持位置 | `gallery/raccoon.png`、`gallery/collie.png` |
| **侧夹物品**（胸前偏侧夹持小板/物件） | 身体微侧 15–30°、前胸朝向观者，把板面与关键标签（如绿对勾）向胸前收紧 | [`assets/references/pose-chest-hold.png`](../assets/references/pose-chest-hold.png) 或 [`assets/references/style-matte-clay.png`](../assets/references/style-matte-clay.png) + 文字写清夹持位置 | 不硬塞不贴合样图；直接用随包基准图配合文字描述胸前夹持关系 |
| **佩戴配件 / 服饰**（肩带、胸前小包、厨师帽与围裙） | 头饰贴合轮廓；**斜挎包身与关键徽标务必移到胸前或前侧**，勿藏于背后 | [`assets/references/style-matte-clay.png`](../assets/references/style-matte-clay.png) | `gallery/bear.png`、`gallery/squirrel-acorn.png`、`gallery/raccoon.png` |
| **轻微前倾**（探身专注、前胸仍朝向观者） | 保持 15–30° 自然微侧与双眼可见，肩胸前倾但道具留在胸前安全区 | [`assets/references/pose-chest-hold.png`](../assets/references/pose-chest-hold.png) + 文字描述前倾姿态 | `gallery/squirrel-pear.png`、`gallery/squirrel-acorn.png` |
| **自然站姿 / 近正视**（靠神态与耳形定轮廓） | 靠耳形、眼神与胸前留白定轮廓，无需复杂手势 | [`assets/references/style-matte-clay.png`](../assets/references/style-matte-clay.png) + 文字描述近正视神态 | 不硬塞不贴合样图；直接用随包材质基准或纯文字描述耳形与眼神 |

> **姿态边界**：默认只用**正视或约 15–30° 自然微侧**，保持双眼可见、前胸与道具朝向观者；**避免强侧脸与背身回头**，防止五官遮挡或背包/道具落入 32 px 圆形裁切盲区。

## 3. 选用数量、授权边界与纯文字回退

1. **外部工具仅用获准输入，无上传授权退回纯文字**：
   - 本地生图工具可在非商用本地参考范围内读取随包 `assets/references/`、仓库 `gallery/` 或用户自备的授权图片；
   - 使用第三方在线生图服务时，**仅在你确认本人有权上传该图片且符合目标服务协议时**才附带参考图；无法确认上传权限时，请直接走 [分图提示词](prompts.md) 的**纯文字模式**（纯文字发往在线服务同样受该服务隐私与使用条款约束）。
2. **默认 1 张，按需才补第 2 张**：具备已获准的图像参考能力时，优先只附**最合适的 1 张**；仅在确需额外约束动作构图时才补第 2 张，并写清图 1 定材质、图 2 仅借动作构图，严禁复制五官、物种或配件。
3. **不默认联网、无图库不报错**：不从网络自动拉取样图、不依赖私有仓库 URL、不假定生图模型能自动读取网页链接；独立安装仅含本技能目录时没有 `gallery/` 也不报错。
4. **授权边界**：图库与随包参考图仅在作者有权授予的范围内供非商用展示与本地参考，不作全盘商用/再分发授权，也不声称可约束用户独立生成的全新头像；详见 [许可与使用边界](license.md)。
