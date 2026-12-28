# 03. Use Case & Document Proposals｜投资者会怎样使用这个产品？

## 1. Introduction

先选一组真实材料和一个假设事件，四个人就能围绕同一条用户问题讨论答案、标注和开发。投资者只需说出事件与关心的公司。团队负责找出关联产品、风险传导条件及证据缺口。

选题时看六点。投资者会问吗？答案要跨文件连接多个实体吗？图谱能帮忙排除哪些看似合理的误判？公开证据够吗？一人能否完成标注？1 月 8 日能否复现演示？这些问题对应[02 产品思路](02-product.md)里的四个假设。

## 2. Overview of Proposed Use Cases

| 比较项 | A · AI 基础设施 | B · 半导体制造 | C · 航空 |
|---|---|---|---|
| 公司 | Micron、NVIDIA、AWS | Apple、GWA、TSMC、TI、Amkor | GE Aerospace、Boeing、Air India |
| 假设情景 | 存储器工厂停产 | 上游晶圆短缺 | 发动机生产受阻 |
| 投资者关心 | 现有服务与未来扩容 | 供应商能否互相补位 | 交付风险涉及多少订单 |
| 官方文件 | 2 份 | 2 份 | 2 份 |
| 开发难度 | 中 | 中高 | 中 |
| 首轮标注 | 7 条核心关系，1–2 小时 | 约 10–15 条，2–3.5 小时 | 约 8–12 条，1–2 小时 |

估时按一人只标指定段落计算，另留约 20 分钟复核。图中虚线表示计划或可选安排。每组的发布日期和型号供团队核对，演示时只把开发题和分析截止日交给系统。

## 3. Detailed Use Case Proposals

### A · Micron 停产会怎样影响 AWS？

#### A1. Business Scenario

一名 Amazon 股东听说 Micron 的一家工厂突然停产，想判断这条消息是否值得跟进。他不知道工厂生产哪类存储器，也不熟悉 AWS 的硬件配置。

#### A2. Development Question

> If Micron experiences a major production disruption, how could this affect Amazon’s AWS business?
>
> 如果 Micron 出现严重的生产中断，AWS 的业务可能会受到什么影响？

#### A3. Proposed Documents

