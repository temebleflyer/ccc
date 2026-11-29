import ddddocr
import sys
import os
import random
import datetime
import hashlib
import base64
import time
import json
import requests
import csv, os
from fake_useragent import UserAgent

proxy_ip_api_url = "http://58ip.top/api/get?token=6ef697151e50daf2cfbf7ac4f68719&number=50&type=https&format=1"
headers={'User-Agent':UserAgent().random}
ocr = ddddocr.DdddOcr()
proxies = None
surnames = [  # 百家姓
    "赵", "钱", "孙", "李", "周", "吴", "郑", "王",
    "冯", "陈", "褚", "卫", "蒋", "沈", "韩", "杨",
    "朱", "秦", "尤", "许", "何", "吕", "施", "张",
    "孔", "曹", "严", "华", "金", "魏", "陶", "姜",
    "戚", "谢", "邹", "喻", "柏", "水", "窦", "章",
    "云", "苏", "潘", "葛", "奚", "范", "彭", "郎",
    "鲁", "韦", "昌", "马", "苗", "凤", "花", "方",
    "俞", "任", "袁", "柳", "酆", "鲍", "史", "唐",
    "费", "廉", "岑", "薛", "雷", "贺", "倪", "汤",
    "滕", "殷", "罗", "毕", "郝", "邬", "安", "常",
    "乐", "于", "时", "傅", "皮", "卞", "齐", "康",
    "伍", "余", "元", "卜", "顾", "孟", "平", "黄",
    "和", "穆", "萧", "尹", "姚", "邵", "湛", "汪",
    "祁", "毛", "禹", "狄", "米", "贝", "明", "臧",
    "计", "伏", "成", "戴", "谈", "宋", "茅", "庞",
    "熊", "纪", "舒", "屈", "项", "祝", "董", "梁",
    "杜", "阮", "蓝", "闵", "席", "季", "麻", "强",
    "贾", "路", "娄", "危", "江", "童", "颜", "郭",
    "梅", "盛", "林", "刁", "钟", "徐", "邱", "骆",
    "高", "夏", "蔡", "田", "樊", "胡", "凌", "霍",
]

