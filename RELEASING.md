# 发布规则

本仓发布「来发信开放服务 Skill 包」。

本仓发布遵循 agent-collab《Q-015 分发包发布通则》（版本：v0.4.1，位置：`tony-apan/agent-collab` 仓 `rules/sop-annex-release-generics.md`，2026-11-22 经 Tony 批准对本仓生效）。本文件仅记录本仓特有内容：发版脚本位置、公布面地址清单、渠道清单、渠道差异登记的引用。

四条铁律与发版检查清单已迁入通则（事故复盘见通则第 8 章），本文件不再复制条文。

## 本仓特有内容

- 发布流程真源：`docs/release-sop.md`（发布六步），本文件不另立流程。
- 收尾闸脚本：`tools/verify-release.sh <版本号>`——七步校验：仓内 catalog 校验、隔离环境实跑官方安装命令的真装验证（与仓内 `laifaxin/` 源码树逐字节比对）、本地公布面扫描、GitHub Release 存在性校验、远端 main catalog 巡检、通知登记校验、登记面校验（按 Release tag 指向的提交核验单文件客户端登记两面与实算一致）。闸不过，不许宣布发布完成。
- 现行分发：官方 GitHub 公开仓库直拉，唯一官方安装命令为 `npx skills add tony-apan/laifaxin-agent -g -y`；真装验证即该脚本第 1 步的内联实现（隔离 HOME/XDG 实跑该命令）。

## 已下线（历史记录，勿按此执行）

zip 压缩包分发与 `.well-known` 发现索引已于 2026-12-01 下线，以下 2026-11-26 前后的条目随之失效，仅作历史留痕：校验码真源 `site/releases/<包名>.zip.sha256`、发版后「下载 → 校验 → 解压」验证、双索引收敛（`tools/build-indexes.py`）、以 `tools/verify-install.sh` 为真装闸并记入 `docs/install-verifications.log`、每日巡检 `tools/patrol-discovery.py`、发布后真装失败时「两份发现索引指回上一版」的止损口径。上述三个工具脚本已于 2026-12-06 退役封存（运行即提示退役并退出），`docs/install-verifications.log` 为下线前的历史验证记录。其中「真装只覆盖命令直跑路径、不覆盖消费侧 AI 代装路径，后者靠接入页与文档的陈述式口径解决，不许拿真装 PASS 代替」一条仍成立，并入现行口径。
