# sample-lab

写完一道题，手里有十几组 `.in` 和 `.out`，我想一次跑完，答错了还能直接看到哪一行不对。这个小脚本就做这件事。

[下载 ZIP](https://github.com/wanghuimin78/sample-lab/archive/refs/heads/main.zip) 后解压，在 `sample_lab.py` 旁边打开终端。只需要 Python 3.10 或更高版本。脚本会直接运行你指定的程序，没有沙箱，请只跑自己信任的代码。

## 两条命令看懂它

先用[加法程序](examples/add.py)跑完[三组数据](examples/sums)。

```bash
python -B sample_lab.py --dir examples/sums -- python -B examples/add.py
```

```text
[01.in] PASS
[02.in] PASS
[03.in] PASS
3/3 passed
```

再故意把 `3 + 4` 的答案写成 `8`。不用改文件，直接让 Python 打印一个 8 就行。

```bash
python -B sample_lab.py examples/add.in examples/add.out -- python -c "print(8)"
```

```text
WRONG ANSWER
line 1
- expected b'7'
+ actual   b'8'
```

`-` 是标准答案，`+` 是你的输出。保留 `b'…'` 这种写法是为了看清空格。比如 `b'7 '` 和 `b'7'` 差了一个尾空格，直接打印很容易看漏。

## 换成自己的程序

`--` 左边放数据，右边照平时的方式运行程序。比如把自己的 C++ 加法解法存成 `solution.cpp`，编译一次就能测整个目录。

```bash
g++ -std=c++17 -O2 solution.cpp -o solution.exe
python -B sample_lab.py --dir examples/sums -- ./solution.exe
```

如果只有[第三组](examples/sums/03.in)挂了，先看看两个加数的类型。`2000000000 + 2000000000` 会超出 32 位有符号整数范围。两个变量都是 `int` 时，写成 `long long ans = a + b;` 也可能溢出，可以改成 `long long ans = 1LL * a + b;`。

只想重跑出错的那组，可以直接给出两个文件名。

```bash
python -B sample_lab.py examples/sums/03.in examples/sums/03.out -- ./solution.exe
```

写 Python 也一样，换成 `python -B sample_lab.py case.in case.out -- python solution.py` 即可。

## 手里的文件怎么配对？

| 文件名举例 | 选项 |
| --- | --- |
| `01.in` 和 `01.out` | `--dir cases`，按文件名排序 |
| `input1.txt` 和 `output1.txt` | `--usaco cases`，按编号排序 |
| `gift1.in1` 和 `gift1.ou1` | `--usaco cases`，保留原名就行 |

每次只读一层目录，区分大小写。缺一份答案就会在开跑前报错。如果用的是[旧版 USACO 数据](https://github.com/wanghuimin78/OI-Public-Library/blob/master/USACO-INDEX.md)，有些题本来就缺文件，可以先单独跑配齐的那几组。程序要走标准输入输出，额外词典需要自己准备。

<details>
<summary>比较规则、超时和退出码</summary>

只比较标准输出。CRLF 和 LF 当成相同换行，空格和末尾换行照常比较。没有浮点容差或特殊判题。标准错误会单独显示。

每组默认限时 2 秒。可写成 `python -B sample_lab.py --timeout 5 --dir cases -- ./solution.exe`。答错、异常退出或超时后会继续跑下一组，最后返回第一次失败的退出码。文件或启动错误会立即停止。

`0` 通过，`1` 答案不同，`2` 参数、文件或启动错误，`3` 程序异常退出，`124` 超时。

脚本直接启动子进程，继承当前目录和权限。不要运行批处理文件。超时只终止直接子进程，后代进程占用管道时仍可能等待。输入和输出都放在内存里，适合小数据。

在可写的项目目录下运行 `python -B -m unittest -v` 可执行测试。[查看自动测试](https://github.com/wanghuimin78/sample-lab/actions/workflows/check.yml)

</details>

我建议把找到的反例也存成一对 `.in` 和 `.out`。下次改代码，它就能跟着原来的样例一起跑。手头没有数据，可以拿 [8 道 OI 练习](https://github.com/wanghuimin78/code) 里某道题的 `cases` 目录试试。

遇到误判时，欢迎[贴出能公开的最小样例](https://github.com/wanghuimin78/sample-lab/issues)，附上命令和实际输出。

作者 [bias_concrete](https://github.com/wanghuimin78) · [MIT](LICENSE) · 编写脚本、测试和文档时用到了 AI。
