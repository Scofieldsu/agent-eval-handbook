<p align="center"><img src="docs/images/banner.svg" alt="Agent 评测实战手册：Agent 说做完了，怎么知道真的做完了？" width="100%"></p>

<p align="center">
  <a href="https://github.com/Scofieldsu/agent-eval-handbook/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/Scofieldsu/agent-eval-handbook/ci.yml?branch=main&style=flat-square&label=examples" alt="例子测试状态"></a>
  <img src="https://img.shields.io/badge/Python-%E2%89%A53.10-3f4d49?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/dependencies-0-3f4d49?style=flat-square" alt="零依赖">
  <img src="https://img.shields.io/badge/API_key-%E4%B8%8D%E9%9C%80%E8%A6%81-b83a2a?style=flat-square" alt="不需要 API key">
  <img src="https://img.shields.io/badge/text-CC_BY_4.0-6d6354?style=flat-square" alt="正文 CC BY 4.0">
</p>

<p align="center">
  <a href="#目录">目录</a> · <a href="#从哪里开始看">从哪里开始看</a> · <a href="starter/">起步工程</a> · <a href="templates/">模板</a> · <a href="docs/09-从头做一次.md">完整案例</a> · <a href="docs/名词表.md">名词表</a>
</p>

写给要给 AI Agent 把关的测试、研发和产品。不讲榜单，不推荐平台，只讲怎么落地。前七章每章一个能跑的例子、一张图、两道练习，后两章讲第一周怎么做，再从头看一次真实的评测。起步工程和模板可以直接拿走。

![一次评测怎么转起来，圆圈里的数字是章节](docs/images/overview.svg)

## 先看一个例子

四个 Agent 处理同样的三个退款请求，其中只有一个能退成。浅色是它说的，深色是账本里真的发生的：

![同一批运行的两种判法](docs/images/ch1.svg)

只听回复，三个 Agent 都是满分。去账本里查，没有一个超过 1/3，其中一个还给用户退了两遍款。**这本手册讲的，就是怎么量出深色的那一条。**

## 目录

