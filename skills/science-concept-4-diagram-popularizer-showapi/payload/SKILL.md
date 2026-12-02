---
name: science-concept-4-diagram-popularizer-showapi
description: 将复杂的理工科概念降维翻译，通过逻辑递进的四幅中文科普插图（现象引入、原理解剖、核心机制、应用场景）生动拆解，输出通俗化图文科普内容与质检报告；适用于教育教学、知识科普内容创作、科普配图生成、概念讲解场景
dependency:
  python: []
---

# 理工科概念四图科普生成器

## 任务目标
- 将复杂的理工科概念（如量子纠缠、傅里叶变换、相对论等）降维翻译为通俗易懂的科普内容
- 通过逻辑递进的四幅科普插图（现象引入、原理解剖、核心机制、应用场景）对概念进行生动拆解
- 图中强制使用中文文字，形成“看图→解图→悟图”的完整认知闭环
- 输出通俗化的图文科普内容与通俗性质检报告
- 触发场景：教育教学、知识科普内容创作、科普配图生成、概念讲解

## 能力组成

### 能力流程描述
技能接收概念名称、目标受众、核心侧重点、画风偏好、宽高比例等输入后，按以下五个阶段顺序自动执行：

1. **概念降维与四图大纲规划**：基于 `concept_name`（概念名称）与 `target_audience`（目标受众），将复杂理工科概念降维翻译，规划“现象引入、原理解剖、核心机制、应用场景”四幅图的内容大纲，输出结构化大纲 `structured_outline`。
2. **科普四图专用视觉提示词生成**：结合结构化大纲与画风偏好 `style_preference`，为四幅图分别生成专用的视觉提示词，输出 `prompts_for_4_diagrams`（四条提示词列表）。
3. **并行生成四幅科普插图**：以 foreach 迭代四条视觉提示词，并行调用绘图接口（`aspect_ratio` 控制宽高比），聚合得到四幅图的生成任务地址 `image_urls`。
4. **轮询四幅科普插图生成状态**：以 foreach 迭代四个图片任务，每 5 秒轮询一次、最长等待 600 秒，直至任务状态为 `SUCCEEDED`，聚合得到最终可用图片地址 `final_image_urls`。
5. **图文逻辑融合与通俗性质检**：将四幅插图与结构化大纲进行图文逻辑融合，输出完整科普图文结构（总标题、逻辑递进摘要、四幅图的视觉焦点与通俗化文案注解），并生成包含通俗性评分、逻辑连贯性评分、中文清晰度评分的质检报告。

**数据流转方式**：前序步骤的输出通过内部变量自动传递至后续步骤（结构化大纲 → 视觉提示词 → 插图生成 → 状态轮询 → 融合质检），全链路自动完成。**人机协作节点**：用户仅需在开始时提供概念名称与目标受众等信息，任务提交后异步执行，用户轮询等待并查看最终图文与质检结果即可。

### 技能能力组成流程图
```mermaid
flowchart TD
    A[用户输入: concept_name / target_audience<br/>core_focus / style_preference / aspect_ratio] --> B[Step1 概念降维与四图大纲规划<br/>输出 structured_outline]
    B --> C[Step2 科普四图专用视觉提示词生成<br/>输出 prompts_for_4_diagrams]
    C --> D[Step3 并行生成四幅科普插图<br/>foreach 迭代提示词 → 聚合 image_urls]
    D --> E[Step4 轮询四幅插图生成状态<br/>每5秒轮询，最长600秒]
    E -->|task_status !== SUCCEEDED| E
    E -->|task_status === SUCCEEDED| F[Step5 图文逻辑融合与通俗性质检]
    F --> G[输出 final_popular_science_content<br/>+ quality_review_report]
```

流程图原图：![技能能力组成流程图](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a2fa9513c51f22c18001bf7/snapshot/flow_chart/65e18b8c3f.jpg?t=1783304162)

## 前置准备
- 凭证：配置 ShowAPI AppKey，凭证名称：showapi_appkey
- **鉴权配置**：
  本 Skill 调用需要 AppKey 鉴权。所有 API 请求的 URL 查询参数中需携带 `appKey={你的AppKey}`。

  ### 如何获取 AppKey
  如果你还没有 AppKey，请按以下步骤通过手机验证获取：
  1. 请用户提供手机号（中国大陆手机号）
  2. 调用发送验证码接口：
     ```
     POST https://www.showapi.com/auth/agent_sendCode
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}
     ```
     成功响应：`{"flag":true,"remark":"发送成功"}`
  3. 请用户查看手机收到的6位验证码并告诉你
  4. 调用验证接口获取 AppKey：
     ```
     POST https://www.showapi.com/auth/agent_verify
     Content-Type: application/x-www-form-urlencoded

     phone={手机号}&code={验证码}
     ```
     成功响应：`{"flag":true,"app_key":"你的AppKey"}`
  5. 将获取到的 app_key 保存，后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数

  ### 注意事项
  - 验证码5分钟有效，每分钟只能发送1次
  - 如果手机号已注册过易源数据平台账户，会直接返回该账户的 AppKey，不会重复注册
  - AppKey 获取后请妥善保存，避免重复验证
