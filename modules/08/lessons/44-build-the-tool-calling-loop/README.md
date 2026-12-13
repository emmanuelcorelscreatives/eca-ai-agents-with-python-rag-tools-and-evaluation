# 44. Build the Tool-Calling Loop

[Course index](../../../../README.md)

## Learning objective

Parse, validate and dispatch proposed calls and return typed tool results.

## Materials

- [tool_loop.py](resources/01-tool_loop.py) — A runnable, network-free Python example of one proposed call, validated dispatch, typed tool output, and a model continuation. The request and tool-result shapes follow the Responses function-calling interface. ([developers.openai.com](https://developers.openai.com/api/docs/guides/function-calling?utm_source=openai))

## Check your understanding

A proposed call becomes a typed application operation, not direct model execution.

## Next lesson

Next, reject any operation outside the approved dispatcher.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [tool_loop.py](practice/tool_loop.py)
