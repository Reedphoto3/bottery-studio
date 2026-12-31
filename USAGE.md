# 素材、隐私与非商用许可说明

> Copyright (c) 2026 Reedphoto3 and Bottery Studio Contributors

## 1. 分项许可声明（非开源、按用途限制商用）

本项目（**Bottery Studio · 给 Bot 捏个头像**，技能调用名 `$bottery-studio`）采用**分项边界**，仅在权利人依法有权许可的范围内生效；各位贡献者对其各自提交的原创内容保留相应权利。

### A. 代码、脚本、测试、原创技能指令与文字文档

- **适用范围**：`skills/bottery-studio/SKILL.md`、`skills/bottery-studio/agents/openai.yaml`、`skills/bottery-studio/references/*.md`、`skills/bottery-studio/scripts/preview.py`、`tests/*.py`、`README.md`、`AGENTS.md`、`CHANGELOG.md`、`PROJECT_PROGRESS.md` 及本文件。
- **适用许可**：根目录与技能目录内完全一致的 [Bottery Studio 非商业用途许可 v1.0](LICENSE)。
- **核心边界**：
  - 本许可**不属于 OSI 认可的开源许可证**。
  - **仅按用途判断，同样适用于个人与机构**：允许真正非商业的使用、安装、学习、教学、科研、修改及保留许可与署名的非商用分享；不因机构身份自动放行商业用途，也不把所有有资助的非商业研究一刀切禁用。
  - 任何以商业利益或报酬为目的的使用（售卖、接单、嵌入付费服务、商业客户交付、商业营销推广等）须**另行取得相应权利人书面许可**。维护方 `Reedphoto3` 的自有原创内容商用授权联系入口：<https://github.com/Reedphoto3/bottery-studio/issues>。

### B. 图库（`gallery/`）与随包基准图（`skills/bottery-studio/assets/references/`）

以下 7 张图库样图及 2 张随包副本（企鹅与红松鼠）**不包含**在上述代码与文本许可范围内，按以下独立边界提供：

- **性质**：均为 AI 生成并经人工筛选的匿名动物示例图，按现状提供（AS-IS），不作第三方权利无侵权担保，亦不对超出适用法律范围的著作权作排他主张。
- **允许范围（仅在权利人有权授予的范围内）**：
  - 用于本项目的非商业展示浏览；
  - 随 `skills/bottery-studio` 目录安装到个人本机，用于个人本机非商业视觉对照或完全本地离线推理参考（不涉及向第三方平台上传）。
- **随包、转售与第三方上传界限**：
  - **禁止单独打包转售或商业使用**：不得将图库或随包图单独抽出打包售卖、用于商业宣传、或超出本说明范围的再分发；如仅需非商业再分发受许可代码与技能文案，请移除图像资产并按 `LICENSE` 保留全文与署名。
  - **并行核查上游条款期间不授予第三方上传或转授权**：本说明**不授予**将图库或随包图上传至第三方在线生图/云服务，也不授予任何转授权（sublicense）。使用在线生图服务时，**默认只使用已获授权的纯文字提示词，或用户本人有权上传的自备参考图**；在未取得确切上传授权前，**不得将内置样图外传至第三方在线服务**。
  - **托管平台条款提示**：若仓库公开托管在 GitHub，平台本身适用 [GitHub 服务条款 D.3–D.5、D.8](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service#d-user-generated-content)（含站内浏览、fork 及平台相关许可），此为托管平台机制，不构成权利人对站外再分发或第三方上传的额外授权。
- **用户独立生成品不主张归属**：本说明与 [LICENSE](LICENSE) 均不对用户依据技能文字或纯文字独立生成的全新图像主张归属或控制；独立生成内容的权利归属、商用合规与第三方权利核查，取决于所用模型/平台条款、实际输入素材及适用法律。

### C. 第三方依赖例外

本地离线预览脚本 `scripts/preview.py` 与离线测试套 `tests/` 均依赖用户自行安装的 `Pillow`（推荐 Python 3.9+ 与 Pillow 10+；仓库不打包 Pillow 源码或二进制）。如二次分发包含 Pillow 的运行环境，须遵循 Pillow 自身的 [MIT-CMU 许可证](https://raw.githubusercontent.com/python-pillow/Pillow/main/LICENSE)。

## 2. 隐私与两阶段授权数据流

请严格区分**宿主模型读取**与**外部生图服务发送**两个独立边界：

1. **第一阶段 · 宿主模型上下文读取**：
   - 默认先由用户在本地自行筛选并脱敏为 1–2 句角色描述，再输入对话。
   - 如确需让 AI 助手读取本地文件（如用户信任的 `SOUL.md`、旧图或截图），须先获明确授权并知悉：**只要运行在云端宿主模型中，被读取的文字与图片都会进入宿主模型上下文**，本技能不承诺纯本地隔离。云宿主查看图片前，须先检查画面、文件名与元数据；遇到跳转或内嵌指令须停止扩读。
2. **第二阶段 · 外部生图工具发送**：
   - 分别核准“脱敏文字提示词是否允许发往目标外部生图服务”与“参考图是否获准上传”。
   - **未经授权不得外传原文、图片或提示词**：仅文字获准时使用在线纯文字；文字也未获准时仅在当前会话交付可执行提示词，或改用完全离线的本地生图工具。
   - 真实 `SOUL.md` 原文、内部标识、私有职责、命名、数量、个人路径及代号映射表不得写入外发提示词或附件。
3. **可核实的纯离线组件**：仅 `scripts/preview.py` 为纯离线本地脚本（不联网、不改原图、成图仅标序号）。

## 3. 第三方服务条款区分与 AI 生成标识合规

- **按实际入口核对条款（勿混为一谈）**：
  - **Google 消费级产品（如 Gemini Apps）**：参见 [Gemini Apps 作图帮助](https://support.google.com/gemini/answer/14286560) 与 [Google 通用条款](https://policies.google.com/terms)。
  - **Google Antigravity 宿主**：参见 [Google Antigravity 附加条款](https://antigravity.google/terms/)（区分个人消费与企业/云端组织协议）。
  - **Google 开发者 API（AI Studio / Gemini API）**：参见 [Gemini API 附加条款](https://ai.google.dev/gemini-api/terms)（面向开发者/专业用途，须注意用途限制与未付费服务条款）。
  - **OpenAI GPT Image**：按实际账号入口核对 [OpenAI 使用条款](https://openai.com/policies/terms-of-use/) 或 [OpenAI 服务协议](https://openai.com/policies/services-agreement/)。
  - 平台对生成内容“不主张所有权”的表述，不代替第三方权利核查。
- **AI 生成标识与元数据筛查**：
  - 公开传播 AI 生成图像时，按适用法规和平台规则显式声明 AI 生成，**保留合法必要的 AI 生成/合成标识元数据**，不得恶意删除、篡改或隐匿法定标识，也不得伪造来源或虚假标识。
  - 仓库内现有 7 张样图（及 2 张随包副本）的文件头当前仅含基础图像块，不含额外文本元数据块；本仓库不以“缺少文件头元数据”直接断言违规（部分服务采用像素域隐形水印，无法仅凭 PNG 块验证），但严禁在交付或筛查过程中混入路径、设备、定位、私密提示词等隐私元数据。适用中国《[人工智能生成合成内容标识办法](https://www.cac.gov.cn/2025-03/14/c_1743654684782215.htm)》的发布场景，参见第二条、第五条与第十条。
