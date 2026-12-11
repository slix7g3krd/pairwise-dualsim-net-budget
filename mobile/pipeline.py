"""业务流水线：对一批记录做快速汇总标注。

接口约定：
- prepare(items)：可选的批量预处理。
- process(batch, options=None)：处理一批业务记录，返回与 batch 等长的结果列表。
- reset()：清理跨批状态。
"""

_LABELS = 8

# prepare() 的预处理缓存：对同一批输入（按对象身份判断）直接复用结果。
_prepared_batch = None
_prepared_results = None


def _compute(batch):
    return [{"label": sum(item["values"]) % _LABELS} for item in batch]


def prepare(items):
    """可选的批量预处理：提前计算结果，供后续 process 复用。"""
    global _prepared_batch, _prepared_results
    if items is None:
        return
    _prepared_batch = items
    _prepared_results = _compute(items)


def process(batch, options=None):
    """处理一批业务记录，返回与 batch 等长的结果列表。"""
    if not batch:
        return []
    if batch is _prepared_batch:
        # 返回浅拷贝，避免调用方修改污染缓存。
        return list(_prepared_results)
    return _compute(batch)


def reset():
    """清理跨批状态。"""
    global _prepared_batch, _prepared_results
    _prepared_batch = None
    _prepared_results = None
