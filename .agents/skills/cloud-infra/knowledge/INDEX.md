# cloud-infra 知识块索引（脚本生成，勿手改）

> 由 `python3 tools/gen_index.py` 生成。禁通读，按主题或关键词定位。
> 共 21 块，其中子目录 0 块。

| 文件 | 主题 | 摘要 | 大小 |
|---|---|---|---|
| `cloud-01-多云资产与攻击面概览.md` | 多云资产与攻击面概览（六云对比） | 1. 有域名/URL：抓响应头与错误页定云定服务（S3 XML 错误… | 7.5KB |
| `cloud-02-AWS攻击面与IAM提权.md` | AWS 攻击面与 IAM 提权（进阶） | 来源异常"顺手"时先怀疑蜜罐：aws sts get-access-… | 8.8KB |
| `cloud-03-Azure与GCP.md` | Azure 与 GCP：身份层攻击与混合穿越（进阶） | 条件访问绕过五条：device code、Legacy Authen… | 8.9KB |
| `cloud-04-国内云.md` | 国内云：OSS / COS / OBS 与元数据差异（进阶） | 另外 DescribeInstanceAttribute（阿里）/ … | 8.8KB |
| `cloud-05-云凭据-IAM-元数据.md` | 云凭据 / IAM / 元数据利用链（进阶） | 持久化按隐蔽性排序：角色信任策略后门（改 AssumeRolePol… | 8.2KB |
| `cloud-06-K8s攻击面-逃逸与集群.md` | K8s 攻击面：容器逃逸判定与集群级扩散 | 先把位置分清，三条线互不排斥：容器内执行权、可达 Kubelet/A… | 8.7KB |
| `cloud-07-K8s攻击面-组件-网络-存储.md` | K8s 攻击面：组件、网络与存储 | 集群内横向的四条独立路线：DNS 服务发现（找到有什么）、sidec… | 7.0KB |
| `cloud-08-容器运行时与镜像.md` | 容器运行时与镜像：Docker、Registry、服务网格 | 先分清视角，证据标准不同：容器内执行权 / 宿主机上的 docker… | 8.5KB |
| `cloud-09-对象存储与Serverless.md` | 对象存储与 Serverless：进阶判定 | 匿名判定（三家并列，S3 用 --no-sign-request 即… | 7.4KB |
| `cloud-10-CICD与供应链与IaC.md` | CI/CD、供应链与 IaC | 致命误用：pullrequesttarget 里写了 ref: ${… | 7.9KB |
| `cloud-infra-supply-chain-01-一、运维-管理类场景表-全景.md` | 运维/管理类场景表（全景） | — | 950B |
| `cloud-infra-supply-chain-02-二、第三方集成类场景表-全景.md` | 第三方集成类场景表（全景） | — | 933B |
| `cloud-infra-supply-chain-03-三、云环境专项-14-4.md` | 云环境专项（14.4） | 1. 取角色名：请求 .../security-credential… | 2.4KB |
| `cloud-infra-supply-chain-04-四、信息泄露专项-K类.md` | 信息泄露专项（K类） | — | 402B |
| `cloud-infra-supply-chain-05-五、供应链安全-L类.md` | 供应链安全（L类） | — | 808B |
| `cloud-infra-supply-chain-06-六、新兴技术类-延伸.md` | 新兴技术类（延伸） | — | 573B |
| `cloud-infra-supply-chain-07-七、验证要点.md` | 验证要点 | — | 568B |
| `dependency-confusion-test.md` | dependency-confusion-test（几乎不交 | — | 344B |
| `info-leak-test.md` | 信息泄露测试手册 | print(f\"{r['status']} {r['url']} … | 10.2KB |
| `中间件与产品CVE实战.md` | 中间件与产品 CVE 实战 | — | 2.3KB |
| `对象存储与云元数据实战.md` | 对象存储与云元数据实战 | 1. GET / 首页常写 bucket 规则；有公开桶时 GET … | 3.1KB |
