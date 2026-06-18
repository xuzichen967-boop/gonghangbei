# GreenRisk-GNN：杨梅绿色供应链图谱风控模型

这是为“工行杯”绿色经济赛道准备的绿色金融风控 Demo。项目面向漳州杨梅等特色水果产业，模拟农户、合作社、收购点、冷链企业、采购企业之间的供应链网络，输出绿色信用评分、质量安全风险、金融违约风险、供应链传染风险和金融决策建议。

## 核心能力

- 规则引擎：处理违规记录、抽检低于阈值、追溯缺失等强约束。
- 机器学习式评分：模拟 XGBoost/LightGBM 的非线性风险概率输出。
- 供应链图谱：计算高风险邻居占比、资金流/物流不匹配、社区风险密度。
- 异常检测：识别价格异常、交易量突增、投诉退货率上升等隐性风险。
- 金融映射：输出授信额度、利率优惠 BP、保险费率折扣和人工复核建议。
- 网页工作台：支持现场录入数据、切换样例、实时评分，并打开下一级详情弹层。

## 最终演示入口

推荐直接双击：

```text
dist\GreenRisk-GNN-链路完整版.exe
```

运行后会自动生成并打开：

```text
dist\output\report.html
```

网页端可点击链路包括：

- 优质合作社 / 普通农户 / 高风险收购点
- 开始评估
- 评估详情
- 图谱详情
- 决策明细
- 查看链路
- 报表详情
- 风险关注 TOP10：查看全部
- 链路自检

## 本地运行

```powershell
python greenrisk_gnn.py --count 500 --out output
```

指定主体评分：

```powershell
python greenrisk_gnn.py --entity-id FA0001
```

## 输出文件

- `entities.csv`：模拟主体数据
- `edges.csv`：供应链关系数据
- `scores.csv`：评分结果
- `scores.json`：评分结果 JSON
- `report.html`：可交互网页工作台

## 测试

```powershell
python test_greenrisk_gnn.py
```

当前验证结果：

```text
All tests passed.
```

已验证的链路：

```text
batch, decision, graph, lineage, model, rank, score
```

## 文件说明

- `greenrisk_gnn.py`：模型主逻辑和数据生成逻辑。
- `greenrisk_web_ui.py`：网页工作台 HTML/CSS/JS 模板。
- `run_greenrisk_app.py`：exe 启动入口，生成报告并打开浏览器。
- `greenrisk_gui.py`：备用 Tkinter 窗口版。
- `test_greenrisk_gnn.py`：模型测试脚本。
- `design-qa.md`：设计和链路 QA 记录。

## 后续升级方向

如果环境允许安装第三方依赖，可将当前无依赖实现升级为：

- `XGBoost` / `LightGBM`：替代机器学习式评分层。
- `NetworkX`：替代自研图谱指标计算。
- `IsolationForest`：替代稳健异常检测。
- `SHAP`：替代当前规则化解释原因。

当前版本优先保证：稳定可运行、便于比赛展示、链路完整、解释清楚。
