# AGENTS.md

本文件面向在此工作区工作的 AI Agent，说明 **MineSweeperTetris 清理与文档化任务** 的目标、约束和标准流程。`meta-AGENTS.md` 是任务概述，本文件是细化步骤的指南。
追加内容见 `extra-AGENTS.md`。

## 1. 任务总览

目标仓库与本地路径：

| 角色 | GitHub 仓库 | 本地路径 | 说明 |
| --- | --- | --- | --- |
| 外层工作区 | `yzc3582/MineSweeperTetris-Analysis-Outer` | 当前 `workspace` 根目录 | 放置 `meta-AGENTS.md`、`AGENTS.md`、`README.md`、临时密钥 |
| 上游原仓库 | `axpokl/MineSweeperTetris` | 不直接作为工作副本 | 纯手工编写的原版游戏源码，不得改动 |
| 主仓库（交付） | `yzc3582/MineSweeperTetris-Analysis` | `workspace/MineSweeperTetris-Analysis` | 从 fork 克隆，**保留先前历史**，便于溯源 |
| 副仓库（交付） | `yzc3582/MineSweeperTetris-Analysis-Silm` | `workspace/MineSweeperTetris-Analysis-Silm` | 由清理后的主仓库树生成，**清除先前历史**，便于快速完整克隆 |
| 额外素材仓库（阶段 D） | `yzc3582/MineSweeperTetris-Analysis-Extra-Assets` | `workspace/MineSweeperTetris-Analysis-Extra-Assets` | 从清理前历史恢复的 `video/` 与 `storeimage/` 美术素材，不参与编译 |

最终交付物：

1. 清理后的主仓库 `yzc3582/MineSweeperTetris-Analysis`：保留原有历史，保留原版代码，只删除与编译无关的内容，并补齐 `README.md`、`.gitignore` 与 `AI/` 目录（`AGENTS.md` 只保留在外层工作区，不放入内层仓库）。
2. 清理后的副仓库 `yzc3582/MineSweeperTetris-Analysis-Silm`：工作树与主仓库最终状态一致，但不包含上游历史，只有干净的初始提交（或仅含本项目自己的少量提交）。
3. 根目录 `README.md`：在第一次删除之前创建，并在每轮删除后同步更新，至少覆盖：
   - 原仓库和游戏的位置
   - 游戏玩法
   - 编译方法（含产物位置、清理方法）
   - 仓库中现有文件的用途
4. 一个位于仓库 `AI/` 目录下的 Python 同步脚本：以 commit 为单位同步上游 `axpokl/MineSweeperTetris`，并按 `.gitignore` 等规则智能丢弃不应进入清理仓库的内容。
5. 向用户说明额外的后续自动化方法（例如用 GitHub Actions 结合该 Python 脚本自动同步）。

> 外层仓库的 `.gitignore` 已忽略 `/keys`、`/MineSweeperTetris-Analysis`、`/MineSweeperTetris-Analysis-Silm`。内层仓库也应有自己的 `.gitignore`，用于记录被清理路径及本地产物，便于同步脚本复用。

## 2. 硬性约束（不得违反）

### 2.1 Git 与 SSH

- **与 GitHub 的所有通信必须走 SSH 信道**，禁止使用 `https://github.com/...` 作为 clone/fetch/pull/push URL。
- `keys/` 中提供临时、无密码、完全权限的 SSH 私钥（`TEMPKEY_ed25519` 及 `.pub`）。仅在工作区本机使用：
  - 不要把密钥内容打印到日志或回复中；
  - 不要把 `keys/` 加入 Git（外层已忽略 `/keys`）；
  - 不要创建新密钥、不要向用户索要外部凭据。
- 在 Windows `cmd.exe` 中可这样为当前会话指定密钥：

  ```bat
  set "GIT_SSH_COMMAND=ssh -i keys/TEMPKEY_ed25519 -o IdentitiesOnly=yes"
  ```

  PowerShell 可用：

  ```powershell
  $env:GIT_SSH_COMMAND="ssh -i keys/TEMPKEY_ed25519 -o IdentitiesOnly=yes"
  ```

  执行前先用 `git remote -v` 检查远端地址是否均为 `git@github.com:...`。若 SSH 主机指纹未信任，按当前环境已有配置处理，不要跳过校验写入不可信配置。

### 2.2 不修改原版代码

