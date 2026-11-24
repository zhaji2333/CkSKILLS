# IDA 9.5 无头模式 Native 安全审计手册

> 合并自 4 个分段（原名 `IDA95-native-audit-pN…`），正文未删改。
> 本文件是查表：禁通读，按关键词搜或按标题定位。

alloca(n)                                          ← n 可控则栈破坏
```

**脚本：一次性扫出所有危险调用点**

```python
import ida_name, ida_xref, ida_funcs, ida_hexrays

DANGEROUS = ["strcpy", "strcat", "sprintf", "vsprintf", "gets", "memcpy",
             "memmove", "sscanf", "__isoc99_sscanf", "alloca", "strncpy"]

for fn in DANGEROUS:
    ea = ida_name.get_name_ea(0, fn)
    if ea == 0xFFFFFFFFFFFFFFFF:
        continue
    xb = ida_xref.xrefblk_t()
    ok = xb.first_to(ea, ida_xref.XREF_ALL)
    while ok:
        f = ida_funcs.get_func(xb.frm)
        if f:
            print(f"{fn:20s} <- {hex(xb.frm)} {ida_funcs.get_func_name(f.start_ea)}")
        ok = xb.next_to()
```

**判定要点**：
- 长度参数是否来自 `JNIEnv->GetStringUTFChars` / `GetArrayLength` / `GetStringUTFLength`（= Java 侧可控）
- 若长度来自 Java 传入的 `jstring`，且**未做 `< sizeof(buf)` 校验** → 可触发
- 有 canary 时：能覆写**返回地址之外**的东西（如函数指针、堆上的回调结构）仍是漏洞
- **越界读**（`memcpy(dst, src, len)` 里 len 超读）→ 信息泄露，可配合绕过 ASLR → 中高危

### 3.2 堆溢出 / UAF / 双重释放

**找什么**：堆分配 + 越界写 + 释放后使用。

**spot-list**：`malloc` / `calloc` / `realloc` / `free` / `new` / `delete` / `operator new[]`

**检查模式**：
- `malloc(len)` 后 `memcpy(buf, src, len2)` 且 **`len2 > len`**
- `realloc` 返回值未检查、原指针未更新 → UAF
- `free(p)` 后继续 `p->field` 使用 → UAF
- 异常路径下重复 `free` → double free
- C++ 容器（`std::vector` / `std::string`）的 `resize` / `reserve` 与实际写入不一致

**脚本：枚举内存操作调用链**

```python
import ida_name, ida_xref, ida_funcs

for fn in ["malloc", "calloc", "realloc", "free", "_Znwm", "_Znam", "_ZdlPv"]:
    ea = ida_name.get_name_ea(0, fn)
    if ea == 0xFFFFFFFFFFFFFFFF:
        continue
    xb = ida_xref.xrefblk_t(); ok = xb.first_to(ea, ida_xref.XREF_ALL)
    while ok:
        f = ida_funcs.get_func(xb.frm)
        if f: print(f"{fn:12s} <- {ida_funcs.get_func_name(f.start_ea)}")
        ok = xb.next_to()
```

**判定**：能在**同一函数内**同时看到分配、越界写、可控长度 → 优先深读该函数。

### 3.3 整数溢出 → 短分配长拷贝

Android native 里最经典的**真实可利用**形态：

```c
// 危险模式：len 相乘/相加溢出后变成小值
int total = width * height;          // width/height 来自 Java，可溢出为小值或负数
char *buf = malloc(total);           // 分配过小
memcpy(buf, src, width * height * 4); // 拷贝时又按未截断的算式 → 堆溢出
```

**检查**：`malloc` 参数是否与后续 `memcpy` 长度**算式不一致**；是否缺少 `if (a > INT_MAX / b)` 类校验。
**符号性**：`size_t` 与 `int` 混用、负数长度传给 `malloc` → 转成巨大 `size_t`。

### 3.4 格式化字符串

**找什么**：`printf` 家族的第一个参数可控（不是字面量）。

```
printf  fprintf  sprintf  snprintf  vprintf  __android_log_print
syslog  vsnprintf
```

**关键判据**：格式串来自 `GetStringUTFChars` 或拼接结果，而非硬编码常量。

```python
import ida_hexrays, ida_funcs

