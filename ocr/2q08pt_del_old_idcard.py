import csv

def filter_original(original_path, result_path, out_path="filtered.csv"):
    # 1. 读出结果数据里所有的 id
    result_ids = set()
    with open(result_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, skipinitialspace=True, restval="")
        for row in reader:
            idcard = (row.get("id") or "").strip()
            if idcard:
                result_ids.add(idcard)

    print(f"结果数据中共有 {len(result_ids)} 个 id")

    # 2. 过滤原始数据
    kept, removed = [], []
    with open(original_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, skipinitialspace=True, restval="")
        fieldnames = ["name", "id"]
        for row in reader:
            name = (row.get("name") or "").strip()
            idcard = (row.get("id") or "").strip()
            if not name and not idcard:
                continue
            if idcard in result_ids:
                removed.append((name, idcard))
            else:
                kept.append({"name": name, "id": idcard})

    # 3. 写出过滤后的原始数据
    with open(out_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(kept)

    print(f"原始数据去重后剩余 {len(kept)} 条，剔除 {len(removed)} 条")
    for name, idcard in removed:
        print(f"  剔除: {name} / {idcard}")
    return kept, removed


if __name__ == "__main__":
    filter_original("original.csv", "result.csv", "original_filtered.csv")