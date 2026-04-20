# RL-snack

一个基于深度强化学习的贪吃蛇项目。这个版本已经完成了界面与文档重构，保留原有 DQN 训练流程的同时，升级了观战/游玩页面，并补充了更清晰的项目说明。

## 亮点

- 更现代的深色 UI，信息面板更清晰
- AI 观战界面重构，状态展示更直观
- 支持玩家手动游玩与 AI 自动游玩
- README 已更新为“重构版”说明，方便展示项目演进

## 项目预览

![重构前后效果预览](https://github.com/Nomination-NRB/RL-snack/assets/83486284/fd689e49-fe8c-40eb-afcb-e890d4623e15)

## 运行效果

![训练结果 1](./outputImage/drawAvgAndMaxLen.png)

![训练结果 2](./outputImage/drawMaxHist.png)

![训练结果 3](./outputImage/drawScores.png)

## 主要改进

### 页面/UI 重构

- 采用更统一的暗色风格，突出蛇身、苹果和信息面板
- 右侧信息区集中展示模式、分数、奖励、长度和操作提示
- 游戏结束时增加遮罩提示，体验更完整
- AI 观战与手动模式使用同一套视觉组件，风格统一

### 文档重构

- 补充项目定位、亮点和使用方式
- 明确展示训练结果与目录结构
- 增加“重构说明”，方便在 GitHub 页面展示这是一个经过整理和升级的版本

## 目录

```
RL-snack
├─ Game.py                # 贪吃蛇、苹果和游戏环境
├─ README.md              # 项目说明文档（重构版）
├─ WatchAgent.py          # AI 观战 / 玩家游玩界面
├─ config/
│  └─ config.py           # 基础参数配置
├─ dir_chk/               # 训练好的模型
├─ model.py               # 神经网络定义
├─ npy/                   # 训练数据保存结果
├─ outputImage/           # 可视化图片输出
├─ replay_buffer.py       # 经验回放
└─ train.py               # 训练入口
```

## 快速开始

### 1. 训练模型

运行训练脚本后会生成模型和可视化结果：

```bash
python train.py
```

### 2. 观看 AI 玩游戏

```bash
python WatchAgent.py
```

默认会加载 `dir_chk/Snake_60000` 作为 AI 模型。

### 3. 手动游玩

在 `WatchAgent.py` 中将 `use_ai` 改为 `False`，即可进入手动模式。

## 操作说明

- 方向键：控制蛇移动
- `R`：重置游戏
- `ESC`：退出窗口

## 训练流程

1. 使用 `QNetwork` 作为 Q 函数近似器
2. 使用 `GameEnvironment` 生成状态与奖励
3. 通过经验回放 `ReplayMemory` 存储样本
4. 使用 ε-greedy 策略进行探索与利用
5. 训练后输出得分、平均长度和最大长度等指标

## 核心文件说明

### `train.py`

- `run_episode()`：执行一轮游戏采样
- `learn()`：从经验回放中采样并更新模型
- `train()`：训练主循环

### `model.py`

- `QNetwork`：深度神经网络模型
- `get_network_input()`：把游戏状态转换为模型输入

### `Game.py`

- `SnakeClass`：蛇的移动、碰撞检测和轨迹记录
- `AppleClass`：苹果生成与得分管理
- `GameEnvironment`：游戏状态更新与奖励计算

### `WatchAgent.py`

- 提供 AI 观战和手动游玩两种模式
- 使用更友好的 HUD 和视觉布局

### `replay_buffer.py`

- 经验回放缓冲区，提升训练稳定性

## 训练结果

训练完成后可在 `outputImage/` 中查看折线图和直方图结果。

## 重构说明

本次重构主要做了两件事：

1. **界面重构**：优化了 `WatchAgent.py` 的显示效果和信息层级
2. **文档重构**：更新了 README，让项目更适合展示“已重构”的状态

如果你想把这个仓库作为作品集展示，这个版本会比原始说明更清楚、更完整。

## 参考

https://github.com/Rafael1s/Deep-Reinforcement-Learning-Algorithms/tree/master/Snake-Pygame-DQN