```

**危害**：`%n` 任意写（可劫持控制流）+ `%s`/`%p` 泄露内存（绕过 ASLR、泄露密钥、泄露沙箱外内存）。
`__android_log_print` 是 Android 上最常见的命中点（日志函数被滥用）。

### 3.5 命令注入 / 危险执行

**这是 RCE 最直接的路径**，优先级最高。

**spot-list**：`system` / `popen` / `execve` / `execl` / `execlp` / `execvp` / `fork`+`exec`
以及 Android 的 `__system_property_set` / `property_set`（可改 `persist.*` 造成持久化）

**检查**：
- 命令字符串是否拼接了 Java 传入的字符串（绕过 Java 层 `Runtime.exec` 的审计）
- 是否调用 `setuid` / `setgid` / `setresuid` 后仍执行外部命令（提权链）
- `system()` 内部走 `/bin/sh -c` → `;` `|` `&&` `` ` `` `$()` 全部可注入

```python
import ida_name, ida_xref, ida_funcs
for fn in ["system", "popen", "execve", "execl", "execlp", "execvp",
           "__system_property_set", "property_set"]:
    ea = ida_name.get_name_ea(0, fn)
    if ea == 0xFFFFFFFFFFFFFFFF: continue
    xb = ida_xref.xrefblk_t(); ok = xb.first_to(ea, ida_xref.XREF_ALL)
    while ok:
        f = ida_funcs.get_func(xb.frm)
        if f: print(f"{fn:22s} <- {ida_funcs.get_func_name(f.start_ea)}")
        ok = xb.next_to()
```

**判定**：命令串可外部控制 → **严重**（RCE）；命令串来自本地配置/常量 → 不报。

### 3.6 提权（Privilege Escalation）

Native 提权的三个方向：

**(a) so 本身运行在特权进程**
系统 App（`system_app` / `platform_app` / `priv_app`）加载的 so 跑在 UID 1000 或 system_server。
此时 so 里的任意代码执行 = **系统权限**。

```bash
adb shell ps -Z | grep <package>
adb shell dumpsys package <package> | grep -E "userId|sharedUser"
```

**(b) Binder 服务 / 系统能力暴露**
so 里若实现或调用了 Binder 接口，检查是否有 `checkCallingPermission` / `checkCallingUid` 校验：

```python
import ida_name
for i in range(ida_name.get_nlist_size()):
    nm = ida_name.get_nlist_name(i) or ""
    if any(k in nm for k in ("Binder", "binder", "IPCThreadState", "Parcel",
                             "checkCalling", "getCallingUid", "permission")):
        print(hex(ida_name.get_nlist_ea(i)), nm)

|---|---|

## 承接

```

**(c) setuid / 能力提升调用**
搜 `setuid` / `setgid` / `setresuid` / `capset` / `prctl(PR_SET_KEEPCAPS)`，
以及读取 `/proc/self/status` 判断权限后走特权分支的逻辑。

**(d) 文件权限 / 路径**
- 写入 `/data/local/tmp/`、`/sdcard/` 后由特权进程加载 → **提权链**
- `chmod` 0777 / `chown` system 的调用是否可被外部触发
- 硬编码路径穿越到 `/data/system/`、`/system/` 等特权目录

**判定**：
- 特权进程内可执行任意命令 → **严重**
- 从普通 App 提升到 system/root → **严重**
- 仅能读写本 App 沙箱 → 不报

### 3.7 沙箱逃逸（Sandbox Escape）

> ⚠️ **口径纪律**：Android 的"沙箱"与云端 Agent 沙箱是**两回事**。
> 本技能只做 **Android App 沙箱 / SELinux 域逃逸**；
> 云端 Agent 容器逃逸走 `agent-sandbox-takeover`，不要混为一谈。

**找什么**：
- 读取本 App 沙箱之外的路径：`/data/data/<其他包名>/`、`/data/system/`、`/system/`、`/proc/<其他pid>/`
- 通过特权代理进程/服务间接访问（Confused Deputy）
- `ContentProvider` / Binder 代理未做调用方校验 → 以受害 App 权限读写
- so 里的 `open()` 路径是否经过 `..` 过滤

```python
import ida_name, ida_xref, ida_funcs
for fn in ["open", "openat", "fopen", "access", "stat", "opendir",
           "rename", "unlink", "chmod", "chown"]:
    ea = ida_name.get_name_ea(0, fn)
    if ea == 0xFFFFFFFFFFFFFFFF: continue
    xb = ida_xref.xrefblk_t(); ok = xb.first_to(ea, ida_xref.XREF_ALL)
    while ok:
        f = ida_funcs.get_func(xb.frm)
        if f: print(f"{fn:10s} <- {ida_funcs.get_func_name(f.start_ea)}")
        ok = xb.next_to()
```

