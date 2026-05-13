# Diagnosis Delay Detector - 病案确诊延迟自动检测与归因器

输入病案首页CSV（入院日期、确诊日期、出院诊断、科室、医生等），自动检测确诊延迟病例，按检查等待/病情复杂/医师疏忽三类归因，输出延迟清单和归因报告。对口病案室、质控科、医务处。

## 功能特性

- **CSV 导入**：支持病案首页 CSV 批量导入，自动解析日期字段
- **延迟检测**：可配置延迟阈值（默认3天），支持按科室/医生/时间范围筛选
- **归因分类**：自动将延迟病例归因至检查等待/病情复杂/医师疏忽三类
- **可视化报告**：生成 HTML 报告，包含统计图表和病例明细
- **CLI 交互**：Rich CLI 界面，支持交互式操作和进度显示
- **REST API**：可选 FastAPI Web 服务，提供 API 接口

## 技术栈

- Python 3.10+
- SQLite（数据存储）
- Rich CLI（交互界面）
- Jinja2（报告模板）
- FastAPI（可选 Web 服务）

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 准备数据

将病案首页 CSV 放入 `data/` 目录，CSV 应包含以下字段：
- 病案号
- 入院日期
- 确诊日期
- 出院日期
- 出院诊断
- 科室
- 主管医生

### 基本使用

```bash
# 导入病案数据
python diagnosis-delay-detector.py import data/sample_cases.csv

# 检测延迟病例
python diagnosis-delay-detector.py detect --threshold 3

# 生成报告
python diagnosis-delay-detector.py report --output report.html
```

## 配置说明

配置文件位于 `src/config/defaults.yaml`，可修改以下参数：
- `delay_threshold_days`：延迟阈值（默认3天）
- `attribution_rules`：归因规则配置
- `output_path`：输出路径

## 项目结构

```
diagnosis-delay-detector/
├── README.md
├── requirements.txt
├── diagnosis-delay-detector.py    # 项目入口
├── src/
│   ├── models/       # 数据模型
│   ├── importers/     # CSV 导入
│   ├── detection/     # 延迟检测
│   ├── attribution/   # 归因分类
│   ├── analytics/     # 统计聚合
│   ├── visualization/ # 可视化图表
│   ├── cli/           # CLI 命令
│   └── api/           # REST API
├── templates/         # Jinja2 模板
├── data/              # 数据目录
└── tests/             # 单元测试
```

## 使用示例

### 导入数据

```bash
$ python diagnosis-delay-detector.py import data/sample_cases.csv
正在导入病案数据...
[100%] 导入完成: 500 条记录
成功: 498 条 | 失败: 2 条
```

### 检测延迟

```bash
$ python diagnosis-delay-detector.py detect --threshold 3 --dept 内科
检测到延迟病例: 23 条
+------------------+----------+--------+------+
| 病案号           | 科室     | 延迟天数 | 归因   |
+------------------+----------+--------+------+
| 2025001234       | 内科     | 5      | 检查等待 |
| 2025001567       | 内科     | 7      | 医师疏忽 |
...
```

### 生成报告

```bash
$ python diagnosis-delay-detector.py report --output delay_report.html
报告已生成: delay_report.html
```

## 开发

```bash
# 运行测试
pytest tests/

# 代码质量检查
ruff check src/
mypy src/
```

## License

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |