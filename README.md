# sample-lab · 竞赛样例自测

[![自动测试](https://github.com/wanghuimin78/sample-lab/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/wanghuimin78/sample-lab/actions/workflows/check.yml)

提交代码前，在本地跑单组样例或整套 OI 测试数据。输出正确会看到 `PASS`，答错时会看到**第一处不同的行号、期望值和实际值**。

**Python 3.10+ · 无第三方依赖**　[下载 ZIP](https://github.com/wanghuimin78/sample-lab/archive/refs/heads/main.zip) · [查看样例](examples)

## 先跑一次加法

解压后，在包含 `sample_lab.py` 的目录打开终端，运行

```bash
python -B sample_lab.py --timeout 2 examples/add.in examples/add.out -- python -B examples/add.py
```

程序读入 `3 4`，输出 `7`，与答案一致，终端显示 `PASS`。如果程序算出了 `8`，你会看到

```text
WRONG ANSWER
line 1
- expected b'7'
+ actual   b'8'
```

## 一次跑完整个目录

运行 [三组加法数据](examples/sums)，分别检查普通加法、正负抵消和超过 32 位有符号整数上限的结果。

```bash
python -B sample_lab.py --dir examples/sums -- python -B examples/add.py
```

```text
[01.in] PASS
[02.in] PASS
[03.in] PASS
3/3 passed
```

**用自己的 C++17 代码。** 把加法程序保存为 `solution.cpp`，编译后让工具逐个启动它。第三组的结果是 4000000000，记得在做加法前使用 64 位整数。

```bash
g++ -std=c++17 -O2 solution.cpp -o solution.exe
python -B sample_lab.py --dir examples/sums -- ./solution.exe
```

- 每个目录放一道题。只读取当前层，按文件名排序，区分大小写，使用同名的 `.in` 和 `.out`。空目录或缺少配对文件会在运行前报错。
- `--timeout` 按每组单独计算。答错、程序异常或超时后仍测试后续数据，最终返回第一组失败的退出码。文件或启动错误立即退出。
- 想挑战更难的题？打开 [OI 山地训练营](https://github.com/wanghuimin78/code#readme)，用任意一道题的 `cases` 目录替换 `examples/sums`，再换成对应题目的程序。

## 直接使用旧版 USACO 数据

在 [资料库的 USACO 索引](https://github.com/wanghuimin78/OI-Public-Library/blob/master/USACO-INDEX.md) 选一道题，将该题的测试文件放到本地 `cases` 目录。先编译你自己的对应解法，确保使用标准输入输出。

```bash
python -B sample_lab.py --usaco cases -- ./solution.exe
```

`--usaco` 按编号顺序匹配 `input1.txt` 与 `output1.txt`，或 `gift1.in1` 与 `gift1.ou1`。不递归，不运行目录中的旧程序。缺少任意一侧时停止并报告文件名。可以用单组模式检查已有配对。工具不会自动提供额外词典、文件重定向或特殊判题。

## 换成自己的题目

把输入保存为 `case.in`，标准答案保存为 `case.out`，和自己的解题程序 `solution.py` 一起放在项目根目录。

```bash
python -B sample_lab.py case.in case.out -- python -B solution.py
```

`--` 前是输入和答案，后面是运行程序的命令。路径含空格时加双引号。工具没有沙箱，只运行你信任的程序。

## 倡议 · 把错例留下来

样例通过只说明这一组输入通过了。试着补一组边界数据，每次修复后再跑一遍。遇到工具误判，欢迎在 [Issues](https://github.com/wanghuimin78/sample-lab/issues) 附上最小输入、期望输出和实际结果。请遵守比赛规则，避免公开未获授权的题面和数据。

## 设计和限制

用 subprocess 参数列表直接启动，关闭 shell。输入按字节送入标准输入。只比较标准输出，将 CRLF 转成 LF，保留空格及末尾换行。首处差异标明行号，减号表示期望，加号表示实际，字节转义显示不可见字符。标准错误另行显示。

退出码 0 通过，1 输出不同，2 参数、文件或启动错误，3 子进程异常退出（显示原码），124 超时。默认限时 2 秒，启动耗时可能另计。

只运行可信程序，避免批处理。没有沙箱，程序继承当前权限和工作目录。超时只终止直接子进程，后代持有管道可能造成等待。输入输出全放内存，适用于小样例，无浮点容差。

## 测试和许可

在项目根目录运行 `python -B -m unittest -v`。单元测试和命令行集成测试只使用项目内自动创建、清理的临时数据，需要项目目录可写。

代码、测试和文档有 AI 辅助。采用 MIT 许可，详见 [LICENSE](LICENSE)。测试覆盖有限，发布前请复核。

