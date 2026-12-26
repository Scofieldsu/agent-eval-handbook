"""第 4 章：假环境要像真的。

一个插件要用两样东西，却忘了声明其中一样。真系统没声明就不给，还会抛错；
错误又被插件自己的「容错」吞掉了。宽松的假环境要什么给什么，测试全过，功能从来没生效。
"""
from shop import table


class RealHost:
    """真系统：只给声明过的东西。"""

    def __init__(self, declared):
        self._declared, self.skills = set(declared), []

    def get(self, name):
        if name not in self._declared:
            raise PermissionError(f"没有声明依赖 {name}")
        return {"files": ["refund.md", "ship.md"], "registry": self.skills}[name]


class LooseFake(RealHost):
    """宽松的假环境：不检查声明。写起来省事，也最容易骗过自己。"""

    def get(self, name):
        self._declared.add(name)
        return super().get(name)


class StrictFake(RealHost):
    """严格的假环境：真系统会拒绝的，它也拒绝。"""


class Plugin:
    declares = ["files"]                    # 漏了 registry

    def start(self, host) -> None:
        try:
            for f in host.get("files"):
                host.get("registry").append(f)
        except Exception:                   # 「容错」：出错也不能影响主程序。结果谁都不知道它坏了
            pass


class FixedPlugin(Plugin):
    declares = ["files", "registry"]


def skills_after_start(plugin_cls, host_cls) -> list:
    host = host_cls(plugin_cls.declares)
    plugin_cls().start(host)
    return host.skills


def agrees_with_real(fake_cls) -> bool:
    """给假环境也写一条测试：同样的用法，它和真系统的结果必须一致。"""
    return all(skills_after_start(p, fake_cls) == skills_after_start(p, RealHost) for p in (Plugin, FixedPlugin))


if __name__ == "__main__":
    rows = []
    for name, host in (("宽松假环境", LooseFake), ("严格假环境", StrictFake), ("真系统", RealHost)):
        rows.append([name, len(skills_after_start(Plugin, host)), len(skills_after_start(FixedPlugin, host)),
                     "-" if host is RealHost else ("一致" if agrees_with_real(host) else "不一致")])
    print(table(["环境", "漏声明的插件注册了几个", "修好后注册了几个", "和真系统"], rows))
