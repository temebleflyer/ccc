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

user_agent = "Mozilla/5.0 (Linux; arm; Android13; RMX3700) AppleWebKit/537.36(KHTML, like Gecko) Chrome/96.0.4664.116YaApp_Android/22.10.1 YaSearchBrowser/22.10.1 BroPP/1.0 SA/3 Mobile Safari/537.36"
register_url = "https://gyzcasset.com/api/v1/client/auth/register"
submit_url = "https://gyzcasset.com/api/v1/client/certifications/submit"
me_url = "https://gyzcasset.com/api/v1/client/auth/me"
#身份证照片缓存
front_bytes = None
back_bytes = None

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

ocr = ddddocr.DdddOcr(show_ad=False)

# 校验码映射表
CHECK_MAP = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']
WEIGHTS = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]


def calc_check_code(first17: str) -> str:
    """根据前17位计算校验码"""
    if len(first17) != 17 or not first17.isdigit():
        raise ValueError("前17位必须是17位数字")
    s = sum(int(first17[i]) * WEIGHTS[i] for i in range(17))
    return CHECK_MAP[s % 11]

def random_phonenum():
    """随机生成一个 11 位手机号：随机前缀 + 9 位随机数"""
    prefix = random.choice(["13", "14", "15", "16", "17", "18"])
    return prefix + str(random.randint(10 ** 8, 10 ** 9 - 1))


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


def get_verifynumber(path):  # 读取验证码
    with open(path, "rb") as f:
        image = f.read()
    return ocr.classification(image)


def save_captcha(data, path):
    img_data = data
    with open(path, "wb") as f:
        f.write(base64.b64decode(img_data))
    print("已保存:", path)
    return get_verifynumber(path)


def getcaptchaImage():
    url = "https://zyymqb.cloud/captchaImage"
    headers = {
        "accept": "*/*",
        "accept-language": "zh-CN,zh;q=0.9",
        "origin": "https://zyymqb.shop",
        "priority": "u=1, i",
        "referer": "https://zyymqb.shop/",
        "sec-ch-ua": '"Not)A;Brand";v="8", "Chromium";v="138"',
        "sec-ch-ua-mobile": "?1",
        "sec-ch-ua-platform": '"Android"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "cross-site",
        "user-agent": user_agent,
    }
    resp = requests.get(url, headers=headers)
    data = resp.json()
    path = "register_captchaImage.jpg"
    return save_captcha(data["img"], path), data["uuid"]

def save_phonenum(phonenum, referral_code):
    filename="phonenums.csv"
    with open(filename, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([phonenum, referral_code])

def get_passwd():
    return "11111111"

def get_referralCode(user_jwt): #获取邀请码
    headers = {
        "accept": "*/*",
        "accept-language": "zh-CN,zh;q=0.9",
        "content-type": "application/json",
        "if-none-match": 'W/"1e7-w41v5Htbx0Gj9DAJ92QJe9LO9qA"',
        "priority": "u=1, i",
        "sec-ch-ua": '"Not)A;Brand";v="8", "Chromium";v="138"',
        "sec-ch-ua-mobile": "?1",
        "sec-ch-ua-platform": '"Android"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": user_agent,
        "Cookie": f"member_session={user_jwt}",
    }
    resp = requests.get(me_url, headers=headers)
    data = resp.json()
    if data.get("code") == "OK":
        member = data.get("data", {})
        referral_code = member.get("referralCode")
        print("referralCode:", referral_code)   # 604283
        return referral_code
    else:
        print("失败:", data.get("message") or data.get("msg"))
    return None
    
def register():
    
    headers = {
        "accept": "*/*",
        "accept-language": "zh-CN,zh;q=0.9",
        "content-type": "application/json",
        "origin": "https://gyzcasset.com",
        "priority": "u=1, i",
        "sec-ch-ua": '"Not)A;Brand";v="8", "Chromium";v="138"',
        "sec-ch-ua-mobile": "?1",
        "sec-ch-ua-platform": '"Android"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": user_agent,
    }

    phonecode, uuid = getcaptchaImage()
    phonenum = random_phonenum()
    payload = {
        "phone": phonenum,
        "password": get_passwd(),
        "referralCode": "604283",   #邀请码
    }
    s = requests.Session()
    resp = s.post(register_url, headers=headers, json=payload)
    token = s.cookies.get("member_session")
    print("member_session:", token)
    print(phonenum)
    data = resp.json()
    if data.get("code") == "OK":
        referral_code = get_referralCode(token)
        save_phonenum(phonenum, referral_code)
    
    return token


def set_photo():
    global front_bytes, back_bytes
    with open("1.jpg", "rb") as f:
        front_bytes = f.read()
    with open("2.jpg", "rb") as f:
        back_bytes = f.read()

def realName(user_jwt):
    headers = {
        "accept": "*/*",
        "accept-language": "zh-CN,zh;q=0.9",
        "origin": "https://gyzcasset.com",
        "priority": "u=1, i",
        "sec-ch-ua": '"Not)A;Brand";v="8", "Chromium";v="138"',
        "sec-ch-ua-mobile": "?1",
        "sec-ch-ua-platform": '"Android"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": user_agent,
        "Cookie": f"member_session={user_jwt}",
    }

    data = {
        "realName": random_name(),
        "idNumber": random_test_id(),
    }
    files = {
        "front": ("1.jpg", front_bytes, "image/jpeg"),
        "back": ("2.jpg", back_bytes, "image/jpeg"),
    }
    resp = requests.post(submit_url, headers=headers, data=data, files=files)
    print(resp.status_code)
    print(resp.text)

def main():
    set_photo()
    user_jwt = register()
    realName(user_jwt)
    # while True:
    #     try:
    #         user_jwt = register()
    #         realName(user_jwt)
    #         print("本轮执行完成")
    #     except Exception as e:
    #         print(f"本轮出错：{e}")

    #     time.sleep(15)

if __name__ == "__main__":
    main()