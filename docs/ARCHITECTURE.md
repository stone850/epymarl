# 架构说明

## 目标

本 fork 的目标是在 EPyMARL 之上建立统一实验平台。平台需要支持
MPE2/PettingZoo、SMACv2 和 Google Research Football，同时尽量保持现有
EPyMARL 训练核心不变。

近期范围是基础设施：环境接入、训练框架、评估、日志和复现。GL-DGOM 以及
相关论文方法暂时通过明确扩展点预留，后续再接入。

## 设计原则

- EPyMARL core 尽量少改。
- 新环境族通过 adapter 接入，而不是为每个环境重写 runner 或 learner。
- 保留现有 `MultiAgentEnv` 契约，作为统一运行时边界。
- 环境 adapter、特征提取、opponent policy、runner、learner 和 evaluation
  代码保持解耦。
- 每个 benchmark run 都应能通过配置、依赖矩阵、seed 列表和输出 manifest
  复现。
- 论文特定的 context encoder 作为稳定平台之上的插件层处理。

## 系统边界

### EPyMARL Core

EPyMARL core 应保持默认执行路径：

- `src/main.py` 负责实验入口和 Sacred 配置。
- `src/run.py` 负责高层训练/测试编排。
- `src/runners/` 负责 rollout 采集和评估循环。
- `src/learners/` 负责优化逻辑。
- `src/controllers/` 负责策略动作选择。
- `src/components/` 负责 buffer 和数据 transform。

对这些模块的改动应小而明确，并且应由共享平台需求支撑。环境专属逻辑不应
泄漏到 learner 中。

### 环境 Adapter

每个目标环境族都应通过兼容 `MultiAgentEnv` 的 adapter 接入：

- MPE2/PettingZoo adapter
- SMACv2 adapter
- Google Research Football adapter

Adapter 负责把 observation、global state、available actions、episode
termination、truncation、reward 和环境元数据规范化为 EPyMARL 期望的接口。

环境族之间的差异也应在 adapter 层处理，例如 agent 命名、action mask、
wrapper、per-agent reward 和 scenario 注册。

### 特征提取

特征提取应从原始环境 adapter 中分离出来。这样，同一个环境可以用于 baseline
EPyMARL 特征、手工 benchmark 特征，以及未来的 context encoder 特征，而不
需要修改环境实现。

Feature extractor 应显式通过配置选择，并记录：

- 从 adapter 消费的输入字段
- 输出 shape
- 特征是 per-agent、global 还是 opponent-specific
- normalization 或 history window 设置

### Opponent Policy

Opponent policy 逻辑不应嵌入环境 adapter 或 learner。如果需要固定、脚本、
预训练或 population-based 的 opponent policy，应通过可配置的 opponent
policy 组件暴露。

Runner 负责协调受控 agent、opponent policy 和环境之间的交互，不应要求
learner 知道哪些 agent 是可训练的。

### Runner、Learner 与 Evaluation

Runner 采集 episode 和 evaluation rollout。Learner 从 batch 中优化策略。
Evaluation 使用确定的设置和声明的 seed 汇总性能。

期望的依赖方向是：

```text
config -> runner -> env adapter
config -> runner -> controller/opponent policy
runner -> episode batch -> learner
evaluation -> runner/env adapter/controller
```

Learner 不应 import 具体环境包。

### 未来 Context Encoder 插件

GL-DGOM 这类论文方法应通过 context encoder 插件边界接入，而不是先修改环境
或 learner 内部。

预留接口应允许 context encoder 消费声明过的 trajectory/history 字段，并
产生 context embedding。这些 embedding 后续可通过配置控制的集成点传给
controller、agent、critic 或 auxiliary loss。

在接口真正实现之前，文档只描述边界；训练算法和环境行为保持不变。

## 配置策略

