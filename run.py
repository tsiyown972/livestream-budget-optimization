"""重新计算样例数据，校验结果，生成离线看板。"""
import base64
import gzip
import json
from io_case import ROOT, DATA, OUT, get
import live


def build():
    tables = {path.stem: get(path) for path in sorted(OUT.glob("03_*.csv"))}
    for key in ['rooms']:
        tables[key] = get(DATA / (key + ".csv"))
    raw = json.dumps(tables, ensure_ascii=False, separators=(",", ":")).encode()
    payload = base64.b64encode(gzip.compress(raw, mtime=0)).decode("ascii")
    template = (ROOT / "report.template").read_text(encoding="utf-8")
    assert template.count("__DATA__") == 1
    html = template.replace("__DATA__", payload)
    (ROOT / "index.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("请关闭 Python -O 模式后运行")
    result = live.run()
    assert result == [1143, 218, 5025, 27, 0.635], result
    build()
    print("PASS", result)
