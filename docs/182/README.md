# GPU 182 · Quick start

[中文](README.zh-CN.md) · [GPU check](../examples/gpu_check.py) · [Training example](../examples/train_example.py)

Use SSH or VS Code to edit your project. Submit training, debugging and preprocessing jobs through Slurm. This guide walks you from your first login to a verified GPU job.

## 1. Sign in

Connect to the university network, or use the university VPN off campus. In a local terminal or PowerShell, replace both placeholders with the username and server address sent to you privately.

```bash
ssh YOUR_USERNAME@SERVER_HOST
```

Enter your initial password. If prompted for the **current** password, enter it again, then set and confirm a new one. If the connection closes, sign in again with the new password.

For VS Code, install **Remote - SSH** and choose **Remote-SSH: Connect to Host**. Use the same username and host. Selecting a Python interpreter does not allocate a GPU.

## 2. Run a GPU check

After signing in, run the **Git clone command in your welcome email** once on the server. This puts the GPU test script (`gpu-check.sbatch`) and training template (`train.sbatch`) in `~/gpu-guide/`. If you already have them, skip the clone step.

To submit the GPU test and check its status, run:

```bash
cd "$HOME/gpu-guide"
sbatch gpu-check.sbatch
squeue --me
```

If you see `Submitted batch job 123`, Slurm accepted the job. A short job may disappear from the queue before you check. Replace 123 below with your own job ID:

```bash
sacct -X -j 123 -o JobID,State,Elapsed,ExitCode
cat check-123.log
```

Look for **GPU check passed** in the log and **COMPLETED** with exit code **0:0** in the accounting record. If the job is still pending, let it start automatically.

## 3. Submit training

From your own project folder containing `train.py`, copy the template once. Review paths, time and resources before submitting it.

```bash
cd "$HOME/my-project"
cp -n "$HOME/gpu-guide/train.sbatch" ./train.sbatch
```

### Single MIG training: CPUs and host RAM

The supplied `train.sbatch` requests one MIG instance. Keep `--gres=gpu:mig:1` and adjust the CPU and memory requests as needed. These lines are **already in the template**:

```bash
#SBATCH --gres=gpu:mig:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=24G
```

| Resource | Template request | Limit per job |
| --- | ---: | ---: |
| CPUs | 8 | 16 |
| Host RAM | 24 GiB | 28 GiB |

- `--cpus-per-task` requests CPUs for each Slurm task. The template runs one task, so it requests 8 CPUs in total. This does not set PyTorch's `num_workers`.
- `--mem` requests total host RAM for the job on this node, not RAM per CPU or GPU memory (VRAM). The template explicitly requests 24 GiB. To request 28 GiB, change that line to `#SBATCH --mem=28G` without increasing the CPU count. Do not use `--mem-per-cpu`.
- **If you omit `--mem`**, the default is 2 GiB per requested CPU, capped at 28 GiB. For example, 8 CPUs get 16 GiB by default, while 16 CPUs get 28 GiB. Explicit requests above the limit are rejected.

The shared RAM limit for the `cpu` preprocessing queue does not apply to GPU training. If you need more resources, contact support and describe your workload.

Save the template and submit it from your project folder:

```bash
sbatch train.sbatch
```

For job 123, look for `train-123.log`. The supplied template exports `RUN_DIR`; configure your training code to write results and checkpoints there. A batch job continues after you disconnect.

## 4. Manage jobs

- **Pending**: wait for scheduling. Do not resubmit a duplicate.
- **Running**: check the job log. Do not override `CUDA_VISIBLE_DEVICES`.
- **Failed**: review the exit code and the end of the log before trying again.
- **Cancel**: only cancel your own job. Replace 123 with the correct ID.

```bash
scancel 123
```

For CPU preprocessing or interactive debugging, use the submission examples from your server's local guide. Type `exit` when you finish an interactive session.

## 5. Environments and storage

Keep code and small configuration files in your home directory. Store datasets, model weights and checkpoints in your assigned data directory. Back up important results to approved storage. Check both space and file counts:

```bash
quota -s
```

Use the medical imaging environment for segmentation and the vision-language environment for multimodal work. Use a personal environment for extra dependencies. Refer to the guide installed on your server for the exact paths.

## 6. Updates and help

To update the server-provided templates, run:

```bash
git -C "$HOME/gpu-guide" pull --ff-only
```

This updates your local guide, not the copies in your project. If you need help, use the contact in your welcome email. Include the job ID and a short, de-identified error message. Never send credentials or patient data, or put them in Git, filenames or logs.
