# 动作意图索引与参考图选用

本技能随包仅内置 **2 张** 基准参考图（位于技能根 `assets/references/`，均复用自保留的 7 张匿名图鉴），完整仓库 `gallery/` 中的 7 张匿名大头图继续可供本机浏览与按需参照。许可与图像边界详见 [许可与使用边界](license.md) 及随包 [`LICENSE`](../LICENSE)。

## 1. 随包内置基准参考（独立安装可用，仅限个人本机非商业参考，无确切授权不外传）

| 文件（相对技能根） | 兼顾用途 | 核心标杆特征 |
| --- | --- | --- |
| [`assets/references/style-matte-clay.png`](../assets/references/style-matte-clay.png) | **画风/材质总基准** + 胸前持物（复用仓库匿名企鹅图） | 细腻哑光圆润软陶、简化低光圆珠眼、平滑圆润块面、左上方宽柔光、无底座无阴影、32 px 圆形下主体与相机清晰可辨 |
| [`assets/references/pose-chest-hold.png`](../assets/references/pose-chest-hold.png) | **捧物/轻微前倾基准** + 15–30° 自然微侧（复用仓库匿名红松鼠图） | 大头近景、15–30° 自然微侧微前倾、前胸与道具朝向观者；32 px 圆形下主体、双耳与小绿梨清晰可辨（注意检查尾缘裁切） |

## 2. 按意图组织的动作索引（仅列出保留的 7 张，不硬塞图）

以下按常见头像动作意图归类。在完整仓库中，可通过本地相对路径查看或用于完全本地离线参考；**脱离仓库独立安装时没有 `gallery/` 也不会报错**，直接使用随包 2 张基准图（本地参考）或纯文字即可；不贴合的意图绝不硬塞图。

| 动作意图 | 32 px 圆形道具可辨要点 | 独立安装随包首选（仅本地参考） | 完整仓库可选图库（本地相对路径，仅在有 `gallery/` 时选用） |
| --- | --- | --- | --- |
| **捧物**（双爪/双翅在胸前托持） | 道具置于下巴下方与胸前中线偏侧，确保相机、小果或书杯等核心道具清晰可辨 | [`assets/references/pose-chest-hold.png`](../assets/references/pose-chest-hold.png) 或 [`assets/references/style-matte-clay.png`](../assets/references/style-matte-clay.png) | `gallery/penguin.png`、`gallery/squirrel-pear.png`、`gallery/red-panda.png`（注意书角/杯柄边缘裁切） |
| **单手持物**（道具举在脸侧或胸前偏侧） | 单爪将道具贴近脸颊/胸侧，避免伸出画外被圆裁切掉 | [`assets/references/style-matte-clay.png`](../assets/references/style-matte-clay.png) + 文字写清手持位置 | `gallery/raccoon.png`、`gallery/collie.png`（风格化张口笑容示例） |
| **侧夹物品**（胸前偏侧夹持小板/物件） | 身体微侧 15–30°、前胸朝向观者，把板面与关键标签（如绿对勾）向胸前收紧 | [`assets/references/pose-chest-hold.png`](../assets/references/pose-chest-hold.png) 或 [`assets/references/style-matte-clay.png`](../assets/references/style-matte-clay.png) + 文字写清夹持位置 | 不硬塞不贴合样图；用纯文字或本地基准图配合文字描述胸前夹持关系 |
| **佩戴配件 / 服饰**（肩带、胸前小包、厨师帽与围裙） | 头饰贴合轮廓；**斜挎包身与关键徽标务必移到胸前或前侧**，并检查 32 px 边缘裁切 | [`assets/references/style-matte-clay.png`](../assets/references/style-matte-clay.png) | `gallery/bear.png`（注意 32 px 下肩带/爪边缘裁切）、`gallery/squirrel-acorn.png`（注意小包下缘）、`gallery/raccoon.png` |
| **轻微前倾**（探身专注、前胸仍朝向观者） | 保持 15–30° 自然微侧与双眼可见，肩胸前倾但核心道具留在胸前安全区 | [`assets/references/pose-chest-hold.png`](../assets/references/pose-chest-hold.png) + 文字描述前倾姿态 | `gallery/squirrel-pear.png`、`gallery/squirrel-acorn.png` |
| **自然站姿 / 近正视**（靠神态与耳形定轮廓） | 靠耳形、眼神与胸前留白定轮廓，无需复杂手势 | [`assets/references/style-matte-clay.png`](../assets/references/style-matte-clay.png) + 文字描述近正视神态 | 不硬塞不贴合样图；直接用纯文字或本地材质基准描述耳形与眼神 |

> **姿态边界**：默认只用**正视或约 15–30° 自然微侧**，保持双眼可见、前胸与道具朝向观者；**避免强侧脸与背身回头**，防止五官遮挡或道具落入 32 px 圆形裁切盲区。

## 3. 选用数量、外发限制与纯文字回退

1. **并行核查上游条款期间，内置图无确切授权不外传**：
   - **完全本地离线生图工具**（如 ComfyUI、Draw Things、InvokeAI）可在个人本机非商业参考范围内读取随包 `assets/references/` 或完整仓库 `gallery/`；
   - **第三方在线生图服务**默认**只使用已获授权的纯文字提示词，或用户本人有权上传的自备参考图**；本技能不授予将随包或图库样图上传至第三方在线服务的权限，亦不授予转授权。
   - **文字外发也须先获授权**：若文字也未获准发往外部服务，请仅输出可执行提示词，不调用外部生图。
2. **默认 1 张，按需才补第 2 张**：在具备合法图像参考权限时，优先只附**最合适的 1 张**；仅在确需额外约束动作构图时才补第 2 张，并写清图 1 定材质、图 2 仅借构图，严禁复制五官、物种或配件。
3. **不默认联网、无图库不报错**：不从网络自动拉取样图、不依赖私有仓库 URL、不假定生图模型能自动读取网页链接；独立安装仅含本技能目录时没有 `gallery/` 也不报错。
4. **授权边界**：图库与随包参考图单列边界（不含于软件许可），禁止单独打包转售或商业使用，也不对用户独立生成的全新图像主张归属；详见 [许可与使用边界](license.md)。
