from fake_useragent import UserAgent
import time
import requests

proxy_ip_api_url = "http://58ip.top/api/get?token=6ef697151e50daf2cfbf7ac4f68719&number=50&type=https&format=1"
headers={'User-Agent':UserAgent().random}
def parse_proxies(raw: str):
    """把接口返回的 text 解析成 ['ip:port', ...]，按你接口实际格式调整。"""
    raw = raw.strip()
    result = []
    # 情况1：每行一个 ip:port
    for line in raw.splitlines():
        line = line.strip().strip(",")
        if not line:
            continue
        # 有些接口返回 "ip:port,ip:port" 或 JSON，这里做个兜底
        if "," in line and ":" in line and "{" not in line:
            result.extend([x.strip() for x in line.split(",") if x.strip()])
        elif ":" in line and "{" not in line:
            result.append(line)
    return result


def check_proxy(proxy: str, timeout=5) -> bool:
    """校验代理是否可用。"""
    proxies = {"http": proxy, "https": proxy}
    try:
        r = requests.get(
            "http://httpbin.org/ip",   # 用 http 目标，避免 https 隧道额外干扰
            proxies=proxies,
            timeout=timeout,
            headers={"User-Agent": UserAgent().random},
        )
        if r.status_code == 200:
            # 可选：确认返回的 ip 确实是代理 ip
            return True
    except Exception:
        return False
    return False


def get_usable_proxy(max_rounds=20, per_round_sleep=2, check_timeout=5) -> dict:
    """
    循环取代理，直到拿到一个可用代理，返回 proxies dict。
    拿不到就抛异常（避免主流程拿到空值继续跑）。
    """
    ua_headers = {"User-Agent": UserAgent().random}

    for round_i in range(1, max_rounds + 1):
        try:
            api_res = requests.post(proxy_ip_api_url, headers=ua_headers, timeout=10)
            api_res.raise_for_status()
            raw = api_res.text
        except Exception as e:
            print(f"[{round_i}] 取代理接口失败: {e}")
            time.sleep(per_round_sleep)
            continue

        candidates = parse_proxies(raw)
        if not candidates:
            print(f"[{round_i}] 代理接口无有效返回: {raw[:100]!r}")
            time.sleep(per_round_sleep)
            continue

        # 接口一次给 5 个，逐个校验，第一个可用就返回
        for ip_port in candidates:
            # 关键：前缀用 http://，不要 https://
            proxy = ip_port if ip_port.startswith("http") else "http://" + ip_port
            if check_proxy(proxy, timeout=check_timeout):
                print(f"[{round_i}] 找到可用代理: {proxy}")
                return {"http": proxy, "https": proxy}
            else:
                print(f"[{round_i}] 代理不可用: {proxy}")

        time.sleep(per_round_sleep)

    raise RuntimeError(f"连续 {max_rounds} 轮未取到可用代理")

