# SPDX-FileCopyrightText: Copyright (c) 2022 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

# Example use for FPGA:
# sh run_tuner.sh 1 1 configspace.json design.aux FPGA_example1 "" 200 8 0.5 0.5 32 ./tuner ./logs
#
# Parameters:
#   $1  gpu:           Use GPU (0=CPU, 1=GPU)
#   $2  multiobj:      Multi-objective optimization (0=single, 1=multi)
#   $3  cfg:           Config space file (e.g., configspace.json) or "" for default
#   $4  aux:           Input design file (.aux for Bookshelf or use interchange_device/netlist)
#   $5  base_ppa:      PPA reference name from AUTODMP_BASE_PPA (e.g., "FPGA_example1")
#   $6  reuse_params:  Reuse best params (design name or JSON file path) or "" for none
#   $7  iterations:    Number of optimization iterations
#   $8  workers:       Number of parallel worker processes
#   $9  d_ratio:       Density weight ratio (used for density_norm in cost function)
#   $10 c_ratio:       Runtime weight ratio (used for runtime_norm in cost function, note: named congestion_ratio for compatibility)
#   $11 m_points:      Minimum points in model for KDE (typically 32)
#   $12 script_dir:    Directory containing tuner scripts (e.g., ./tuner)
#   $13 log_dir:       Output log directory (e.g., ./logs)

#!/bin/bash -x

# export PYTHONPATH=/AutoDMP

gpu=${1}
multiobj=${2}
cfg=${3}
aux=${4}
base_ppa=${5}
reuse_params=${6}
iterations=${7}
workers=${8}
d_ratio=${9}
c_ratio=${10}
m_points=${11}
script_dir=${12}
log_dir=${13}
auxbase=$(basename $aux .aux)
# script_dir=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )

echo "Parameters:" $@
printf "# Parameters: %s\n" "${#@}"
echo "GPU: $gpu, MultiObj: $multiobj, Design: $aux, BasePPA: $base_ppa, Workers: $workers, Iterations: $iterations"
# kill previous processes
# ps -fA | grep tuner_train | awk '{print $2}' | xargs kill -9 $1

# launch master process
python $script_dir/tuner_train.py --multiobj $multiobj --cfgSearchFile $cfg --n_workers $workers --n_iterations $iterations --min_points_in_model $m_points --log_dir $log_dir/$auxbase --run_args aux_input=$aux &

# launch worker processes
for i in $(seq $workers); do
    python $script_dir/tuner_train.py --multiobj $multiobj --log_dir $log_dir/$auxbase --worker --worker_id $i --run_args aux_input=$aux gpu=$gpu base_ppa=$base_ppa reuse_params=$reuse_params --density_ratio $d_ratio --congestion_ratio $c_ratio &
done