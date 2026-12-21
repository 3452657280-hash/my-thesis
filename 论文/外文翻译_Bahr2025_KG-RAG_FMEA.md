<!-- 外文资料翻译 v0.2（2026-11-20 通读审校定稿）。学校要求 ≥1200 字并附原文；本稿译出摘要、第1节、第3节（约 4100 字），补齐原文引用、图1～图3与数学符号对照。原文许可 CC BY 4.0，可翻译并注明出处。 -->

# 外文资料翻译

**原文出处**：BAHR L, WEHNER C, WEWERKA J, et al. Knowledge graph enhanced retrieval-augmented generation for failure mode and effects analysis[J]. Journal of Industrial Information Integration, 2025, 45: 100807. DOI:10.1016/j.jii.2025.100807.（原文节选与译文均依据预印本arXiv:2406.18114v3；期刊正式版采用CC BY 4.0许可协议）

**翻译范围**：摘要；第1节 引言；第3节 面向FMEA的问答（3.1–3.3）。

---

## 译文

# 知识图谱增强的检索增强生成在失效模式与影响分析中的应用

**作者**：Lukas Bahr, Christoph Wehner, Judith Wewerka, José Bittencourt, Ute Schmid, Rüdiger Daub

**单位**：慕尼黑工业大学工程与设计学院；班贝格大学认知系统组；宝马集团电池生产数字化部门；慕尼黑工业大学机床与工业管理研究所；弗劳恩霍夫铸造、复合材料与加工技术研究所（IGCV）。以上单位均位于德国。

### 摘要

失效模式与影响分析（FMEA）是降低潜在失效风险的重要工具，在新产品的产能爬坡阶段尤其如此。然而，FMEA工具通常采用表格结构，其推理能力有限，往往制约了FMEA的有效性。与此同时，大语言模型（LLM）为高级自然语言处理任务带来了新的前景，但在需要事实性知识的任务中仍面临挑战，检索增强生成（RAG）方法正是为弥补这一空白而提出的。RAG从非参数化数据存储中检索信息，并利用语言模型生成响应。在此基础上，本文提出用知识图谱（KG）来增强非参数化数据存储。通过将知识图谱集成到RAG框架中，我们旨在面向FMEA数据同时发挥分析型问答和语义型问答能力。本文的贡献包括：提出FMEA数据的集合论标准化表示及其图谱模式（schema）、从FMEA知识图谱生成向量嵌入的算法，以及知识图谱增强的RAG框架。我们通过一项用户体验设计研究验证了该方法，并评测了上下文检索的精确率与召回率表现。

**关键词**：FMEA；风险评估；知识图谱；检索增强生成；大语言模型

### 1 引言

新产品在全球范围内近乎同步的投产，给纵向和横向价值链上的多个跨学科团队带来了挑战。在投产阶段，质量保证团队尤为关注受控程度较差的工艺过程（Colledani et al., 2018）。此外，工艺过程往往十分复杂，因果关系难以识别，例如全球生产网络中存在着各类运营、协调或沟通壁垒（Possner et al., 2024; Wehner et al., 2023）。因此，必须采用以用户为中心的方法，将在试生产阶段获得的、与生产系统爬坡及运行期间潜在问题相关的经验，传递给全球生产网络中的量产工厂（Eirich et al., 2023）。

失效模式与影响分析（FMEA）是在爬坡阶段规避潜在失效的工具之一。FMEA是一种风险分析工具，侧重于系统地识别失效并预防缺陷，例如工艺链或产品设计中的缺陷（ISO/IEC, 2019; IEC, 2018）。复杂产品通常涉及众多利益相关方，导致各方采用的FMEA方法不同且缺乏一致性，使得不同开发部门之间难以围绕FMEA分析开展推理（Ozarin, 2013）。此外，由于各参与方维护的数据条目不一致，FMEA文档很快会变得错综复杂，导致文档的完整性与一致性不明确、难以评估（Carlson, 2012）。最后，FMEA结果通常以表格形式组织，缺乏推理能力，例如难以归纳错误模式的共性、进行汇总，或为预防错误提供分析性指导。

大语言模型（LLM）的最新进展使得在自定义数据集上进行微调成为可能，可用于信息检索以及与FMEA中的事实进行交互。大语言模型通常在海量文本上训练，在语言理解、问答等任务中展现出巨大潜力（Brown et al., 2020），但在需要事实性知识时往往容易出错（Pan et al., 2024）。如何针对需要事实性知识的任务设计大语言模型，仍是一个开放的研究问题。在Shuster et al.（2021）的研究中，作者表明在要求事实精确性的问答（QA）任务上，检索增强生成（RAG）优于单纯的语言模型。RAG架构将信息保存在非参数化存储中，并利用语言模型生成答案。非参数化存储是一种灵活、无固定模式的数据库方案，用于存储和检索数据。

然而，由于数值所附带的符号含义会丢失，现有RAG方法难以提取分析型数据，这限制了从FMEA的数值信息中推导结论。例如，“工序X中风险优先数最高的失效原因是什么？”这一问题便无法从非参数化数据存储中正确推断出来。一种可行的解决方案是将非参数化存储中的数据嵌入知识图谱（KG）中。知识图谱通过将数据表示为有向带标签多重图中的节点和关系来存储符号化事实（Hogan et al., 2021）。知识图谱的符号结构为数据赋予了上下文，使可解释的推理器能够从数据中推导出新的见解（Schramm et al., 2023）。搜索引擎（Google、Bing等）和问答服务（Apple Siri、Amazon Alexa等）等知名工具均已认识到语义技术的优势（Noy et al., 2019; Nigam et al., 2020）。

本文的贡献在于将知识图谱集成到RAG框架中，实现对FMEA数据兼具用户友好性与分析能力的问答（图1）。本文对FMEA进行了集合论意义上的标准化形式描述，使得任何FMEA均可映射到知识图谱中，而不受其创建或存储工具的限制。为将这一集合论标准化表示转换为知识图谱，本文面向通用FMEA提出了一套图谱模式。随后，本文提出一种遍历FMEA知识图谱以生成向量嵌入的算法。最后，本文展示了如何将非参数化数据存储集成到知识图谱中，构建知识图谱增强的RAG（KG-RAG）框架。KG-RAG框架既能检索人类可理解的信息，又能借助知识图谱的图查询提供分析能力。一项用户体验设计研究考察了该方法的有效性，我们还进一步评测了上下文召回率与精确率。

![图1 FMEA问答机器人界面截图（界面保持简洁，点击Context可展开从FMEA知识图谱中检索到的信息）](../_build/_bahr_figs/bahr_fig1.png)

### 3 面向FMEA的问答

本文提出知识图谱增强的RAG框架，用于对FMEA数据进行分析型和语义型问答。与微调大语言模型不同，KG-RAG框架允许在不重新训练的情况下动态更新数据，并支持基本的数值分析，例如找出风险优先数最高的失效模式。在3.1节中，我们用集合论形式化地描述FMEA，使其能够转换为3.2节所述的FMEA知识图谱。我们还给出了从FMEA知识图谱计算向量嵌入的算法。在3.3节中，我们介绍KG-RAG框架，它通过向量检索获取FMEA上下文，并以知识图谱的图查询加以增强，为用户的查询提供定制化的结果。

#### 3.1 FMEA的集合论形式化

在制造系统语境下，任何FMEA均可用集合论框架加以形式化定义。一个FMEA由集合 $F$ 组成，其中每个元素代表一种不同的失效模式（Automotive Quality and Process Improvement Committee, 2021）。失效模式是指工艺、产品或系统可能无法实现其预定功能的具体方式。形式上，设 $F = \{f_1, f_2, \dots, f_n\}$ 为所有已识别失效模式的集合，每一失效模式 $f \in F$ 均与以下要素相关联（Automotive Quality and Process Improvement Committee, 2021）：

- 失效影响 $E(f)$：该失效模式对系统造成的影响或后果；
- 失效原因 $C(f)$：导致该失效模式的根本原因或理由；
- 失效措施 $M(C(f))$：用于评估该失效模式的措施。

此外，存在映射 $A: F(f) \to P$，将失效模式 $F(f)$ 映射到其在制造产线中出现的位置，其中 $P$ 表示制造过程中的发生位置，例如工序或工位。

FMEA还引入其他映射，以等级集合 $R = \{1, \dots, 5\}$ 评价严重度、发生频度（发生概率）与探测度（探测概率），等级越高表示该失效模式的关键程度越高（Stamatis, 2003）。风险优先数（RPN）给出失效模式的总体风险水平评级。我们遵循如下映射定义：

- 严重度 $S$：映射 $S: E(f) \to R$，输入失效影响 $E(f)$，返回严重度等级；
- 发生概率 $O$：映射 $O: C(f) \to R$，输入失效原因 $C(f)$，返回该事件的发生概率等级；
- 探测概率 $D$：映射 $D: M(C(f)) \to R$，输入失效措施 $M(C(f))$，返回探测概率等级；
- 风险优先数 $\mathrm{RPN}$：映射 $\mathrm{RPN}: (S, O, D) \to U$，输入 $S$、$O$ 和 $D$，返回总体风险等级 $U = S \cdot O \cdot D$（IEC, 2018, 2006）。

以这种方式定义FMEA的核心要素与映射，可将任何具体的FMEA纳入统一的集合论形式化框架之中。该方法保证了一致性，便于跨不同FMEA开展系统化分析；同时，它也使任意FMEA能够转换为知识图谱，以支持图查询与向量检索。

#### 3.2 在知识图谱中建模FMEA数据