words = [
    # 自然/五行
    "火", "木", "金", "土", "王", "田", "日", "月", "星", "云",
    "雨", "风", "雷", "电", "雪", "花", "草", "树", "鸟", "鱼",
    "虫", "马", "牛", "羊", "猪", "狗", "猫", "鸡", "鸭", "鹅",
    # 情绪/状态
    "好", "坏", "美", "丑", "爱", "恨", "情", "仇", "喜", "怒",
    "哀", "乐", "高", "低", "快", "慢", "新", "旧", "有", "无",
    "多", "少", "上", "下", "左", "右", "前", "后", "里", "外",
    "东", "南", "西", "北", "中", "国", "家", "乡", "村", "镇",
    # 地点/设施
    "市", "街", "道", "房", "屋", "楼", "堂", "馆", "所", "厂",
    "学", "校", "医", "院", "商", "店", "银", "行", "邮", "局",
    "车", "船", "飞", "机", "铁", "路", "公", "交", "警", "察",
    # 军事/科技/文化
    "军", "队", "战", "士", "武", "器", "枪", "炮", "弹", "药",
    "科", "技", "文", "化", "教", "育", "体", "育", "运", "动",
    "音", "乐", "歌", "曲", "舞", "蹈", "戏", "剧", "电", "影",
    "电", "视", "书", "报", "杂", "志", "网", "络", "游", "戏",
    # 生活/经济
    "吃", "喝", "玩", "乐", "衣", "食", "住", "行", "钱", "财",
    "工", "作", "学", "习", "劳", "动", "休", "息", "睡", "觉",
    "梦", "想", "希", "望", "失", "望", "快", "乐", "悲", "伤",
    "成", "功", "失", "败", "安", "全", "危", "险", "健", "康",
    "疾", "病", "死", "亡", "生", "命", "时", "间", "空", "间",
    # 物理/感知
    "长", "短", "远", "近", "深", "浅", "宽", "窄", "厚", "薄",
    "冷", "热", "温", "暖", "凉", "爽", "干", "湿", "软", "硬",
    "光", "明", "阴", "暗", "黑", "白", "红", "黄", "蓝", "绿",
    "紫", "灰", "粉", "棕", "橙", "颜", "色", "形", "状", "大",
    "小", "方", "圆", "扁", "平", "立", "体", "直", "弯", "曲",
    "线", "段", "点", "面", "角", "度", "距", "离", "速", "度",
    "加", "减", "乘", "除", "百", "分", "比", "数", "量", "单",
    "位", "重", "量", "质", "量", "时", "间", "频", "率", "周",
    # 科学/人文学科
    "期", "规", "律", "自", "然", "科", "学", "物", "理", "化",
    "学", "生", "物", "地", "理", "历", "史", "政", "治", "经",
    "济", "法", "律", "心", "理", "哲", "学", "宗", "教", "信",
    "仰", "道", "德", "品", "质", "素", "养", "能", "力", "才",
    "华", "智", "慧", "知", "识", "学", "问", "思", "考", "判",
    "断", "推", "理", "决", "策", "计", "划", "组", "织", "协",
    "调", "沟", "通", "表", "达", "领", "导", "管", "理", "创",
    "新", "发", "展", "进", "步", "改", "革", "开", "放", "保",
    # 社会/环保/政治
    "护", "环", "境", "资", "源", "节", "约", "利", "用", "可",
    "持", "续", "发", "展", "社", "会", "主", "义", "共", "产",
    "主", "义", "民", "主", "自", "由", "平", "等", "公", "正",
    "法", "治", "纪", "律", "尊", "严", "权", "益", "责", "任",
    "义", "务", "权", "利", "利", "益", "价", "值", "观", "念",
    # 心理/人际关系
    "意", "识", "精", "神", "思", "想", "感", "受", "情", "绪",
    "记", "忆", "想", "象", "联", "系", "关", "系", "亲", "戚",
    "朋", "友", "同", "事", "同", "学", "老", "师", "领", "导",
    "上", "级", "下", "属", "合", "作", "竞", "争", "对", "手",
    "敌", "人", "胜", "利", "失", "败", "经", "验", "教", "训",
    # 方法/管理/商业
    "总", "结", "归", "纳", "演", "绎", "推", "广", "应", "用",
    "实", "践", "探", "索", "研", "究", "发", "现", "创", "造",
    "发", "明", "专", "利", "技", "术", "产", "品", "服", "务",
    "质", "量", "标", "准", "检", "测", "认", "证", "评", "估",
    "审", "核", "监", "督", "管", "理", "营", "销", "推", "广",
    "品", "牌", "形", "象", "宣", "传", "广", "告", "媒", "介",
    "渠", "道", "客", "户", "消", "费", "者", "满", "意", "度",
    "反", "馈", "建", "议", "投", "诉", "处", "理", "维", "护",
    "升", "级", "更", "新", "换", "代", "转", "型", "跨", "越",
    "突", "破", "发", "展", "趋", "势", "未", "来", "预", "测",
    "规", "划", "设", "计", "构", "建", "实", "施", "完", "成",
]

PROGRESS_FILE = "progress.json"
PV = "uLG^tmdiFb%@rN$b!ZPc@4QFjLLnZrMK$CdtLh5o45Uwao*KmOV75A7iTq"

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



def make_sign(data: dict, token: str = "yes") -> dict:
    params = dict(data)
    # params["timestamp"] = int(time.time())
    params["m"] = "ffffcmlrj12138"
    params["token"] = token
    # 删除 None 值
    params = {k: v for k, v in params.items() if v is not None}

    # 1. 排序拼接
    f = "&".join(f"{k}={params[k]}" for k in sorted(params))

    # 2. Base64（等价于 JS 的 btoa(unescape(encodeURIComponent(...)))）
    h = base64.b64encode((f + PV).encode("utf-8")).decode("ascii")

    # 3. MD5
    sign = hashlib.md5((h + PV).encode("utf-8")).hexdigest()

    return {"token": token, "sign": sign, "payload": params}


def load_progress():
    if os.path.isfile(PROGRESS_FILE):
        with open(PROGRESS_FILE) as f:
            return json.load(f)
    return {"do18_code_i": 0, "do18_phone_i": 0}


def save_progress(progress):
    with open(PROGRESS_FILE, "w") as f:
        json.dump(progress, f)


def random_phonenum13():  # 生成手机号码
    phonenum = "13" + str(random.randint(10 ** 8, 10 ** 9 - 1))
    return phonenum


