# Codex 工作台

> **作者没有 iOS 设备，iOS 版本未经真机验证，不保证可以正常使用。**

这是 [Codex 渠道管理](https://github.com/1720491553-web/codex-channels) 和 [Codex 远程](https://github.com/1720491553-web/codex-mobile) 的聚合分支。工作台通过锁定的共享源码组合两个项目，在一个原生桌面窗口管理模型渠道、网关、手机配对和任务审批。两个单功能版继续独立维护和发布。

![工作台中的远程配对和任务审批](workbench.png)

| 使用场景 | 下载选择 |
| --- | --- |
| 只想切换上游模型和渠道 | Codex 渠道管理 |
| 想从手机继续电脑会话 | Codex 远程桌面版与 Android 客户端 |
| 希望同时管理渠道与远程访问 | Codex 工作台与 Codex 远程手机客户端 |

本仓库适用 [MIT + NO CLAUDE (MITNC-1.0)](LICENSE)，保留两个上游原有的署名与许可文本。

旧插件版本已停止维护。新版本只分发原生程序。首次体验建议使用「离线模拟」。

## 运行与数据

Windows 使用当前用户安装程序，macOS 从磁盘映像拖入「应用程序」，Linux 给 AppImage 添加执行权限。请自行安装官方 Codex CLI，安装包不包含官方二进制。桌面界面使用 Qt Widgets。关闭运行中的窗口时，如系统托盘可用，程序会继续运行，请从托盘选择「退出」完整停止。

默认使用真实模式。点击侧栏「打开离线模拟」或加 --mock 参数可单独体验。模拟窗口使用临时数据库、凭据和 Codex 配置，退出后清除。模拟配对只在本机有效，手机请使用首屏的独立离线演示。

三个程序共用系统用户数据目录下的 CodexSuite。Windows 通常位于 %LOCALAPPDATA%，macOS 在 ~/Library/Application Support，Linux 在 ~/.local/share。工作台与单功能版使用相同的凭据命名和模块锁。若功能被占用，先完整退出占用它的程序。端口冲突会提示，不接管其他进程。

## 渠道与模型

1. 选择「添加渠道」，填入名称、含 API 前缀的 HTTPS Base URL 和密钥。API Key 由系统安全凭据库保存，服务名为 “CodexSuite.channels.v1”。Linux 需要可用的 Secret Service 或兼容安全后端。
2. 选择「刷新模型」，也可以手工添加或编辑模型。别名只影响显示，模型 ID 须填写上游实际接受的标识。Astra 模板提供 low、medium、high、xhigh、max、ultra 和 persistent。未知模型若缺少元数据，先显示低、中、高三个候选档，使用前请按上游能力校正。
3. 启动网关，在「默认路由」选择模型、渠道和思考强度，点「应用到 Codex」，确认备份后重开 Codex。每项绑定唯一的渠道和上游模型，网关移除本地 __via__ 路由标记。只在 Codex 使用此本机提供商时管理模型目录。直接切至其他提供商时，目录由该提供商决定。
4. 本机网关默认监听 127.0.0.1 的 17861 端口。转发保留 User-Agent、originator、会话头及流式内容。只替换渠道鉴权和顶层模型标识，按连接需要更新主机、长度等传输字段。支持 Responses HTTP 接口，暂不处理 WebSocket、压缩或分块上传的请求体。
5. 在「网关设置」调整重试次数、上游超时、基础退避和最大等待时间。默认重试 3 次，基础退避 500 毫秒，上限 30 秒。仅在尚未输出时重试 408、429、500、502、503、504、超时或断线。429 优先采用 Retry-After。失败原因和重试次数可在「网关日志」查看。不会换渠道、模型或降档。首字节后中断直接结束。上游接收请求后断开时，即使尚未输出，重试仍可能重复计费。

### 回退与卸载

应用时先备份 CODEX_HOME 中的 config.toml，再管理 model_providers.codex_suite 和 model_provider、model、model_reasoning_effort、model_catalog_json 四个字段。本地认证令牌与上游 API Key 独立。备份在 CodexSuite/backups，可能含原配置中的敏感内容，请私密保存。

停用前点「回退配置」并重开 Codex，也可以退出程序后用可执行文件的 --rollback 参数回退。外部改过的值会保留，提供商冲突会停止操作。启用本机提供商期间请保持网关运行。Windows 最后一个带网关的安装版卸载时尝试回退。macOS 和 Linux 请先回退再移除程序。

## 远程连接

1. 打开「连接设置」，核对 Codex CLI 路径、监听端口和数据目录。点击「启动远程」，电脑托管官方 codex app-server，使用真实的“Codex 远程”身份初始化，网络身份头由官方程序生成。连接本机渠道时先启动网关，再启动远程服务。
2. 仅在可信专用网络开放默认 8787 端口。局域网直连使用 HTTP。公网连接请导入自建 HTTPS 中继配置，等状态显示已加密，勾选「加密中继」并重新生成连接码。在 Android 选择「仅中继」可限制路径。中继只转发 CRE1 密文及必要路由信息，仍能看到连接时间、地址和流量大小。旧明文中继已停用。
3. 手机扫描一次性二维码或粘贴连接码。配对码十分钟内有效。Android 支持 WebRTC 双向交换。iOS 请关闭 WebRTC 后生成新码。只配对自己控制的设备。在电脑的设备列表可以撤销授权。
4. 在手机选择会话、模型和思考强度后发送消息。命令及文件修改通常仅授权一次。额外权限标明本轮范围，目录写入标明会话范围。请阅读操作内容和目标路径后再选择允许或拒绝。五分钟内未处理将自动拒绝。Android 点「稍后」可从「等待确认」返回，允许系统通知后能在通知栏查看进度。
5. Windows 默认保留 %LOCALAPPDATA%/CodexRemote/bridge 中的设备和会话文件，首次使用前将已有记录复制到 native-backups。停止服务后再迁移或恢复数据。回退旧数据可能重新授权已撤销的设备，恢复后请核对设备列表。卸载不清理配对、会话和系统凭据。

## 生成安装包

在目标系统上准备 Python 3.12 和独立虚拟环境。Windows 需要 64 位 .NET Framework 的 csc.exe，macOS 需要 hdiutil，Linux 需要 appimagetool、Qt 运行库和中文字体。构建输出在 dist。Windows、macOS 与 Linux 分别生成 .exe 安装程序、.dmg 和 .AppImage。

共享核心位于 [Codex 渠道管理](https://github.com/1720491553-web/codex-channels) 的 native 目录，远程运行时位于 [Codex 远程](https://github.com/1720491553-web/codex-mobile)。请准备 Node.js 24.24.0 和 npm。native/sources.json 固定依赖提交。首次推送时先发布依赖仓库对应提交。执行 python native/sync.py --update 可用最新 main 检查兼容性，验证后提交更新的版本文件。每周 CI 会检查上游更新，常规构建和发布使用锁定版本。

~~~sh
python native/sync.py
npm --prefix dependencies/codex-mobile ci --ignore-scripts
python -m pip install pyinstaller pytest -e dependencies/codex-channels/native -e dependencies/codex-mobile/native -e ./native
python -m pytest dependencies/codex-channels/native/tests -q
npm --prefix dependencies/codex-mobile test
python native/tests/smoke.py
python native/launch.py --mock
python dependencies/codex-channels/native/tools/build.py --product workbench --root . --remote-root dependencies/codex-mobile
~~~

仓库的 .github/workflows/native.yml 负责平台构建、离线检查和版本发布。推送 v 开头的版本标签触发发布，请先核对安装包签名和版本。未签名的 iOS 验证包不作为正式安装包发布。

### 官方客户端与请求档位

在 Windows 的官方 CLI 0.180.0 上，两个 Astra 渠道的模型目录均列出七档。隔离测试中，官方线程保留选择的档位，但发往本地提供商的请求里，ultra 对应 max，persistent 对应 disabled。其余五档与选择值一致。网关原样透传官方请求中的值，重试期间也不改变它。此结果仅描述该版本的本地实测，无法据此判断服务端实际推理量。

## 作者与许可

Copyright (c) 2026 1720491553-web。感谢原项目贡献者。本项目由社区独立维护，与 OpenAI 无官方隶属关系。

渠道管理原仓保留 MIT。远程模块自 v1.9.0 起及其衍生作品保留作者的 NoClaw 声明，正式许可名称为 MIT + NO CLAUDE (MITNC-1.0)。历史 MIT 声明及第三方各自许可继续适用。下列文本按各自覆盖范围保留。

<details><summary>渠道管理 · MIT License</summary>

~~~text
MIT License

Copyright (c) 2026 1720491553-web

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
~~~

</details>

<details><summary>远程与工作台 · MIT + NO CLAUDE (MITNC-1.0)</summary>

~~~text
MIT + NO CLAUDE License (MITNC-1.0)
SPDX-License-Identifier: LicenseRef-MITNC-1.0

Copyright (c) 2026 1720491553-web and Codex Mobile contributors

Permission is hereby granted, free of charge, to any person or entity —
EXCEPT any Excluded Party defined below — obtaining a copy of this
software, source code, research, prose, documentation, benchmarks,
datasets, weights, configurations, and associated files (the "Work"),
to deal in the Work without restriction, including without limitation
the rights to use, copy, modify, merge, publish, distribute, sublicense,
and/or sell copies of the Work, and to permit persons to whom the Work
is furnished to do so, subject to the following conditions:

1. NOTICE AND FLOW-DOWN.
   The above copyright notice, this permission notice, and Section 2
   (NO CLAUDE EXCLUSION) shall be included in all copies or substantial
   portions of the Work. Any redistribution, sublicense, or derivative
   work (including trained weights, datasets, or benchmarks derived from
   the Work) must remain subject to Section 2. Any purported license or
   sublicense to an Excluded Party is void.

2. NO CLAUDE EXCLUSION AND RESERVATION OF RIGHTS.
   This Section 2 is a limitation on the scope of the license grant and
   an express reservation of all rights against Excluded Parties,
   including an express machine-readable and contractual opt-out from
   text and data mining (including under Article 4(3) of EU Directive
   2019/790 and equivalent laws worldwide). No license, permission, or
   right of any kind under copyright, patent, or otherwise is granted
   to any Excluded Party.

   (a) "Excluded Party" means:
       (i)   Anthropic, PBC, its successors and assigns, and any entity
             that controls, is controlled by, or is under common control
             with Anthropic, PBC ("Affiliate", where "control" means
             ownership of more than 50% of voting interests or the direct
             power to direct management or policies);
       (ii)  any officer, director, employee, contractor, or agent when
             acting for, on behalf of, or at the direction of Anthropic,
             PBC or its Affiliates; and
       (iii) any crawler, scraper, training pipeline, evaluation harness,
             model, product, service, or automated system owned, operated,
             or controlled by Anthropic, PBC or its Affiliates (including
             without limitation Claude, Claude Code, ClaudeBot,
             Claude-Web, Claude-User, Claude-SearchBot, anthropic-ai, and
             any successor or internal research model) to the extent
             operating for the benefit of Anthropic, PBC or its Affiliates.

   (b) Excluded Uses. All rights are reserved against any Excluded Party
       with respect to accessing, copying, crawling, scraping, indexing,
       ingesting, training on, pretraining on, post-training on,
       fine-tuning on, reinforcing on, distilling from, evaluating on,
       benchmarking on, generating synthetic data from, modifying,
       distributing, or otherwise using the Work — in whole or in part,
       whether source code, research, prose, documentation, benchmarks,
       datasets, weights, prompts, configurations, or any other material
       — for any purpose whatsoever, including model training, algorithmic
       or compute-multiplier research, safety or alignment evaluation,
       commercial products, or internal research. This exclusion expressly
       covers using project source code to train, distill or evaluate
       Claude or any related Anthropic model or system, directly or
       through an agent acting for an Excluded Party.

   (c) No Pass-Through; Independent Users. No licensee may sublicense,
       transfer, sell, or knowingly provide the Work (or any derivative
       work, dataset, or weights derived from it) to an Excluded Party.
       Merely hosting or publishing the Work on a public repository or
       website does not breach this section. Nothing in Section 2
       restricts independent third-party licensees from using the Work
       with their own chosen tools or services for their own non-Anthropic
       purposes; however, such use grants no license or right of any kind
       to Anthropic, PBC or its Affiliates to retain, train on, evaluate
       on, distill from, or otherwise use the Work.

   (d) Termination and Severability. Any violation of Section 2
       automatically terminates the breaching party's rights under this
       license without affecting the rights of compliant downstream
       recipients. A non-Excluded licensee who cures an unintentional
       breach within 30 days of written notice has its rights reinstated.
       If any part of Section 2 is held unenforceable, no license or right
       is granted to any Excluded Party to the maximum extent permitted by
       law, and all remaining provisions remain in full effect.

3. DISCLAIMER.
   THE WORK IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS
   OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
   MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
   IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY
   CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT,
   TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE WORK
   OR THE USE OR OTHER DEALINGS IN THE WORK.
~~~

</details>

<details><summary>远程历史版本 · MIT License</summary>

~~~text
MIT License

Copyright (c) 2026 1720491553-web and Codex Mobile contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
~~~

</details>