**再配合 strings 找特权路径常量**：

```bash
strings -a libxxx.so | grep -E "/data/(system|data|local)|/system/|\.\./|/proc/|/dev/"
```

**判定**：
- 能读写其他 App 沙箱 / 系统目录 → **高危**
- 能以特权身份执行操作 → **严重**
- 仅能访问自己沙箱内文件 → 不报

### 3.8 DoS（拒绝服务）

> ⚠️ **厂商忽略清单明确不收录**：畸形 Intent 导致崩溃、用户重启即恢复的本地 DoS。
> 只有满足以下条件才报：**影响面大（系统级服务不可用）** 或 **不可自恢复（持久化崩溃）**。

**有价值的 DoS 形态**：
- so 被**系统服务**加载，崩溃导致系统服务反复重启（如 SystemUI、telephony、bluetooth）
- native 层死循环 / 无限递归 → ANR 且无法通过重启 App 恢复
- 内存耗尽（可控超大 `malloc`）导致系统级 OOM
- 畸形输入导致 **native crash 且被 Sink 到持久化状态**（下次启动即崩 → bootloop）

```python
import ida_funcs, ida_xref
def self_recursive(ea):
    xb = ida_xref.xrefblk_t(); ok = xb.first_to(ea, ida_xref.XREF_ALL)
    f = ida_funcs.get_func(ea)
    while ok:
        cf = ida_funcs.get_func(xb.frm)
        if f and cf and cf.start_ea == f.start_ea:
            return True
        ok = xb.next_to()
    return False
```

**判定**：
- 系统级服务崩溃且可远程/本地稳定触发 → **中危**（需说明影响面）
- 仅目标 App 崩溃可重启 → **不报**（忽略清单）

### 3.9 Native 层证书校验绕过 / 网络直连

**找什么**：so 里直接用 `socket` / `libcurl` / `openssl` 发包，绕过 Java 层 `network_security_config.xml`。

```bash
strings -a libxxx.so | grep -iE "curl|openssl|SSL_|TLS_|socket" | head -20
```

**判定**：绕过证书固定 + 明文传输敏感数据 → **中危**（厂商清单里"缺少证书绑定"本身忽略，
但**绕过已配置的校验**可报）。

### 3.10 硬编码密钥 / 算法还原（联动 1.3）

so 里常藏签名密钥与加密算法。IDA 无头是**离线还原**的最佳工具：

```python
import ida_bytes, ida_strlist
ida_strlist.build_strlist()
for i in range(ida_strlist.get_strlist_qty()):
    si = ida_strlist.string_info_t()
    if ida_strlist.get_strlist_item(si, i):
        s = ida_bytes.get_strlit_contents(si.ea, si.length, si.type)
        if s and any(k in s.lower() for k in
                     (b"key", b"secret", b"sign", b"aes", b"md5", b"iv", b"salt")):
            print(hex(si.ea), s[:120])
```

拿到加密函数后 → Python 重写 → 离线构造签名 → 打未授权接口（回到 `android-security-audit` 一、密钥追踪专项）。

---

## 四、常用 IDAPython 片段（可直接复制进 `execute_python`）

### 4.1 总览：函数数量与关键统计

```python
import ida_funcs, ida_segment, ida_entry
print("functions:", ida_funcs.get_func_qty())
print("exports:", ida_entry.get_entry_qty())
print("segments:", [ (ida_segment.get_segm_name(ida_segment.getnseg(i)),) for i in range(ida_segment.get_segm_qty()) if ida_segment.getnseg(i) ])
```

### 4.2 按名字找函数并反编译

```python
import ida_name, ida_funcs, ida_hexrays
ea = ida_name.get_name_ea(0, "JNI_OnLoad")
print("found:", hex(ea))
if ea != 0xFFFFFFFFFFFFFFFF:
    print(ida_hexrays.decompile(ea))
```

### 4.3 批量导出反编译伪代码（供离线通读）

