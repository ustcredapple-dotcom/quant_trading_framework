# 基础量化金融交易框架

这是一个面向学习的 Python 量化交易框架。第一版刻意保持小而完整：你可以读懂每个模块，也可以在它上面逐步扩展。

如果你希望按步骤学习和开发，可以先打开 `interactive_guide.html`。它会用交互式清单带你完成环境准备、理解数据、运行回测、修改策略和选择下一轮扩展方向。

## 它现在包含什么

- 行情数据规范：以 `pandas.Series` 或包含 `close` 列的 `DataFrame` 表示价格。
- 策略接口：策略只需要输出目标仓位，例如 `0` 表示空仓，`1` 表示满仓做多。
- 回测引擎：使用昨日策略信号参与今日收益，避免最常见的未来函数错误。
- 交易成本：支持佣金和滑点，按仓位变化计算。
- 绩效指标：总收益、年化收益、年化波动、夏普比率、最大回撤、胜率。
- 示例策略：买入持有、均线交叉。

## 快速运行

在本目录下执行：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .[dev]
python examples/run_moving_average.py
python -m pytest
```

如果你暂时不想创建虚拟环境，也可以直接在已有 Python 环境中安装依赖后运行示例。

## 目录结构

```text
src/qtf/
  backtest.py    # 回测引擎和结果对象
  data.py        # 数据加载与规范化
  metrics.py     # 绩效指标
  strategy.py    # 策略基类和示例策略
examples/
  run_moving_average.py
tests/
  test_backtest.py
```

## 第一阶段学习路线

1. 先读 `examples/run_moving_average.py`，理解“价格 -> 策略信号 -> 回测结果”。
2. 再读 `src/qtf/backtest.py`，重点看仓位如何 `shift(1)` 来避免未来函数。
3. 改动均线参数，例如 `fast_window=10, slow_window=60`，观察收益和回撤变化。
4. 写一个自己的策略，只要继承 `Strategy` 并实现 `generate_signals`。
5. 加入更多真实约束：单次最大仓位、止损、调仓频率、多资产组合、现金管理。

## 重要提醒

这个项目是学习和研究框架，不是投资建议，也不能直接用于实盘。真正的交易系统还需要处理数据质量、复权、停牌、成交量约束、订单执行、风险控制、日志审计和异常恢复。
