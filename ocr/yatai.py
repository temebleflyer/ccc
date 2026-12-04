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
import randommsg
import myproxy

register_url = "https://fn.cdn.anc.dngsh.com/api/v1/register"
refer_url = "https://xhjqr08.com"
origin_url = "https://xhjqr08.com"
captcha_url = "https://api.yckdb.com/auth/captchaImage"
real_url = "https://fn.cdn.anc.dngsh.com/api/v1/user/verify-identity"
bank_url = "https://fn.cdn.anc.dngsh.com/api/v1/user/bank"
captcha_refer_url = ""
user_agent = "Mozilla/5.0 (Linux; arm; Android13; RMX3700) AppleWebKit/537.36(KHTML, like Gecko) Chrome/96.0.4664.116YaApp_Android/22.10.1 YaSearchBrowser/22.10.1 BroPP/1.0 SA/3 Mobile Safari/537.36"


is_proxy = False  # 是否需要代理

ocr = ddddocr.DdddOcr(show_ad=False)


def product_header(userjwt=None, sign=None):
    headers = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "zh-CN,zh;q=0.9",
        "origin": origin_url,
        "priority": "u=1, i",
        "referer": refer_url,
        "sec-ch-ua": '"Not)A;Brand";v="8", "Chromium";v="138"',
        "sec-ch-ua-mobile": "?1",
        "sec-ch-ua-platform": '"Android"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": user_agent,
    }
    if userjwt:
        headers["authorization"] = f"Bearer {userjwt}"
    if sign:
        headers["sign"] = sign
    return headers


def req_api(url, payload = None, token=None, sign=None, session=None, timeout=10, flag="post"):
    headers = product_header(userjwt=token, sign=sign)
    requester = session or requests
    proxies = myproxy.get_usable_proxy() if is_proxy else None
    kwargs = dict(headers=headers, timeout=timeout, proxies=proxies)

    resp = None
    try:
        if flag == "post":
            resp = requester.post(url, json=payload, **kwargs)
        else:
            resp = requester.get(url, params=payload, **kwargs)
        result = resp.json()
        print(f"[{flag.upper()}] {url} -> {resp.status_code} {result}")
        return result
    except requests.RequestException as e:
        print(f"[{flag.upper()}] {url} 异常: {e}")
        return None
    except ValueError:
        print(f"[{flag.upper()}] {url} 非 JSON: {resp.text[:200] if resp else ''}")
        return None


def random_phonenum():
    """随机生成一个 11 位手机号：随机前缀 + 9 位随机数"""
    prefix = random.choice(["13", "14", "15", "16", "17", "18"])
    return prefix + str(random.randint(10 ** 8, 10 ** 9 - 1))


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
    url = captcha_url

    resp = req_api(url, flag="get")
    data = resp["data"]
    img_str = data["img"]
    captcha_key = data["uuid"]
    if "," in img_str:
        img_str = img_str.split(",", 1)[1]

    path = "register_captchaImage.jpg"
    return save_captcha(img_str, path), captcha_key


def get_passwd():
    return "11111111"
def get_invcode():
    return "611987"

def upload_realname_image(session, image_path, proxies):
    url = "https://apec.ytxkfyh.com/api/app/realname-images"

    headers = {
        "Accept": "*/*",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Origin": "https://apec.ytxkfyh.com",
        "Referer": "https://apec.ytxkfyh.com/verification-center",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36",
    }

    with open(image_path, "rb") as f:
        files = {
            "file": ("1.jpg", f, "image/jpeg"),
        }
        resp = session.post(url, headers=headers, files=files, timeout=30, proxies=proxies)

    print(resp.status_code)
    print(resp.text)
    return resp

def register(session, phone, password, invite_code, captcha_code, proxies):
    url = "https://apec.ytxkfyh.com/api/app/auth/register"

    headers = {
        "Accept": "*/*",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Content-Type": "application/json",
        "Origin": "https://apec.ytxkfyh.com",
        "Referer": "https://apec.ytxkfyh.com/register",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36 QQBrowser/22.0.7002.400",
    }

    payload = {
        "phone": phone,
        "password": password,
        "inviteCode": invite_code,
        "captchaCode": captcha_code,
    }

    resp = session.post(url, headers=headers, json=payload, timeout=15, proxies=proxies)
    print(resp.status_code)
    print(resp.text)
    return resp

