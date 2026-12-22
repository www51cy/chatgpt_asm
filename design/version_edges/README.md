# version_edges 校验说明

`SHA256SUMS` 按项目 raw gzip 归档约定列出原始逻辑文件名与内容 SHA256；`d04_version_probes.jsonl` 在仓库中以无损单文件 `d04_version_probes.jsonl.gz` 保存。因此直接在目录内执行 `sha256sum -c SHA256SUMS` 会报告缺少 `d04_version_probes.jsonl`，这是预期行为，不是清单损坏。

校验方法（在 `design/version_edges/` 目录执行）：

```sh
gzip -dc d04_version_probes.jsonl.gz | sha256sum
sha256sum -c <(grep -v '  d04_version_probes\.jsonl$' SHA256SUMS)
```

预期解压内容 SHA256 为 `75dcbdefe52042375b10c14b076f8d8f93596e554a066d96d2d14cefa02c8fe4`。也可将 `.gz` 解压为 `d04_version_probes.jsonl` 后运行完整 `sha256sum -c SHA256SUMS`，校验后删除临时解压文件。
