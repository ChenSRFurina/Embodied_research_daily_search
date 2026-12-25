# 🤖 Embodied AI Daily Research

每日追踪有实验支撑（真机实验或严谨基准评测）、有强背书的具身智能前沿论文与开源项目，覆盖五大方向：

- **具身智能 (Embodied AI)**
- **机械臂操作 (Robotic Manipulation)**
- **灵巧手 (Dexterous Hands / Manipulation)**
- **Agent / Harness**（Embodied Agents、评测基准、自进化框架）
- **VLA / WAM / JEPA**

## 📖 在线阅读站点（GitHub Pages）

👉 **[https://chensrfurina.github.io/Embodied_research_daily_search/](https://chensrfurina.github.io/Embodied_research_daily_search/)**

- 按日期分组浏览每日精选，支持方向筛选、关键词搜索与暗色模式切换
- 每篇论文均配有独立精读页（核心动机、方法架构、定量实验、复现要点与研究启发）
- 每日定时更新并自动推送，GitHub Pages 同步发布

## 🗂 仓库结构

- `index.html`：每日精选主站入口
- `days/YYYY-MM-DD/<slug>.html`：各篇论文独立精读页面
- `data/YYYY-MM-DD.json`：每日结构化论文数据与精读内容
- `data/index.json`：已收录论文总索引（用于每日去重）
- `scripts/build_site.py`：静态站点生成脚本