- 原项目特色是“纯古法手搓代码”。**不得修改、重构、格式化或重命名原版源码、资源、工程文件与上游构建产物**。
- 清理只能是**删除与编译无关、且非原作者自创的文件**；编译必需文件与原作者自创代码/脚本一律保留（外界版权所有、可联网获取的专有套件除外，如 Valve Steamworks 文件）。
- 如为验证编译必须临时调整设置，只能在临时目录/临时分支试验并回滚，不能提交对原版代码的改动。
- 所有新增的 AI 内容（分析文档、清单、日志、脚本、辅助说明等）**必须放到内层仓库的 `AI/` 子文件夹内**。唯一可放在内层仓库根目录的 AI 内容是 `README.md`；`AGENTS.md` 只保留在外层工作区，**不要复制到内层仓库**。不要把 AI 文件散落在根目录或源码目录中，也不要把原版文件移动到 `AI/`。

### 2.3 保留与清理边界

- **必须保留**：
  - 编译必需的文件（源文件、头文件、工程/解决方案文件、资源文件、运行时数据等，外界版权文件除外）；
  - **确认为原作者自创的代码/脚本/测试**（包括 `steam.bat`、`steambuild.bat`、`steambuild_test.bat` 等 Steam 打包/发布脚本，以及 `bugtest/`、`bugtest2/`…`bugtest6/` 等 BUG 测试包/日志——它们是原作者写的测试，不得直接清理，按第 2.5 节半清理）；
  - 上游已有构建目录 `release*/`（例如 `release32/`、`release64/`）；
  - `LICENSE` 等许可与仓库基础文件；
  - 其它难以确定归属或是否必需的文件（先记录到 `AI/`，不要贸然删除）。
- **应当清理**（先分类、确认非编译必需、且非原作者自创代码/脚本，再从最不重要的开始删）：
  - 演示视频（如 `video/` 中的视频）；
  - 外界可获取/外界版权所有、非作者原创的套件（如 Steamworks SDK/Valve 专有文件、第三方工具和库等）；
  - 编译的中间产物：如 `Temp/` 下的 `.obj`、`.tlog`，IDE 缓存 `.vs/`，`windres` 生成的 `icon32.res`/`icon64.res`，`make.bat` 从 `icon.rc` 复制并替换日期生成的 `icon_.rc`，`-save-temps` 生成的 `block.res`，以及 VS 资源编辑器缓存 `*.aps` 等（具体以本仓库核实结果为准）。
  - 其他经确认与编译无关的缓存、自动生成的测试输出/临时目录等（如 `make.bat` 重建的 `test/` 运行测试拷贝）；难以确定的保留。
- 分类时不能只看扩展名，必须结合 `MineSweeperRush.sln`、`MineSweeperRush.vcxproj`、`make.bat`、`format.bat`、源码 `#include` 和运行时资源引用确认依赖。
- **识别编译中间产物不能只看扩展名**：查看近期 commit（如 `git log --stat` / `git show`），如果某次提交只改了构建脚本的一行或版本日期，却连带修改了若干二进制文件、带下划线/怪名字的文件，应怀疑它们是自动生成物；再回溯构建脚本（如 `windres`、`copy`/重定向、`-save-temps`）确认来源。没有源码/工程直接引用、可由构建重新生成的文件归入中间产物清理；但若生成物被工程直接 `#include`/链接且构建过程不会自动生成（例如需保留的 `version.h`），应保留并在 README 说明。
- **Steam/Valve 专有外部文件必须清理**：`sdk/`（Steamworks SDK、ContentBuilder/steamcmd 等）、`steam/` 下的 Valve 头文件（如 `steam_api.h`）、根目录 `steam_api*.lib` / `steam_api*.dll` 等带有 Valve 版权字样的文件，属于官网可获取的外部依赖；即使被 `steam.h`、`.vcxproj` 或 `make.bat` 直接 `#include`/链接，也按任务要求删除，不随仓库分发（也符合 GPL-3.0 对专有依赖分发的审慎处理）。游戏自身的 `steam.cpp`、`steam.h` 源码以及 `steam.bat`、`steambuild*.bat` 等原作者脚本仍保留。
- README 的编译说明必须明确提示：Steamworks 头文件、库和运行时 DLL 因 Valve 版权/许可原因已从仓库清理，编译前需自行从 Steamworks 官方 SDK 获取并按原工程路径补齐；不要声称仓库克隆后可直接无依赖编译。
- **绝对不要删除 `release*/` 下的上游构建产物**。

### 2.4 删除流程（每类都必须执行）

`README.md` 必须在第一次删除前就已经存在。随后**每一类删除**严格按以下顺序在分支中完成：

