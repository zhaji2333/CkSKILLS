# internal-network 知识块索引（脚本生成，勿手改）

> 由 `python3 tools/gen_index.py` 生成。禁通读，按主题或关键词定位。
> 共 10 块，其中子目录 0 块。

| 文件 | 主题 | 摘要 | 大小 |
|---|---|---|---|
| `internal-01-域侦察与决策树.md` | 内网域侦察与攻击决策树 | netexec smb DCIP -u '' -p '' --use… | 5.1KB |
| `internal-02-Kerberos与票据攻击.md` | Kerberos 与票据攻击 | 手动链（自动化被拦时按步走）： | 7.5KB |
| `internal-03-委派-ACL-ADCS.md` | 委派、ACL 与 ADCS | LDAP 过滤器（直接抄用，别自造）： | 7.4KB |
| `internal-04-凭据-中继-投毒.md` | 凭据、中继与投毒 | — | 6.1KB |
| `internal-05-横向移动.md` | 横向移动与跨库跳板 | 检测风险从低到高（按检测风险排序）：wmiexec < smbexe… | 5.4KB |
| `internal-06-隧道与多层网络.md` | 隧道与多层网络 | 多网卡（eth0 外网、eth1 10.x）＝天然跳板；只有内网 I… | 6.4KB |
| `internal-07-后渗透与提权.md` | 后渗透与提权 | 按成功率排队：sudo 滥用 → SUID/SGID → Capab… | 7.8KB |
| `internal-08-持久化与痕迹.md` | 持久化与痕迹 | :: 计划任务（SYSTEM 触发） | 8.5KB |
| `internal-09-内网基础设施打法.md` | 内网基础设施打法 | 喷洒前先确认锁定阈值，单账号只试 1–2 次；New-Mailbox… | 11.1KB |
| `internal-10-工具投递与规避.md` | 工具投递与规避 | 只有轻量单次请求（curl 一下、查个 DNS）才适合经隧道在本地做… | 8.6KB |
