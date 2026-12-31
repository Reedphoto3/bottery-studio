# 维护约定与离线预览工具

## 1. 环境依赖（Python 3.9+ 与 Pillow 10+）

本仓库不打包第三方依赖。运行离线预览脚本 `skills/bottery-studio/scripts/preview.py` **以及**运行离线单元测试 `tests/` 均需要 **Python 3.9+** 和 **Pillow 10+**（纯文字生成头像或只阅读提示词可跳过安装）。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade "Pillow>=10"
```

## 2. 单独使用离线预览工具（支持任意可写工作目录与只读安装）

`preview.py` 纯离线本地运行，将任意数量的方形图片缩放为 28、32、64 像素，在浅色与深色背景上并排展示圆角方形与圆形遮罩效果。**建议在你自己的可写工作目录中调用**，即使技能目录设为只读权限也能正常运行；脚本只读输入、不改写原图、不覆盖已有输出，成图仅标序号。

```sh
# 从仓库根目录运行
.venv/bin/python skills/bottery-studio/scripts/preview.py --out ./review.png ./a.png ./b.png

# 或从任意可写工作目录调用已安装的只读技能
.venv/bin/python "$HOME/.agents/skills/bottery-studio/scripts/preview.py" --out ./review.png ./a.png ./b.png
```

## 3. 离线测试与隐私回归验证

修改预览逻辑、技能说明、许可文件或参考图后，在仓库根目录统一使用 `.venv/bin/python -B` 运行离线测试（使用临时目录和合成图片，无需联网，`-B` 避免写入 `__pycache__`）：

```sh
.venv/bin/python -B -m unittest discover -s tests -v
```

测试覆盖全量发布树文本扫描、逐块 PNG 二进制元数据筛查（含 `IDAT` 后置文本块、同名重复键、`tEXt`/`iTXt`/`zTXt`、未知私有块与 `IEND` 后尾随数据）、合法 AI 标识保留回归、独立只读安装与跨目录预览调用、以及安装脚本幂等与冲突保护。需要私下附带本地敏感词表复扫时，可通过外部环境变量 `BOTTERY_STUDIO_EXTRA_DENY_PATTERNS` 或 `BOTTERY_STUDIO_DENY_PATTERNS_FILE` 在运行时注入正则，严禁将真实私有标识写入仓库或测试文件。

## 4. 仓库维护约定

- **独立只读安装**：保持 `skills/bottery-studio`（调用名 `$bottery-studio`）可脱离仓库单独安装（自带 `LICENSE`、`references/license.md`、2 张 `assets/references/` 基准图与 `scripts/preview.py`），内部路径一律相对技能根解析，禁止硬编码个人主目录绝对路径，缺失 `gallery/` 不报错，纯文字模式始终可用。
- **匿名与白名单**：示例与 Bot 示范全部使用虚构题材。`gallery/` 与 `skills/bottery-studio/assets/references/` 仅收录逐张审阅的匿名动物图，所有入库文件（含 `LICENSE`）按路径逐个加入 `.gitignore` 白名单。真实设定文件、本地工作稿、审计报告、截图、日志和压缩包保留在仓库外。
- **元数据筛查与 AI 标识边界**：筛查并拦截隐私元数据字段、异常未知块与文件尾附带数据；保留合法必要的 AI 生成/合成标识，不伪造标识，也不以缺少文件头元数据直接断言违规。
- **同步核对**：修改技能说明时同步检查触发范围、相对链接、独立安装命令、非商用许可边界、两阶段隐私授权披露与示例命令。