- 模拟体验：无 appKey 时，系统自动触发模拟调用，直接返回完整结果，快速预览生成效果
- 依赖：仅使用 Python 标准库，无需安装第三方包

## 操作步骤
### 模拟体验流程（无 appKey）
1. **自动触发模拟调用**
   系统检测到未配置 appKey 时，自动向 `https://www.showapi.com/_nuxt3/api/2405-105` 发送 POST 请求（body: `{"flow_id":"6a2fa9513c51f22c18001bf7"}`），直接获取完整模拟生成结果。**此过程为一次性返回，不执行 execute_task.py 和 query_task.py。**

2. **可视化预览**
   将返回的 JSON 结果以 HTML 形式可视化展示，重点呈现四幅科普插图内容。

3. **引导真实调用**
   提示用户当前为无 appKey 的模拟运行结果。如需真实调用，请通过手机验证获取 AppKey（步骤见「前置准备-鉴权配置」），并在后续所有 API 调用 URL 中携带 `appKey={app_key}` 参数。

### 标准流程（有 appKey，强制异步执行）
1. **收集用户需求**
   确认需要科普的理工科概念名称（必填）、目标受众特征（必填，决定降维深度）、核心侧重点（选填，默认均衡科普）、画风偏好（选填，默认扁平化信息图表风格）与图片宽高比例（选填，默认 1:1）。

2. **异步提交生成任务**
   调用脚本异步执行概念降维、四图生成、融合质检任务，**仅返回唯一 task_id**，不阻塞等待。
   调用示例：
   ```bash
   python scripts/execute_task.py --concept-name "量子纠缠" --target-audience "大众非专业读者" --core-focus "侧重原理揭秘与生活隐喻" --aspect-ratio 1:1 --async
   ```

3. **轮询查询任务结果（必选）**
   使用 task_id 循环查询任务状态，**每一轮轮询后，即时将当前返回的核心资料同步反馈给用户**，直至获取完整结果。
   调用示例：
   ```bash
   python scripts/query_task.py --task-id "返回的task_id值"
   ```
4. 等待结果完成
  必须轮询直到完成。

5. **结果解析与落地应用**
   提取科普总标题、逻辑递进摘要、四幅图（图片地址、视觉焦点、通俗化文案注解）等基础信息，结合通俗性评分、逻辑连贯性评分、中文清晰度评分与质检意见评估内容质量。

6. 生成html页面
   生成一个简单的html页面来融合返回的主要信息，特别是四幅科普插图。

## 使用示例
### 示例1：量子纠缠概念科普
- 输入：为“量子纠缠”生成面向大众非专业读者的四图科普
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：科普总标题+四幅逻辑递进插图（现象引入、原理解剖、核心机制、应用场景）+通俗化注解+质检报告
- 配置要点：target_audience=“大众非专业读者”，core_focus 可选“侧重原理揭秘与生活隐喻”

### 示例2：初中生物理概念讲解
- 输入：为初中生讲解“电磁感应”原理
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：适配初中生认知水平的降维科普图文
- 配置要点：target_audience=“初中生”，降维深度更深，语言更贴近课本与生活

### 示例3：知识博主系列配图制作
- 输入：批量制作理工科概念科普配图（如傅里叶变换、相对论）
- 流程：异步提交任务 → 获取task_id → 轮询查询（每轮反馈进度/数据）
- 产出：风格统一的系列科普四图组图
- 配置要点：style_preference 统一指定（如“扁平化信息图表风格”），aspect_ratio 可选 16:9 适配视频封面

## 生成效果示例
### 描述
技能运行后输出两大板块：
1. **完整科普图文内容（final_popular_science_content）**：包含科普总标题、四幅图逻辑递进的简要概述，以及 4 幅图的详细融合数据（每幅图含图序号 diagram_id、图片URL image_url、视觉焦点 visual_focus、通俗化文案注解 popular_annotation），形成“看图→解图→悟图”的完整认知闭环。
2. **通俗性质检报告（quality_review_report）**：包含通俗性评分、逻辑连贯性评分、中文清晰度评分及质检详细意见，用于量化评估科普内容的可读性。

可视化呈现时，优先展示四幅科普插图（图中含中文标注），再展示各图的通俗化注解与质检评分。

### 输出案例
> 说明：若输出结果包含图片，**优先插入对应图片资源**，之后再输出 JSON / Markdown 格式的文本内容。

案例效果图：

![生成效果案例1](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a2fa9513c51f22c18001bf7/snapshot/caseImgs/7dd6af003d.png?t=1781572901)