def random_phonenum14():  # 生成手机号码
    phonenum = "14" + str(random.randint(10 ** 8, 10 ** 9 - 1))
    return phonenum


def random_phonenum15():  # 生成手机号码
    phonenum = "15" + str(random.randint(10 ** 8, 10 ** 9 - 1))
    return phonenum


def random_phonenum16():  # 生成手机号码
    phonenum = "16" + str(random.randint(10 ** 8, 10 ** 9 - 1))
    return phonenum


def random_phonenum17():  # 生成手机号码
    phonenum = "17" + str(random.randint(10 ** 8, 10 ** 9 - 1))
    return phonenum


def random_phonenum18():  # 生成手机号码
    phonenum = "18" + str(random.randint(10 ** 8, 10 ** 9 - 1))
    return phonenum


# 校验码映射表
CHECK_MAP = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
WEIGHTS = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]


def calc_check_code(first17: str) -> str:
    """根据前17位计算校验码"""
    if len(first17) != 17 or not first17.isdigit():
        raise ValueError("前17位必须是17位数字")
    s = sum(int(first17[i]) * WEIGHTS[i] for i in range(17))
    return CHECK_MAP[s % 11]


def validate_id(id_no: str) -> bool:
    """校验18位身份证是否合法"""
    if len(id_no) != 18:
        return False
    first17, last = id_no[:17], id_no[17].upper()
    if not first17.isdigit():
        return False
    # 日期合法性
    try:
        datetime.datetime.strptime(id_no[6:14], "%Y%m%d")
    except ValueError:
        return False
    return calc_check_code(first17) == last


def generate_id(area_code: str, birth: datetime.date, gender: str = "M",
                seq: int = None) -> str:
    """
    生成一个合法身份证号
    :param area_code: 6位地址码，如 '440825'
    :param birth: 出生日期 datetime.date
    :param gender: 'M' 男 / 'F' 女
    :param seq: 顺序码 0-999，不传则随机
    """
    if len(area_code) != 6 or not area_code.isdigit():
        raise ValueError("地址码必须是6位数字")

    # 顺序码：第17位控制性别
    if seq is None:
        seq = random.randint(0, 999)
    if gender.upper() == "M":
        seq = seq // 10 * 10 + random.choice([1, 3, 5, 7, 9])  # 奇数
    else:
        seq = seq // 10 * 10 + random.choice([0, 2, 4, 6, 8])  # 偶数

    first17 = f"{area_code}{birth.strftime('%Y%m%d')}{seq:03d}"
    return first17 + calc_check_code(first17)


def random_test_id():
    area = random.choice(["110101", "310101", "440825", "440305"])
    start = datetime.date(1970, 1, 1)
    birth = start + datetime.timedelta(days=random.randint(0, 20000))
    return generate_id(area, birth, random.choice(["M", "F"]))


def random_name():
    firstname = surnames[random.randint(0, len(surnames) - 1)]
    lastname1 = words[random.randint(0, len(words) - 1)]
    lastname2 = words[random.randint(0, len(words) - 1)]
    return firstname + lastname1 + lastname2


def get_password():  # 密码
    return "12345678"


def get_invitation_num():  # 邀请码
    return random.choice(["021864", "843414"])


def get_verifynumber(path):  # 读取验证码
    with open(path, "rb") as f:
        image = f.read()
    return ocr.classification(image)


def get_phonenumber():
    funcs = [random_phonenum13, random_phonenum14, random_phonenum15, \
             random_phonenum16, random_phonenum17, random_phonenum18]
    return random.choice(funcs)()


def get_key():
    return "authCode"


def make_body(image_path):
    body = {
        "phone": get_phonenumber(),
        "password": get_password(),
        "confirm_password": get_password(),
        "code": get_verifynumber(image_path),
        "sms_code": "",
        "key": get_key(),
        "invitation_code": get_invitation_num(),
    }
    return body


# 注册
def make_url():
    timestamp = int(time.time())
    return timestamp, "https://www.qingtuigj.com/api/captcha/captcha?timestamp=" + str(
        timestamp) + "&m=ffffcmlrj12138&token=yes"