我们提出一个两步流程，用于在知识图谱中存储和嵌入FMEA数据。FMEA数据通常以表格格式存放在数据库中。第一步，将表格数据结构映射到前文提出的集合论FMEA形式化表示上；这一标准化集合有助于将FMEA数据转换为按既定图谱模式组织的知识图谱结构。第二步，对FMEA数据进行聚合与向量嵌入，并将嵌入挂载到知识图谱上，使图结构能够支持向量检索。

**将FMEA数据转换为知识图谱。**设知识图谱 $\mathcal{G}$ 为有向图，定义为

$$\mathcal{G} = (N, R, T) \tag{1}$$

其中 $n \in N$ 为节点集合，$r \in R$ 为图中的关系（Schneider, 1973; Hogan et al., 2021）。集合 $T$ 由形如 $T = (n_h, r, n_t)$ 的事实（三元组）组成，其中 $n_h$ 为头节点，$r$ 为关系，$n_t$ 为尾节点（Hogan et al., 2021）。

带有字面量 $l \in L$ 的知识图谱为图增加了描述性特征。这些字面量提供关于节点及其关系的附加信息，使 $\mathcal{G}$ 成为带字面量的知识图谱。在此语境下，节点表示为元组 $n = (s_n, l_1, \dots, l_k)$，其中 $s_n$ 表示节点的符号（如名称），$l_1, \dots, l_k$ 为提供描述信息的字面量（Hogan et al., 2021）。字面量可以是描述性字符串、数值或关于该节点的其他信息。类似地，关系表示为 $r = (s_r, l_1, \dots, l_m)$，其中 $s_r$ 为标识关系 $r$ 的符号，变量 $k$ 和 $m$ 分别表示节点和关系所关联的字面量个数。

知识图谱可通过图谱模式（schema）加以组织，图谱模式提供特定于领域的一组类与规则，包括建立类的层次结构以及定义关系类型，如关系的起点类别与终点类别（Hogan et al., 2021）。为形式化FMEA图谱模式，我们将FMEA的集合论表示映射到图谱模式中对应的节点符号 $s_n$ 和关系符号 $s_r$ 上。对于 $f \in F$，每一失效模式对应FMEA知识图谱中的一个子图。我们将节点 $F(f)$ 定义为 `FailureMode`（失效模式），$E(f)$ 定义为 `FailureEffect`（失效影响），$C(f)$ 定义为 `FailureCause`（失效原因），$M(C(f))$ 定义为 `FailureMeasure`（失效措施），$P$ 定义为 `ProcessStep`（工序）。该图谱模式通过关系 `isDueToFailureCause` 建立 $F(f)$ 与 $C(f)$ 之间的层次连接，通过 `isImprovedByFailureMeasure` 连接 $C(f)$ 与 $M(C(f))$，通过 `resultsInFailureEffect` 连接 $F(f)$ 与 $E(f)$；映射 $A: F(f) \to P$ 对应关系 `occursAtProcessStep`，将失效模式关联至对应工序（原文作“failure effect”，与映射 $A$ 的定义及图2不符，现按失效模式译出——译者注）；其余映射如 $\mathrm{RPN}$、$S$、$O$ 和 $D$ 则作为数值字面量挂载在知识图谱模式中各自对应的节点上。图2展示了完整FMEA图谱模式的可视化结构。

![图2 本文提出的FMEA知识图谱模式概览（含符号、字面量与关系；节点 n₁–n₅ 表示一个失效模式子图，并展示如何在树状图结构上执行深度优先搜索）](../_build/_bahr_figs/bahr_fig2.png)

将FMEA建模为知识图谱后，即可使用推理、聚类、路径搜索等图算法，并借助图查询语言便捷地检索复杂的联合信息（Hogan et al., 2021）。尽管知识图谱领域已有较成熟的推理方法（例如基于规则或基于分布式表示的推理方法），但这些方法难以随知识图谱规模扩展，或难以检索更深层的组合信息（Chen et al., 2020）；表述不够规范的查询尤其会给上述推理方法带来困难。为解决这一问题，我们提出将FMEA数据的信息块嵌入为向量表示，从而支持基于向量的检索推理。

**生成FMEA知识图谱的向量嵌入。**为保证向量检索能提取出有意义的信息，向量嵌入必须能够表征整个FMEA知识图谱。为此，我们从知识图谱中构建能够刻画FMEA底层结构的信息块。例如，“X对Y有什么后果？”这类询问并不明确，其含义高度依赖上下文X和Y，上下文稍有变化，结果便可能不同。因此，必须采用一种能够涵盖FMEA数据中全部潜在关联信息的高效方法。为此，我们提出利用FMEA知识图谱的树状结构（参见图2）对其进行遍历，将层次结构转换为序列结构。对每个 `FailureMode` 节点执行深度优先搜索（DFS）以获取其连通节点，接着将从根节点出发遍历到的各节点属性汇编为单一字符串表示。针对生成的文本块，调用任意词向量编码器计算向量嵌入，完整步骤见算法1。随后创建一个标签为 `VectorEmbedding` 的新节点，以字面量形式索引并存储该向量嵌入，并将其链接至对应的 `FailureMode` 节点。

