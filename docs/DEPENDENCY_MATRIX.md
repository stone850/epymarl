# 依赖矩阵

本矩阵记录依赖兼容性审计结果。原则：只把本机命令、仓库文件或上游官方文档
确认过的信息写为“已确认”；未在当前机器完成安装/运行验证的版本保持 `TBD`
或写入待验证项，不凭空锁定版本。

初始审计未执行 `pip install`、`apt install`，也未修改系统环境。随后按
MPE2 优先级创建并安装了隔离 conda 环境 `marl-mpe2`；该环境的安装结果在
本文单独记录。未执行 `apt install`，未修改系统 Python。

## 本机环境快照

| 项目 | 已确认结果 | 来源 | 风险 / 备注 |
| --- | --- | --- | --- |
| Ubuntu | 20.04.6 LTS (focal) | `lsb_release -a` | 可作为三环境共同 OS 基线。 |
| Kernel | 5.15.0-139-generic | `uname -a` | 无特殊结论。 |
| 当前 `python` | Python 3.12.7，`/home/stone/anaconda3/bin/python` | `python --version`, `which python` | 当前 base 未安装 `torch`；不应作为训练环境直接使用。 |
| conda env | `base`, `mpe`, `mpe2`, `omis` | `conda env list` | 仅确认存在，不等于平台标准环境。 |
| `mpe` env | Python 3.6.13；torch 1.8.1+cu111；CUDA runtime 11.1；在 Codex 执行环境中 CUDA 不可见 | `/home/stone/anaconda3/envs/mpe/bin/python ...` | Python 过旧，不适合 MPE2/PettingZoo 现代依赖；CUDA 可见性需在用户终端中验证。 |
| `mpe2` env | Python 3.8.13；未安装 torch | `/home/stone/anaconda3/envs/mpe2/bin/python ...` | 可作为候选，但 MPE2 官方要求需再次确认。 |
| `marl-mpe2` env | Python 3.10.20；MPE2/PettingZoo/Gymnasium、EPyMARL 非 torch 依赖与 PyTorch 均可导入 | `conda list -n marl-mpe2`；导入 smoke；`pip check` | Codex 执行环境中 GPU/NVML 不可见，CUDA 可用性需在用户终端验证。 |
| GPU | NVIDIA 设备存在：PCI device `2684`；用户终端 `nvidia-smi` 正常 | `lspci`；用户终端确认 | Codex 执行环境中 `/dev/nvidia*` 不可见，不能代表宿主终端 GPU 不可用。 |
| NVIDIA driver | 宿主终端由用户确认可用；Codex 执行环境中 `nvidia-smi` 失败 | 用户终端确认；Codex 只读命令 | 训练前在目标 conda env 的用户终端中再次运行 `nvidia-smi` 与 torch CUDA smoke。 |
| CUDA toolkit | 10.1.243 | `nvcc --version` | 与 `mpe` env 的 torch cu111 不一致；不可作为统一 CUDA 结论。 |
| GCC/G++ | 9.4.0 | `gcc --version`, `g++ --version` | 对 GRF 编译可能够用，但需按 GRF 官方依赖补齐系统库。 |
| CMake | 3.22.0 | `cmake --version` | GRF/原生扩展构建仍需实际验证。 |
| Make | GNU Make 4.2.1 | `make --version` | 无特殊结论。 |

## 仓库依赖审计

| 项目 | 发现 | 来源 | 风险 / 备注 |
| --- | --- | --- | --- |
| EPyMARL Python 版本 | 当前仓库没有 `.python-version`、`setup.py`、`setup.cfg`、`pyproject.toml` 或 CI workflow | `find . ...` | 仓库未声明标准 Python 版本。 |
| 原始依赖 | `requirements.txt` 未整体 pin；仅 `PyYAML==5.3.1` 固定 | `requirements.txt` | Python 3.12 上旧 PyYAML 可能构建失败；需在隔离环境中验证。 |
| 环境依赖 | `env_requirements.txt` 包含 `pettingzoo`、`pysc2==3.0.0`、`s2clientprotocol==4.10.1.75800.0`、SMAC/SMACv2 git 依赖 | `env_requirements.txt` | 将所有环境装进一个 env 会放大依赖冲突。 |
| 原始 Dockerfile | `nvidia/cuda:9.2-cudnn7-devel-ubuntu16.04`，安装 Python3/pip、torch、SMAC | `docker/Dockerfile` | 这是旧 PyMARL/SMAC 风格镜像，不适合作为 MPE2/GRF 统一基线。 |
| 平台 requirements | `requirements/base.txt` 继承原始 `requirements.txt`；`requirements/mpe2.txt` 记录 `marl-mpe2` 已验证的非 torch 依赖 | `requirements/*.txt` | MPE2 环境不直接继承 base，因为 base 会引入 torch/torchvision 与旧 `PyYAML==5.3.1`。 |

