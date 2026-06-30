# 实验协议

## 目的

本协议定义在平台上运行、评估和复现实验所需的最小信息。它适用于
MPE2/PettingZoo、SMACv2 和 Google Research Football 实验。

## Run Manifest

每个实验都应记录：

- repository commit
- command line
- algorithm config
- environment config
- environment family 和 scenario/map/task
- adapter name
- feature extractor name
- 使用时记录 opponent policy name
- seed
- training timesteps 或 episodes
- evaluation interval
- evaluation episode count
- checkpoint policy
- dependency matrix snapshot
- hardware summary
- output directory

## Seeds

每个正式报告的结果都应使用明确 seed 列表。集成检查可以只使用单个 smoke-test
seed，但 benchmark 结论需要多个 seed，并报告聚合规则。

Seed 传播应覆盖：

- 使用时的 Python random state
- NumPy
- PyTorch
- environment package
- wrapper 或 adapter 级随机状态

## 训练

训练运行应从配置启动，而不是依赖临时代码修改。算法配置放在
`src/config/algs/`，环境配置放在 `src/config/envs/`。

添加新 benchmark task 时，应记录：

- task identifier
- time limit
- reward mode
- observation 和 state 格式
- agent 数量
- action space
- 所有 wrapper

## 评估

评估应使用声明过的设置，并避免隐式改变训练行为。

需要记录：

- evaluation frequency
- evaluation episodes 数量
- deterministic 或 stochastic action selection
- 使用的 checkpoint
- test seeds，如与 training seeds 不同
- 输出的 metrics

跨环境比较时，应先保留环境专属指标；只有在记录 normalization 方式后，才进行
聚合。

## 日志和产物

预期产物包括：

- raw logs
- scalar metrics
- final config
- dependency matrix snapshot
- 启用时保存 checkpoints
- evaluation summaries
- 从 raw logs 生成的 plots 或 tables

生成结果应能追溯到 command、config、seed、commit 和 dependency snapshot。

## 复现检查清单

- 依赖已在 `docs/DEPENDENCY_MATRIX.md` 中确认。
- Config 已提交或随输出归档。
- Seed list 已声明。
- Environment assets 已安装，并在可行时记录版本。
- Evaluation settings 已声明。
- Result aggregation script 和输入文件已记录。
- 已知 nondeterminism 已记录。

## Bootstrap 政策

平台 bootstrap 期间，集成 smoke tests 可以使用短运行和较少 seed。这类运行只
验证接线是否正确，不应作为算法证据呈现。