> **算法1**　从FMEA知识图谱 $\mathcal{G}$ 获取向量嵌入
> 1: **过程** `GETVECTOREMBEDDINGS`($\mathcal{G}$)
> 2: 　`vectorEmbeddings`：向量嵌入集合（初始为空集）
> 3: 　**对每个** `node` $\in$ `FailureMode` **执行**：
> 4: 　　`connectedNodes` $\leftarrow$ `DFS`(`node`)
> 5: 　　`chunk`：保存 `connectedNodes` 属性的字符串（初始为空串）
> 6: 　　**对每个** `properties` $\in$ `connectedNodes` **执行**：
> 7: 　　　`chunk` $\leftarrow$ `add`(`properties`)
> 8: 　　**结束循环**
> 9: 　　`vectorEmbeddings` $\leftarrow$ `computeVectorEmbedding`(`chunk`)
> 10: 　**结束循环**
> 11: 　**返回** `vectorEmbeddings`
> 12: **结束过程**

#### 3.3 KG-RAG框架

大语言模型凭借在海量数据上的大规模预训练，能够理解语言的细微差别并给出符合上下文的准确输出。我们按如下方式定义大语言模型的运算：大语言模型根据给定的上下文或指令 $c$ 处理文本输入 $x$ 并生成输出；预处理函数 $h_{\mathrm{process}}$ 以 $x$ 和 $c$ 为输入生成组合提示，再送入大语言模型计算推理结果 $\mathrm{LLM}(h_{\mathrm{process}}(x, c))$。

设 $\mathcal{G}$ 表示3.2节提出的FMEA知识图谱。下面介绍用于从 $\mathcal{G}$ 中检索信息的知识图谱增强RAG框架。该框架包含两个信息检索组件：（i）$\mathcal{G}$ 的图查询语言；（ii）向量检索。

知识图谱查询语言能够检索目标对象已知的特定事实信息，或执行基本的统计分析。设 $w$ 表示用户询问，例如“工序X的累计风险优先数是多少？”。大语言模型遵循查询语言语法自动生成具体查询 $q$：模型结合图语义结构与指令所提供的上下文 $c$，使用合适的图查询语言（如SPARQL）生成图查询 $q = \mathrm{LLM}(h_{\mathrm{process}}(w, c))$，随后在 $\mathcal{G}$ 上执行。该过程可表示为 $\mathcal{Q}: q \to \mathcal{R}_{\mathrm{query}}$，其中 $\mathcal{R}_{\mathrm{query}}$ 是从 $\mathcal{G}$ 中检索到的查询结果集合。

对于因语义信息未知而未返回结果的查询（例如用户询问 $w$ 中使用了与图谱不一致的节点标签命名，或图查询自动生成失败），我们提供基于 $\mathcal{G}$ 中向量嵌入的向量检索回退机制。设 $\boldsymbol{v}_w$ 表示询问 $w$ 的向量表示，$\{\boldsymbol{v}_i\}_{i=1}^{\mathcal{I}}$ 为数据库中的向量嵌入集合，$\mathcal{I}$ 为 $\mathcal{G}$ 中嵌入的总数。定义相似度检索函数 $\mathcal{S}: (\boldsymbol{v}_w, \{\boldsymbol{v}_i\}_{i=1}^{\mathcal{I}}) \to \{\boldsymbol{v}_{i_1}, \boldsymbol{v}_{i_2}, \dots, \boldsymbol{v}_{i_k}\}$ 返回与 $\boldsymbol{v}_w$ 最相似的 $k$ 个向量，其检索结果记为 $\mathcal{R}_{\mathrm{vector}}$。底层相似度度量采用余弦函数 $S: (\boldsymbol{v}_w, \boldsymbol{v}_i) \to \cos(\theta) = (\boldsymbol{v}_w \cdot \boldsymbol{v}_i)/(\lVert\boldsymbol{v}_w\rVert \lVert\boldsymbol{v}_i\rVert)$（Camacho-Collados and Pilehvar, 2018），取值范围为 $-1$ 到 $1$，其中 $-1$ 表示两个向量方向完全相反，$1$ 表示两个向量方向相同。

通用KG-RAG框架包含两条流水线：一条根据用户询问 $w$ 从FMEA知识图谱中检索信息，另一条将检索到的信息组织并呈现给用户。图3概括了该框架。首先，将用户询问 $w$ 输入大语言模型（参见图3步骤(1)）；大语言模型综合考虑询问 $w$ 与FMEA图谱模式的图语义结构生成图查询 $q$（参见图3步骤(2)）。若 $\mathcal{Q}(q)$ 返回非空结果，则信息检索完成（参见图3步骤(3)）；若 $\mathcal{Q}(q)$ 未返回任何结果，则触发向量检索 $\mathcal{S}(\boldsymbol{v}_w, \{\boldsymbol{v}_i\}_{i=1}^{\mathcal{I}})$ 召回最相似的 $k$ 个向量（参见图3步骤(4)）。最终，检索阶段所得结果 $\mathcal{R}_{\mathrm{query}}$ 或 $\mathcal{R}_{\mathrm{vector}}$ 被送入大语言模型，结合指令上下文 $c$ 生成回应用户询问的自然语言答案，形式化表示为 $\mathrm{LLM}(h_{\mathrm{process}}(\mathcal{R}, c))$。