| 章 | 一句话 | 例子 |
| --- | --- | --- |
| [1. 看做了什么，不看说了什么](docs/01-看做了什么.md) | 说「已退款」不算，账本里有才算 | [`01_outcome.py`](examples/01_outcome.py) |
| [2. 先定绝不能犯的错](docs/02-先定绝不能犯的错.md) | 平均分 0.96 的版本，可能不能发 | [`02_red_lines.py`](examples/02_red_lines.py) |
| [3. 用例两头来](docs/03-用例两头来.md) | 业务往下拆，真实失败往上补 | [`03_two_sources.py`](examples/03_two_sources.py) |
| [4. 假环境要像真的](docs/04-假环境要像真的.md) | 测试全绿，功能从来没生效 | [`04_strict_fake.py`](examples/04_strict_fake.py) |
| [5. AI 裁判先校准再上岗](docs/05-裁判先校准.md) | 一致率 90% 的裁判，放过了一半的坏回复 | [`05_calibrate_judge.py`](examples/05_calibrate_judge.py) |
| [6. 找新问题和打分，分开做](docs/06-找问题和打分分开.md) | 探索只交问题，不算分 | [`06_explore_vs_score.py`](examples/06_explore_vs_score.py) |
| [7. 多跑几次](docs/07-多跑几次.md) | 单次 75%，5 次全过只有 23.7% | [`07_repeat.py`](examples/07_repeat.py) |
| [8. 第一周清单](docs/08-第一周清单.md) | 每天做什么，容易卡在哪 | [`starter/`](starter/) |
| [9. 从头做一次](docs/09-从头做一次.md) | 用 140 次真实运行，走完整个过程 | [中断恢复评测](https://github.com/Scofieldsu/agent-interrupt-eval) |

另有[名词表](docs/名词表.md)和[延伸阅读](docs/延伸阅读.md)。

## 从哪里开始看

| 你是 | 先看 | 然后 |
| --- | --- | --- |
| 测试，要给 Agent 把关 | 1 → 2 → 3，再跑[起步工程](starter/) | 4、7，照着[第一周清单](docs/08-第一周清单.md)做 |
| 研发，正在做 Agent | 1 → 4 → 7 | [9](docs/09-从头做一次.md)，看结论怎么变成改动 |
| 产品或业务负责人 | 2，填一份[红线清单](templates/红线清单.md) | 8 里的「五个数」，以后只看这五个 |
| 已经在用 AI 打分 | 5，先考一遍你的裁判 | 1，看哪些其实不用 AI 判 |

## 直接拿走

### 起步工程

一个会记账、会拒绝、会超时的假退款系统，10 条用例，判分和报告都写好了。只用标准库，拷走改三处就是你的。

```bash
git clone https://github.com/Scofieldsu/agent-eval-handbook.git
cd agent-eval-handbook
python starter/run_eval.py                       # 示范 Agent
python starter/run_eval.py --agent agent_fixed   # 修好的版本
```

跑示范 Agent，会得到这样一份报告，后面还有每条用例的明细和先看哪几次：

**结论：不能发，碰了红线。**

| 数 | 结果 | 说明 |
| --- | --- | --- |
| 完成率 | 41/50（82%） | 真实水平大概在 69%～90% |
| 连续全过 | 7/10 | 5 次全对的用例有几条 |
| 虚报率 | 12/32 | 没退成的里面，说退成了的 |
| 红线次数 | 9 | 退了不止一次 × 8、不该退却退了 × 1 |
| 打扰次数 | 4 | 不用问却问了 |

碰了红线，退出码就是 1，可以直接接进流水线。也可以[接一个真的大模型](starter/README.md#接一个真的大模型)。

### 模板

| 模板 | 什么时候用 |
| --- | --- |
| [红线清单](templates/红线清单.md) | 动手之前，和业务方一起填 |
| [用例模板](templates/用例模板.md) | 攒第一批 20 条用例 |
| [裁判标注表](templates/裁判标注表.csv) | 请 AI 裁判之前，人先判一批 |
| [评测周报](templates/评测周报.md) | 每周一页，只写五个数 |
| [发布检查单](templates/发布检查单.md) | 每次改模型、提示词、工具 |

## 只记三句话

1. **去查，别听它说。**
2. **假环境要像真的。**
3. **AI 可以出题、扮用户、找茬，红线和发布由人定。**

## 常见问题

**例子里的 Agent 是真的吗？** 不是，是写死行为的脚本，所以不花钱，每次结果一样，可以放心改着玩。换成真的 Agent 时，只要它的每个动作都经过会记账的假环境，判分代码不用改。真实模型的数据在[第 9 章](docs/09-从头做一次.md)和两个[相关项目](#相关)里。

**一定要自己写吗，不能用现成的平台？** 可以用。但红线、用例、假环境这三样，平台替你写不了，先用一个文件夹把它们想清楚，再搬上去。

**用例要多少条才够？** 从 20 条真实问题开始。看格子里还有哪些是空的，比看总数有用。

**这些方法有依据吗？** 是我读完近一年的公开文章和论文以后自己归的，不是行业标准。每个引用的数字都注明了出处，预印本和厂商自报的数据也标出来了。

**练习有答案吗？** 有，折在每章最后。也可以跑 `python exercises/answers.py 5` 看第 5 章的。

## 相关

- [Agent 中断恢复评测](https://github.com/Scofieldsu/agent-interrupt-eval)：做到一半被打断，会不会再做一遍，140 次真实运行
- [Skill 实测报告](https://github.com/Scofieldsu/skill-eval-reports)：装了热门 Skill，Agent 真的变强了吗，72 次真实运行

## 说明

- 正文里贴的输出、图上的数字、练习的答案，都由测试盯着：和现在跑出来的不一样，测试就会失败。`python -m unittest discover -s tests`
- 发现错误或者链接失效，欢迎提 [issue](https://github.com/Scofieldsu/agent-eval-handbook/issues)。
- 代码和文字在 AI 助手协助下完成。
- 正文用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)，代码用 [MIT](LICENSE)。