# def login(phonenumber):
#     session = requests.Session()
#     session.headers.update({
#             "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
#             "Referer": "https://www.https://www.qingtuigj.com/login",
#             "Accept": "application/json, text/plain, */*",
#         })
#     session.get("https://www.qingtuigj.com/login", timeout=10)
#     timestamp, url = make_url()
#     body = {"timestamp": timestamp, }
#     result = make_sign(body)
#     headers = {"sign": result["sign"], "token": result["token"]}
#     resp = session.get(
#         url,
#         params=result["payload"],
#         headers=headers,
#         timeout=10,
#     )


#     # img_data = resp["data"]["img"]
#     # b64 = img_data.split(",", 1)[1]
#     # path = "login.jpg"
#     # with open(path, "wb") as f:
#     #     f.write(base64.b64decode(b64))
#     # print("已保存:", path)
#     # verifynumber = get_verifynumber(path)

#     print("status:", resp.status_code)
#     print("content-type:", resp.headers.get("Content-Type"))
#     print("body:", resp.json())


#     login_choujiang(resp.json(), timestamp, phonenumber)

def session(invitation_code):
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
        "Referer": "https://www.qingtuigj.com/register",
        "Accept": "application/json, text/plain, */*",
    })
    session.get("https://www.qingtuigj.com/register", timeout=10)
    timestamp, url = make_url()
    body = {"timestamp": timestamp, }
    result = make_sign(body)
    headers = {"sign": result["sign"], "token": result["token"]}

    resp = session.get(
        url,
        params=result["payload"],
        headers=headers,
        timeout=10,
        proxies=proxies,
    )
    data = resp.json()
    print(data["data"]["key"])
    print(data["data"]["img"][:50])
    path = data["data"]["key"] + ".jpg"
    return save_captcha(data, path, timestamp, invitation_code)


def save_tofile(data):
    print(data)
    file = "user_info.csv"
    file_exists = os.path.isfile(file)
    with open(file, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["phone", "td_balance", "invite_code"])
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "phone": data["phone"],
            "td_balance": data["td_balance"],
            "invite_code": data["invite_code"],
        })


def save_tofile_cj(data):
    print(data)
    file = "cj_user_info.csv"
    file_exists = os.path.isfile(file)
    with open(file, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["phone", "td_balance", "invite_code"])
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "phone": data["phone"],
            "td_balance": data["td_balance"],
            "invite_code": data["invite_code"],
        })


# 签到
def sign_day(nowtoken):
    print("签到")
    body = {"timestamp": int(time.time()), }
    result = make_sign(body, token=nowtoken)
    headers_issign = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "zh-CN,zh;q=0.9",
        "content-type": "application/json",
        "origin": "https://www.qingtuigj.com",
        "referer": "https://www.qingtuigj.com/user",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
        "sign": result["sign"],
        "token": result["token"],
    }
    resp = requests.post(
        "https://www.qingtuigj.com/api/user/is-sign",
        json=result["payload"],  # {"timestamp": ..., "m": "ffffcmlrj12138", "token": "..."}
        headers=headers_issign,
        timeout=10,
        proxies=proxies,
    )
    time.sleep(5)
    print(resp)
    headers_signday = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "zh-CN,zh;q=0.9",
        "content-type": "application/json",
        "origin": "https://www.qingtuigj.com",
        "referer": "https://www.qingtuigj.com/user",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
        "sign": result["sign"],
        "token": result["token"],
    }
    resp1 = requests.post(
        "https://www.qingtuigj.com/api/user/sign-day",
        json=result["payload"],  # {"timestamp": ..., "m": "ffffcmlrj12138", "token": JWT}
        headers=headers_signday,
        timeout=10,
        proxies=proxies,
    )
    time.sleep(5)
    print(resp1)
    body1 = {"timestamp": int(time.time()), }
    result1 = make_sign(body1, token=nowtoken)
    headers_cj = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "zh-CN,zh;q=0.9",
        "content-type": "application/json",
        "origin": "https://www.qingtuigj.com",
        "referer": "https://www.qingtuigj.com/lottery",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
        "sign": result1["sign"],
        "token": result1["token"],
    }
    resp = requests.post(
        "https://www.qingtuigj.com/api/cj/cj",
        json=result1["payload"],  # {"timestamp": ..., "m": "ffffcmlrj12138", "token": JWT}
        headers=headers_cj,
        timeout=10,
        proxies=proxies,
    )
    time.sleep(5)
    print(resp)
    headers_cjindex = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "zh-CN,zh;q=0.9",
        "content-type": "application/json",
        "origin": "https://www.qingtuigj.com",
        "referer": "https://www.qingtuigj.com/lottery",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
        "sign": result1["sign"],
        "token": result1["token"],
    }

    body2 = {"timestamp": int(time.time()), }
    result2 = make_sign(body2, token=nowtoken)
    resp = requests.post(
        "https://www.qingtuigj.com/api/cj/index",
        json=result2["payload"],
        headers=headers_cjindex,
        timeout=10,
        proxies=proxies,
    )
    time.sleep(5)
    print(resp)
    headers_invite_code = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "zh-CN,zh;q=0.9",
        "referer": "https://www.qingtuigj.com/lottery",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
        "sign": result2["sign"],
        "token": result2["token"],
    }
    resp = requests.get(
        "https://www.qingtuigj.com/api/user/info",
        params=result2["payload"],  # GET 用 params，不是 json
        headers=headers_invite_code,
        timeout=10,
        proxies=proxies,
    )
    print(resp)
    body = resp.json()["data"]
    save_tofile(body)
    # invite_code = body["data"]["invite_code"]
    # phone = body["data"]["phone"]
    # td_balance = body["data"]["td_balance"]


