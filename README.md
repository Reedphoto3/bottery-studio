# Bottery Studio · 给 Bot 捏个头像

**Bottery Studio**（Bot + Pottery）是一个可独立安装的软陶头像技能（技能调用名保持通用的 `clay-avatar-studio`）：用一句话描述，给自己或 Bot 做出细腻哑光的软陶大头头像，并检查缩到 32 像素圆形后是否依然清晰好认。

## 效果示例

> 以下 7 张样图均为 AI 生成并经人工筛选，用于展示软陶材质与大头近景构图（点击可查看原图）。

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

1. **安装技能目录**：把 [skills/clay-avatar-studio](skills/clay-avatar-studio) 复制或链接到用户级技能目录（默认推荐 `~/.agents/skills`，兼容 `${CODEX_HOME:-$HOME/.codex}/skills`；目标已存在时先核对旧版）。为兼容既有安装流程，技能目录与调用名统一为 `clay-avatar-studio`。独立安装自带 2 张基准参考图（企鹅与红松鼠）与许可入口，不依赖 `gallery/` 目录，也不默认联网。

```sh
dest="$HOME/.agents/skills"
mkdir -p "$dest"
if [ ! -e "$dest/clay-avatar-studio" ] && [ ! -L "$dest/clay-avatar-studio" ]; then
  ln -s "$PWD/skills/clay-avatar-studio" "$dest/clay-avatar-studio"
fi
```

2. **打开新会话，复制一句试画**：

```text
用 $clay-avatar-studio 画一只自然微侧、眯眼微笑、双爪托着棕色马克杯的橘猫，细腻哑光圆润软陶大头近景，浅黄纯底。只用文字描述，不传参考图。
```

给 Bot 配头像时，直接提供一两句脱敏角色描述即可自动提炼动作与胸前道具；兼容主流在线生图工具与本地生图工具（详见 [支持工具与试用示例](skills/clay-avatar-studio/references/models.md)），没有绘图工具时也能直接生成可执行提示词。

## 隐私与非商用许可

- **隐私**：默认仅使用脱敏后的简短描述；如你主动授权读取自己信任的 `SOUL.md`，当前宿主 AI 模型仍可能接收上下文，敏感信息绝不会写入生图提示或上传附件。
- **许可（非开源、禁止商用）**：代码、脚本、原创技能指令与文档采用项目专用 [非商业用途许可（草案）](LICENSE)（仅按用途判断，个人与机构均可真正非商用；非 OSI 开源许可，任何商业用途须另行取得书面许可）；图库与内置参考图另列边界，仅在有权授予范围内供非商用展示与本地参考，详见 [素材与许可说明](USAGE.md)。

## 详细文档

- [工作流程](skills/clay-avatar-studio/SKILL.md) — 脱敏提炼、构图护栏、参考图回退与交付验收
- [支持工具与试用示例](skills/clay-avatar-studio/references/models.md) — 在线/本地生图工具与单张、成套试用步骤
- [提示词与 Bot 提炼](skills/clay-avatar-studio/references/prompts.md) — 通用提示模板、反污染句与虚构 Bot 示范
- [动作索引与参考图](skills/clay-avatar-studio/references/references.md) — 按意图选用参考图、随包基准与纯文字回退
- [素材与许可说明](USAGE.md) — 分项许可范围、图像边界、隐私数据流与 AI 标识合规
- [预览工具与开发维护](AGENTS.md) — 离线 28/32/64 px 预览脚本安装、单元测试与维护约定
