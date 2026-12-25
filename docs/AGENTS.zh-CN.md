# 《夜行列车》开发规则(中文阅读版)

这是 `AGENTS.md` 的中文版,方便阅读。AI 代理读取的是英文版,两者不一致时以英文版为准。

这些规则适用于两位项目所有者,以及在本仓库工作的所有 AI 代理:Claude、OpenAI Codex 和 Gemini。改动任何内容之前,请先读完全文。文中"你的负责人"指启动你的人,"对方"指另一位所有者。

最重要的三条:

1. **一个任务,一个负责人,一个分支。** 不要做对方已经认领的任务。
2. **编辑 Unreal 文件前先加锁。** `.uasset` 和 `.umap` 无法合并,两个人同时改同一个文件,必有一人的成果丢失。
3. **不要直接推送到 `main`,不要强制推送,不要强行解锁。** 改动只能通过检查全部通过的拉取请求(PR)进入 `main`,不需要对方批准。

如果某条规则让你无法继续,请停下来告诉你的负责人,不要绕过它。

## 1. 项目概况

- 3D 列车游戏,使用 Unreal Engine **5.9**,C++ 加蓝图。升级引擎或添加插件需要两人都同意。
- 第一个目标是沙漠主题的 15 分钟单人测试,双人模式以后再做。
- 必须能在 RX 6700 XT 加 16 GB 内存的电脑上流畅运行。
- 所有给玩家看的文字都要有英文和中文。
- 代码前缀是 `NT`,主模块和内容文件夹都叫 `NightTrain`。
- 已确认的设计放在 `docs/design/`,决定放在 `docs/decisions/`。代码与设计不一致时,问你的负责人以哪个为准。

## 2. 开始之前

1. 阅读 GitHub issue,确认它依赖的任务都已合并到 `main`。
2. 确认 issue 已分配给你的负责人。没有分配就请负责人认领;已分配给对方就停下。
3. 运行 `git status`。如果有不是你做的改动,停下来询问,不要暂存(stash)、提交或丢弃。
4. 拉取、合并或切换分支之前,先关闭 Unreal 编辑器。
5. 从最新的 `main` 开始:

   ```
   git switch main
   git pull --ff-only
   git switch -c 2.4-fog
   ```

6. 告诉你的负责人你预计会改哪些文件。如果其中有文件属于另一个未合并的分支或 PR,先商量好谁先改。

同一个项目文件夹同一时间只能有一个代理工作,第二个代理需要单独克隆一份仓库。锁属于 GitHub 账号,所以**不能**防止同一个人的两个代理互相覆盖。

## 3. 分支

- 命名:`<任务编号>-<简短名称>`,小写加连字符,例如 `2.4-fog`。没有任务编号时用 `fix-`、`docs-` 或 `chore-` 开头,例如 `fix-train-stuck-on-curve`。
- 一个分支只做一个任务,只由一个人推送。
- 永远从 `main` 创建分支,不要从另一个未合并的分支创建。
- 分支要短,最好几天内合并。L 级任务拆成多个 PR。
- 更新分支时,先运行 `git fetch`,再运行 `git merge origin/main`。已推送的分支不要变基(rebase)。
- 合并后删除分支,不要重复使用。

## 4. 锁定 Unreal 文件

适用于 `.uasset`、`.umap`,以及 `.gitattributes` 中标为 `lockable` 的所有类型。这些文件在加锁之前是只读的。

**编辑已有文件之前:**

1. 运行 `git fetch`,再运行 `git log HEAD..origin/main -- <路径>`。如果有输出,说明你的版本是旧的,先合并 `origin/main`。
2. 运行 `git lfs locks`,查看谁锁定了什么。
3. 运行 `git lfs lock <路径>`。如果失败,不要编辑该文件。

**持有锁期间:**

- 只锁需要的文件,并且在快要用到时才锁。
- 锁对所有分支都有效。
- 如果编辑器提示 **Make Writable**(设为可写),请拒绝,因为这会绕过锁。
- 如果要离开两天以上,请先合并或交接,让锁可以释放。

**PR 合并之后:** 切换到 `main` 并拉取,然后运行 `git lfs unlock <路径>`。合并前解锁会让对方编辑到旧版本。如果放弃改动,先把文件恢复为 `main` 上的版本,再解锁。