# 实名验证
def real_auth(data):
    print("实名验证")
    url = "https://www.qingtuigj.com/api/user/real-auth"
    payload = {
        "real_name": random_name(),
        "id_card_no": random_test_id(),
        "timestamp": int(time.time()),
    }
    print(payload)
    result = make_sign(payload, token=data["data"])
    headers = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "zh-CN,zh;q=0.9",
        "content-type": "application/json",
        "origin": "https://www.qingtuigj.com",
        "referer": "https://www.qingtuigj.com/identity-verification?mandatory=1&redirect=%2F",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
        "sign": result["sign"],
        "token": result["token"],
    }
    resp = requests.post(
        url,
        json=result["payload"],  # 含 real_name/id_card_no/timestamp/m/token
        headers=headers,
        timeout=10,
        proxies=proxies,
    )

    print(resp)
    sign_day(data["data"])
    return data["data"]


def register(verifynumber, authCode, timestamp, invitation_code):
    print("注册")
    url = "https://www.qingtuigj.com/api/login/register"
    payload = {
        "phone": get_phonenumber(),
        "password": get_password(),
        "confirm_password": get_password(),
        "code": verifynumber,
        "sms_code": "",
        "key": authCode,
        "invitation_code": invitation_code,
        "timestamp": timestamp,
        "m": "ffffcmlrj12138",
        "token": "yes"
    }
    time.sleep(5)
    print(payload)
    result = make_sign(payload, token="yes")
    headers = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "zh-CN,zh;q=0.9",
        "content-type": "application/json",
        "origin": "https://www.qingtuigj.com",
        "referer": "https://www.qingtuigj.com/register",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
        "sign": result["sign"],
        "token": result["token"],
    }
    resp = requests.post(
        "https://www.qingtuigj.com/api/login/register",
        json=result["payload"],  # 用 payload，含 timestamp/m/token
        headers=headers,
        timeout=10,
        proxies=proxies,
    )
    print(resp)
    data = resp.json()
    print("注册响应:", data)
    print("data 字段类型:", type(data.get("data")), "值:", data.get("data"))
    return real_auth(data)


def save_captcha(data, path, timestamp, invitation):
    img_data = data["data"]["img"]
    b64 = img_data.split(",", 1)[1]
    with open(path, "wb") as f:
        f.write(base64.b64decode(b64))
    print("已保存:", path)
    verifynumber = get_verifynumber(path)
    return register(verifynumber, data["data"]["key"], timestamp, invitation)