```python
import ida_funcs, ida_hexrays, os
out = "/tmp/pseudo"
os.makedirs(out, exist_ok=True)
ida_hexrays.init_hexrays_plugin()
n = 0
for i in range(ida_funcs.get_func_qty()):
    ea = ida_funcs.get_func_ea_by_num(i)
    nm = ida_funcs.get_func_name(ea) or f"sub_{ea:x}"
    try:
        cf = ida_hexrays.decompile(ea)
        if cf:
            open(os.path.join(out, f"{ea:x}_{nm}.c"), "w").write(str(cf))
            n += 1
    except Exception:
        pass
print("exported:", n)
```

> 大 so 上很慢。**先筛函数再导出**（例如只导 JNI 导出 + 其被调用者）。

### 4.4 搜字符串并回溯引用者

```python
import ida_bytes, ida_strlist, ida_xref, ida_funcs
KEYWORDS = (b"key", b"secret", b"sign", b"http", b"/data/", b"su")
ida_strlist.build_strlist()
for i in range(ida_strlist.get_strlist_qty()):
    si = ida_strlist.string_info_t()
    if not ida_strlist.get_strlist_item(si, i): continue
    s = ida_bytes.get_strlit_contents(si.ea, si.length, si.type)
    if not s or not any(k in s.lower() for k in KEYWORDS): continue
    print(f"\n[{hex(si.ea)}] {s[:100]}")
    xb = ida_xref.xrefblk_t(); ok = xb.first_to(si.ea, ida_xref.XREF_ALL)
    while ok:
        f = ida_funcs.get_func(xb.frm)
        if f: print("   used in:", hex(f.start_ea), ida_funcs.get_func_name(f.start_ea))
        ok = xb.next_to()
```

### 4.5 危险函数交叉引用总扫（3.1~3.5 的合并版）

```python
import ida_name, ida_xref, ida_funcs

BUCKETS = {
    "溢出": ["strcpy","strcat","sprintf","vsprintf","gets","memcpy","memmove",
             "sscanf","__isoc99_sscanf","alloca","strncpy"],
    "内存": ["malloc","calloc","realloc","free","_Znwm","_Znam","_ZdlPv"],
    "执行": ["system","popen","execve","execl","execlp","execvp",
             "__system_property_set","property_set"],
    "格式串": ["printf","fprintf","snprintf","__android_log_print","syslog","vsnprintf"],
    "文件": ["open","openat","fopen","access","stat","unlink","chmod","chown","opendir"],
}

for bucket, fns in BUCKETS.items():
    print(f"\n===== {bucket} =====")
    for fn in fns:
        ea = ida_name.get_name_ea(0, fn)
        if ea == 0xFFFFFFFFFFFFFFFF: continue
        hits = set()
        xb = ida_xref.xrefblk_t(); ok = xb.first_to(ea, ida_xref.XREF_ALL)
        while ok:
            f = ida_funcs.get_func(xb.frm)
            if f: hits.add((f.start_ea, ida_funcs.get_func_name(f.start_ea)))
            ok = xb.next_to()
        for a, nm in sorted(hits):
            print(f"  {fn:22s} <- {hex(a)} {nm}")
```

### 4.6 假阳过滤：区分"字面量"与"可控输入"

反编译后看调用点：`printf("literal: %d", v)` 是安全的；`printf(v)` 才是格式串漏洞。
写脚本自动粗筛：

```python
import ida_hexrays, ida_funcs
cf = ida_hexrays.decompile(ea)
import re
for line in str(cf).splitlines():
    m = re.search(r'\b(printf|sprintf|snprintf|__android_log_print)\s*\(\s*([^,)]+)', line)
    if m:
        first_arg = m.group(2).strip()
        kind = "字面量(安全)" if first_arg.startswith('"') else "变量(需审查)"
        print(f"{kind}: {line.strip()}")
```

---

## 五、证据与成稿要求

每个 native 漏洞必须凑齐这条链，缺一项不许定级：

| # | 证据 | 获取方式 |
| 1 | Java 侧入口 | JADX 源码 + 行号：哪个导出组件/native 方法 |
| 2 | .so 清单与架构 | `lib/arm64-v8a/` 路径 + so 名 |
| 3 | 函数地址与伪代码 | IDA 反编译片段（**贴伪代码，不贴汇编**） |
| 4 | 参数可达性 | 从 Java 外部输入 → JNI 参数 → Sink 的完整调用链 |
| 5 | 缓解措施现状 | `readelf` 输出的 canary/RELRO/NX 结论 |
| 6 | 触发验证 | ADB / PoC App 实际触发（crash log / 返回值 / 读取到的内容） |
| 7 | 评级依据 | 对照本手册第三章的判定标准 |