## `marl-mpe2` 已安装快照

安装目标是先完成 MPE2/PettingZoo/Gymnasium、EPyMARL 非 torch 依赖，
并使 PyTorch 至少能够导入。当前真实状态如下。

| 依赖 | 已安装版本 | 来源 | 验证结果 | 风险 / 备注 |
| --- | --- | --- | --- | --- |
| Python | 3.10.20 | `conda create -n marl-mpe2 python=3.10 pip` | 可启动 | 满足 MPE2/PettingZoo 的 Python `>=3.9` 要求。 |
| MPE2 | 1.1.0 | pip | `import mpe2` 通过 | 尚未跑 EPyMARL wrapper smoke。 |
| PettingZoo | 1.26.1 | pip | `import pettingzoo` 通过 | 需验证 parallel API、action mask、seed。 |
| Gymnasium | 1.3.0 | pip | `import gymnasium` 通过 | 与旧 Gym/GRF 不共环境。 |
| NumPy | 2.2.5 | conda | `import numpy` 通过 | 需通过实际训练确认 EPyMARL 代码兼容 NumPy 2.x。 |
| SciPy | 1.15.3 | pip | `import scipy` 通过 | 无额外结论。 |
| PyYAML | 6.0.3 | conda | `import yaml` 通过 | 与原始 `requirements.txt` 的 `PyYAML==5.3.1` 不同，需用 EPyMARL 配置加载 smoke 验证。 |
| Sacred | 0.8.7 | pip | `import sacred` 通过 | 需要 `pkg_resources`；已将 setuptools 限制在 `<81`。 |
| setuptools | 80.10.2 | pip | Sacred 导入通过 | `conda list` 报告旧 setuptools metadata 删除警告，功能暂未受影响。 |
| PyTorch | 2.5.1, CUDA 11.8, cuDNN 9.1 build | conda `pytorch`/`nvidia` | `import torch` 通过；`torch.version.cuda == 11.8` | Codex 执行环境中 `torch.cuda.is_available()` 为 `False` 且提示 NVML 不可初始化；以用户终端 CUDA smoke 为准。 |
| torchvision | 0.20.1, cu118 build | conda `pytorch` | 可随 torch 导入路径继续验证 | 后续训练 smoke 前再确认与 torch 匹配。 |
| MKL/OpenMP | `mkl==2023.1.0`；`intel-openmp==2023.0.0`；`tbb==2021.8.0` | conda `defaults` | 修复了 `iJIT_NotifyEvent` 导入错误 | 不要自动升级回 2025 系列。 |
| fsspec | 2026.6.0 | conda `defaults` | `pip check` 通过 | PyTorch 依赖。 |
| SymPy | 1.13.1 | pip | `pip check` 通过 | PyTorch 2.5.1 要求该版本。 |

通过的非 torch smoke：

```bash
/home/stone/anaconda3/envs/marl-mpe2/bin/python -c \
  "import gymnasium, pettingzoo, mpe2, numpy, scipy, yaml, sacred, pytest"
```

通过的 PyTorch smoke：

```bash
env -u LD_LIBRARY_PATH /home/stone/anaconda3/envs/marl-mpe2/bin/python -c \
  "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"
```

输出显示 torch 可导入，版本为 `2.5.1`，CUDA runtime 为 `11.8`。由于 Codex
执行环境中 GPU/NVML 不可见，`torch.cuda.is_available()` 在此处为 `False`；
训练前需在用户终端中重新验证。

## 兼容性矩阵

