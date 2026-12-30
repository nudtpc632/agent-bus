"""受控记忆桥：受控、按需、带来源、可撤销；中枢不拥有、不拷贝私有记忆。"""

from dataclasses import dataclass, field
from typing import Any


class NamespaceLockedError(KeyError):
    """未绑定的命名空间不可访问——打通≠吞并。"""


@dataclass(frozen=True)
class BridgeView:
    value: Any
    source_link: str


@dataclass(frozen=True)
class Receipt:
    id: str
    namespace: str
    keys: tuple[str, ...]
    source_link: str
    revocable: bool = True


def source_link_for(namespace: str, key: str) -> str:
    adapter = namespace.split(":/")[0]
    area = namespace.split("/")[-1]
    if area == "preferences":
        area = "pref"
    return f"{adapter}://{area}/{key}"


class MemoryBridge:
    """只持有对各 Adapter 私有 store 的引用与来源/回执元数据，不落盘私有值。"""

    def __init__(self):
        self._stores: dict[str, dict] = {}
        self._receipts: dict[str, Receipt] = {}
        self._links: list[str] = []
        self._counter = 0

    def bind(self, namespace: str, store: dict) -> None:
        self._stores[namespace] = store

    def _store(self, namespace: str) -> dict:
        if namespace not in self._stores:
            raise NamespaceLockedError(f"namespace not bound: {namespace}")
        return self._stores[namespace]

    def read(self, namespace: str, key: str) -> BridgeView:
        value = self._store(namespace)[key]
        link = source_link_for(namespace, key)
        self._links.append(link)
        return BridgeView(value=value, source_link=link)

    def write(self, namespace: str, key: str, value: Any, source_link: str) -> Receipt:
        return self.write_batch(namespace, {key: value}, source_link)

    def write_batch(self, namespace: str, items: dict[str, Any], source_link: str) -> Receipt:
        store = self._store(namespace)
        store.update(items)
        self._counter += 1
        receipt = Receipt(
            id=f"rcpt-{self._counter}",
            namespace=namespace,
            keys=tuple(items.keys()),
            source_link=source_link,
            revocable=True,
        )
        self._receipts[receipt.id] = receipt
        return receipt

    def revoke(self, receipt_id: str) -> bool:
        receipt = self._receipts.get(receipt_id)
        if receipt is None:
            return False
        store = self._stores.get(receipt.namespace, {})
        for key in receipt.keys:
            store.pop(key, None)
        return True

    def hub_state(self) -> dict:
        """中枢可持久化的视图：只有来源链接与回执元数据，绝无私有数据值。"""
        return {
            "namespaces": sorted(self._stores),
            "source_links": list(self._links),
            "receipts": [vars(r) for r in self._receipts.values()],
        }
