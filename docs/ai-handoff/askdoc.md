# askdoc · AI 历史参考

askdoc 已暂停迭代。以下入口用于追溯设备点检的既有条款格式。源码固定于 `lanxinova/askdoc@9e2da822b95d4d0f04e20621af9253a5a7e0f796`。

- 命令行使用 `ask_doc.py clauses`，`clause_store.py` 处理版本快照、引用、差异和检索，`examples/clauses/` 提供虚构双版本示例。
- 设备点检消费的引用字段包含 `document_id`、`version`、`clause_id`、`page` 和 `text`。设备任务冻结生成时引用。联验流程和模型验证边界见 [PP-121](../../progress/logs/2026-11-30-PP-121-clauses.md)。
- 在参考仓运行 `python -m unittest discover -s tests -v` 可复跑条款用例。真实 Ollama 检索效果待验证。参考入口见 [固定源码](https://github.com/lanxinova/askdoc/tree/9e2da822b95d4d0f04e20621af9253a5a7e0f796)。
