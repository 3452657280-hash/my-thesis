"""论文全文查重风险与规范性核对脚本。"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


def clean_md(txt: str) -> str:
    txt = re.sub(r"<!--.*?-->", "", txt, flags=re.S)
    txt = re.sub(r"!\[.*?\]\(.*?\)", "", txt)
    txt = re.sub(r"```.*?```", "", txt, flags=re.S)
    return txt


def main():
    kaiti_raw = (ROOT / "01_开题报告.md").read_text(encoding="utf-8")
    # 去掉开题报告的参考文献部分再比对正文自引重复
    kaiti_body = kaiti_raw.split("## 六、参考文献")[0]
    kaiti_clean = re.sub(r"\s+", "", clean_md(kaiti_body))

    trans_raw = (ROOT / "论文" / "外文翻译_Bahr2025_KG-RAG_FMEA.md").read_text(encoding="utf-8")
    trans_clean = re.sub(r"\s+", "", clean_md(trans_raw))

    files = sorted((ROOT / "论文").glob("0[0-9]_*.md"))
    print("=== 1. 各章节字数与对开题报告/外文翻译的 13 字连续重合核查 ===")
    tot = 0
    body_tot = 0
    dup_kaiti_tot = 0
    dup_trans_tot = 0
    chap_texts = {}

    for f in files:
        c = clean_md(f.read_text(encoding="utf-8"))
        z = re.sub(r"\s+", "", c)
        zh = re.findall(r"[\u4e00-\u9fff]", c)
        chap_texts[f.name] = z

        is_ref = f.name.startswith("08_")
        mk = [False] * len(z)
        mt = [False] * len(z)
        if not is_ref:
            for i in range(max(0, len(z) - 12)):
                g = z[i : i + 13]
                if g in kaiti_clean:
                    for j in range(i, i + 13):
                        mk[j] = True
                if g in trans_clean:
                    for j in range(i, i + 13):
                        mt[j] = True
        dk = sum(mk)
        dt = sum(mt)
        print(
            f"{f.name:24s} | 非空字符:{len(z):5d} | 汉字:{len(zh):5d} | "
            f"与开题重合:{dk:4d} ({dk/max(1,len(z))*100:4.1f}%) | "
            f"与译文重合:{dt:4d} ({dt/max(1,len(z))*100:4.1f}%)"
        )
        tot += len(z)
        if f.name[:2] in {"01", "02", "03", "04", "05", "06", "07"}:
            body_tot += len(z)
            dup_kaiti_tot += dk
            dup_trans_tot += dt

    print(
        f"合计: 全文非空字符={tot}, 第1-7章正文={body_tot}, "
        f"正文与开题重合={dup_kaiti_tot} ({dup_kaiti_tot/body_tot*100:.2f}%), "
        f"正文与外文翻译重合={dup_trans_tot} ({dup_trans_tot/body_tot*100:.2f}%)"
    )

    # 2. 检查章节内部/跨章节的 20 字以上完全重复片段
    print("\n=== 2. 论文内部跨章节 ≥20 字连续重复片段核查 ===")
    body_names = [f.name for f in files if f.name[:2] in {"00", "01", "02", "03", "04", "05", "06", "07"}]
    seen_hits = set()
    for idx, n1 in enumerate(body_names):
        z1 = chap_texts[n1]
        for n2 in body_names[idx + 1 :]:
            z2 = chap_texts[n2]
            i = 0
            while i <= len(z1) - 20:
                if z1[i : i + 20] in z2:
                    end = i + 20
                    while end < len(z1) and z1[i : end + 1] in z2:
                        end += 1
                    seg = z1[i:end]
                    if seg not in seen_hits:
                        seen_hits.add(seg)
                        print(f"  [{n1} <-> {n2}] ({len(seg)}字): {seg}")
                    i = end
                else:
                    i += 1
    if not seen_hits:
        print("  无跨章节 ≥20 字连续重复片段。")

    # 3. 检查参考文献引用顺序与覆盖率
    print("\n=== 3. 参考文献引用编号与顺序核查 ===")
    body_ordered = "".join(
        clean_md((ROOT / "论文" / f"0{k}_{name}").read_text(encoding="utf-8"))
        for k, name in [
            (1, "第1章_绪论.md"),
            (2, "第2章_相关技术.md"),
            (3, "第3章_需求分析.md"),
            (4, "第4章_总体设计.md"),
            (5, "第5章_关键技术与实现.md"),
            (6, "第6章_测试与实验.md"),
            (7, "第7章_总结与展望.md"),
        ]
    )
    cites = []
    for m in re.finditer(r"\[(\d+(?:\s*[-–,，]\s*\d+)*)\]", body_ordered):
        part = m.group(1)
        # 排除区间如 [51.3%, 77.1%] 或 [27,46]：检查前面是否是百分比或 CI
        ctx = body_ordered[max(0, m.start() - 15) : m.end() + 5]
        if "%" in ctx or "CI" in ctx:
            continue
        nums = [int(x) for x in re.findall(r"\d+", part)]
        if all(1 <= x <= 30 for x in nums):
            for x in nums:
                if x not in cites:
                    cites.append(x)
    print("  首次出现顺序:", cites)
    print("  是否严格等于 1..30:", cites == list(range(1, 31)))

    # 4. 检查第1章与开题报告的具体连续重合句子（≥25字）
    print("\n=== 4. 第1章与开题报告 ≥25 字连续重合句子明细 ===")
    z_ch1 = chap_texts["01_第1章_绪论.md"]
    i = 0
    cnt = 0
    while i <= len(z_ch1) - 25:
        if z_ch1[i : i + 25] in kaiti_clean:
            end = i + 25
            while end < len(z_ch1) and z_ch1[i : end + 1] in kaiti_clean:
                end += 1
            cnt += 1
            print(f"  #{cnt:02d} ({end-i}字): {z_ch1[i:end]}")
            i = end
        else:
            i += 1


if __name__ == "__main__":
    main()
