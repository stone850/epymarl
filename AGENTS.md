# AGENTS.md

这是当前 EPyMARL fork 的仓库导航和开发规则。

## 项目目的

本仓库用于建立一个基于 EPyMARL 的可复现多智能体强化学习实验平台。在尽量
保持 EPyMARL core 稳定的前提下，统一支持以下环境族：

- MPE2 / PettingZoo 粒子环境
- 基于 StarCraft II 和 PySC2 的 SMACv2
- Google Research Football

当前优先级是环境集成、MAPPO/IPPO baseline、评估流程、实验复现和
opponent-policy 管理。GL-DGOM 后续通过 context encoder 接口加入；bootstrap
阶段只预留接口，不实现训练逻辑。

## 关键路径

- `src/main.py`：Sacred 实验入口。
- `src/run.py`：训练和评估主流程。
- `src/config/`：算法与环境 YAML 配置。
- `src/config/algs/`：算法配置。
- `src/config/envs/`：环境配置。
- `src/envs/`：EPyMARL 环境 wrapper 与 registry。
- `src/envs/features/`：环境特征提取接口和环境族特征占位。
- `src/envs/opponents/`：opponent policy 接口、简单策略和策略池。
- `src/runners/`：episode 采集与评估循环。
- `src/learners/`：算法 learner 实现。
- `src/controllers/`：多智能体 controller。
- `src/modules/`：agent、critic、mixer 与神经网络模块。
- `src/modules/context_encoders/`：未来 GL-DGOM/context encoder 插件接口。
- `src/components/`：episode buffer、transform 与共享组件。
- `src/evaluation/`：评估、指标和结果聚合工具。
- `src/utils/`：日志和辅助工具。
- `requirements/`：按环境族拆分的可复现依赖入口。
- `scripts/`：bootstrap、smoke、训练种子、评估和聚合脚本。
- `results/`：本地实验输出目录，不提交实验产物。
- `docs/`：架构、环境、依赖和实验协议说明。

## 修改代码前必读

- 架构说明：`docs/ARCHITECTURE.md`
- 环境契约：`docs/ENVIRONMENTS.md`
- 依赖决策：`docs/DEPENDENCY_MATRIX.md`
- 评估规则：`docs/EXPERIMENT_PROTOCOL.md`
- 当前实施计划：`docs/exec-plans/active/bootstrap-platform.md`

## 架构规则

- 除非任务明确要求，不修改已有算法逻辑。
- EPyMARL core 的改动应尽量少。
- 新环境优先通过兼容 `MultiAgentEnv` 的 adapter 接入。
- 环境专属逻辑应放在 `src/envs/` 下。
- 神经网络代码不得放进环境 wrapper。
- Opponent policies 必须与环境实现分离。
- 环境逻辑、特征提取、opponent policy、runner、learner 和 evaluation
  代码保持解耦。
- Training runner 和 evaluation runner 应保持分离。
- Actor inputs 必须与 privileged training information 保持分离。
- 不要静默修改 MAPPO 超参数。
- 新增依赖必须更新 `docs/DEPENDENCY_MATRIX.md`。
- GL-DGOM/context encoder 在接口明确并验证前，只作为插件边界预留。
- 未验证的依赖版本记录为 `TBD`，不要猜测。

## 开发流程

修改前：

1. 运行 `git status --short`。
2. 阅读相关文档。
3. 识别现有 EPyMARL 扩展点。
4. 优先做小而可审查的 patch。

修改后：

1. 运行 targeted tests。
2. 运行 `git diff --check`。
3. 汇报变更文件。
4. 汇报执行过的命令及结果。
5. 如实汇报未解决问题。

## 安全规则

- 不在仓库外执行递归删除。
- 不修改 system Python。
- 未经明确批准，不使用 `sudo` 安装系统包。
- 未经明确请求，不下载 StarCraft II 或 GRF assets。
- 不覆盖已有实验结果。
- 不提交 credentials、W&B keys、SSH keys、checkpoints 或 datasets。

## 初始测试命令

- `python -m pytest tests/unit -q`
- `python -m pytest tests/envs -q`
- `python -m pytest tests/integration -q`

如果测试目录还不存在，应创建最小相关测试，而不是声称变更已验证。