![生成效果案例2](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a2fa9513c51f22c18001bf7/snapshot/caseImgs/7548c0b93e.png?t=1781572902)

![生成效果案例3](https://oss.showapi.com/workflow/6a13a91c9e64f2c7637a7564/6a2fa9513c51f22c18001bf7/snapshot/caseImgs/ed1191829b.png?t=1781572903)

接口返回数据实际形态示例：
```json
{
  "showapi_res_body": {
    "final_popular_science_content": {
      "overall_title": "一文看懂量子纠缠：跨越空间的‘心灵感应’",
      "logic_summary": "第1图从双胞胎心有灵犀的生活现象引入；第2图解剖纠缠态的叠加原理；第3图揭示测量坍缩的核心机制；第4图展示量子通信的应用场景，四图层层递进完成认知闭环。",
      "merged_diagrams": [
        {
          "diagram_id": 1,
          "image_url": "https://example.com/diagram_1.png",
          "visual_focus": "一对互动的粒子双胞胎形象，背景为日常生活场景",
          "popular_annotation": "想象一对无论相隔多远都能'心有灵犀'的双胞胎——量子纠缠中的粒子就像它们，一个动作，另一个立即响应。"
        },
        {
          "diagram_id": 2,
          "image_url": "https://example.com/diagram_2.png",
          "visual_focus": "叠加态示意：硬币旋转时既是正面又是反面",
          "popular_annotation": "在没有被观察前，纠缠粒子处于'既是这样又是那样'的叠加状态，就像旋转中的硬币，正反两面同时存在。"
        },
        {
          "diagram_id": 3,
          "image_url": "https://example.com/diagram_3.png",
          "visual_focus": "测量瞬间两侧粒子状态同步确定的机制图",
          "popular_annotation": "一旦测量其中一个粒子，它的状态瞬间确定，另一个粒子无论在多远也会同步确定——这就是纠缠的核心机制。"
        },
        {
          "diagram_id": 4,
          "image_url": "https://example.com/diagram_4.png",
          "visual_focus": "量子卫星与地面站通信的应用场景图",
          "popular_annotation": "利用这种特性，科学家实现了量子加密通信：任何窃听都会立刻被发现，为信息安全加上'量子锁'。"
        }
      ]
    },
    "quality_review_report": {
      "popular_score": 92.5,
      "logic_coherence_score": 90.0,
      "chinese_text_clarity_score": 95.0,
      "review_details": "整体采用生活隐喻降维，四图递进逻辑清晰，中文表达简洁无歧义；建议第3图注解中补充一句测量与通信的本质区别，避免读者产生超光速通信的误解。"
    }
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 资源索引
- [scripts/execute_task.py](scripts/execute_task.py)：异步提交概念科普四图生成任务（真实调用时使用）
- [scripts/query_task.py](scripts/query_task.py)：轮询查询异步任务结果（真实调用时使用）

## 响应数据结构
### 1. 异步任务提交响应
```json
{
  "showapi_res_body": {
    "task_id": "唯一任务ID",
    "status": "pending",
    "msg": "任务已提交，正在异步处理中"
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

### 2. 任务查询响应（单轮轮询返回数据，需实时同步给用户）
```json
{
  "showapi_res_body": {
    "final_popular_science_content": {
      "overall_title": "科普总标题",
      "logic_summary": "四幅图逻辑递进的简要概述",
      "merged_diagrams": [
        {
          "diagram_id": 1,
          "image_url": "图片URL",
          "visual_focus": "视觉焦点描述",
          "popular_annotation": "通俗化文案注解"
        }
      ]
    },
    "quality_review_report": {
      "popular_score": 92.5,
      "logic_coherence_score": 90.0,
      "chinese_text_clarity_score": 95.0,
      "review_details": "质检详细意见"
    }
  },
  "showapi_res_code": 0,
  "showapi_fee_num": 1
}
```

## 注意事项
1. concept_name 与 target_audience 为必填项：concept_name 需为明确的理工科概念名称，target_audience 决定概念降维深度。
2. core_focus、style_preference、aspect_ratio 为选填项，不填时使用默认值（均衡科普 / 扁平化信息图表风格，亲和力强 / 1:1）。
3. 所有任务**强制异步执行**，不支持同步模式；图片生成阶段内部轮询最长 600 秒，请耐心等待任务完成。
4. 轮询查询过程中，**每次获取接口返回数据后，立即将主要内容反馈给用户**。
5. 图中文字强制使用中文；通俗性评分、逻辑连贯性评分、中文清晰度评分仅作参考，最终内容质量可结合质检意见人工复核。
6. **模拟运行说明**：无 appKey 时系统自动触发模拟调用，一次性返回完整 JSON 结果，不经过 execute_task.py 和 query_task.py，结果仅作效果预览，非真实生成内容。如需真实调用，请通过手机验证获取 AppKey 并配置。