| 依赖 | 版本来源 | 已确认兼容版本 | 待验证事项 | 安装方式 | 风险 |
| --- | --- | --- | --- | --- | --- |
| Python for EPyMARL core | 当前仓库未声明；本机 base 为 3.12.7，旧 `mpe` 为 3.6.13，`mpe2` 为 3.8.13；`marl-mpe2` 为 3.10.20 | `marl-mpe2` 当前使用 Python 3.10.20，非 torch 导入 smoke 通过 | 验证 EPyMARL 配置加载、runner smoke 与训练入口 | conda/venv，见隔离环境设计 | Python 3.12 与旧依赖风险高；Python 3.6 不适合现代 Farama 包。 |
| PyTorch/CUDA | 本机 `mpe` env 有 torch 1.8.1+cu111；`marl-mpe2` 安装了 torch 2.5.1 + CUDA 11.8；用户终端 `nvidia-smi` 正常 | `marl-mpe2` 中 `import torch` 通过；CUDA runtime 为 11.8 | 在用户终端确认 `torch.cuda.is_available()` 与 GPU device count | conda `pytorch`/`nvidia`；MKL/OpenMP 固定在 2023 系列 | Codex 执行环境无法验证 GPU/NVML；不要把 Codex 的 CUDA false 误判为宿主 GPU 不可用。 |
| EPyMARL | 本地 fork commit `76f888061700b3a778da72db139a0c9c5aeff848`；remote upstream `uoe-agents/epymarl` | 本地代码可审计，运行兼容 TBD | 确认上游 tag/commit；补充 CI 或环境文件 | git checkout + `requirements/base.txt` | 当前依赖未锁定，复现性不足。 |
| MPE2 | Farama MPE2 官方 `pyproject.toml`；本机安装 smoke | `mpe2==1.1.0` 在 `marl-mpe2` 中导入通过 | 确认使用 MPE2 直接 API 还是 PettingZoo/Gymnasium 路径；选择 scenario；验证 action mask 与 seed | `requirements/mpe2.txt` | 与旧 Python/旧 Gym 生态不兼容。 |
| PettingZoo | Farama PettingZoo 官方 `pyproject.toml`；本仓库已有 `src/envs/pz_wrapper.py`；本机安装 smoke | `pettingzoo==1.26.1` 在 `marl-mpe2` 中导入通过 | 确认 PettingZoo 与 MPE2 版本组合；验证 parallel API 和 Gymnasium wrapper | `requirements/mpe2.txt` | 当前只验证导入，尚未跑 EPyMARL wrapper。 |
| Gymnasium | EPyMARL `requirements.txt` 未 pin；PettingZoo/MPE2 官方依赖 Gymnasium；本机安装 smoke | `gymnasium==1.3.0` 在 `marl-mpe2` 中导入通过 | 验证与 EPyMARL `pz_wrapper.py` 的实际运行兼容性 | `requirements/mpe2.txt` | 与 GRF 的 legacy `gym<=0.21.0` 是不同生态。 |
| SMACv2 | 本仓库 `env_requirements.txt` 使用 `git+https://github.com/oxwhirl/smacv2.git`；官方 SMACv2 README | TBD | 确认 SMACv2 commit；验证 `src/envs/smacv2_configs/`；确认 map/config 安装 | `requirements/smacv2.txt` 中待确认后启用 git 依赖 | git main 分支不可复现，需锁 commit。 |
| PySC2 | 本仓库 `env_requirements.txt` pin `pysc2==3.0.0` | 候选为 `pysc2==3.0.0`，运行兼容 TBD | 验证 Python 版本、protobuf、s2clientprotocol 与 SMACv2 wrapper | `requirements/smacv2.txt` 中待确认后启用 | PySC2/protobuf 常见冲突；不建议与 GRF/MPE2 混装。 |
| s2clientprotocol | 本仓库 `env_requirements.txt` pin `s2clientprotocol==4.10.1.75800.0` | 候选为 `4.10.1.75800.0`，运行兼容 TBD | 与 SC2 binary/build、PySC2、SMACv2 一起验证 | `requirements/smacv2.txt` 中待确认后启用 | 与 StarCraft II binary 版本强相关。 |
| StarCraft II | SMAC/SMACv2 官方安装说明；本仓库旧 Dockerfile 设置 `SC2PATH` | TBD | 确认 SC2 binary 版本、Linux headless 运行、map/config 路径、license/asset 策略 | 手动安装并设置 `SC2PATH`；不要由 requirements 下载 | 资产大且有许可/路径要求；不可自动下载。 |
| Google Research Football | 官方 README 与 compile docs | TBD | 确认 Python 版本、`gym<=0.21.0`、C++ 编译依赖、headless rendering、scenario assets | `requirements/grf.txt` 中待确认后启用；系统包需单独文档化 | 需要编译和系统库；legacy Gym 与 Gymnasium/MPE2 不宜共环境。 |
| GRF 系统库 | 官方 GRF install/compile docs | 本机已有 GCC/G++、CMake、Make、SDL2/OpenGL/Boost Python 3.8 库迹象；完整兼容 TBD | 确认 `libsdl2-dev`、`libboost-python-dev`、`libboost-system-dev`、`libboost-filesystem-dev`、`libboost-thread-dev`、`python3-dev` 等 dev 包 | apt 手动安装，需明确批准 | 当前只确认运行时库片段，未确认 dev headers。 |