1. 从最新主分支切出清理分支（如 `clean/video`），不要直接在主分支删除；
2. 在该分支内执行本类删除，并用 `git rm` 等标准方式暂存变更；
3. 同步更新 `.gitignore`，把已清理类别纳入忽略规则。`.gitignore` 必须使用两段注释分开：
   ```gitignore
   # 全清理（文件夹内已无残留）
   # 半清理
   ```
   只有文件夹内已无残留的路径才能写入忽略：纯完整清理的路径放入 `# 全清理（文件夹内已无残留）`；半清理后移走脚本并删除原目录的路径放入 `# 半清理`。若原目录仍残留待半清理文件，暂缓写入忽略，待第 2.5 节半清理完成后再补充。
4. 更新 `README.md`：删除本轮已删类别的相关表述（文件表、目录说明、玩法/编译描述中不再出现已不存在的文件）；
5. **先通过 SSH 将清理分支推送到 GitHub 并保留远端分支**（如 `git push -u origin clean/video`），再合并回主分支并推送主分支；
6. 检查工作区干净、构建不受影响；然后进入下一类。

> 每轮清理分支都必须发布到 GitHub（不能只推 `main`），合并后也不删除远端清理分支，以便查看每轮变化。

建议按“最不重要 → 较不重要 → 需谨慎确认”的顺序推进（仅适用于完整清理内部；**全部完整清理完成后才做半清理**，见第 2.6 节），例如：

1. 演示视频/媒体素材（其中的原作者视频处理脚本按第 2.5 节半清理）；
2. 外界可获取/版权所有、非作者原创的套件（Steamworks/Valve 专有文件、第三方工具等）；
3. 编译的中间产物、缓存、自动生成的测试输出/临时目录（原作者的 BUG 测试按第 2.5 节半清理）；
4. 每轮结束后复核剩余内容是否还有可安全清理项。

### 2.5 半清理流程（每类都必须执行）

“半清理内容”是指**属于不清理内容（原作者自创代码/脚本/测试等），但没那么重要**的文件，例如“仅仅用来处理视频的脚本”和“BUG 等的测试”（如 `bugtest/`、`bugtest2/`…`bugtest6/`）。这类内容不直接删除，而是保留到 `.trash/` 中：

1. 与第 2.4 节一样从最新主分支切出清理分支（普通清理为 `clean/<类别>`，半清理为 `clean/half/<类别>`，如 `clean/half/video`），在分支内操作；
2. 新建仓库根目录下的 `.trash/`，**保持原相对目录结构**移动文件，例如 `video/0/ffmpeg_make.bat` 移动后变为 `.trash/video/0/ffmpeg_make.bat`；
3. 移动完成后删除原来的目录（不能留下空的 `video/` 等目录），用 `git add`/`git rm` 暂存变更；
4. 此时原目录已无残留，更新 `.gitignore` 登记原路径（放入 `# 半清理` 段；不要与 `# 全清理（文件夹内已无残留）` 段混放），但 **不要忽略 `.trash/`**，它需要被提交以便保留原作者脚本；
5. 创建/更新 `.trash/README.md`：内容风格类似根目录 `README.md`，解释半清理是什么、为什么保留这些文件，并列出 `.trash/` 中各文件/目录的原路径、用途与来源轮次；
6. 更新 `README.md`：删除原路径相关表述，并在文件用途中说明 `.trash/` 的用途；
7. 提交并 **先通过 SSH 将半清理分支推送到 GitHub 并保留远端分支**（如 `git push -u origin clean/half/video`），再合并回主分支并推送主分支；
8. 不属于半清理的反例：记录心路历程的 `note.txt`、`bugrepair.txt` 等 txt 备忘属于作者内容，直接保留在原处，不移动也不删除。

### 2.6 整体顺序（优先级最高）

该顺序**优先于**“最不重要 → 较不重要 → 需谨慎确认”的类别排序：

1. 先完成全部**完整清理**（第 2.4 节，直接删除，分支命名为 `clean/<类别>`）；
2. 所有完整清理完成后，再统一进行**半清理**（第 2.5 节，移入 `.trash/`，分支命名为 `clean/half/<类别>`）。

不得在完整清理尚未结束时穿插半清理，也不得用 `clean/...` 分支执行半清理。

## 3. 标准工作步骤

### 阶段 A：准备

1. 检查 `keys/TEMPKEY_ed25519` 存在且外层 `git status` 干净。
2. 按外层 `.gitignore` 的约定，通过 SSH 克隆 fork 到 `workspace/MineSweeperTetris-Analysis`：

   ```bat
   git clone git@github.com:yzc3582/MineSweeperTetris-Analysis.git MineSweeperTetris-Analysis
   ```

