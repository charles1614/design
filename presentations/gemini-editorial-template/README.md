# Gemini Editorial 2026 PowerPoint Template

一套 12 页 16:9 宽屏 **Google Editorial / Antigravity 风格通用 PPT 模板**，100% 原生 OpenXML 矢量图形、渐变与可编辑表格，完美兼容 **PowerPoint、Keynote 与 Google Slides**。

- 成品文件：[Gemini_Design_Template.pptx](Gemini_Design_Template.pptx)
- 生成源码：[build_gemini_pptx.py](build_gemini_pptx.py)（纯 Python 标准库，零外部依赖）
- 对应设计规范：[tokens/google-editorial-2026.md](../../tokens/google-editorial-2026.md)

## 12 页版式清单

| 页码 | 版式类型 | 背景与视觉要点 |
| :---: | :--- | :--- |
| 01 | **封面 Cover** | 冰蓝渐白画布 + 淡蓝星尘微粒 + 单颗克制星标 + 悬浮纯白信息底栏 |
| 02 | **议程目录 Agenda** | 纯白画布 + 无边框 `#F8F9FA` 柔灰块 + 薄荷天蓝高亮当前章节 |
| 03 | **章节过渡 Divider** | 冰蓝渐白画布 + 星尘微粒 + 大号章节序数 + 话题标签胶囊 |
| 04 | **三卡案例 Pillars** | 左右柔灰 `#F8F9FA` + 中间薰衣草渐变聚焦 + 极简圆角配图占位区 |
| 05 | **核心指标 KPI** | 薄荷主指标卡 + 两张柔灰辅助卡 + 薰衣草增长宽卡 |
| 06 | **方案展示 Showcase** | 左侧步骤高亮 + 右侧 Antigravity 星尘柔蓝光晕白卡与蓝圆箭头 |
| 07 | **方案对比 Table** | 原生可编辑表格（谷歌蓝推荐表头 + 极淡天蓝数据列）+ 薄荷结论条 |
| 08 | **数据对比 Benchmark** | 柔灰水平柱状图（原生可编辑条）+ 薰衣草竖条洞察卡 |
| 09 | **四阶段路线图 Roadmap** | 横向进度轴 + Q1–Q4 柔灰阶段卡（当前 Q2 薄荷高亮） |
| 10 | **通用四步流程 Workflow** | 柔灰流程节点 + 薰衣草核心环节高亮 + 底部保障底座 |
| 11 | **核心金句 Quote** | 纯白画布 + 薄荷渐变浮卡 + 边角微星尘 + 超大编辑引号 |
| 12 | **致谢封底 Closing** | 冰蓝渐白 + 星尘微粒 + 柔蓝光晕悬浮联系胶囊栏 |

## 二次定制与重新生成

如需批量修改整套配色、字体或新增页面，可直接编辑 [build_gemini_pptx.py](build_gemini_pptx.py) 后运行：

```bash
python3 build_gemini_pptx.py
```

脚本会直接覆写当前目录下的 `Gemini_Design_Template.pptx` 并自动完成全部 XML 合法性校验。