不要使用 `git lfs unlock --force`。只有两人一起商量后才能决定这样做。

## 5. 避免冲突

- 游戏规则用 C++ 编写,可调数值放在文本文件里(`.csv` 或 `.json`)。蓝图只用于外观和简单连接。
- 如果 Data Table 资产是从文本文件导入的,以文本文件为准。修改文本,重新导入,两者一起提交。
- 每个功能有自己的文件夹和测试关卡。
- 共享关卡要保持开启 **Use External Actors**,让每个物体有单独的文件。不要重命名、移动或手动编辑 `__ExternalActors__` 和 `__ExternalObjects__` 里的文件。
- 只在 Unreal 编辑器里重命名、移动或删除资产,然后运行 **Fix Up Redirectors**。操作前先锁定该资产和所有引用它的文件,并单独提一个 PR。
- 只保存你想改的资产。没看清列表之前不要点 **Save All**。
- 只改任务需要的行,不要顺手重新排版、调整顺序或整理旁边的代码。
- 共享 `.csv` 文件的行按键名排序。都加在末尾会引起冲突。

### 共享文件

两个人都依赖这些文件。先在对应的 GitHub issue 里说明要改什么,让对方知道,再用一个单独的小 PR 修改。不必等对方回复。

| 内容 | 路径 | 任务 |
|---|---|---|
| 轨道数据 | `Source/NightTrain/Shared/NTTrackData.h` | 2.1 |
| 职业和敌人设定 | `docs/design/classes-and-enemies.md` | 4.1 |
| 轨道与战斗的交接 | `Source/NightTrain/Shared/NTBattleHandoff.h` | 5.1 |
| 美术风格指南 | `docs/design/art-style.md` | 6.1 |
| 文字表 | `Content/NightTrain/Text/` | 7.1 |
| 项目设置 | `Config/`、`*.uproject`、`*.Build.cs` | 任意 |
| 本规则 | `AGENTS.md`、`CLAUDE.md`、`GEMINI.md`、`.gitattributes`、`.gitignore` | 任意 |

编辑器可能会自动改写 `Config/` 里的文件,只提交你确实想改的行。

### 如果还是发生了冲突

- **文本或代码:** 读懂两边的改动,保留双方的意图。如果两边要的行为不同,就问两个人。然后重新构建和测试。
- **Unreal 或其他二进制文件:** 不要自己选择保留哪一边,告诉你的负责人。通常的做法是保留 `main` 上的版本,再把较小的改动重做一遍。

## 6. 文件夹

```
Source/NightTrain/<Feature>/         单个功能的 C++ 代码
Source/NightTrain/<Feature>/Tests/   该功能的自动测试
Source/NightTrain/Shared/            功能之间共享的数据
Content/NightTrain/<Feature>/        单个功能的资产和测试关卡
Content/NightTrain/Data/             文本形式的可调数值
Content/NightTrain/Text/             英文和中文文字
docs/design/                         已确认的设计
docs/decisions/                      每个决定一个文件
```

功能包括 `Track`、`Train`、`Fog`、`Battle`、`Heroes`、`Enemies`、`Town`、`UI` 和 `Audio`,新增前先询问。AI 原始图片、弃用的模型和工作文件不要放进仓库,因为每个保存过的版本都会占用 10 GB 的大文件空间。

## 7. 命名

使用英文和 PascalCase,不用空格。宁可用完整单词,也不用含糊的缩写。各处使用同一套游戏用语:`Track`(轨道)、`Carriage`(车厢)、`Engine`(车头)、`Fog`(雾)、`Coal`(煤)、`Citizen`(居民)、`Traveler`(旅客)、`Hero`(英雄)、`CityOfLight`(光之城)。

### C++

| 类型 | 格式 | 例子 |
|---|---|---|
| Actor 类 | `ANT…` | `ANTTrain` |
| 组件或其他对象 | `UNT…` | `UNTFogComponent` |
| 结构体 | `FNT…` | `FNTTrackPiece` |
| 枚举 | `ENT…` | `ENTPieceType::CurveLeft` |
| 接口 | `INT…` | `INTTrainJob` |
| 文件 | 类名去掉首字母 | `NTTrain.h`、`NTTrain.cpp` |
| 函数 | 动词开头 | `PlaceTrackPiece()` |
| 是/否变量 | `b` 加陈述 | `bIsOnTrack` |
| 带单位的数值 | 单位放最后 | `FogDelaySeconds`、`SpeedCmPerSecond` |
| 事件 | `On…` | `OnCarriageLost` |
| 测试 | `NightTrain.<Feature>.<WhatItProves>` | `NightTrain.Fog.TakesLastCarriageFirst` |