![图3 本文提出的KG-RAG框架示意图（通过知识图谱查询语言或向量检索获取信息，并由大语言模型负责生成图查询及组织最终回答）](../_build/_bahr_figs/bahr_fig3.png)

**认知不确定性的处理。**当大语言模型因缺乏相似示例的充足训练数据而面临认知不确定性（epistemic uncertainty）时，容易产生幻觉（Hüllermeier and Waegeman, 2021）。默认情况下，大语言模型无法主动表达自身的不确定性，无论内部置信度高低都会生成看似通顺合理的回答。本文提出的KG-RAG框架通过依赖检索到的外部上下文而非模型内部参数来生成答案，并向用户展示所检索到的上下文，让用户能够自行评估答案的不确定性。其中，基于图查询获得的上下文源自对FMEA事实数据的精确符号操作，可靠性很高；对于向量检索回退分支，KG-RAG方法在展示检索上下文的同时一并给出余弦距离，用以表征候选信息与用户查询在语义空间上的接近程度——距离越大，表明认知不确定性越高。

---

## 原文

# Knowledge graph enhanced retrieval-augmented generation for failure mode and effects analysis

### Abstract

Failure mode and effects analysis (FMEA) is an essential tool for mitigating potential failures, particularly during the ramp-up phases of new products. However, its effectiveness is often limited by the reasoning capabilities of the FMEA tools, which are usually tabular structured. Meanwhile, large language models (LLMs) offer novel prospects for advanced natural language processing tasks. However, LLMs face challenges in tasks that require factual knowledge, a gap that retrieval-augmented generation (RAG) approaches aim to fill. RAG retrieves information from a non-parametric data store and uses a language model to generate responses. Building on this concept, we propose to enhance the non-parametric data store with a knowledge graph (KG). By integrating a KG into the RAG framework, we aim to leverage analytical and semantic question-answering capabilities for FMEA data. This paper contributes by presenting set-theoretic standardization and a schema for FMEA data, an algorithm for creating vector embeddings from the FMEA-KG, and a KG-enhanced RAG framework. Our approach is validated through a user experience design study, and we measure the precision and performance of the context retrieval recall.

**Keywords**: FMEA; Risk assessment; Knowledge graphs; Retrieval-augmented generation; Large language models

### 1 Introduction

A global and close-to-simultaneous start of production for a new product challenges multiple and interdisciplinary teams along the vertical and horizontal value chain. Quality assurance teams are particularly concerned during the start of production with poorly controlled processes (Colledani et al., 2018). Furthermore, processes are often complex, and cause-and-effect relationships are difficult to identify, for example, due to various operations, coordination, or communication barriers in a global production network (Possner et al., 2024; Wehner et al., 2023). For this reason, experience gained in pre-series with regard to possible problems during the ramp-up and operation of production systems must be transferred to the series plants in a global production network using user-centered approaches (Eirich et al., 2023).

Failure mode and effects analysis (FMEA) is one tool to avoid potential failures during a ramp-up phase. FMEA is a risk analysis tool that focuses on systematically identifying failures and preventing defects, for example, in the process chain or the product's design (ISO/IEC, 2019; IEC, 2018). Typically, many stakeholders are involved in complex products, leading to different and incoherent FMEA approaches that make it difficult to reason over the FMEA analysis between the different development units (Ozarin, 2013). Furthermore, FMEA documents become quickly inextricable as actors maintain inconsistent data entries, leading to documentation that is difficult to evaluate with unclear completeness and integrity (Carlson, 2012). Lastly, FMEA results are usually tabular structured and lack reasoning capabilities, such as finding generalizations in error patterns, summarizing, or analytic guidance for error prevention.

Recent advances in large language models (LLMs) enable fine-tuning of custom data sets. This can be used for information retrieval and interactions with facts of the FMEA. LLMs are commonly trained on large amounts of text and show great potential, among others, in tasks such as language comprehension or answering questions (Brown et al., 2020). However, LLMs often fail when factual knowledge is required (Pan et al., 2024). Designing LLMs for tasks that require factual knowledge remains an open research question. In Shuster et al. (2021), the authors show that retrieval-augmented generation (RAG) outperforms language models for question-answering (QA) tasks that require factual precision. The RAG architecture stores the information in a non-parametric store and utilizes a language model to generate the answer. A non-parametric store is a flexible and schema-less database solution for storing and retrieving data.