## 是否共用一个 Python 环境

结论：不建议共用一个 Python 环境。

理由：

- MPE2/PettingZoo 走现代 Farama/Gymnasium 生态，官方 Python 要求不低于
  3.9。
- SMACv2 依赖 PySC2、protobuf、s2clientprotocol、StarCraft II binary 和
  maps/configs，最好单独锁 commit 与资产路径。
- GRF 需要 C++/SDL/Boost 编译链，并依赖 legacy `gym<=0.21.0`；这与
  MPE2/PettingZoo 的 Gymnasium 生态分离。
- 当前 CUDA 工具链状态仍需隔离验证：`nvcc` 为 10.1，旧 `mpe` env 的 torch
  runtime 为 cu111；用户终端 `nvidia-smi` 正常，但 Codex 执行环境看不到
  `/dev/nvidia*`。

因此平台应使用三个隔离环境。MPE2 相关版本已在 `marl-mpe2` 中通过导入
smoke；SMACv2/GRF 仍保持候选/TBD。`marl-mpe2` 中 PyTorch 已可导入，
但 GPU 可用性需在用户终端中验证。

## 隔离环境设计

### `marl-mpe2`

- 目标：MPE2/PettingZoo/Gymnasium smoke 与 MAPPO/IPPO baseline。
- Python：已创建 `3.10.20`。
- 安装入口：`requirements/mpe2.txt`。
- 已确认导入：`mpe2==1.1.0`、`pettingzoo==1.26.1`、`gymnasium==1.3.0`。
- 待确认：scenario 列表、parallel API、action mask、seed、EPyMARL
  wrapper smoke、MAPPO/IPPO 训练入口。
- 风险：不要复用 Python 3.6 的旧 MPE 环境；不要让旧 `mpe` 环境的
  `LD_LIBRARY_PATH` 污染 `marl-mpe2`。

### `marl-smacv2`

- 目标：SMACv2 + PySC2 + StarCraft II。
- Python：TBD；优先选择与 `pysc2==3.0.0`、SMACv2 commit、torch 组合兼容的
  版本。
- 安装入口：`requirements/smacv2.txt`。
- 外部资产：手动安装 StarCraft II 和 maps/configs，设置 `SC2PATH`。
- 待确认：SC2 binary 版本、SMACv2 commit、PySC2/protobuf/s2clientprotocol
  组合、headless 运行、GPU/CPU 策略。
- 风险：PySC2/protobuf 与其他包冲突；SC2 assets 不应自动下载。

### `marl-grf`

- 目标：Google Research Football adapter、headless smoke 和评估。
- Python：TBD；优先验证 GRF 官方文档支持的 Python 范围。
- 安装入口：`requirements/grf.txt`。
- 系统依赖：按 GRF 官方文档单独准备 SDL2、Boost、Python headers、CMake、
  compiler 等，不写入 pip requirements。
- 待确认：GRF package/version、`gym<=0.21.0` 兼容性、编译参数、headless
  rendering、video/replay 策略。
- 风险：legacy Gym 与 MPE2/Gymnasium 不宜混装；编译失败风险高。

## 官方来源

- EPyMARL upstream: https://github.com/uoe-agents/epymarl
- Farama MPE2: https://github.com/Farama-Foundation/MPE2
- Farama PettingZoo: https://github.com/Farama-Foundation/PettingZoo
- SMACv2: https://github.com/oxwhirl/smacv2
- PySC2: https://github.com/google-deepmind/pysc2
- Google Research Football: https://github.com/google-research/football
