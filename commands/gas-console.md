---
description: 打开 Google Agent Stack 本地控制台（体检状态、Flow 点数、Agent 同步一览）
---

启动 Google Agent Stack 本地控制台并把链接发给用户：

1. 运行 `python3 ${CLAUDE_PLUGIN_ROOT}/skills/google-agent-stack/scripts/console.py`（后台运行，不要阻塞）。
2. 控制台地址是 `http://127.0.0.1:7788`（如端口被占用，用脚本输出的实际端口）。以 Markdown 链接形式发给用户，例如 [Google Agent Stack 控制台](http://127.0.0.1:7788)。
3. 告诉用户：页面上的「运行体检」会调用真实 doctor.py；密钥填写和浏览器授权仍然由用户本人完成，控制台只读、不执行任何写操作或扣费操作。
4. 如果用户想停止控制台，找到对应的 python3 console.py 进程并结束它。
