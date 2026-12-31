# Bottery Studio · 给 Bot 捏个头像

**Bottery Studio**（Bot + Pottery）是一个非商业用途的软陶头像技能（调用名 `$bottery-studio`）：用一两句脱敏描述，给自己或 Bot 设计细腻哑光的软陶大头头像，并离线验收 32 像素圆形图标辨识度。本技能不含内置生图引擎，默认走纯文字流程；无生图工具时可直接输出可执行提示词。

[效果示例](#效果示例) · [2 步安装与试用](#2-步安装与试用) · [隐私与非商用许可](#隐私与非商用许可) · [详细文档](#详细文档)

## 效果示例

> 以下 7 张样图均由 AI 生成并经人工筛选，仅用于展示软陶材质与大头近景构图（点击可查看原图）。

<div align="center">
<table>
  <tr>
    <td align="center" valign="top" width="210"><a href="gallery/collie.png"><img src="gallery/collie.png" alt="软陶棕白边境牧羊犬" width="190"></a><br><strong>边境牧羊犬</strong><br>棕白折耳元气微笑，前爪扶着亮黄飞盘。</td>
    <td align="center" valign="top" width="210"><a href="gallery/bear.png"><img src="gallery/bear.png" alt="软陶棕熊" width="190"></a><br><strong>棕熊</strong><br>圆耳短吻，一只爪子搭在浅色肩带上。</td>
    <td align="center" valign="top" width="210"><a href="gallery/penguin.png"><img src="gallery/penguin.png" alt="软陶企鹅" width="190"></a><br><strong>企鹅</strong><br>深蓝圆头配好奇珠眼，双翅扶着珊瑚红相机。</td>
    <td align="center" valign="top" width="210"><a href="gallery/squirrel-acorn.png"><img src="gallery/squirrel-acorn.png" alt="软陶灰松鼠" width="190"></a><br><strong>灰松鼠</strong><br>蓬尾上卷，双爪把橡果收进胸前小包。</td>
  </tr>
</table>
<table>
  <tr>
    <td align="center" valign="top" width="210"><a href="gallery/raccoon.png"><img src="gallery/raccoon.png" alt="软陶浣熊面包师" width="190"></a><br><strong>浣熊</strong><br>矮白厨师帽配围裙，单爪托起金黄牛角包。</td>
    <td align="center" valign="top" width="210"><a href="gallery/red-panda.png"><img src="gallery/red-panda.png" alt="软陶小熊猫" width="190"></a><br><strong>小熊猫</strong><br>白眉浅颊，胸前托着翻开的书和热杯。</td>
    <td align="center" valign="top" width="210"><a href="gallery/squirrel-pear.png"><img src="gallery/squirrel-pear.png" alt="软陶红松鼠" width="190"></a><br><strong>红松鼠</strong><br>竖耳大蓬尾，双爪在胸前捧着嫩绿小梨。</td>
  </tr>
</table>
</div>

## 2 步安装与试用

下载解压或克隆本仓库后，进入包含 `README.md` 和 `skills/bottery-studio/` 的**仓库根目录**执行安装（默认安装到用户级 `~/.agents/skills`；旧版客户端如需兼容可自行改为 `${CODEX_HOME:-$HOME/.codex}/skills`）。独立安装自带 2 张基准图（企鹅与红松鼠）与许可入口，不依赖 `gallery/`，不默认联网。

1. **安装技能目录（先校验源目录与许可，冲突或断链即停止，绝不覆盖已有文件）**：

- **方式 A：固定副本安装（推荐，移动源仓库不受影响）**：

```sh
src="$PWD/skills/bottery-studio"
dest="$HOME/.agents/skills"
target="$dest/bottery-studio"
if [ ! -r "$src/SKILL.md" ] || [ ! -r "$src/LICENSE" ] || ! grep -q '^name: bottery-studio$' "$src/SKILL.md"; then
  echo "请在包含 README.md 与 skills/bottery-studio 的仓库根目录运行。" >&2; exit 1
fi
mkdir -p "$dest"
if [ -L "$target" ] || [ -e "$target" ]; then
  echo "目标已存在或为软链接：${target}，请先人工核对，未做覆盖。" >&2; exit 1
fi
cp -R "$src" "$target" && [ -r "$target/SKILL.md" ] && echo "已复制安装到 ${target}"
```

- **方式 B：符号链接安装（需保留源仓库目录不移动；重复运行同一路径幂等）**：

```sh
src="$PWD/skills/bottery-studio"
dest="$HOME/.agents/skills"
target="$dest/bottery-studio"
if [ ! -r "$src/SKILL.md" ] || [ ! -r "$src/LICENSE" ] || ! grep -q '^name: bottery-studio$' "$src/SKILL.md"; then
  echo "请在包含 README.md 与 skills/bottery-studio 的仓库根目录运行。" >&2; exit 1
fi
mkdir -p "$dest"
src_real="$(cd "$src" && pwd -P)"
if [ -L "$target" ]; then
  if [ ! -e "$target" ]; then
    echo "检测到损坏软链接：${target}，请先人工核对移除。" >&2; exit 1
  fi
  cur_real="$(cd "$target" && pwd -P)"
  if [ "$cur_real" = "$src_real" ]; then
    echo "已正确安装（幂等跳过）：${target}"
  else
    echo "目标链接指向其他位置：${cur_real}，未做覆盖。" >&2; exit 1
  fi
elif [ -e "$target" ]; then
  echo "目标已存在非链接文件或目录：${target}，请先人工核对，未做覆盖。" >&2; exit 1
else
  ln -s "$src_real" "$target" && [ -r "$target/SKILL.md" ] && echo "已链接安装到 ${target}"
fi
```

2. **打开新会话，复制一句试画**（其他支持 `SKILL.md` 的助手按对应方式调用，或直接参考 [提示词模板](skills/bottery-studio/references/prompts.md)）：

```text
用 $bottery-studio 画一只自然微侧、眯眼微笑、双爪托着棕色马克杯的橘猫，细腻哑光圆润软陶大头近景，浅黄纯底。只用文字描述，不传参考图。
```

给 Bot 配头像时，默认直接提供一两句脱敏角色描述即可自动提炼动作与胸前道具；兼容在线与本地生图工具（详见 [支持工具与试用示例](skills/bottery-studio/references/models.md)），**无生图工具时仅输出可执行提示词**。离线小图预览脚本需要 Python 3.9+ 与 Pillow 10+（见 [预览与开发维护](AGENTS.md)）。

## 隐私与非商用许可

- **两阶段授权与隐私**：宿主模型读取本地文件/图片与向外部生图工具外发分别授权；云宿主查看前请先在本地筛选并脱敏，未经授权不向外部发送原文、图片或提示词，支持真正离线工具与仅输出文字。
- **非商用许可（非开源）**：代码、脚本、原创技能指令与文档采用 [Bottery Studio 非商业用途许可 v1.0](LICENSE)（仅按用途限制商用，个人与机构均可真正非商用；非 OSI 开源许可，商用授权联系维护方 `Reedphoto3` via [GitHub Issues](https://github.com/Reedphoto3/bottery-studio/issues)）。
- **样图边界**：图库与随包 2 张基准图单列，仅限有权授予范围内的非商业展示与本地参考，不授予第三方在线上传或单独打包转售权；在线生图默认只用获准文字或用户有权上传的自备图，详见 [素材与许可说明](USAGE.md)。

## 详细文档

- [工作流程](skills/bottery-studio/SKILL.md) — 脱敏提炼、两阶段授权、构图护栏、只读预览与交付验收
- [支持工具与试用示例](skills/bottery-studio/references/models.md) — 区分 Gemini Apps / Antigravity / 开发者 API 与本地工具
- [提示词与 Bot 提炼](skills/bottery-studio/references/prompts.md) — 通用提示模板、反污染句与虚构 Bot 示范
- [动作索引与参考图](skills/bottery-studio/references/references.md) — 按意图选用参考图、随包基准与纯文字回退
- [素材与许可说明](USAGE.md) — 分项许可范围、图片/随包边界、隐私数据流与 AI 标识合规
- [预览工具与开发维护](AGENTS.md) — Python 3.9+ / Pillow 10+ 离线预览、单元测试与维护约定
