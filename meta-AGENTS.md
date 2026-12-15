# meta-AGENTS.md

请根据下面的简单约束，补充细节，生成详尽的`AGENTS.md`。
`meta-AGENTS.md` 相当于是任务的概述，用于生成 `AGENTS.md`；
`AGENTS.md` 则是细化步骤的指南。
亦可参考同目录的`README.md`。
如果你想，你可以先主动克隆下文中的fork并浏览，以定向补充细节。
另外，`AGENTS.md` 内原样包含一句：
````markdown
追加内容见 `extra-AGENTS.md`。
````

【目标】
清理仓库 https://github.com/axpokl/MineSweeperTetris，
并逐步生成README.md，覆盖以下内容：
- 原仓库和游戏的位置
- 游戏玩法
- 编译方法
  - 产物位置
  - 清理方法
- 仓库里现有的文件都有什么用

【背景/严格限制】
远端已有 [fork](https://github.com/yzc3582/MineSweeperTetris-Analysis)。
本地工作目录（记为`workspace`）下有.gitignore，
请据其克隆到`workspace/MineSweeperTetris-Analysis`。
与github的通信应全程使用ssh信道。

原项目的最大特色是纯古法手搓代码，
请不要对原版代码进行任何改动，
属于内层的所有AI内容（除README.md）
请特地放到仓库的`AI`子文件夹内

keys 文件夹包含完全权限，无密码的GitHub ssh key（临时），推拉时可使用。

【清理内容】
编译无关的内容，包括：
- 某些演示视频
<!-- - 外部工具链（Steam相关） -->
- 外界可获取/外界版权所有，非作者原创的套件，例如：
  - Steam 相关的 Valve 专有文件（`steam/` 下的头文件、`steam_api*.lib` / `steam_api*.dll` 等）
    > 带有 Valve 版权字样，属于网上可获取的资源，按 GPL-3.0 也不宜随仓库分发，应删除；README 中说明编译前需自行从 Steamworks 获取补齐
- 编译的中间产物（不能只看扩展名：可对比近期 commit，若只改构建脚本或日期行却连带动了若干二进制/带下划线的文件，多为自动生成物；例如 `windres` 生成的 `icon32.res`/`icon64.res`、由 `icon.rc` 生成的 `icon_.rc`、`-save-temps` 生成的 `block.res` 等）
- ……

【不清理内容】
- 编译必需的文件（外界版权除外）
- 确认为作者自创的代码/脚本/测试
- 上游的构建（release*/）
- 其它难以确定的文件

【半清理内容】
- 属于不清理内容，但其实没那么重要的内容。
  - 算是的：
    - 仅仅用来处理视频的脚本
    - BUG等的测试
  - 不算的：
    - 记录心路历程（？）的txt

【清理方法】
README.md从删除前就创建！
先分类，再从最不重要的开始删除。
最好想办法带上.gitignore：
```gitignore
# 全清理（文件夹内已无残留）
# 半清理
```
两段注释要分开；只有文件夹内已无残留时才写入忽略（若还残留待半清理的文件，等半清理完成后再写）。
每删除一类前（清理分支也要推送到 GitHub 并保留远端分支）：
1. 将仓库分支并推送到 GitHub（如 `git push -u origin clean/xxx`）
2. 在分支内操作
3. 更新README.md（删除这轮删除类的相关表述）
4. 合并进主分支并推送主分支（保留远端清理分支）

【半清理方法】
与清理方法类似（分支名用 `clean/half/...` 与普通清理区分），
除了把“删除”替换为：
新建.trash文件夹，保留目录结构地移进去。
> 例如存在脚本/path/to/script.bat，半清理后就会变成/.trash/path/to/script.bat
> 原来的目录删除
同时在 `.trash/` 中维护 `README.md`（即 `/.trash/README.md`）：
内容类似根目录 `README.md`，解释半清理是什么、为什么保留这些文件，并列出其中文件的原路径与用途。

【整体顺序】
先完成全部完整清理，再进行半清理。
每部分的清理遵从【清理方法】的“先分类，再从最不重要的开始删除”。
普通清理分支命名为 `clean/<类别>`，半清理分支命名为 `clean/half/<类别>`。

【产物】
两个GitHub上的仓库：
- 主仓库yzc3582/MineSweeperTetris-Analysis（保留先前历史）
- 副仓库yzc3582/MineSweeperTetris-Analysis-Silm（清除先前历史）
> 注：为什么要分两个仓库：
> 主仓库保留历史，便于溯源，但不利于完整克隆（由于历史文件可恢复，依旧要克隆几GiB的仓库内容）
> 副仓库则解决了主仓库的痛点。
同时产出一个python脚本，用于以Commit为单位同步上游。
由于上游的复杂性，脚本可能需要智能丢弃某些内容（可能就是.gitignore指定的内容！）
同步时也考虑同步半清理内容到 `.trash/`（保持原相对路径，而不是直接丢弃或放回原路径）。

【额外说明】
可以跟我说一下额外的方法（比如之后直接用Actions结合python脚本自动同步）
---
某些美术部分（例如示例视频、Steam图片）可能可以放到第三仓库（Extra-Assets，从清理前仓库状态扒出来）？
这个应放到清理完成后再做。
（看了一下Steam，video大概就是商店页面的视频，也有一些截图）

【小技巧】
GitHub 上的 commit/Pull Request 等地址后面加 `.diff` 可以获取 diff 格式的变动，例如：
https://github.com/yzc3582/MineSweeperTetris-Analysis/commit/bb59da4a8450542745733694f903f09d1560711a.diff
这也许对自动更新脚本有帮助。
