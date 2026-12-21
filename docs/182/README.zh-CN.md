# GPU 182 · 快速上手

[English](README.md) · [GPU 自检](../examples/gpu_check.py) · [训练示例](../examples/train_example.py)

用 SSH 或 VS Code 编辑代码、管理项目。训练、调试和预处理通过 Slurm 提交。按下面的步骤登录服务器，提交第一个 GPU 作业并检查结果。

## 1. 首次登录

校内连接校园网，校外先连学校 VPN。在自己电脑的终端或 PowerShell 中输入下面的命令，把两个占位符换成单独收到的用户名和服务器地址。

```bash
ssh YOUR_USERNAME@SERVER_HOST
```

输入初始密码。如果提示 **Current password**，再输入一次初始密码，然后设置并确认新密码。如果连接断开，用新密码重新登录。

使用 VS Code 时，先完成首次改密，再安装 **Remote - SSH** 扩展，选择 **Remote-SSH: Connect to Host**，填写相同的用户名和地址。选择 Python 解释器不会分配 GPU。

## 2. GPU 自检

登录后，在服务器上执行一次**开户邮件中的 Git 克隆命令**。GPU 自检脚本（`gpu-check.sbatch`）和训练模板（`train.sbatch`）会下载到 `~/gpu-guide/`。已克隆的用户可跳过这一步。

提交 GPU 自检并查看任务状态：

```bash
cd "$HOME/gpu-guide"
sbatch gpu-check.sbatch
squeue --me
```

看到 `Submitted batch job 123` 代表已提交。短作业可能很快从队列中消失。把下面的 123 替换成实际任务号，再查运行记录和日志：

```bash
sacct -X -j 123 -o JobID,State,Elapsed,ExitCode
cat check-123.log
```

日志出现 **GPU check passed**，且记录显示 **COMPLETED**、退出码 **0:0**，表示自检通过。如果还在排队，等待系统自动启动即可。

## 3. 提交训练

进入自己的项目目录（示例目录中已有 `train.py`），复制模板。检查项目路径、时长和资源申请后再提交。

```bash
cd "$HOME/my-project"
cp -n "$HOME/gpu-guide/train.sbatch" ./train.sbatch
```

确认已修改好项目内的模板，再运行：

```bash
sbatch train.sbatch
```

以作业 123 为例，日志是 `train-123.log`。模板会导出 `RUN_DIR`，训练代码应读取该变量并将结果与检查点保存到对应目录。批处理作业提交后，断开 SSH 不影响运行。

## 4. 管理作业

- **排队中**：系统会自动调度，不要重复提交。
- **运行中**：查看作业日志。不要手动修改 `CUDA_VISIBLE_DEVICES`。
- **失败**：重新提交前，先看退出码和日志末尾的报错。
- **取消**：仅取消自己的作业，确认后把 123 换成对应任务号。

```bash
scancel 123
```

CPU 预处理和交互调试请参考服务器本地指南中的提交示例。交互结束后输入 `exit` 释放资源。

## 5. 环境和存储

代码和小型配置放在家目录，数据集、模型权重和检查点放在分配给自己的数据目录。重要结果请另存到实验室指定的备份存储。查看空间和文件数：

```bash
quota -s
```

影像分割使用医学影像环境，多模态任务使用视觉语言环境。额外依赖请安装在个人环境中。具体路径以所选服务器上的本地指南为准。

## 6. 更新与求助

更新服务器提供的指南和模板：

```bash
git -C "$HOME/gpu-guide" pull --ff-only
```

这条命令不会更新已经复制到项目目录里的文件。需要帮助时，请联系开户邮件中的支持人员，附上任务号和简短的脱敏报错。不要发送密码或患者信息，也不要将这些内容写入 Git、文件名或日志。
