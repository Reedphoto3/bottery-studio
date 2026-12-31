# 支持的生图工具与试用示例

本技能本身**不含内置生图引擎**；没有生图工具或未获外发授权时，可直接交付可执行提示词，不强制调用外部服务。以下产品名称仅作兼容性说明，不代表官方合作或背书。

## 1. 在线与本地生图工具（按入口区分条款）

请按**实际使用的入口与账号类型**核对服务协议，不要把消费级应用、IDE 宿主与开发者 API 条款混为一谈：

- **Google 消费级应用（个人推荐入口）**：[Gemini Apps 作图帮助](https://support.google.com/gemini/answer/14286560)，适用 [Google 通用条款](https://policies.google.com/terms) 及对应产品条款。
- **Google Antigravity 宿主**：如在 Antigravity 环境中调用内置绘图能力，适用 [Google Antigravity 附加条款](https://antigravity.google/terms/)（区分个人消费与企业/云端组织协议）。
- **Google 开发者 API（专业/开发入口）**：[Google Gemini API 图像生成文档](https://ai.google.dev/gemini-api/docs/image-generation) 与 [Gemini API 附加条款](https://ai.google.dev/gemini-api/terms)（面向开发者与专业用途，须核对用途限制及未付费服务数据使用规则）。
- **OpenAI GPT Image**：[OpenAI 图像生成指南](https://developers.openai.com/api/docs/guides/image-generation)，按个人或企业账号分别核对 [OpenAI 使用条款](https://openai.com/policies/terms-of-use/) 或 [OpenAI 服务协议](https://openai.com/policies/services-agreement/)。
- **字节 Seedream**：[Seedream 官方说明](https://seed.bytedance.com/en/seedream5_5)（按实际接入平台核对条款）。
- **本地离线工具（适合本机离线推理参考）**：[ComfyUI](https://docs.comfy.org/installation/system_requirements)、[Draw Things](https://drawthings.ai/)、[InvokeAI](https://github.com/invoke-ai/InvokeAI)。

### 外发授权与参考图提醒
- 向任何在线生图工具发送前，须**分别确认**：脱敏文字是否获准发往该服务、参考图是否获准上传。未获文字外发授权时，仅输出提示词或改用完全离线的本地工具。
- **内置图无确切授权不外传**：使用在线生图服务时，默认仅用已获授权的纯文字提示词，或用户本人有权上传的自备参考图；不要将本仓库或随包内置样图上传至第三方在线服务。
- 不要假定任何生图工具能自动访问网页或私有链接。

## 2. 试用路径 A：单角色纯文字起手

在同一段对话里，依次试试下面几句话（其他支持 `SKILL.md` 的助手按对应方式调用）：

1. **画第一张（纯文字默认起手）**　用 `$bottery-studio` 画一只自然微侧 20°、前胸朝向观者、眯眼微笑、双爪托着棕色马克杯的橘猫。做成细腻哑光圆润软陶大头近景头像，浅黄色纯底，无底座和落地阴影。只用文字描述，不传参考图。
2. **只换杯子颜色**　只把橘猫的杯子从棕色改成天蓝色，表情、微侧角度和背景都别动。把两版并排给我看。
3. **跨物种延展一套**　沿用同样的细腻哑光圆润软陶质感和柔光，再画一只自然微侧 20°、前胸朝向观者的小白兔，一耳竖起一耳尖下折，胸前偏侧稳稳夹着带青绿色对勾的小打钩板，浅粉色纯底。
4. **验收 32 px 圆形道具可辨性**　在你自己的可写工作目录运行离线预览脚本（需 Python 3.9+ 与 Pillow 10+，如 `python3 -m pip install "Pillow>=10"`），确认猫爪与杯子、白兔折耳与胸前绿色对勾在 32 px 圆形下清晰可辨：

```sh
python3 "$HOME/.agents/skills/bottery-studio/scripts/preview.py" --out ./review.png ./cat.png ./rabbit.png
```

## 3. 试用路径 B：给 Bot 做一套头像（虚构脱敏示例）

1. **用一两句脱敏描述提炼**　用 `$bottery-studio` 给三个虚构 Bot 设计成套软陶头像：分别是“细致核对清单的核验助手”“随时出发传递消息的外勤助手”和“安静陪读整理的慢读助手”。先给我角色物种、正视或 15–30° 微侧动作、胸前高辨识道具和组内去重理由，确认后再出图或输出分图提示词。
2. **按权限选用纯文字、自备图或离线本地工具**　在线生图且文字获准外发时，直接按提炼后的脱敏纯文字提示词逐张生成（或仅附用户本人有权上传的自备参考图）；如使用完全离线的本地生图工具，可按需参考随包 1 张基准图稳住材质；若未获任何外发授权，直接交付分图提示词。
3. **离线检查 28/32/64 px**　在你的可写工作目录运行离线预览脚本，确认成套头像在浅色和深色界面的 32 px 圆形下都能一眼分清主体与道具。