def login(phonenumber):
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
        "Referer": "https://www.qingtuigj.com/login",  # 你写成了 https://www.https://...，多了前缀
        "Accept": "application/json, text/plain, */*",
    })
    session.get("https://www.qingtuigj.com/login", timeout=10, proxies=proxies)
    # 1. 拿验证码
    timestamp, url = make_url()
    result = make_sign({"timestamp": timestamp})
    headers = {"sign": result["sign"], "token": result["token"]}
    resp = session.get(url, params=result["payload"], headers=headers, timeout=10)
    captcha = resp.json()
    print("验证码响应:", captcha)

    # 2. 下载 + OCR
    img_data = captcha["data"]["img"]
    b64 = img_data.split(",", 1)[1]
    path = "login.jpg"
    with open(path, "wb") as f:
        f.write(base64.b64decode(b64))
    code = get_verifynumber(path)
    key = captcha["data"]["key"]
    print("识别结果:", code, "key:", key)

    # 3. 登录
    body = {
        "phone": phonenumber,
        "password": "12345678",
        "code": code,
        "key": key,
        "timestamp": timestamp,
        "m": "ffffcmlrj12138",
        "token": "yes"
    }

    result = make_sign(body, token="yes")
    headers = {
        "accept": "application/json, text/plain, */*",
        "content-type": "application/json",
        "origin": "https://www.qingtuigj.com",
        "referer": "https://www.qingtuigj.com/login",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
        "sign": result["sign"],
        "token": result["token"],
    }
    resp = requests.post(
        "https://www.qingtuigj.com/api/login/login",
        json=result["payload"],
        headers=headers,
        timeout=10,
        proxies=proxies,
    )
    print("登录 status:", resp.status_code, "body:", resp.text)

    login_body = resp.json()
    if login_body.get("code") != 1:
        raise RuntimeError(f"登录失败: {login_body.get('message')}")

    user_jwt = login_body["data"]  # JWT 字符串
    if not isinstance(user_jwt, str) or not user_jwt:
        raise RuntimeError(f"JWT 无效: {user_jwt!r}")
    print("登录成功, JWT:", user_jwt[:50], "...")

    # 4. 用 JWT 调后续接口（抽奖/签到/用户信息）
    return user_jwt, timestamp


def lottery(user_jwt):
    body1 = {"timestamp": int(time.time()), }
    result1 = make_sign(body1, token=user_jwt)
    headers_cj = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "zh-CN,zh;q=0.9",
        "content-type": "application/json",
        "origin": "https://www.qingtuigj.com",
        "referer": "https://www.qingtuigj.com/lottery",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
        "sign": result1["sign"],
        "token": result1["token"],
    }
    resp = requests.post(
        "https://www.qingtuigj.com/api/cj/cj",
        json=result1["payload"],  # {"timestamp": ..., "m": "ffffcmlrj12138", "token": JWT}
        headers=headers_cj,
        timeout=10,
        proxies=proxies,
    )
    print(resp.json())
    time.sleep(5)
    headers_cjindex = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "zh-CN,zh;q=0.9",
        "content-type": "application/json",
        "origin": "https://www.qingtuigj.com",
        "referer": "https://www.qingtuigj.com/lottery",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
        "sign": result1["sign"],
        "token": result1["token"],
    }

    body2 = {"timestamp": int(time.time()), }
    result = make_sign(body2, token=user_jwt)
    resp = requests.post(
        "https://www.qingtuigj.com/api/cj/index",
        json=result["payload"],
        headers=headers_cjindex,
        timeout=10,
        proxies=proxies,
    )
    time.sleep(5)
    print(resp)
    headers_invite_code = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "zh-CN,zh;q=0.9",
        "referer": "https://www.qingtuigj.com/lottery",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
        "sign": result["sign"],
        "token": result["token"],
    }
    resp = requests.get(
        "https://www.qingtuigj.com/api/user/info",
        params=result["payload"],  # GET 用 params，不是 json
        headers=headers_invite_code,
        timeout=10,
        proxies=proxies,
    )
    print(resp)
    body = resp.json()["data"]
    save_tofile_cj(body)