**报告口径**（厂商忽略清单约束）：
- ✅ 写「native 层缺少边界校验导致堆溢出，可远程触发」
- ❌ 不写「用 IDA 无头分析发现」——**工具名不进报告**，只写漏洞本身
- ❌ 「so 未做混淆/加固」「可被重打包」属忽略清单，不报

---

## 六、快速自检

开工前 30 秒确认环境：

```bash
python3.11 -c "import idapro; print(idapro.get_library_version())"

<你的 Agent> mcp doctor | grep -A3 "ida (stdio"

ls -la /tmp/apktool_out/lib/arm64-v8a/
```

三条全过再开工。任一条失败，先修环境，不要用降级工具硬上。

> 本文件是 `android-security-audit` 的**操作手册**，不是可选参考。
> 做 SO/Native 深挖前必须读完「一、环境与工具」和「二、工作流」两节。
> 目标：用 IDA 9.5 无头模式（idalib）+ 官方 MCP，对 APK 的 `.so` 做**可复现证据级**的漏洞挖掘。

---

## 一、环境与工具（参考配置）

### 1.1 参考路径（按你的环境替换）

| 项目 | 值 |
| IDA | IDA 9.5+（macOS 通常在 `/Applications/IDA Professional 9.5.app`） |
| idalib 引擎 | `(9, 5, 261001)` |
| **必须用的 Python** | Python 3.11+（idalib 只挂在 3.11 解释器上；Homebrew 安装通常在 `/opt/homebrew/bin/python3.11`） |
| JADX CLI | `$JADX_HOME/jadx`（如 `~/tools/jadx/bin/jadx`） |
| MCP server | `uvx --exclude-newer=1s ida-mcp stdio --agent=<name>` |
| 授权文件 | 安装目录下的 `ida.hexlic`（随授权方式不同） |

### 1.2 官方 IDA MCP 的 6 个工具（代码模式架构）

| 工具 | 用途 | 关键点 |
| `open_database` | 打开 .so / .i64 | 返回 `instance_id`；`backend: "idalib"` = 真无头。**每开一个 so 都会在样本同目录生成 `.i64`** |
| `execute_python` | 执行 IDAPython | 这是主力。有 `timeout` 参数，大函数反编译要调大 |
| `reference` | 查 ida-domain API 用法 | **先查再写**，避免猜 API 名浪费轮次 |
| `list_databases` | 列出已打开的库 | 多 so 并行分析时确认状态 |
| `save_database` | 落盘 .i64（持久化重命名/注释/类型） | 分析成果要留存时才调 |
| `close_database` | 释放会话租约 | 分析完必须调，否则残留 idalib worker 占内存 |

### 1.3 ✅ Domain API 已可用（已实测通过）

**结论：`ida_domain` 现已安装，推荐优先使用 Domain API。**

背景：MCP 的 `open_database` 返回提示写着「`db` and `ida_domain` are available globally」，
但 9.5 安装时**并不自带**该包（首次实测报 `ModuleNotFoundError`）。现已通过 PyPI 安装修复：

```bash
python3.11 -m pip install ida-domain
```

**`execute_python` 里两个全局开箱可用**（已实测）：

| 全局名 | 类型 | 说明 |
| `db` | `ida_domain.database.Database` | 当前已打开的数据库句柄，**不要自己再 `Database.open()`** |
| `ida_domain` | module | 模块本身 |

**Domain API 正确用法（实测通过的 schema，别猜属性名）**：

```python
db.architecture, db.bitness, db.format        # 'ARM' 64 'ELF64 for ARM64 (Shared object)'

funcs = list(db.functions)
for f in funcs:
    f.start_ea, f.end_ea, f.name, f.size
    f.is_lib, f.is_thunk                       # 库函数/跳转桩过滤

txt = db.pseudocode.decompile(f.start_ea)
print(str(txt))
db.pseudocode.decompile_many, db.pseudocode.get_text   # 批量/取文本

db.strings.get_all()                           # 迭代所有字符串
db.strings.get_at(ea), db.strings.get_between(a, b)

db.xrefs.get_callers(ea)                       # ⭐ 回溯调用者
db.xrefs.calls_to_ea(ea), db.xrefs.calls_from_ea(ea)
db.xrefs.code_refs_to_ea(ea), db.xrefs.data_refs_to_ea(ea)
db.xrefs.reads_of_ea(ea), db.xrefs.writes_to_ea(ea)
```