环境族应在 `src/config/envs/` 下拥有清晰配置。算法配置继续放在
`src/config/algs/` 下。Seed、评估间隔、checkpoint 和日志等共享实验协议设置
记录在 `docs/EXPERIMENT_PROTOCOL.md` 中。

新增配置键应使用显式命名，避免隐式行为。任何会改变 reward scalarisation、
agent control、wrapper 或 feature format 的配置键，都必须记录到实验
manifest 中。

## Bootstrap 阶段非目标

- 重写现有 EPyMARL 算法。
- 实现 GL-DGOM 训练逻辑。
- 修改环境物理或 benchmark 规则。
- 在验证前猜测依赖版本。

## 代码审计结论

本节记录 bootstrap 阶段对当前 EPyMARL fork 的运行路径审计。审计只定位
扩展点，不实现新环境。

### 环境 Registry

环境 registry 位于 `src/envs/__init__.py`。当前默认注册：

- `REGISTRY["gymma"]`
- `REGISTRY["smaclite"]`

`sc2` 和 `sc2v2` 通过 `register_smac()` 与 `register_smacv2()` 动态注册，
因为同时注册 SMAC 和 SMACv2 会触发 PySC2 冲突。`EpisodeRunner` 与
`ParallelRunner` 在构造时根据 `args.env` 调用这些动态注册函数，然后从
`env_REGISTRY[self.args.env]` 创建环境实例。

### MultiAgentEnv 必需接口

`MultiAgentEnv` 定义在 `src/envs/multiagentenv.py`。环境 adapter 至少需要实现
以下方法和属性语义：

- `step(actions)`：返回 `obs, reward, terminated, truncated, info`。
- `reset(seed=None, options=None)`：重置环境，并让后续 `get_obs/get_state`
  可用。
- `get_obs()` 与 `get_obs_agent(agent_id)`。
- `get_obs_size()`。
- `get_state()` 与 `get_state_size()`。
- `get_avail_actions()` 与 `get_avail_agent_actions(agent_id)`。
- `get_total_actions()`。
- `render()`、`close()`、`seed(seed=None)`、`save_replay()`。
- `get_stats()`，默认可返回 `{}`。
- `n_agents` 与 `episode_limit` 属性，供默认 `get_env_info()` 生成
  `state_shape`、`obs_shape`、`n_actions`、`n_agents`、`episode_limit`。

### Runner 调用环境的方式

`EpisodeRunner` 位于 `src/runners/episode_runner.py`，用于 `batch_size_run == 1`。
它在 `reset()` 中创建新的 `EpisodeBatch` 并调用 `env.reset()`；在每个 step
前写入 `env.get_state()`、`env.get_avail_actions()`、`env.get_obs()`；随后用
`mac.select_actions(...)` 选动作，并调用 `env.step(actions[0])`。如果
`terminated` 或 `truncated` 为真，episode 结束。最后还会再次写入末状态的
`state/avail_actions/obs`，并为末状态选择一次 action。

`ParallelRunner` 位于 `src/runners/parallel_runner.py`，通过 multiprocessing
worker 并行运行环境。主进程在 `reset()` 时向每个 worker 发送 `reset`，worker
调用 `env.reset()` 后返回 `state/avail_actions/obs`。主循环向未结束的 worker
发送 `step`，worker 调用 `env.step(actions)`，再立即调用
`get_state/get_avail_actions/get_obs` 生成下一步选择动作所需数据。

### EpisodeBatch Scheme

`EpisodeBatch` 与 `ReplayBuffer` 定义在 `src/components/episode_buffer.py`。
默认 scheme 在 `src/run.py` 的 `run_sequential()` 中由 `runner.get_env_info()`
生成：

- `state`: `env_info["state_shape"]`
- `obs`: `env_info["obs_shape"]`，group 为 `agents`
- `actions`: shape `(1,)`，group 为 `agents`，dtype 为 `th.long`
- `avail_actions`: shape `(env_info["n_actions"],)`，group 为 `agents`
- `terminated`: shape `(1,)`
- `reward`: `common_reward=True` 时 shape `(1,)`，否则 shape `(n_agents,)`

