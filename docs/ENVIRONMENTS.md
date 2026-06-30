# 环境说明

## 范围

平台目标支持三个环境族：

- MPE2 / PettingZoo
- 基于 StarCraft II 和 PySC2 的 SMACv2
- Google Research Football

所有环境族都应通过实现 EPyMARL `MultiAgentEnv` 接口的 adapter 访问。Adapter
契约是环境包和训练代码之间的稳定边界。

## Adapter 契约

每个 adapter 应提供 EPyMARL 期望的字段和行为：

- `reset`
- `step`，返回 `obs, reward, terminated, truncated, info`
- `get_obs`
- `get_obs_agent`
- `get_obs_size`
- `get_state`
- `get_state_size`
- `get_avail_actions`
- `get_avail_agent_actions`
- `get_total_actions`
- `get_env_info`
- 支持时提供 `render`
- `close`
- 支持时提供 `seed` 或等价的确定性初始化方式
- 支持时提供 `save_replay`
- `get_stats`，无统计信息时可返回 `{}`

Adapter 实现应记录：

- agent 数量和 agent 身份映射
- observation shape
- global state shape
- action space 类型和 action mask 语义
- scalarisation 前后的 reward shape
- termination 和 truncation 行为
- time limit 处理方式
- scenario/map/task 标识符
- 已知不支持的模式

## 当前实现位置

- PettingZoo wrapper：`src/envs/pz_wrapper.py`。它把 PettingZoo parallel API
  注册为 Gymnasium env，再由 `GymmaWrapper` 通过 `env_args.key` 使用。
- Gymnasium/MPE 路径：`src/envs/gymma.py`。README 中当前 MPE 示例使用
  `--env-config=gymma` 和 `env_args.key="pz-mpe-..."`。
- SMACv2 wrapper：`src/envs/smacv2_wrapper.py`。
- SMACv2 config：`src/config/envs/sc2v2.yaml` 与
  `src/config/envs/smacv2_configs/`。
- 环境 registry：`src/envs/__init__.py`。`gymma` 与 `smaclite` 默认注册，
  `sc2/sc2v2` 延迟注册。

## Runner 数据流要求

Adapter 必须支持 runner 的固定调用顺序：

1. `runner.get_env_info()` 读取 `n_agents`、`n_actions`、`state_shape`、
   `obs_shape`、`episode_limit`。
2. `runner.reset()` 调用 `env.reset()`。
3. 每个 timestep 先调用 `get_state()`、`get_avail_actions()`、`get_obs()` 写入
   batch，再由 controller 选动作。
4. runner 调用 `step(actions)`，把 `terminated or truncated` 视为环境停止。
5. step 后必须仍能调用 `get_state()`、`get_avail_actions()`、`get_obs()`，用于
   下一 timestep 或末状态。

返回 shape 必须稳定。`get_avail_actions()` 应返回每个 agent 的离散动作 mask，
shape 为 `(n_agents, n_actions)`；没有动态非法动作时返回全 1 mask。

## MPE2 / PettingZoo

MPE2/PettingZoo 环境应视为 PettingZoo 风格的多智能体 API，并包装进 EPyMARL
的 `MultiAgentEnv` 运行时。

当前第一个可运行里程碑使用 `src/envs/mpe2_wrapper.py` 接入
`mpe2.simple_tag_v3.parallel_env`。没有直接复用现有
`src/envs/pz_wrapper.py` + `gymma` 路径的原因是：现有 PettingZoo wrapper 会把
PettingZoo 中的所有 agents 暴露为 EPyMARL learner-controlled agents；而
simple_tag 里程碑要求明确区分 ego agents 与 opponent agents，并且只让训练
框架为 ego agents 选择动作。`MPE2Wrapper` 因此只把
`agent_0` 暴露给 EPyMARL，把 `adversary_0..2` 留给独立的
`OpponentPolicy`，再将 ego 动作和 opponent 动作合并为 MPE2 parallel API 的
action dict。

当前 simple_tag 默认角色：

