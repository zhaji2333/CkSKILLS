---
name: binary-re
description: 二进制/固件/ELF/PE/内存破坏/桌面客户端逆向专项。当目标是 PE/ELF/SO/固件可执行文件、Windows 服务、TCP 二进制服务、桌面客户端（安装目录/自定义协议/本地回环端口/内嵌浏览器）、需要逆向协议或挖内存破坏漏洞时调用。
---

# binary-re — 二进制/固件/ELF/PE/内存破坏逆向专项

## 何时调用

- PE/.NET/ELF/SO/固件二进制
- TCP 行协议/自定义协议服务
- 内存破坏（溢出/UAF/格式化字符串/越界）
- 逆向算法/授权/加密/口令
- 驱动/内核组件
- 桌面客户端：安装目录/自定义协议/本地回环端口/内嵌浏览器（CEF/Electron/WPF/QT/Tauri）

## 30 秒分诊

1. 先 `file`/`checksec`/`strings`/`readelf` 摸清形态
2. 服务型：nc 看 banner/HELP 摸命令集
3. 下载型：拿二进制本地静态逆向；再找隐藏路由/表单
4. 固件型：找口令常量/XOR 表/状态机/加密数据
5. 客户端型：先框架特征（`app.asar`/`libcef.dll`/`*.exe.config`/`Qt5*.dll`）+ `netstat -ano` 回环端口，再挑一条打（`knowledge/desktop-client-hunting.md`）

## 首枪顺序

- 未初始化内存：BUILD/DUMP/EXPORT 直接 dump 结构体
- 越界读：声明长度 > 载荷（heartbeat）；固定偏移常见凭据/敏感数据
- LRU/历史：PUT 满容量触发淘汰，HIST 读被淘汰项
- 负偏移/超长写：覆写 guard/secret → REVEAL
- 栈溢出：无 canary/NX off → ret2shellcode/ROP
- 固件：rodata XOR 表、口令常量、状态转移表、TEA/RC4/PJW/FNV
- Go stripped：pclntab 恢复符号；VM/decoy 识别
- 真实环境：校验通过后读取本地授权文件/输出设备凭证；未公开表单/命令从二进制字符串抄
- 桌面客户端：先测绘（安装目录框架/协议注册表/`netstat` 回环端口/asar/内核版本），再打 CDP、本地口功能面或下载落盘链（`knowledge/desktop-client-hunting.md`）

## 知识库索引

> 全量索引 `knowledge/INDEX.md`（脚本生成，15 块，含主题与体积）。按主题定位，禁通读。

## 相关

- `source-audit` / `mobile-app`