3. 进入内层仓库，确认默认分支与远端；可添加上游只读远端（同样使用 SSH）：

   ```bat
   git remote add upstream git@github.com:axpokl/MineSweeperTetris.git
   ```

4. 在**任何删除之前**，先创建/补齐内层仓库根目录 `README.md`（初版可以说明当前仓库全貌，并列出待清理项），同时可放入内层 `.gitignore`。提交并推送到主分支。
5. 创建 `AI/` 目录，在其中记录完整分类清单（路径、大小、是否编译必需、用途、处理决定、计划轮次）。

### 阶段 B：分类与清理

1. 先分类、后删除，不可边猜边删。
2. 每轮删除严格执行第 2.4 节分支流程。
3. 每轮删除后确认：
   - 原版代码内容无修改；
   - `release*/` 完整保留；
   - `README.md` 描述与当前仓库一致；
   - 能验证编译时，按 README 中的方法做一次构建验证（若本机缺少工具链，如实记录未验证，不要假称构建通过）。
4. 主仓库清理完成后，再生成副仓库 `MineSweeperTetris-Analysis-Silm`：
   - 不能在主仓库上强推覆盖历史；
   - 以清理后的最终树创建无上游历史的干净仓库（如从最终树初始化/孤儿提交），通过 SSH 推送到 `git@github.com:yzc3582/MineSweeperTetris-Analysis-Silm.git`；
   - 验证副仓库历史不含上游历史，且工作树与主仓库最终树一致。

### 阶段 C：产出同步脚本与说明

在 `AI/` 中实现并测试 Python 同步脚本，并在交付说明中给出后续 Actions 自动化建议。脚本要求见第 5 节。

### 阶段 D：清理完成后的可选后续（Extra-Assets）

清理与交付完成后，已将示例视频、Steam 商店图片等美术素材恢复到第三仓库 <https://github.com/yzc3582/MineSweeperTetris-Analysis-Extra-Assets>（本地路径 `workspace/MineSweeperTetris-Analysis-Extra-Assets`，外层 `.gitignore` 已忽略），素材提取自清理前提交 `bb59da4a8450542745733694f903f09d1560711a`。该阶段不阻塞清理阶段，也不改变“不修改原版代码”、全程 SSH 等约束。

## 4. README.md 规范

`README.md` 面向想了解游戏、想编译或想继续维护仓库的读者，必须保持**与实际仓库文件一致**：

1. **原仓库和游戏的位置**
   - 上游源码仓库 `https://github.com/axpokl/MineSweeperTetris`；
   - 相关 fork / 主仓库 / 瘦身仓库链接；
   - 游戏位置：Steam 上的 MineSweeper Tetris（app `2204230`）与 MineSweeper Rush（app `3665840`）页面及本仓库中可执行文件/构建目录位置。
2. **游戏玩法**
   - 说明游戏目标、基本规则、操作方式、模式/特色；
   - 内容应以仓库内说明文档（如 `readme.txt`、`help.txt`、`guide.txt`、`guide_.txt`、`about.txt`、`MineSweeperRush 更新.txt` 等）、源码与实际上游页面为准，不要凭空编造。
3. **编译方法**
   - 所需环境与工具链；
   - **Steamworks 依赖说明**：Valve 专有的 Steamworks 头文件、库与运行时 DLL 已按版权/许可原因清理，编译前需自行从 Steamworks 官方 SDK 获取并按原工程路径补齐；
   - 具体编译步骤/命令（根据仓库中的 `.sln`、`.vcxproj`、`make.bat` 等核实后编写）；
   - **产物位置**：明确列出输出目录/可执行文件所在位置（例如 `Output/`、`release32/`、`release64/` 等，以实际核实为准）；
   - **清理方法**：说明如何清理中间产物/构建缓存，以及哪些目录（源码、`release*/`）不可误删。
4. **仓库文件用途**
   - 以表格或分组列表说明清理后根目录中每个文件/文件夹、`.trash/` 及 `AI/` 目录的用途；
   - 每轮删除后同步删除已不存在的条目、更新说明；
   - 不夸大文件用途，不确定时注明“需结合实际工程确认”。

`README.md` 应描述**当前仓库状态**；清理过程历史主要保留在 Git 提交记录和 `AI/` 记录中，不必在 README 中保留已删除类别的介绍。

半清理完成后，还需维护 `/.trash/README.md`（见第 2.5 节）：内容类似根目录 `README.md`，解释半清理是什么、为什么保留这些文件，并列出 `.trash/` 中各文件/目录的原路径与用途。

## 5. 上游同步脚本要求