- ego agents：`agent_0`
- opponent agents：`adversary_0`、`adversary_1`、`adversary_2`
- opponent policy：`random`
- action API：MPE2 parallel API，离散动作
- reward：默认聚合 ego rewards，遵循 `common_reward` 与
  `reward_scalarisation`
- time limit：通过 `env_args.time_limit` 传入，并映射为
  `info["episode_limit"]`

实现期间需要确认：

- 准确的包名和版本
- 支持的 scenario 列表
- 使用 AEC 还是 parallel API 入口
- discrete 与 continuous action 的处理方式
- per-agent reward 与 `common_reward` 行为
- agent 顺序是否稳定
- 是否存在 action mask
- seed 如何穿过 wrapper 传递

## SMACv2

SMACv2 集成应复用 benchmark 预期的 StarCraft II 和 PySC2 设置。Adapter 应隔离
StarCraft 相关依赖，并暴露与现有 SMAC 风格 runner 相同的 EPyMARL 接口。

实现期间需要确认：

- SMACv2 包版本
- StarCraft II binary 版本
- map/config 安装路径
- PySC2 版本
- Linux 运行时要求
- 确定性 seed 支持
- action availability 语义
- episode limit 的真实来源

## Google Research Football

Google Research Football 应作为单独的 adapter 环境族加入。Football scenario
需要把受控球员、对手、reward、observation 和 action availability 映射为
EPyMARL 兼容数据。

实现期间需要确认：

- 包和安装方式
- 支持的 scenario
- representation 类型
- 受控球员数量
- 内置 opponent mode
- reward 定义
- episode termination 和 time limit
- rendering/headless 行为
- seed 行为

GRF adapter 的最小要求：

- 实现 `src/envs/grf_wrapper.py`，不要修改 Football 环境规则。
- 将 GRF 的 scenario 名称映射到统一 task identifier，并决定是否同时提供
  `env_args.scenario` 与兼容 EPyMARL 日志命名的 `env_args.key`。
- 将 observation 转为每个受控 agent 的定长向量，并提供全局 state。若使用
  privileged state，必须保证 actor input 与 privileged training information
  分离。
- 将离散 action set 映射为 EPyMARL 的 `n_actions`，并为每个 agent 返回
  `avail_actions`。若 GRF 不提供动态 action mask，应返回全 1 mask。
- 明确 reward 是 common reward 还是 per-agent reward，并与 `common_reward`
  和 `reward_scalarisation` 保持一致。
- 正确区分自然终止、truncation 和 time-limit，并在 time-limit 结束时设置
  `info["episode_limit"] = True`，以匹配 runner 对 terminated mask 的处理。
- `save_replay()` 可以先显式 no-op，但必须记录 GRF replay/video 的后续策略。

## 特征提取边界

Adapter 应暴露规范化的原始字段。Feature extractor 负责把这些字段转换为模型
输入。这样可以让 benchmark 机制独立于方法特征，并为未来 context encoder
保留空间。

Feature extractor 应通过配置选择，并且不应静默改变环境的 reward、
termination 或 action availability。

## 评估记录

每次环境运行都应记录：

- environment family
- scenario/map/task name
- adapter name
- 已确认的环境包版本
- seed list
- reward mode
- feature extractor name
- 使用时记录 opponent policy name
- wrapper stack

这些记录是跨算法比较结果之前的必要条件。

## 接入边界

新增文件即可完成的工作：

- GRF adapter 实现、feature extractor、opponent policy、环境配置、smoke
  config、依赖说明和测试。
- MPE2/PettingZoo 新 adapter 或现有 `gymma` 路径的文档化配置。
- 评估与聚合脚本，只要它们调用现有 runner/learner 接口。

必须修改现有 EPyMARL core 或注册路径的工作：

- 在 `src/envs/__init__.py` 中注册新的 `grf` env key。
- 若使用 `env_args.scenario` 作为 GRF 标识，需要调整 `src/main.py` 和
  `src/run.py` 当前只读取 `map_name/key` 的日志命名逻辑，或在 config 中提供
  兼容字段。

不应修改的工作：

- 不复制 MAPPO/IPPO learner。
- 不改 runner 主循环，除非 adapter contract 无法表达目标环境。
- 不静默修改 MAPPO/IPPO 超参数。