However, current RAG approaches face difficulties extracting analytical data due to the loss of symbolic meaning attached to numerical values. This limits drawing conclusions from the numerical information of the FMEA. For example, "What failure cause has the highest risk priority number for the process step X?" cannot be correctly inferred from the non-parametric data store. One possible solution is to embed the non-parametric data stored in a knowledge graph (KG). KGs store symbolic facts by representing data as nodes and relations in a directed, labeled multi-graph (Hogan et al., 2021). The symbolic structure of the KG contextualizes the data and allows interpretable reasoners to derive novel insights from the data (Schramm et al., 2023). Prominent tools such as search engines (Google, Bing, etc.) or query answering services (Apple Siri, Amazon Alexa, etc.) have recognized the benefits of semantic technologies (Noy et al., 2019; Nigam et al., 2020).

This paper contributes by integrating KGs within a RAG framework for user-friendly and analytic QA on FMEA data. This paper formalizes a set-theoretic standardization of the FMEA, enabling any FMEA to be mapped into a KG, regardless of the tools used for the FMEA's creation or storage. To transpose this set-theoretic standardization into a KG, the paper proposes a schema for any FMEA. Subsequently, the paper suggests an algorithm for traversing the FMEA-KG to create vector embeddings. Finally, the paper demonstrates how to integrate the non-parametric data store into a KG, resulting in a KG-enhanced RAG (KG-RAG) framework. The KG-RAG framework enables retrieving human-understandable information while allowing analytical capabilities through the KG graph query. A user experience design study provides information on the effectiveness of the approach. We further measure the performance of context recall and precision.

### 3 QA for FMEA

In this paper, we introduce the KG-enhanced RAG (KG-RAG) framework for analytical and semantic QA on FMEA data. Unlike fine-tuning an LLM, the KG-RAG framework allows dynamic data updating without relearning and basic numerical analytics, like identifying the failure mode with the highest risk priority number. In Section 3.1, we formalize FMEA set-theoretically, enabling transposition into the FMEA knowledge graph described in Section 3.2. We also outline an algorithm for computing vector embeddings from the FMEA-KG. In Section 3.3, we introduce the KG-RAG framework, which retrieves the FMEA context through vector search, enhanced with KG graph queries, for customized user query results.

#### 3.1 Set-theoretic formalization of FMEA

In the context of manufacturing systems, any FMEA can be formally defined using a set-theoretic framework. An FMEA consists of a set $F$ where each element represents a distinct failure mode (Automotive Quality and Process Improvement Committee, 2021). A failure mode is the specific manner in which a process, product, or system could potentially fail to perform its intended function. Formally, let $F = \{f_1, f_2, \dots, f_n\}$ be the set of all identified failure modes. Each failure mode $f \in F$ is associated with the following elements (Automotive Quality and Process Improvement Committee, 2021):

- Failure effect $E(f)$: The effect or impact of the failure mode on the system.
- Failure cause $C(f)$: The underlying cause or reason for the failure mode.
- Failure measure $M(C(f))$: The measure used to evaluate the failure mode.

Furthermore, there is a mapping $A: F(f) \to P$ from the failure mode $F(f)$ to its appearance within the manufacturing line, where $P$ denotes the occurrence in the manufacturing process, such as process step or station.

The FMEA employs further mappings that evaluate the severity, occurrence probability, and detection probability with a rating $R = \{1, \dots, 5\}$, for which a higher rating indicates a higher criticality for the failure mode (Stamatis, 2003). The risk priority number (RPN) gives the overall risk level rating of the failure mode. We follow the mappings:

- Severity $S$: A mapping $S: E(f) \to R$, which takes a failure effect $E(f)$ and returns the severity rating.
- Occurrence probability $O$: A mapping $O: C(f) \to R$, which takes a failure cause $C(f)$ and returns the probability rating of the event.
- Detection probability $D$: A mapping $D: M(C(f)) \to R$, which takes a failure measure $M(C(f))$ and returns the detection rating probability.
- Risk priority number $\mathrm{RPN}$: A mapping $\mathrm{RPN}: (S, O, D) \to U$, which takes $S$, $O$, and $D$ and returns the overall risk level rating $U = S \cdot O \cdot D$ (IEC, 2018; IEC, 2006).

Defining the core elements and mappings of an FMEA in this manner allows any specific FMEA to be integrated into the set-theoretic formalization. This approach ensures consistency and facilitates systematic analysis across different FMEAs. In addition, it enables the transposition of any FMEA into a KG for querying and vector search.

#### 3.2 Modeling FMEA data within a KG

We propose a two-step process to store and embed FMEA data in a KG. Typically, FMEA data are structured in a tabular format within a database. First, the tabular data structure is mapped to the previously proposed set-theoretic FMEA formalization. The standardized set helps to transpose the FMEA data into a KG structure for which a schema is defined. Second, the FMEA data must be aggregated, embedded, and attached to the KG to enable the graph structure for vector search.