脚本放在内层仓库 `AI/` 下（建议 `AI/sync_upstream.py`），用途：以 **commit 为单位**把上游 `axpokl/MineSweeperTetris` 的更新同步到清理后的仓库（主仓库，并可按需支持瘦身仓库/目标分支）。

至少应满足：

- 使用 Python 3 标准库即可运行，优先通过 `subprocess` 调用 Git，尽量减少额外依赖；
- 所有远端操作用 SSH 地址，支持通过参数指定上游/目标仓库、分支、起始/上次同步 commit；
- 按上游提交顺序逐个应用，保留提交说明和对应关系，并在状态文件（如 `AI/sync_state.json`）记录最后同步的上游 commit SHA，保证可重复运行、幂等；
- **只根据 commit 内容同步文件**：逐个读取上游 commit 的树/差异内容（新增、修改、删除、重命名）来应用文件，不依据本地文件系统或工作区扫描结果推断变更；
- **智能丢弃排除内容**：读取目标仓库 `.gitignore`（以及可能的内置清理规则），区分 `# 全清理（文件夹内已无残留）` 与 `# 半清理` 两段；同步时跳过被完整清理/忽略的路径，不能让上游已删除内容重新出现，也不能把排除内容带进提交；
- **半清理内容映射（考虑项）**：若上游变更命中“半清理”规则（如视频处理脚本、`bugtest*` 测试），考虑将内容以原相对路径同步到 `.trash/<原路径>`，而不是直接丢弃或放回原路径；同步后应提示/维护 `.trash/README.md`，并提供开关及 `--dry-run` 预览，不得静默覆盖已有作者文件；
- 处理删除、重命名、二进制文件与冲突：遇到无法自动处理的冲突应安全中止、给出明确提示，不强行覆盖或强推主分支；
- 提供 `--dry-run` 等预演模式，便于先查看将同步哪些 commit 和文件；
- 小技巧：GitHub 上 commit / Pull Request 等 URL 后加 `.diff` 可获取 diff 格式变动（例如 `https://github.com/yzc3582/MineSweeperTetris-Analysis/commit/bb59da4a8450542745733694f903f09d1560711a.diff`），可辅助实现同步脚本的预演/校验；但脚本的 Git 远端操作仍须使用 SSH 地址，不以 HTTPS 作为 clone/fetch/push 信道；
- 脚本不得修改原版源码逻辑，因排除规则丢弃文件时应在输出中列出被丢弃路径。

同步脚本本身及其说明、测试记录都应放在 `AI/` 内。外层工作区可另写自动化建议（GitHub Actions 定时/手动触发，通过 Secrets 配置部署密钥或使用 GitHub App，调用该脚本同步并开 PR 检查），但不要把临时密钥提交进仓库。

## 6. 交付验收清单

完成前逐项核实并如实报告：

- [ ] 全程 GitHub 通信使用 SSH；临时密钥未被提交或泄露；
- [ ] 主仓库保留先前历史，且历史与工作树中原版代码未被修改；
- [ ] `release*/` 完整保留；编译必需文件与原作者自创脚本（如 Steam 打包脚本）保留；
- [ ] Valve/Steamworks 等外界版权专有文件已清理，且 README 提示编译前需自行获取补齐；
- [ ] 清理按类别分分支执行，每轮分支均推送到 GitHub 并保留远端分支，且每轮均更新 `README.md` 并合并回主分支；
- [ ] 半清理内容已按原目录结构移入 `.trash/`，原目录已删除，原作者脚本仍被保留；且全部完整清理后才进行半清理，分支名分别使用 `clean/<类别>` 与 `clean/half/<类别>`；
- [ ] 半清理时创建并维护了 `/.trash/README.md`，说明半清理含义与原路径/用途；
- [ ] `README.md` 在首次删除前已创建，并完整覆盖位置、玩法、编译方法（产物位置、清理方法）、文件用途；
- [ ] 所有 AI 额外内容位于内层仓库 `AI/`（内层根目录仅保留 `README.md`；`AGENTS.md` 仅保留在外层工作区）；
- [ ] 内层仓库带有合适的 `.gitignore`，并用 `# 全清理（文件夹内已无残留）` 与 `# 半清理` 两段注释分开，且无残留前未提前忽略；
- [ ] 副仓库 `MineSweeperTetris-Analysis-Silm` 已生成并推送，清除了上游历史，工作树与主仓库最终状态一致；
- [ ] 上游同步 Python 脚本已产出并实际测试（至少 `--dry-run` 及一次受控同步验证）；
- [ ] 已向用户说明后续自动化同步方案（如 Actions + Python 脚本）。