其余遵循 Epic 的 C++ 编码规范:用制表符缩进,大括号单独成行。

### Unreal 资产

格式:`Prefix_Name_Detail_Variant`(前缀_名称_细节_变体),例如 `SM_Carriage_Damaged_A`。不需要的部分可以省略。

| 资产 | 前缀 | 资产 | 前缀 |
|---|---|---|---|
| Blueprint | `BP_` | Material | `M_` |
| Widget Blueprint | `WBP_` | Material Instance | `MI_` |
| Animation Blueprint | `ABP_` | Texture | `T_` |
| Blueprint Interface | `BI_` | Static Mesh | `SM_` |
| Actor Component | `AC_` | Skeletal Mesh | `SK_` |
| Data Table | `DT_` | Skeleton | `SKEL_` |
| Data Asset | `DA_` | Animation Sequence | `AS_` |
| Blueprint Enum | `E_` | Animation Montage | `AM_` |
| Blueprint Structure | `F_` | Niagara System | `FXS_` |
| Input Action | `IA_` | Niagara Emitter | `FXE_` |
| Input Mapping Context | `IMC_` | Sound Wave | `SW_` |
| Level | `L_` | MetaSound Source | `MSS_` |
| Level Sequence | `LS_` | Physics Asset | `PHYS_` |

- 测试关卡命名为 `L_Test_<Feature>`,例如 `L_Test_Fog`。
- 贴图以用途结尾:`_D` 颜色,`_N` 法线,`_ORM` 合并的遮蔽、粗糙度和金属度。
- 不要留下 `NewBlueprint`、`Cube2`、`Final_v3` 这样的名字。

### 数据和文字

- 数据文件:`PascalCase.csv`,例如 `FogSettings.csv`。
- 文字键名:`Area.Screen.Item`,例如 `Battle.Hud.ParryHint`。
- 文档:小写加连字符,例如 `art-style.md`。

## 8. 注释

- 注释用英文写完整的句子。
- 说明**为什么**这样做,或读者看不出来的限制,不要重复代码本身的意思。
- 头文件中的每个类和公开函数都要有简短的 `/** … */` 注释,写明单位以及失败时会怎样。
- 设计师可以调整的每个变量都要有提示(tooltip),说明数值变大会有什么效果。
- 未完成的内容要标上任务编号,方便搜索:

  ```cpp
  // TODO(2.4): Fade the fog out when the run ends.
  // FAKE(5.1): Always returns a win until the battle hand-off is merged.
  ```

- 蓝图中每组节点都要加注释框,说明这一组的用途。
- 修改代码时,同步更新或删除相关注释。
- 不要留下被注释掉的代码、作者名、日期或修改历史,这些由 Git 保存。

## 9. 给玩家看的文字

不要把给玩家看的文字直接写进 C++ 或蓝图。在文字表里添加键名,并同时填写英文和中文。如果有一种翻译你无法核对,请在 PR 里说明。

## 10. 提交信息

提交信息用英文书写:

```
type(area): what this commit does

Why it was needed, if that isn't obvious.

Task: 2.4
```

- 类型:`feat`(新功能)、`fix`(修复)、`balance`(只改数值)、`art`、`audio`、`text`、`refactor`、`test`、`docs`、`chore`。
- 范围用小写的功能名,例如 `fog`,也可以用 `repo` 或 `shared`。
- 摘要以动词开头,例如 "add" 或 "stop"。第一行不超过 72 个字符,结尾不加句号。
- 每次提交只做一件事。每次提交后,项目都应该能打开并构建。
- 按文件名暂存,不要用 `git add .` 或 `git add -A`。
- 二进制文件的改动要在正文里说明,因为差异对比里看不出来。
- 代理可以加上它惯用的 `Co-Authored-By` 行。

好:`feat(fog): take the last carriage first`
好:`balance(battle): widen the parry window to 0.35 seconds`
不好:`update files`、`fix stuff`、`WIP`

## 11. 拉取请求(PR)