**Transposing the FMEA data into a KG.** Consider a KG $\mathcal{G}$ to be a directed graph defined by

$$\mathcal{G} = (N, R, T) \tag{1}$$

where $n \in N$ is the set of nodes and $r \in R$ are the relations of the graph (Schneider, 1973; Hogan et al., 2021). The set $T$ consists of facts (triples) in the form $T = (n_h, r, n_t)$, where $n_h$ is the head node, $r$ is the relation, and $n_t$ is the tail node (Hogan et al., 2021).

KGs enhanced with literals $l \in L$ add descriptive features to the graph. These literals provide additional information about the nodes and their relations, transforming $\mathcal{G}$ into a knowledge graph with literals. In this context, a node is represented as a tuple $n = (s_n, l_1, \dots, l_k)$, where $s_n$ denotes the symbol of the node (such as its name), and $l_1, \dots, l_k$ are literals providing descriptive information (Hogan et al., 2021). Literals can be descriptive strings, numeric values, or any other information about the node. Similarly, a relationship is indicated as $r = (s_r, l_1, \dots, l_m)$, where $s_r$ is the symbol that identifies the relationship $r$. The variables $k$ and $m$ denote the number of literals associated with the nodes and the relations, respectively.

KG can be structured using a schema that provides a set of classes and rules specific to the domain. This includes establishing a class hierarchy and defining the types of relations, such as their origin and target categories (Hogan et al., 2021). To formalize an FMEA schema, we map the set-theoretic formalization of an FMEA to the corresponding node $s_n$ and relation $s_r$ symbols of the schema. For $f \in F$, each failure mode corresponds to a subgraph of the FMEA-KG. We define the nodes $F(f)$ as `FailureMode`, $E(f)$ as `FailureEffect`, $C(f)$ as `FailureCause`, $M(C(f))$ as `FailureMeasure` and $P$ as `ProcessStep`. The schema realizes a hierarchy between $F(f)$ and $C(f)$ by the relationship `isDueToFailureCause`, $C(f)$ and $M(C(f))$ by `isImprovedByFailureMeasure`, $F(f)$ and $E(f)$ by `resultsInFailureEffect`. The mapping $A: F(f) \to P$ corresponds to the relation `occursAtProcessStep`, linking the failure effect to a process step. Other mappings such as $\mathrm{RPN}$, $S$, $O$, and $D$ are numerical literals associated with their respective nodes within the KG schema.
The modeling of FMEA as KG allows the usage of graph algorithms, such as reasoning, clustering, or pathfinding, and a query language that facilitates the retrieval of complex joint information (Hogan et al., 2021). Although there are sophisticated reasoning methods within KGs, e.g., ruled-based or distributed representation-based inference methods, the methods do not scale with the KG's size or have difficulty retrieving deeper compositional information (Chen et al., 2020). Particularly poorly formulated queries pose challenges for reasoning methods. To address this issue, we propose to embed information chunks of the FMEA data as vector representations, enabling vector-based reasoning.

**Creating vector embeddings of the FMEA-KG.** To ensure meaningful information extraction from the vector search, vector embeddings must represent the entire FMEA graph. For this, we build information chunks from the KG that capture the underlying structure of the FMEA. For example, an inquiry such as "What is the consequence of X on Y?" is not explicit and depends on the context X and Y. The results could differ by a slight change with the context of the inquiry. Hence, adopting an efficient approach that encompasses all potential information within the FMEA data is essential. For this, we propose traversing the FMEA-KG by exploiting the tree-like structure of the FMEA-KG (cf. Figure 2) to transform the hierarchical structure into a sequential structure. For each FailureMode node, we perform a depth-first search (DFS) to obtain the connecting nodes. Next, we compile a singular string representation of the nodes traversed from the root node. With the generated text chunk, we compute the vector embeddings utilizing any word-to-vector encoder. Algorithm 1 fully details the steps for getting the vector embeddings. Subsequently, we create a new node n labeled VectorEmbedding that indexes and stores the vector embeddings as literal and links it to the corresponding FailureMode node.

> **Algorithm 1** Get vector embeddings from FMEA graph $\mathcal{G}$
> 1: **procedure** `GETVECTOREMBEDDINGS`($\mathcal{G}$)
> 2: 　`vectorEmbeddings`: set of vector embeddings
> 3: 　**for** `node` $\in$ `FailureMode` **do**
> 4: 　　`connectedNodes` $\leftarrow$ `DFS`(`node`)
> 5: 　　`chunk`: string holding properties of `connectedNodes`
> 6: 　　**for** `properties` $\in$ `connectedNodes` **do**
> 7: 　　　`chunk` $\leftarrow$ `add`(`properties`)
> 8: 　　**end for**
> 9: 　　`vectorEmbeddings` $\leftarrow$ `computeVectorEmbedding`(`chunk`)
> 10: 　**end for**
> 11: 　**return** `vectorEmbeddings`
> 12: **end procedure**

