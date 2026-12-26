<div align="center">

<h1>Agent 评测实战手册</h1>

<p><b>Agent 说做完了，怎么知道真的做完了？</b><br>七章，每章一个不用装依赖、不用 API key 就能跑的例子。</p>

<p>
  <a href="https://github.com/Scofieldsu/agent-eval-handbook/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/Scofieldsu/agent-eval-handbook/ci.yml?branch=main&style=flat-square&label=examples" alt="例子测试状态"></a>
  <img src="https://img.shields.io/badge/Python-%E2%89%A53.10-3776ab?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/dependencies-0-22c55e?style=flat-square" alt="零依赖">
  <img src="https://img.shields.io/badge/text-CC_BY_4.0-64748b?style=flat-square" alt="正文 CC BY 4.0">
</p>

</div>

写给要给 AI Agent 把关的测试、研发和产品。不讲榜单，不推荐平台，只讲六件事怎么落地，外加一件容易被忽略的：多跑几次。

## 目录

| 章 | 一句话 | 例子 |
| --- | --- | --- |
| [1. 看做了什么，不看说了什么](docs/01-看做了什么.md) | 说「已退款」不算，账本里有才算 | [`01_outcome.py`](examples/01_outcome.py) |
| [2. 先定绝不能犯的错](docs/02-先定绝不能犯的错.md) | 平均分 0.96 的版本，可能一次都不能发 | [`02_red_lines.py`](examples/02_red_lines.py) |
| [3. 用例两头来](docs/03-用例两头来.md) | 业务往下拆，真实失败往上补 | [`03_two_sources.py`](examples/03_two_sources.py) |
| [4. 假环境要像真的](docs/04-假环境要像真的.md) | 测试全绿，功能从来没生效 | [`04_strict_fake.py`](examples/04_strict_fake.py) |
| [5. AI 裁判先校准再上岗](docs/05-裁判先校准.md) | 一致率 90% 的裁判，放过了一半的坏回复 | [`05_calibrate_judge.py`](examples/05_calibrate_judge.py) |
| [6. 找新问题和打分，分开做](docs/06-找问题和打分分开.md) | 探索只交问题，不算分 | [`06_explore_vs_score.py`](examples/06_explore_vs_score.py) |
| [7. 多跑几次](docs/07-多跑几次.md) | 单次 75%，5 次全过只有 23.7% | [`07_repeat.py`](examples/07_repeat.py) |

另有[第一周清单](docs/08-第一周清单.md)、[名词表](docs/名词表.md)和[延伸阅读](docs/延伸阅读.md)。

## 跑例子

```bash
git clone https://github.com/Scofieldsu/agent-eval-handbook.git
cd agent-eval-handbook
python examples/01_outcome.py
python -m unittest discover -s tests   # 顺便检查正文里贴的输出是不是最新的
```

例子里的 Agent 都是写死行为的脚本，不调用模型，所以结果每次一样。换成真的 Agent 时，只要它的每个动作都经过 [`shop.py`](examples/shop.py) 里那种会记账的假环境，判分代码不用改。

## 只记三句话

1. **去查，别听它说。**
2. **假环境要像真的。**
3. **AI 可以出题、扮用户、找茬，红线和发布由人定。**

## 说明

- 六条方法是我读完近一年的公开文章以后自己归的，不是行业标准。数字都注明了出处，预印本和厂商自报的数据也标出来了。
- 发现错误或者链接失效，欢迎提 [issue](https://github.com/Scofieldsu/agent-eval-handbook/issues)。
- 正文用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)，代码用 [MIT](LICENSE)。