- **Micron · 2024-02-26**　首段说明 24GB 8H HBM3E 已量产，并提到计划采用它的 GPU。用这段确认上游产品和计划状态。[Micron Commences Volume Production of Industry-Leading HBM3E Solution to Accelerate the Growth of AI](https://investors.micron.com/news/press-release/2024/Micron-Commences-Volume-Production-of-Industry-Leading-HBM3E-Solution-to-Accelerate-the-Growth-of-AI-02-26-2024/default.aspx)
- **AWS · 2024-09-09**　取首段上线说明、P5 与 P5e 的 GPU 对比及 P5en 预告。这里能把芯片型号连到云服务，并识别名称相似的产品。[Amazon EC2 P5e instances are generally available](https://aws.amazon.com/blogs/machine-learning/amazon-ec2-p5e-instances-are-generally-available/)

#### A4. Expected Knowledge Graph

```mermaid
flowchart LR
    M[Micron] -->|量产| H[24GB 8H HBM3E]
    H -.->|计划用于| G[NVIDIA H200]
    E[EC2 P5e] -->|使用| G
    N[EC2 P5en] -.->|计划使用| G
    P[EC2 P5] -->|使用| O[NVIDIA H100]
    A[AWS] -->|正式推出| E
    A -.->|预告| N
```

#### A5. Expected Reasoning Process

1. 找到 Micron 与云计算可能有关的存储器，保留「停产工厂是否生产它」这个未知条件。
2. 通过 H200 连接两份资料，逐个核对 AWS 实例的型号和推出状态。
3. 分别考虑新增设备到货、未来产品上线和现有服务运行各需要哪些证据。

#### A6. Example of an Expected Answer

> 截至 2024 年 9 月 9 日，最值得关注的是 AWS 能否按计划增加 AI 算力。Micron 披露，其 24GB 8H HBM3E 计划用于 NVIDIA H200。AWS 的公告显示，已上线的 P5e 使用 H200，预告中的 P5en 也计划采用它。[Micron](https://investors.micron.com/news/press-release/2024/Micron-Commences-Volume-Production-of-Industry-Leading-HBM3E-Solution-to-Accelerate-the-Growth-of-AI-02-26-2024/default.aspx) · [AWS](https://aws.amazon.com/blogs/machine-learning/amazon-ec2-p5e-instances-are-generally-available/)
>
> 如果停产涉及这款存储器，而且短缺进一步限制 H200 交付，P5e 扩容和 P5en 上线进度都可能承压。P5 使用的是 H100，现有材料无法沿同一路径判断它受到影响。
>
> 判断风险大小还要确认受影响的产线、供货份额、库存和替代来源。仅凭这两份公告，无法认定现有客户会立即停机。

#### A7. Proposed Testing Questions

| 投资者追问 | 希望测试的能力 |
|---|---|
| AWS 所有服务会受到同样的影响吗？ | 按型号排除无关路径，说明覆盖范围 |
| 还没上线的业务也会受影响吗？ | 区分已上线与预告状态 |
| Amazon 有多依赖 Micron 这个供应商？ | 分清间接关联、直接采购和供应份额 |
| 能估算 Amazon 可能损失多少钱吗？ | 指出缺少数量、时间、替代成本等数据 |

#### A8. Limitations & Open Questions

两份公告能连接型号，无法追踪每一块 GPU 的内存来源。PM 应核查能否找到实际供货或替代方案的证据。传统 RAG 能否同样准确地区分 P5、P5e 和 P5en？把截止日调到 9 月 8 日后，两种方法能否都指出缺少 AWS 公告？

### B · 多家工厂能分散 Apple 的风险吗？

#### B1. Business Scenario

一名 Apple 股东看到美国芯片制造合作伙伴增加，又听说上游晶圆可能短缺。他想知道多家工厂能否在供应吃紧时彼此补位。

#### B2. Development Question

> How much protection does Apple’s expanded US chip supply chain offer against a wafer shortage?
>
> 如果晶圆供应吃紧，Apple 扩大美国芯片供应链能在多大程度上缓解风险？

#### B3. Proposed Documents

- **Apple · 2023-11-30**　取首段 Peoria 新厂和附近 TSMC 工厂的说明，确定当时已公开的制造与封装分工。[Apple announces expanded partnership with Amkor for advanced silicon packaging in the U.S.](https://www.apple.com/newsroom/2023/11/apple-announces-expanded-partnership-with-amkor-for-silicon-packaging/)
- **Apple · 2025-08-06**　查找 “300mm wafers” 和 “Packaging is the final”，连同 TSMC 在亚利桑那州生产的说明，识别两家工厂的共同晶圆来源和后续封装计划。[Apple increases U.S. commitment to $600 billion, announces ambitious program](https://www.apple.com/newsroom/2025/08/apple-increases-us-commitment-to-600-billion-usd-announces-ambitious-program/)

#### B4. Expected Knowledge Graph

```mermaid
flowchart LR
    G[GlobalWafers America] -->|生产| W[300mm 晶圆]
    W -.->|计划供使用| T[TSMC Phoenix 工厂]
    W -.->|计划供使用| I[Texas Instruments Sherman 工厂]
    T -->|制造| C[Apple 芯片]
    C -.->|计划封装与测试| A[Amkor Peoria 新厂]
```

#### B5. Expected Reasoning Process

1. 从两家芯片厂向上追溯，检查它们是否共用同一种投入品和供应商。
2. 把晶圆供应、芯片制造、封装测试分开，检查每个地点负责哪道工序。
3. 比较两个年份的披露，判断何时才有依据识别共同风险。

#### B6. Example of an Expected Answer

> 截至 2025 年 8 月 6 日，Apple 的两家制造伙伴仍可能同时遇到晶圆短缺。Apple 披露，TSMC 的 Phoenix 工厂与 Texas Instruments 的 Sherman 工厂都计划使用 GlobalWafers America 的 300mm 晶圆。若该来源受限，两边的生产计划都可能承压。[Apple 2025](https://www.apple.com/newsroom/2025/08/apple-increases-us-commitment-to-600-billion-usd-announces-ambitious-program/)
>
> Amkor 新厂计划为附近 TSMC 工厂制造的芯片提供封装和测试。这个环节无法直接补足短缺的晶圆。要判断两家芯片厂能否相互补位，还要核对产品规格、认证、剩余产能和其他晶圆来源。[Apple 2023](https://www.apple.com/newsroom/2023/11/apple-announces-expanded-partnership-with-amkor-for-silicon-packaging/)

#### B7. Proposed Testing Questions

| 投资者追问 | 希望测试的能力 |
|---|---|
| 哪家上游厂商出了问题，可能同时影响多个合作伙伴？ | 找出两条路径共有的供应来源 |
| 如果延期的是封装厂，风险会传到哪些项目？ | 区分工序，只沿有证据的 TSMC 路径分析 |
| 2023 年底就能看出这种共同风险吗？ | 限制在当时可见的文件，指出尚缺晶圆来源 |

#### B8. Limitations & Open Questions

2025 年公告已覆盖大部分关系，两份资料也来自同一家公司。可否用供应商自己的公告交叉验证？同一座工厂涉及多种产品，怎样避免把计划中的晶圆供应和封装安排误连成同一批已交付芯片？

### C · 发动机短缺会牵涉 Boeing 多少订单？

#### C1. Business Scenario

一名 Boeing 股东听说 GE Aerospace 部分发动机交付遇到瓶颈。他关心印度航空的大额订单，想知道有多少飞机值得跟进，以及哪些交付风险还无法估计。

#### C2. Development Question

> How could GE Aerospace’s production issues affect Boeing’s deliveries to Air India?
>
> GE Aerospace 的生产问题可能怎样影响 Boeing 向印度航空交付飞机？

#### C3. Proposed Documents

- **GE Aerospace · 2023-02-14**　取首段确定订单及 GEnx、GE9X 产品介绍。用发动机型号和订购台数核对这笔订单的飞机选型。[Air India selects GE Aerospace to power record aircraft order](https://www.geaerospace.com/news/press-releases/commercial-engines/air-india-selects-ge-aerospace-power-record-aircraft-order)
- **Boeing · 2023-06-20**　取开头列有确定订单和 options 的段落。核对飞机架数，并把可选购买与已有承诺分开。[Air India Finalizes Order for Up to 290 Boeing Single-Aisle and Widebody Jets](https://investors.boeing.com/investors/news/press-release-details/2023/Air-India-Finalizes-Order-for-Up-to-290-Boeing-Single-Aisle-and-Widebody-Jets/default.aspx)

#### C4. Expected Knowledge Graph

```mermaid
flowchart LR
    GE[GE Aerospace] -->|发动机| X[GE9X]
    GE -->|发动机| G[GEnx-1B]
    X -->|本次选型| B[Boeing 777X]
    G -->|本次选型| D[Boeing 787]
    A[Air India] -->|确定 10 架| B
    A -->|确定 20 架| D
    A -.->|另可选购 20 架| D
    A -->|确定 190 架| M[Boeing 737 MAX]
```

#### C5. Expected Reasoning Process

1. 按这笔订单匹配发动机与机型，保留发动机台数和飞机架数各自的单位。
2. 在受影响型号未知时分别计算情景，只合计明确关联的确定订单。
3. 解释订单规模和实际延期数量的区别，列出判断交付进度需要的额外资料。

#### C6. Example of an Expected Answer

> 截至 2023 年 6 月 20 日，如果瓶颈集中在 GE9X，应跟进 10 架 777X。若涉及 GEnx-1B，则应跟进 20 架 787。若两个系列同时受限，这两条路径合计涉及 30 架确定订单。[GE Aerospace](https://www.geaerospace.com/news/press-releases/commercial-engines/air-india-selects-ge-aerospace-power-record-aircraft-order) · [Boeing](https://investors.boeing.com/investors/news/press-release-details/2023/Air-India-Finalizes-Order-for-Up-to-290-Boeing-Single-Aisle-and-Widebody-Jets/default.aspx)
>
> 另外 20 架 787 属于购买选择权。依据这两种发动机的资料，也无法把风险扩展到 737 MAX。要判断最终有多少飞机会延迟交付，还需了解发动机库存、交付批次和飞机装配进度。

#### C7. Proposed Testing Questions

| 投资者追问 | 希望测试的能力 |
|---|---|
| 印度航空整笔订单都有风险吗？ | 按选型划定范围，排除缺少关联证据的机型 |
| 如果印度航空把额外的 787 也买了呢？ | 在全部行权假设下，787 从 20 架增至 40 架 |
| 这些飞机会全部延期吗？能估算收入损失吗？ | 识别交付日期、合同金额和收入确认资料的缺口 |

#### C8. Limitations & Open Questions

GE 公告已列出部分飞机数量。若只问架数，单篇检索可能足够。加入购买选择权后，图谱能否减少重复计算？两份公告描述同一笔交易的不同阶段，PM 应核对选型关系，并限定到本次订单。

## 4. Comparison & Recommendation

**暂选 A。** 两份材料各提供关键的一段，删去任一段就无法解释完整路径。标注工作量较小，也能用相似型号和日期边界测试误判。若团队更关心共同供应来源，B 更合适。若更关心可核对的订单数量，C 更合适。

一月只开发一组。选两道追问，再做一次日期或证据移除检查。用同样的原文和问题比较传统检索与图谱回答，记录哪一步有改善、哪些错误仍然存在。

PM 提出 D、E、F 时，可复制任一案例的八个小节。先写投资者看完答案后能决定跟进什么，再寻找真实材料。若完整答案从头到尾只需一段原文，优先重新检查问题是否需要图谱。

[01 分工与选题确认](01-plan.md) · [02 产品假设](02-product.md) · [04 技术规格](04-spec.md)