#### 3.3 KG-RAG framework

The LLM leverages its extensive training on vast amounts of data to comprehend language nuances and provide contextually accurate output. We define the operation of the LLM in the following way. LLMs process text input $x$ based on a given context or instruction $c$ to generate an output. $h_{\mathrm{process}}$ takes $x$ and $c$ as input and generates a combined input. This combined input is fed into the LLM, which computes the inference by $\mathrm{LLM}(h_{\mathrm{process}}(x, c))$.

Let $\mathcal{G}$ denote the FMEA-KG proposed in Section 3.2. Subsequently, we introduce the KG-enhanced RAG framework for information retrieval from $\mathcal{G}$. The framework has two components for the retrieval of information: (i) the graph query language of $\mathcal{G}$ and (ii) vector search.

The KG query language enables retrieving specific information for which the object is known or for basic analytics. Let $w$ denote a user inquiry. For example, "What is the cumulative risk priority number for the process step X?" An LLM automatically generates a specific query $q$ adhering to the querying language definition. For this, the LLM generates the graph query using the appropriate graph query language, such as SPARQL, by leveraging the context $c$ provided by the graph's semantics and instruction. The graph query $q = \mathrm{LLM}(h_{\mathrm{process}}(w, c))$ is then executed on $\mathcal{G}$. The process can be expressed by $\mathcal{Q}: q \to \mathcal{R}_{\mathrm{query}}$, where $\mathcal{R}_{\mathrm{query}}$ is the set of retrieved query results from $\mathcal{G}$.

For queries that do not return results due to unknown semantic information, such as wrong node label conventions in $w$ or failures in the automatic query generation, we provide a vector search based on vector embeddings in $\mathcal{G}$. Let $\boldsymbol{v}_w$ denote the vector representation of $w$, and $\{\boldsymbol{v}_i\}_{i=1}^{\mathcal{I}}$ be the set of vector embeddings in the database, where $\mathcal{I}$ is the total number of embeddings in $\mathcal{G}$. We define a similarity function $\mathcal{S}: (\boldsymbol{v}_w, \{\boldsymbol{v}_i\}_{i=1}^{\mathcal{I}}) \to \{\boldsymbol{v}_{i_1}, \boldsymbol{v}_{i_2}, \dots, \boldsymbol{v}_{i_k}\}$, which returns the vectors $k$ most similar to $\boldsymbol{v}_w$. The results of the most similar vectors are given by $\mathcal{R}_{\mathrm{vector}}$. The similarity function is given by the cosine function $S: (\boldsymbol{v}_w, \boldsymbol{v}_i) \to \cos(\theta) = (\boldsymbol{v}_w \cdot \boldsymbol{v}_i)/(\lVert\boldsymbol{v}_w\rVert \lVert\boldsymbol{v}_i\rVert)$, which measures the similarity between $\boldsymbol{v}_w$ and $\boldsymbol{v}_i$ (Camacho-Collados and Pilehvar, 2018). It ranges from $-1$ to $1$, with $-1$ indicating completely opposite vectors and $1$ indicating similar vectors.

The general KG-RAG framework operates with two pipelines: one for retrieving information from the FMEA-KG given the user inquiry $w$ and another for serving the information to the user. Figure 3 summarizes the framework. Initially, the user inquiry $w$ is fed into an LLM (cf. Fig. 3 (1)). The LLM generates a graph query $q$, considering $w$ and the graph's semantic structure of the FMEA schema (cf. Fig. 3 (2)). If $\mathcal{Q}(q)$ yields a result, the information retrieval is complete (cf. Fig. 3 (3)). If $\mathcal{Q}(q)$ does not output any results, we perform a vector search $\mathcal{S}(\boldsymbol{v}_w, \{\boldsymbol{v}_i\}_{i=1}^{\mathcal{I}})$ to retrieve the $k$ most similar vectors (cf. Fig. 3 (4)). The results from the retrieval process, either $\mathcal{R}_{\mathrm{query}}$ or $\mathcal{R}_{\mathrm{vector}}$, are input to the LLM to generate a response addressing the user's inquiry embedded in the context $c$. This can be expressed by $\mathrm{LLM}(h_{\mathrm{process}}(\mathcal{R}, c))$.

**Handling of epistemic uncertainty.** LLMs are prone to hallucination when faced with epistemic uncertainty when they lack sufficient training data for similar examples (Hüllermeier and Waegeman, 2021). By default, LLMs cannot indicate uncertainty and generate plausible-sounding responses regardless of confidence. The proposed KG-RAG framework approach addresses this by relying on retrieved context rather than model parameters for answer generation. It enables users to assess uncertainty by displaying retrieved contexts. Graph query-based contexts are highly reliable, as they derive from symbolic manipulation and factual data in the FMEA. For vector-based search, the KG-RAG approach provides the cosine distance alongside the retrieved context, signaling semantic proximity to the user query. Greater distances indicate higher epistemic uncertainty.
