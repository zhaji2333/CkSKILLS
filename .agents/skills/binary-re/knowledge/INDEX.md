# binary-re 知识块索引（脚本生成，勿手改）

> 由 `python3 tools/gen_index.py` 生成。禁通读，按主题或关键词定位。
> 共 15 块，其中子目录 0 块。

| 文件 | 主题 | 摘要 | 大小 |
|---|---|---|---|
| `desktop-client-hunting.md` | 桌面客户端攻击面与漏洞链（Windows 为主） | 产出：一张「攻击面 → 类型 → 可能漏洞」清单，落线索板 §1；不… | 9.3KB |
| `windows-reverse-engineering-01-一、漏洞类型全景.md` | 漏洞类型全景 | — | 785B |
| `windows-reverse-engineering-02-二、工具链.md` | 工具链 | YARA：  规则匹配已知漏洞模式/恶意特征 | 1.0KB |
| `windows-reverse-engineering-03-三、静态分析要点.md` | 静态分析要点 | 文件类型：DIE / TrID 识别编译器/语言/壳 | 1.8KB |
| `windows-reverse-engineering-04-四、动态分析要点.md` | 动态分析要点 | 断点：bp <addr> / 条件断点 / 内存断点 / 硬件断点 | 1.1KB |
| `windows-reverse-engineering-05-五、缓冲区溢出专项挖掘.md` | 缓冲区溢出专项挖掘 | 验证： | 1.3KB |
| `windows-reverse-engineering-06-六、远程命令执行专项.md` | 远程命令执行专项 | 特殊字符：& | ; %PATH% $(cmd) cmd | 976B |
| `windows-reverse-engineering-07-七、权限提升专项.md` | 权限提升专项 | 前提：服务以 SYSTEM 启动，普通用户可写父目录 | 1.4KB |
| `windows-reverse-engineering-08-八、信息泄露专项.md` | 信息泄露专项 | PDB 路径：泄露开发目录结构/用户名 | 765B |
| `windows-reverse-engineering-09-九、拒绝服务专项.md` | 拒绝服务专项 | 长度异常：超长输入 → 分配失败 / 越界 | 483B |
| `windows-reverse-engineering-10-十、反调试-反虚拟机对抗.md` | 反调试 / 反虚拟机对抗 | 硬件断点检测：Dr0-Dr7 | 1.0KB |
| `windows-reverse-engineering-11-十一、漏洞利用构造.md` | 漏洞利用构造 | 1. 漏洞类型：栈/堆/格式化/任意写/逻辑 | 921B |
| `windows-reverse-engineering-12-十二、模糊测试.md` | 模糊测试 | 选择： | 488B |
| `windows-reverse-engineering-13-十三、验证要点.md` | 验证要点 | — | 598B |
| `二进制与固件逆向实战.md` | 二进制与固件逆向实战 | 1. 授权码/常量：rodata 里 XOR 表（xxd 找重复模式… | 4.0KB |