def get18():
    with open("user_info.csv", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        invite_codes = [
            row["invite_code"]
            for row in reader
            if row["td_balance"] == "18.00"
        ]
    return invite_codes


def get00():
    with open("user_info.csv", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        invite_codes = [
            row["phone"]
            for row in reader
            if row["td_balance"] == "0.00"
        ]
    return invite_codes


def getall():
    with open("user_info.csv", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        invite_codes = [
            row["phone"]
            for row in reader
        ]
    return invite_codes


def get18_phone():
    with open("user_info.csv", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        invite_codes = [
            row["phone"]
            for row in reader
            if row["td_balance"] == "18.00"
        ]
    return invite_codes


def get_jf(user_jwt, timestamp):
    body = {"timestamp": timestamp, }
    result = make_sign(body, token=user_jwt)
    headers = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "zh-CN,zh;q=0.9",
        "referer": "https://www.qingtuigj.com/user",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
        "sign": result["sign"],
        "token": result["token"],
    }
    resp = requests.get(
        "https://www.qingtuigj.com/api/user/info",
        params=result["payload"],  # GET 用 params，不是 json
        headers=headers,
        timeout=10,
        proxies=proxies,
    )
    data = resp["data"]
    row = {
        "phone": data.get("phone") or "",
        "td_balance": data.get("td_balance") or "",
        "invite_code": data.get("invite_code") or "",
        "jf_balance": data.get("jf_balance") or "",
    }
    file = "jf_user_info.csv"
    file_exists = os.path.isfile(file)
    with open(file, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["phone", "td_balance", "invite_code", "jf_balance"])
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


def view_jf(user_jwt):
    data1234 = getall()
    print(data1234)
    for i in range(len(data1234)):
        user_jwt, timestamp = login(data1234[i])
        get_jf(user_jwt, timestamp)
        logout(user_jwt)


def logout(user_jwt):
    body1 = {"timestamp": int(time.time()), }
    result = make_sign(body1, token=user_jwt)
    headers = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "zh-CN,zh;q=0.9",
        "referer": "https://www.qingtuigj.com/user",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
        "sign": result["sign"],
        "token": result["token"],
    }
    resp = requests.get(
        "https://www.qingtuigj.com/api/user/quit",
        params=result["payload"],  # GET 用 params，不是 json
        headers=headers,
        timeout=10,
        proxies=proxies,
    )
    print(resp.status_code, resp.text)
    print("退出登录")


def do18(code, phone):
    try:
        data1234 = get18()
        print("in do18")
        print(data1234)
        for i in range(len(data1234)):
            print(code)
            if data1234[i] not in code:
                code.append(data1234[i])
                for j in range(5):
                    ret = session(data1234[i])
                    logout(ret)
        if len(code) == len(data1234):
            code.clear()
        phonenumber = get18_phone()
        print(phonenumber)
        for i in range(len(phonenumber)):
            print(phonenumber[i])
            if phonenumber[i] not in phone:
                phone.append(phonenumber[i])
                user_jwt, _ = login(phonenumber[i])
                for j in range(5):
                    lottery(user_jwt)
                time.sleep(1 * 60)
    except Exception as e:
        print("失败")
        raise


def do00():
    data1234 = get00()
    print("in do00")
    print(data1234)
    for i in range(len(data1234)):
        user_jwt, _ = login(data1234[i])
        sign_day(user_jwt)
        #time.sleep(60)


def main():
    global proxies
    proxies = get_usable_proxy()
    print("当前代理:", proxies)
    code = []
    phone = []
    while True:
        try:
            print("begin do18")
            do18(code, phone)
            #time.sleep(5 * 60)
            # do00()
            # time.sleep(10*60)
        except KeyboardInterrupt:
            print("手动停止")
            break
        except Exception as e:
            print("本轮出错:", e)
            try:
                proxies = get_usable_proxy()
                print("已切换代理:", proxies)
            except Exception as ee:
                print("换代理失败:", ee)
            #time.sleep(60)

    # if len(sys.argv) < 2:
    #     print("用法: python ocr_digits.py <图片路径> [psm]")
    #     sys.exit(1)
    # mode = sys.argv[1]
    # if mode == "1":
    #     invitation_code = sys.argv[2]
    #     # 新号注册
    #     for i in range(5):
    #         session(invitation_code)
    #         time.sleep(60)
    # if mode == "2":
    #     # 有积分的号跑抽奖
    #     phonenumber = sys.argv[2]
    #     user_jwt = login(phonenumber)
    #     for i in range(5):
    #         lottery(user_jwt)
    # if mode == "3":
    #     # 纯签到
    #     phonenumber = sys.argv[2]
    #     user_jwt = login(phonenumber)
    #     sign_day(user_jwt)

    # print(get_verifynumber(image_path))  # 输出识别结果
    # print(random_phonenum13())
    # print(random_test_id())
    # print(len(surnames))
    # print(len(words))
    # print(random_name())

    # body = { "timestamp": "1795759867", }
    # retsign = json.dumps(make_sign(body), ensure_ascii=False, indent=2)
    # print(retsign)

    # print(json.dumps(make_sign(make_body(image_path)), ensure_ascii=False, indent=2))
    # print(session())


if __name__ == "__main__":
    main()