> ⚠️ **两个易错点**：
> 1. **地址属性是 `f.start_ea` / `f.end_ea`**，写 `f.address` 会报
>    `AttributeError: 'func_t' object has no attribute 'address'`。
> 2. `db.pseudocode.decompile()` 返回对象不是字符串，**要 `str()`** 才能当文本处理/写文件。

**降级策略**：若某台机器上 `ida_domain` 缺失或 API 不兼容，**回退标准 IDAPython**
（`ida_funcs` / `ida_bytes` / `ida_name` / `ida_xref` / `ida_hexrays` / `ida_segment` /
`ida_entry` / `ida_nalt`，实测全部可用）——本手册第四章片段两种写法都给了，不会卡住。
**不要因为 Domain API 报错就换工具。**

**坑 2：`getn_func()` 已弃用**（注意：`ida_domain` 包内部自己也在用它，会有 DeprecationWarning，可忽略）

```python
ida_funcs.getn_func(i)                  # ⚠️ DeprecationWarning（9.5）
ida_funcs.get_func_ea_by_num(i)         # ✅ 取第 i 个函数的地址
ida_funcs.get_func_entry_info_by_num(i) # ✅ 取入口信息
```

按数量遍历函数一律用 `get_func_qty()` + `get_func_ea_by_num(i)`。

**坑 3：别拿 `/bin/ls` 之类自测**

macOS 上 `/bin/ls` 是 dyld 缓存桩，`open_database` 会返回 `2`、0 函数。**这是假失败**。
测试用 APK 里真实提取的 `.so`。

### 1.4 无 MCP 时的等价脚本用法

```python
import idapro          # 必须第一个 import，且在任何 IDA 模块之前
import ida_auto, ida_funcs, ida_hexrays

r = idapro.open_database("/path/to/libxxx.so", True)   # 0 = 成功
ida_auto.auto_wait()
ida_hexrays.init_hexrays_plugin()

for i in range(ida_funcs.get_func_qty()):
    ea = ida_funcs.get_func_ea_by_num(i)
    print(hex(ea), ida_funcs.get_func_name(ea))

idapro.close_database(False)
```

运行：`python3.11 script.py`

---

## 二、工作流（六步，按序执行）

### Step 1：DEX 侧先定位 JNI 入口（不要一上来就全量逆向 so）

```bash
grep -rn "native " /tmp/jadx_out/sources/ | grep -v "//"

grep -rn "System.loadLibrary\|System.load" /tmp/jadx_out/sources/

ls -la /tmp/apktool_out/lib/arm64-v8a/
```

理由：`.so` 动辄几万个函数，**先拿到「Java 调了哪些 native 方法」这张地图**，
再带着目标进 IDA，比盲目全量逆向快一个数量级。

### Step 2：用 IDA MCP 打开 so

```
open_database("/tmp/apktool_out/lib/arm64-v8a/libxxx.so")
```

若已有 `.i64`（之前分析过）可直接开 `.i64`，省去重复分析。

### Step 3：枚举 JNI 导出，定位真正的攻击面

```python
import ida_entry, ida_name, ida_funcs

n = ida_entry.get_entry_qty()
for i in range(n):
    ea = ida_entry.get_entry_ordinal(i)
    addr = ida_entry.get_entry(ea)
    nm = ida_entry.get_entry_name(ea) or ""
    if nm.startswith("Java_") or nm.startswith("JNI_"):
        print(hex(addr), nm)

for ea, nm in [ (ida_name.get_nlist_ea(i), ida_name.get_nlist_name(i))
                for i in range(ida_name.get_nlist_size()) ]:
    if nm and (nm.startswith("Java_") or nm.startswith("JNI_")):
        print(hex(ea), nm)
```

**静态注册**：函数名形如 `Java_com_example_app_NativeLib_sign` → 直接对应 Java 方法。
**动态注册**：so 里搜不到 `Java_` 前缀 → 必须找 `JNI_OnLoad` 追 `RegisterNatives`：