`actions` 会通过 `OneHot(out_dim=args.n_actions)` 预处理出 `actions_onehot`。
`ReplayBuffer` 的序列长度是 `episode_limit + 1`，因此 adapter 报告的
`episode_limit` 必须稳定且足够覆盖实际 episode。

### MAPPO/IPPO 假设

MAPPO 和 IPPO 都使用 `ppo_learner`、`parallel` runner、`soft_policies`
action selector、`mask_before_softmax=True`，并默认使用离散动作。

关键假设：

- Reward：`PPOLearner` 从 `batch["reward"][:, :-1]` 读取 reward。若
  `common_reward=True`，reward 第三维必须为 1，并会 expand 到 `n_agents`。
  若 `common_reward=False`，reward shape 必须为 `(n_agents,)`。默认启用
  `standardise_rewards=True`。
- Terminated：runner 把 `truncated` 合并进环境结束信号，但写入 batch 的
  `terminated` 会排除 `info["episode_limit"] == True` 的 time-limit 结束。
  `PPOLearner` 用 `terminated` 更新 mask：真实终止后的后续 timestep 不参与
  loss。
- Episode limit：`episode_limit` 来自 `env.get_env_info()`，用于构造
  `EpisodeBatch/ReplayBuffer` 的 `max_seq_length = episode_limit + 1`。
- Available actions：controller 从 batch 中读取 `avail_actions`。在
  `agent_output_type == "pi_logits"` 且 `mask_before_softmax=True` 时，controller
  在 softmax 前把不可用动作 logits 设为极小值。`soft_policies` selector
  本身只从概率分布采样，不再次检查 mask。因此 adapter 必须返回 shape 为
  `(n_agents, n_actions)` 的稳定 action mask；若环境无动态非法动作，应返回全
  1 mask。

### 已有运行能力

- Parallel runner：已有，`src/runners/__init__.py` 注册 `REGISTRY["parallel"]`。
  MAPPO/IPPO 默认使用它。
- Evaluation mode：已有，`src/run.py` 支持 `evaluate=True`，并通过
  `runner.run(test_mode=True)` 执行 `test_nepisode`。
- Checkpoint loading：已有，`checkpoint_path` 与 `load_step` 在 `src/run.py`
  中选择 timestep 目录并调用 `learner.load_models(model_path)`。
- Replay saving：已有入口，`save_replay=True` 时调用 `runner.save_replay()`。
  能否产出 replay 取决于具体环境 adapter 的 `save_replay()` 实现。

### GRF 接入最小改动边界

可以通过新增文件完成：

- 完成 `src/envs/grf_wrapper.py`，实现 `MultiAgentEnv` contract。
- 完成或调整 `src/config/envs/grf.yaml` 与 smoke config。
- 增加 GRF feature extractor、opponent policy、依赖说明、smoke 脚本和测试。
- 在 `docs/DEPENDENCY_MATRIX.md` 记录 GRF 包、安装方式、headless 运行要求和
  assets 策略。

必须修改 EPyMARL core 或核心注册路径的最小项：

- `src/envs/__init__.py`：注册 `env: "grf"`，并决定是否像 SMACv2 一样延迟
  import，以避免未安装 GRF 时影响其他环境。
- `src/main.py` 与 `src/run.py` 的 run-name/map-name 逻辑当前只尝试
  `env_args.map_name` 或 `env_args.key`。GRF 若使用 `env_args.scenario`，需要
  最小化调整为通用 task identifier 读取，或在 grf config 中兼容提供现有 key。

应避免修改：

- `src/learners/ppo_learner.py`、MAPPO/IPPO config 超参数、controller、runner
  主循环。只有在 `MultiAgentEnv` contract 无法表达 GRF 需求时，才考虑核心改动。
