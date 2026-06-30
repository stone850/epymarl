#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PYTHON_BIN="${PYTHON:-/home/stone/anaconda3/envs/marl-mpe2/bin/python}"

cd "${ROOT_DIR}"

"${PYTHON_BIN}" src/main.py --config=mappo --env-config=mpe2 with \
  name="smoke_mpe2" \
  seed=0 \
  use_cuda=False \
  use_tensorboard=False \
  use_wandb=False \
  save_model=False \
  batch_size_run=1 \
  batch_size=1 \
  buffer_size=1 \
  t_max=30 \
  test_nepisode=1 \
  test_interval=30 \
  log_interval=30 \
  runner_log_interval=10 \
  learner_log_interval=10 \
  env_args.time_limit=10 \
  env_args.scenario="simple_tag" \
  env_args.key="simple_tag" \
  env_args.ego_agents='["agent_0"]' \
  env_args.opponent_agents='["adversary_0","adversary_1","adversary_2"]' \
  env_args.opponent_policy="random"
