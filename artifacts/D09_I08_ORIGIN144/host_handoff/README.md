# 第二执行宿主交接 · 仅预检

目标分支 engineering/e1-e2-u1-matrix-contract，仓库 www51cy/chatgpt_asm。使用这台机器准备长期保留的本地工作盘，完整检出此分支，使用 Linux 或 WSL 的 Linux 文件系统，Python 3.12、Node 24 或 26、Bash、Git、sha256sum。保持 LF 和原始二进制。不要在 CI、临时容器或网络文件系统执行。若已有未提交研究成果，另建干净工作树。

在仓库根运行以下命令。提示时按实际可从启动时连续保留的小时数填写，允许小数，未知填 0。此前另一台机器的约4小时仅是估算，不能代填。脚本不签发授权，不运行自然单元，不自动推送。

```bash
git switch engineering/e1-e2-u1-matrix-contract
git pull --ff-only
bash artifacts/D09_I08_ORIGIN144/host_handoff/collect.sh
```

检查命令成功退出、核验通过且 receipt.json 已生成后，只提交以下四项原件。若分支已前移或推送被拒，保留原件，禁止强推。

```bash
d=artifacts/D09_I08_ORIGIN144/host_handoff/measurement
git add -f -- "$d/host.json" "$d/start.json" "$d/freeze.json" "$d/receipt.json"
git commit -m "I08: return actual host preflight only" -- "$d/host.json" "$d/start.json" "$d/freeze.json" "$d/receipt.json"
git push origin HEAD:engineering/e1-e2-u1-matrix-contract
```

保留同一机器、工作卷和检出环境，等 A 核验回传并另行裁决。不得设置 D09_NATURAL_AUTHORIZATION，不得调用 run。若预检失败，保留已生成的文件及错误上下文，切勿把失败作为机器终止。host.json 的 head 是历史脚本固定基线，真实预检提交取 receipt.json 的 checkout。时间和空间比较只作筛查。无须上传账号、环境变量、主机名或凭据。
