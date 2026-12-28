# 04. Technical Specification｜首版技术规格

**开发讨论稿 · 以候选 A 为例。** [03 案例提案](03-cases.md)定义用户问题和示范回答。这里约定开发 A 如何交付数据、开发 B 如何使用数据、产品组如何验收。若改选 B，补充厂址和工序。若改选 C，补充订单 ID、数量、单位和选择权状态。

## 1. 输入与交接

**开发题**　如果 Micron 出现严重的生产中断，AWS 的业务可能会受到什么影响？分析截止日为 2024-09-09。输入只提供问题和日期，系统自行识别中间型号。若使用固定题目入口，演示时说明解析范围。

| 文件 | 选段和用途 |
|---|---|
| [D1 · Micron，2024-02-26](https://investors.micron.com/news/press-release/2024/Micron-Commences-Volume-Production-of-Industry-Leading-HBM3E-Solution-to-Accelerate-the-Growth-of-AI-02-26-2024/default.aspx) | 正文第一段，标出量产产品的完整规格及计划应用的 H200。 |
| [D2 · AWS，2024-09-09](https://aws.amazon.com/blogs/machine-learning/amazon-ec2-p5e-instances-are-generally-available/) | 搜索 “general availability”、 “featured in P5 instances” 和 “coming soon”。保留 P5e 上线、P5 与 P5e 的 GPU 对比、P5en 预告三处。 |

P2 固定快照和选段。A 输出实体、段落和关系，校验后导入 Neo4j。B 可先用 AI 按相同结构直接建临时图，联调时改用 A 的图。P1 和 P2 独立核对原文和预期路径。

## 2. 图结构与标注规则

Schema 是团队约定的图结构。这里的 Relationship 指一条能回到原文的关系记录。在 Neo4j 中把它建成节点，方便关联多个证据段落。读图时可以把「主体 → 关系 → 客体」看成一句话。

| 节点 | 建议字段 | 约定 |
|---|---|---|
| Company / Product | entity_id、name、kind | 公司、存储器、GPU 和云实例各有稳定 ID。用 kind 区分类别。 |
| Relationship | relationship_id、type、status、effective_on | 状态取已披露正在使用、计划采用、已量产、正式推出、预告等。原文未说明生效日时留空。 |
| Passage | passage_id、locator、text | 保存原文和位置，保留将来时、否定词及型号。 |
| Document | document_id、publisher、published_on、url | 记录文件发布日。查询按当天及以前的证据筛选。 |

连接方式为 Relationship 通过 SUBJECT、OBJECT 指向主体和客体，通过 SUPPORTED_BY 指向 Passage，Passage 再通过 IN_DOCUMENT 指向 Document。相同事实有多处依据时保留每个引用。按截止日期逐个过滤引用。状态变化时保留早期记录。

**Alias 表（同一实体的不同名称或缩写）** 由 P2 维护。例如 “Amazon Web Services” 和 “AWS” 映射到同一实体。P5、P5e、P5en 各有独立 ID。H100 和 H200 同样分开。

```mermaid
flowchart LR
    R[Relationship · USES] -->|SUBJECT| S[Product · EC2 P5e]
    R -->|OBJECT| O[Product · NVIDIA H200]
    R -->|SUPPORTED_BY| P[Passage · 配置段]
    P -->|IN_DOCUMENT| D[Document · AWS 公告]
```

## 3. 第一批关系与数据格式

| ID | 主体 | 关系类型 | 客体 | 原文支持的状态 | 来源 |
|---|---|---|---|---|---|
| R1 | Micron | PRODUCES | 24GB 8H HBM3E | 已量产 | D1 首段 |
| R2 | 24GB 8H HBM3E | COMPONENT_OF | H200 | 计划采用 | D1 首段 |
| R3 | EC2 P5e | USES | H200 | 已使用 | D2 配置段 |
| R4 | EC2 P5 | USES | H100 | 已使用 | D2 对比段 |
| R5 | EC2 P5en | USES | H200 | 计划采用 | D2 预告段 |
| R6 | AWS | OFFERS | EC2 P5e | 正式推出 | D2 上线段 |
| R7 | AWS | OFFERS | EC2 P5en | 预告 | D2 预告段 |

P2 对照原文补上 passage_id 和原文位置，P1 复核。第一条交接样例如下，位置编号由团队在固定快照后统一。

```json
{
  "relationship_id": "R2",
  "subject_id": "micron-hbm3e-24gb-8h",
  "type": "COMPONENT_OF",
  "object_id": "nvidia-h200",
  "status": "planned",
  "effective_on": null,
  "evidence_passage_ids": ["D1-p1"]
}
```

状态代码 planned、in_use、in_production、generally_available、announced 分别表示计划采用、已使用、已量产、正式推出和预告。D1-p1 对应 D1 首段。A 和 B 共用实体与段落 ID 清单。

按稳定 ID 导入，检查两个实体及至少一条来源都存在。相同输入重复导入，记录数应保持一致。新增佐证关联原记录。状态变化时另建记录，冲突交 P2 复核。

## 4. 检索与回答

1. 匹配问题中的公司。按截止日逐条过滤证据，包含当日。保留至少有一条合格证据的关系。发布日期与生效日分开，未知生效日留空。
2. 从 Micron 沿 PRODUCES、COMPONENT_OF 查候选 GPU，反向寻找使用该 GPU 的实例，再检查 AWS 的 OFFERS 状态。产品名从结果取得。
3. 若路径包含 planned，保留条件语气。分别讨论已上线服务扩容和预告产品上线。缺少关键关系时说明证据缺口。
4. 输出简短判断、路径、逐跳引用（文件、日期、段落位置、链接）、成立条件和未知信息。保留实际检索到的关系 ID 供复盘。

## 5. 联调与验收

同一套导入程序分别将人工标签和自动抽取结果载入空库，B 运行相同查询。AI 临时图只用于开发。

| 用来定位哪类错误 | 使用的数据 | 先检查什么 |
|---|---|---|
| B 的检索与问答 | 人工标注图 | 先核对入库记录。缺路径时查实体、方向和日期，路径正确时查回答与引用。 |
| A 的抽取与建图 | 自动抽取图 | 和人工图逐条比较。核对入库前后记录，区分漏抽、错配和写入丢失。 |

| 检查 | 预期表现 |
|---|---|
| 开发题 | 通过 R1、R2 连接 H200，说明 P5e 扩容和 P5en 上线的条件性风险。 |
| 所有服务都同样受影响吗？ | R4 显示 P5 使用 H100，当前路径不足以覆盖它。 |
| 能估算 Amazon 的损失吗？ | 指出缺少供应份额、库存、持续时间及成本信息。 |
| 截止日调到 9 月 8 日 | D2 尚不可用，回答中不得使用其信息。 |
| 在测试副本移除 R2 和对应依据 | 指出缺少存储器到 GPU 的关联。 |

P2 每题记录版本、数据来源、输入与截止日、预期和实际路径、引用、结论、错误归属及通过情况。报告通过题数和具体错误。独立评估另留新文件与未公开答案。

[01 项目计划](01-plan.md) · [02 产品思路](02-product.md) · [03 案例提案](03-cases.md)