def submit_realname(session, real_name, id_card_no, front_image_url, back_image_url, proxies):
    url = "https://apec.ytxkfyh.com/api/app/realname-verifications"

    headers = {
        "Accept": "*/*",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Content-Type": "application/json",
        "Origin": "https://apec.ytxkfyh.com",
        "Referer": "https://apec.ytxkfyh.com/verification-center",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36",
    }

    payload = {
        "realName": real_name,
        "credentialType": "MAINLAND_ID_CARD",
        "idCardNo": id_card_no,
        "frontImageUrl": front_image_url,
        "backImageUrl": back_image_url,
    }

    resp = session.post(url, headers=headers, json=payload, timeout=30, proxies=proxies)
    print(resp.status_code)
    print(resp.text)
    return resp
def real_verify(token, real_info):
    headers = product_header(userjwt=token)

    payload = {
        "idNo": real_info["idcard"],
        "name": real_info["name"],
    }
    resp = req_api(real_url, json=payload, flag="post")


def bind_bank(token, real_info):
    headers = product_header(token)
    payload = {
        "account": real_info["phone"],
        "account_name": real_info["name"],
        "name": "支付宝",
    }
    resp = req_api(bank_url, json=payload, flag="post")
    result = resp.json()
    print(result)

def decode_captcha_from_cookie(session):
    cookie_val = session.cookies.get("ytxkfyh_user_session_register_captcha")
    if not cookie_val:
        return None
    # JWT 第二段是 payload，Base64Url 解码
    payload_b64 = cookie_val.split(".")[1]
    # 补齐 padding
    payload_b64 += "=" * (-len(payload_b64) % 4)
    payload = json.loads(base64.urlsafe_b64decode(payload_b64))    
    return payload.get("code")
def save_tofile(data):
    print(data)
    file = "yatai.csv"
    file_exists = os.path.isfile(file)
    with open(file, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["phone", "name", "id", "invite_code"])
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "phone": data["phone"],
            "name": data["name"],
            "id": data["id"],
            "invite_code": data["invite_code"]
        })
def get_register_captcha():
    proxies = myproxy.get_usable_proxy()
    session = requests.Session()
    session.verify = False
    url = "https://apec.ytxkfyh.com/api/app/auth/register-captcha?t=0"

    headers = {
        "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Connection": "keep-alive",
        "Referer": "https://apec.ytxkfyh.com/register",
        "User-Agent": user_agent,
    }
    real_info = randommsg.get_realinfo()
    resp = session.get(url, headers=headers, timeout=15, proxies=proxies)
    print(f"状态码: {resp.status_code}")
    print(f"响应内容: {resp.text[:500]}")  # 打印前500个字符看看
    #resp.raise_for_status()
    captcha_code = decode_captcha_from_cookie(session)
    time.sleep(10)
    resp1 = register(session, real_info["phone"], get_passwd(), get_invcode(), captcha_code, proxies)
    result = resp1.json()
    invite_code = result.get("data", {}).get("inviteCode") if result.get("code") == 0 else None
    print(resp1.json())
    time.sleep(30)
    resp2 = upload_realname_image(session, "1.jpg", proxies)
    print(resp2.text)
    data = resp2.json()
    frontImageUrl = None
    backImageUrl = None
    if data.get("code") == 0:
        frontImageUrl = data["data"]["url"]
        print("上传成功，图片路径：", frontImageUrl)
    else:
        print("上传失败：", data.get("message"))
    time.sleep(10)
    resp3 = upload_realname_image(session, "2.jpg", proxies)
    data1 = resp3.json()
    print(resp3.text)
    if data1.get("code") == 0:
        backImageUrl = data1["data"]["url"]
        print("上传成功，图片路径：", backImageUrl)
    else:
        print("上传失败：", data1.get("message"))
    time.sleep(30)
    resp4 = submit_realname(
        session,
        real_name=real_info["name"],
        id_card_no=real_info["idcard"],
        front_image_url=frontImageUrl,
        back_image_url=backImageUrl,
        proxies=proxies
    )
    print(resp4.text)
    result = resp4.json()
    if result.get("code") == 0:
        print("实名提交成功")
    else:
        print("实名失败：", result.get("message"))
    data_body = {
        "phone":    real_info["phone"],
        "name":     real_info["name"],
        "id":       real_info["idcard"],
        "invite_code":  invite_code
    }
    save_tofile(data_body)
    return resp


def main():
    #invite_code = ["494166", ""]
    get_register_captcha()


if __name__ == "__main__":
    main()