提 PR 之前,把 `origin/main` 合并进你的分支,构建、运行测试,并自己读一遍差异。标题的写法与提交摘要相同。说明里包括:

- **改了什么**,以及它关闭的 issue(`Closes #12`)。
- **怎么试玩:** 打开哪个关卡,做什么。
- **改动的 Unreal 文件**,每个用一行说明改了什么,看得见的改动附截图。
- **证明(Proof):** 按第 12 节的要求,写明你运行了什么,结果如何。没有运行的要说明。
- **仍是假的或未完成的部分。**

然后:

1. 不必等对方审查或批准。两人在试玩和设计评审时一起查看成果,需要时再修改或撤销。
2. 如果对方提出了意见,由作者修改,审查者不要往作者的分支推送。
3. 如果 `main` 有更新,先合并进来再测试一次。
4. 使用 **Squash and merge**,一次只合并一个 PR。只有在负责人要求、并且检查全部通过时,代理才能合并。
5. 解锁文件,删除分支,并在 issue 里写交接说明:改了什么,在哪里,哪些还是假的。

## 12. 构建和测试

目前还没有构建命令。任务 1.5 合并之前,请在编辑器里手动构建和测试,并在 PR 里说明。

- 新的游戏规则需要自动测试。外观和手感需要真人试玩。
- 不要为了通过测试而删除、跳过或放宽测试。
- 没有运行过,就不要说它能用。

### 工作证明

代理在宣布任务完成之前,必须先测试自己的成果,并在工作报告里和向负责人出示证明。证明必须来自对最终版本的实际运行:

- **代码:** 构建和测试命令、运行时所在的提交,以及显示结果的那几行输出。
- **看得见或会动的内容:** 游戏运行时的截图或短视频。
- **修复问题:** 一个测试或一组步骤,没有修复时失败,修复后通过。
- **没有测试的部分:** 说明是什么,以及原因。

"应该能用"不算证明,只读代码也不算。

### 工作报告

代理每次改动项目,都要写一份报告,说明做了什么,并附上证据。没有改动任何内容的提问和审查不需要报告。

1. 把 `docs/reports/TEMPLATE.md` 复制为 `docs/reports/<日期>-<任务>-<简短名称>/report.md`,例如 `docs/reports/2026-12-24-2.4-fog/report.md`。保留每一个部分。
2. 图片放在同一个文件夹里:看得见的成果用截图或渲染图,性能或平衡用图表。必须是所测试版本的真实输出,不能用示意图或编造的数字。
3. 报告与成果提交到同一个分支,并在 PR 的 Proof 部分附上链接。同时把报告正文和图片直接发到你工作的聊天或线程里,方便负责人在那里审查,只发链接不够。
4. 每个任务一份报告,合并之前持续更新。合并之后保留作为记录,新的工作另写一份。

仓库是公开的,大文件存储空间也有限,所以:

- 每张图片小于 1 MB,只放能证明问题的图片。较长的视频上传到 PR。
- 只截取游戏、编辑器或图表窗口,不要截取整个桌面。不要出现真实姓名、邮箱、个人文件夹路径或密钥。

### 自动检查

每次推送和每个 PR,GitHub 都会运行 `Tools/ci/check_repo.py`。请先暂存文件,再自己运行一遍:

```
python Tools/ci/check_repo.py
```

它检查大文件存储、资产和类的命名、数据文件、泄露的密钥、工作报告、PR 标题,以及 Proof 部分是否附上报告链接。它不能编译 C++,也不能打开 Unreal,所以检查通过不能代替工作证明。检查没有通过时不要合并。

## 13. 代理绝对不能做的事

- 推送到 `main`、强制推送,或改写已推送的历史。
- 对不是自己做的改动运行 `git reset --hard`、`git clean`、`git restore` 或 `git stash drop`。
- 把锁定的文件设为可写、强行解锁、关闭锁检查,或使用 `--no-verify`。
- 修改或关闭对方的分支、issue 或 PR。
- 提交密码、API 密钥,或授权不明的资产。
- 在负责人没有要求时改动已确认的设计或本规则。

## 14. 决定和规则修改

每个影响两人的决定都单独写一个文件,例如 `docs/decisions/2026-12-24-use-hex-map.md`,写明决定、原因和由谁决定。分开的文件不会冲突。

要修改本规则,请提一个 PR,在同一个 PR 里更新英文版和本文件,并告诉对方改了什么。
