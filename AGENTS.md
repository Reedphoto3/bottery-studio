# 维护约定与离线预览工具

## 1. 单独使用离线预览工具

只有运行本地预览脚本时才需要 Python 3.9+ 和 Pillow（仓库不打包 Pillow，按需自行安装）。脚本纯离线本地运行，将任意数量的方形图片缩放为 28、32、64 像素，在浅色与深色背景上并排展示圆角方形与圆形遮罩效果，用于 100% 实际像素核查耳朵与胸前关键道具是否被圆裁切掉。

预览图只标序号，不改写原图，也不覆盖已有输出文件（如命令行报错，错误信息可能回显传入文件名或路径）。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade Pillow
.venv/bin/python skills/clay-avatar-studio/scripts/preview.py --out review.png a.png b.png
```

## 2. 离线测试与校验

修改预览逻辑、技能说明、许可文件或参考图后，在仓库根目录运行离线测试（使用临时目录和合成图片，无需联网）：

```sh
python3 -m unittest discover -s tests -v
```

需要私下附带本地敏感词表复扫时，可通过外部环境变量 `CLAY_AVATAR_EXTRA_DENY_PATTERNS` 或 `CLAY_AVATAR_DENY_PATTERNS_FILE` 在运行时注入正则，严禁将真实私有标识写入仓库或测试文件。

## 3. 仓库维护约定

- **独立安装**：保持 `skills/clay-avatar-studio`（技能调用名 `clay-avatar-studio`）可单独安装（自带 `LICENSE`、`references/license.md`、2 张 `assets/references/` 基准图与 `scripts/preview.py`），内部路径一律从技能根目录相对解析，禁止硬编码个人主目录绝对路径，缺失 `gallery/` 不报错，纯文字模式始终可用。
- **匿名与白名单**：示例与 Bot 示范全部使用虚构题材。`gallery/` 与 `skills/clay-avatar-studio/assets/references/` 仅收录逐张审阅的匿名动物图，所有入库文件（含 `LICENSE`）按路径逐个加入 `.gitignore` 白名单。真实设定文件、本地工作稿、截图、日志和压缩包保留在仓库外。
- **元数据筛查而非盲删**：核查入库与交付图像时，筛查并禁止路径、设备、定位、作者或私密提示词等隐私元数据字段，同时保留合法必要的 AI 生成/合成标识元数据。
- **同步核对**：修改技能说明时同步检查触发范围、相对链接、独立安装入口、非商用许可边界、隐私数据流披露与示例命令。
