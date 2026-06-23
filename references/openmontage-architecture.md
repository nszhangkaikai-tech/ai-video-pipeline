# OpenMontage 架构参考

来源: https://github.com/calesthio/OpenMontage

## 核心设计模式

### 1. 管道驱动（Pipeline-Driven）

每个视频请求必须经过预定义管道，不走 ad-hoc 路径。

```
research → proposal → script → scene_plan → assets → edit → compose → publish
```

### 2. 阶段导演（Stage Director）

每个阶段有专门的 director skill，定义：
- 输入依赖（required_artifacts_in）
- 输出产出（produces）
- 可用工具（tools_available）
- 人工审批（human_approval_default）
- 成功标准（success_criteria）

### 3. 工具注册表（Tool Registry）

所有工具通过注册表统一管理，支持：
- 按能力查询（video_generation, image_generation, tts）
- 按 provider 查询（aicopy, bailian, fal）
- 状态检测（available, unavailable, needs_api_key）
- 回退机制（fallback_tools）

### 4. 预算控制

每个管道有默认预算，成本逐项追踪。

### 5. 质量门禁

每个阶段有 review_focus 和 success_criteria，不通过则驳回。

## 13 种管道

| 管道 | 用途 | 稳定性 |
|------|------|--------|
| animated-explainer | 动画解释器 | production |
| talking-head | 口播视频 | beta |
| screen-demo | 屏幕录制 | production |
| clip-factory | 素材剪辑 | beta |
| podcast-repurpose | 播客二次利用 | beta |
| cinematic | 电影预告 | production |
| animation | 动画 | production |
| character-animation | 角色动画 | beta |
| hybrid | 混合素材 | production |
| avatar-spokesperson | 虚拟主播 | production |
| localization-dub | 本地化配音 | beta |
| documentary-montage | 纪录片蒙太奇 | - |
| framework-smoke | 测试 | test |

## 对我们 Skill 的启发

1. **阶段化执行**：不要跳过阶段，每个阶段产出必须确认后再进入下一阶段
2. **人工审批点**：提案和脚本阶段必须等用户确认
3. **成本透明**：每个方案都要有成本估算
4. **工具发现**：先检测可用工具，再决定生成路径
