# Prompt Template

Use this prompt when asking Codex to convert image2.0/imagegen slide images into an object-level editable PowerPoint deck. Replace the placeholders in braces.

```text
请使用 chengjie-ppt-skill、image-to-editable-ppt 和 Presentations skills，将我提供的 PPT 截图/图片页重建为对象级可编辑的 PowerPoint，并保存为 .pptx。

输入图片：
- {ABSOLUTE_PATH_TO_SLIDE_IMAGE_1}
- {ABSOLUTE_PATH_TO_SLIDE_IMAGE_2}

输出文件：
- {ABSOLUTE_OUTPUT_PPTX_PATH}

核心要求：
1. 禁止把整张截图直接作为整页背景或整页图片插入 PPT。
2. 页面比例、构图、配色、字体层级、间距和视觉风格尽量与原图一致。
3. 所有标题、正文、标签、数字、脚注和参考文献必须使用独立的 PowerPoint 文本框，文字可编辑。
4. 所有边框、卡片、色块、圆形、虚线、分隔线、连接线和箭头必须使用独立的 PowerPoint 原生图形，能够单独移动、修改颜色和调整尺寸。
5. 图案和文字必须分开。图片内部不得保留与可编辑文本重复的标题、标签或说明文字。
6. 无连接关系的图片元素必须拆分为独立图片对象，不得合并成一张大图。
7. 有视觉整体性的复杂插画、人物、器官、脑区、实验图标可作为整体图片，不要求拆解图片内部结构，但每个图案必须是独立、可移动的图片对象。
8. 不得裁掉图像边缘；所有图案必须完整显示，不得拉伸变形。
9. 连接线和箭头先建立，再放置节点、图案和文字，避免线条遮挡内容。
10. 保留页眉、页脚、学校标志、参考文献和原页面中的必要装饰元素。

对象拆分标准：
- 文字：每个语义块单独文本框。
- 线条：每条连接线、虚线、分隔线独立。
- 箭头：每个箭头独立。
- 图案：每个无连接的器官、人物、图标或插画独立。
- 容器：每个卡片、栏目框、标题条独立。
- 图表：坐标轴、柱形、标签和数值尽量使用原生对象重建。

制作流程要求：
1. 使用 editppt prepare 创建 run，并为每一页生成 page worker prompt。
2. 将本提示词完整追加到每个 page worker 的约束段，不能省略。
3. 每页必须生成并通过：manifest.json、imagegen-jobs.json、page.pptx、preview.png、split_assets_contact.png、validation.json、page_result.json。
4. 每页 record 后再 finalize，且 finalize 前必须检查 deck_manifest.json 的 job_dir 是否指向当前 active run。
5. 若对页面做过后续微调，必须重新生成 page.pptx/preview.png，并确保 final deck 读取的是当前 run 的 manifest。

制作完成后必须执行：
1. 导出整页预览图并逐项检查。
2. 检查是否存在图像裁剪、文字换行错误、文字重叠、图形遮挡和线条错位。
3. 检查 PPTX 中是否存在覆盖整页的源截图；若存在则删除并重建。
4. 检查文本框、原生图形和图片对象数量，确认页面确实为对象级拆分。
5. 如发现图标或文字在 PowerPoint 打开后偏移，必须回到原图坐标和最终 PPTX 对象坐标对照修正，而不是只看 page.pptx。
6. 修正问题后重新 finalize、重新导出并再次检查。

交付内容：
- 最终可编辑 PPTX 文件。
- 简要说明文本对象、原生图形对象和独立图片对象的数量。
- 明确说明是否使用了整页截图。
```

## Short Invocation

```text
Use $chengjie-ppt-skill to convert these generated slide images into an object-level editable PPTX: {IMAGE_PATHS}. Output to {OUTPUT_PATH}. Follow the no-full-slide-screenshot rule, split all text/shapes/icons, run final render QA, and report object counts.
```