```python
import ida_name, ida_funcs, ida_xref, ida_bytes

for target in ("JNI_OnLoad", "RegisterNatives"):
    ea = ida_name.get_name_ea(0, target)
    print(f"{target} @ {hex(ea) if ea != 0xFFFFFFFFFFFFFFFF else 'NOT FOUND'}")

rn = ida_name.get_name_ea(0, "RegisterNatives")
if rn != 0xFFFFFFFFFFFFFFFF:
    xb = ida_xref.xrefblk_t()
    ok = xb.first_to(rn, ida_xref.XREF_ALL)
    while ok:
        print("called from:", hex(xb.frm))
        ok = xb.next_to()
```

拿到 `JNINativeMethod` 数组后，`{name, signature, fnPtr}` 三元组把 Java 方法与 native 函数一一对应。

### Step 4：按危险面逐项审计（见第三章清单）

对每个可达的 JNI 函数：
1. 反编译拿伪 C
2. 追参数来源：JNI 参数（`JNIEnv*` / `jobject` / `jstring`）→ 是否来自 Java 侧外部输入
3. 检查 Sink：危险函数、无边界的内存操作、路径拼接
4. 记录证据（函数名 + 地址 + 伪代码片段）

```python
import ida_hexrays
cf = ida_hexrays.decompile(ea)
print(cf)
```

### Step 5：交叉引用回溯可达性（判断"能不能被外部触发"）

**这一步决定漏洞评级**——不可达的 Sink 不是漏洞。

```python
import ida_xref, ida_funcs

def callers_of(ea, depth=2, seen=None):
    """递归取调用者，用于回溯 JNI 入口"""
    seen = seen or set()
    xb = ida_xref.xrefblk_t()
    ok = xb.first_to(ea, ida_xref.XREF_ALL)
    while ok:
        f = ida_funcs.get_func(xb.frm)
        if f and f.start_ea not in seen:
            seen.add(f.start_ea)
            print("  " * (2 - depth), "←", hex(f.start_ea), ida_funcs.get_func_name(f.start_ea))
            if depth > 1:
                callers_of(f.start_ea, depth - 1, seen)
        ok = xb.next_to()

callers_of(suspect_func_ea)
```

### Step 6：收尾

- 有价值的重命名/注释 → `save_database` 落盘
- `close_database` 释放会话
- 分析产物 `.i64` 归档到 `hunts/<目标>/ida/`

---

## 三、Native 漏洞挖掘清单

> 每项都给出：**找什么 → 怎么找（脚本/命令）→ 怎么判定**。
> 判定分级统一遵循：**能证明可达 + 可触发 = 高危；仅可疑 = 中危；纯理论 = 不报**。

### 3.0 先判断"能不能溢出"——看编译期缓解措施

**这一步必须先做**：ASLR/DEP/Canary/FORTIFY 决定了栈溢出到底是不是漏洞。
Android 官方 NDK 默认开启 canary 与 FORTIFY，**现代 App 的"栈溢出"多数不可利用**。

```bash
readelf -hW  libxxx.so     | grep Type        # DYN = PIE
readelf -lW  libxxx.so     | grep -i stack    # GNU_STACK: RW = 无 NX（可执行栈，极罕见）
readelf -sW  libxxx.so     | grep -iE "stack_chk|fortify"   # 有 __stack_chk_fail = 有 canary
readelf -dW  libxxx.so     | grep -iE "bind_now|relro"      # BIND_NOW + GNU_RELRO = Full RELRO
```

判定速查：

| 现象 | 含义 | 对评级的影响 |
| `GNU_STACK` 为 `RWE` | 栈可执行 | 栈溢出可直接劫持执行流 → **严重** |
| 无 `__stack_chk_fail` 符号 | 无栈保护 | 栈溢出可利用性大增 |
| 有 `__stack_chk_fail` | 有 canary | 纯栈溢出通常打不通 → 转看**堆溢出/整数溢出/越界读** |
| `BIND_NOW` 缺失 | 非 Full RELRO | GOT 覆写可行（需配合任意写） |
| 无 `__*_chk` 符号 | 无 FORTIFY | `strcpy`/`sprintf` 等未加固 |

> 系统 App（`/system/priv-app/`）常编译于更宽松的时代，**优先审计这些**。

### 3.1 栈溢出 / 缓冲区溢出

**找什么**：不定长写入固定栈缓冲。

**spot-list（反编译里搜这些调用）**：

```
strcpy  strcat  sprintf  vsprintf  gets
memcpy  memmove  strncpy(dst, src, strlen(src))   ← 长度用错也是溢出
sscanf  scanf  __isoc99_sscanf
