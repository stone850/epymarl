# Bootstrap 平台实施计划

## 目标

建立一个基于 EPyMARL 的统一实验平台，支持 MPE2/PettingZoo、SMACv2 和
Google Research Football，同时保持现有训练算法和环境机制不变。

## 里程碑 1：仓库基线

验收标准：

- `AGENTS.md` 和核心 docs 已存在。
- 当前 EPyMARL fork 结构已记录。
- 未修改训练算法逻辑。
- `git diff --check` 通过。

## 里程碑 2：依赖审计

验收标准：

- Python、PyTorch、CUDA、EPyMARL、MPE2/PettingZoo、SMACv2、StarCraft II、
  PySC2 和 Google Research Football 版本已确认。
- 安装来源和确认日期已记录。
- 未知或机器相关项在验证前继续标记为 `TBD`。

## 里程碑 3：环境 Adapter 盘点

验收标准：

- 已梳理现有 environment registry：`src/envs/__init__.py`。
- 已记录 `MultiAgentEnv` 必需方法：见 `docs/ARCHITECTURE.md` 和
  `docs/ENVIRONMENTS.md`。
- 已记录 runner 对 `reset/step/get_obs/get_state/get_avail_actions` 的调用顺序。
- 已记录 EpisodeBatch scheme 定义位置：`src/run.py` 与
  `src/components/episode_buffer.py`。
- 已记录 MAPPO/IPPO 对 reward、terminated、episode_limit 和 available
  actions 的假设。
- 已定位当前 PettingZoo wrapper 与 SMACv2 wrapper。
- 已确认已有 parallel runner、evaluation mode、checkpoint loading 和 replay
  saving 入口。
- 后续仍需为每个环境族选定真实 smoke-test scenario/map/task。

## 里程碑 4：MPE2/PettingZoo Adapter 路径

验收标准：

- 已选择 MPE2/PettingZoo 入口。
- 已记录 agent ordering、rewards、action spaces 和 time limits。
- 已按 `MultiAgentEnv` 审查最小 adapter 设计。
- 设计被接受后，再添加一个 smoke-test config。

## 里程碑 5：SMACv2 Adapter 路径

验收标准：

- StarCraft II、PySC2、maps/configs 和 SMACv2 package setup 已验证。
- 添加新代码前，已测试现有 SMAC/SMACv2 支持。
- 已记录 episode limits 和 action masks。
- 已验证一个 smoke-test config。

## 里程碑 6：Google Research Football Adapter 路径

验收标准：

- Football 安装和 headless runtime 已验证。
- 已记录 controlled-player mapping 和 opponent modes。
- 已选择 observation representation 和 reward mode。
- 已按 `MultiAgentEnv` 审查最小 adapter 设计。
- 已确认最少新增文件：
  `src/envs/grf_wrapper.py`、`src/config/envs/grf.yaml`、GRF feature extractor、
  opponent policy、测试、依赖说明和 smoke 脚本。
- 已确认最少 core 修改：
  `src/envs/__init__.py` 注册 `grf`，以及必要时调整 `src/main.py`/`src/run.py`
  对 task identifier 的 `map_name/key/scenario` 读取逻辑。
- 不修改 MAPPO/IPPO learner，不复制 runner，不实现 GL-DGOM。

## 里程碑 7：评估与复现

验收标准：

- 已定义 run manifest 格式。
- 已检查 Python、NumPy、PyTorch 和每个 adapter 的 seed handling。
- 已记录 evaluation episode counts 和 deterministic action settings。
- 结果目录包含 configs 和 dependency snapshots。

## 里程碑 8：Context Encoder 接口预留

验收标准：

- Context encoder 的输入和输出已在接口层说明。
- 本里程碑不实现 GL-DGOM 算法逻辑。
- 已识别 runner/controller 集成点。
- 不使用 context encoder 时，baseline algorithms 仍可运行。

## 里程碑 9：端到端 Smoke Matrix

验收标准：

- 每个环境族都能运行一个短训练/评估 smoke test。
- 产出 logs、configs、seeds 和 dependency snapshots。
- 失败项带有环境专属诊断记录。
- 不基于 smoke-test 结果提出 benchmark 结论。
