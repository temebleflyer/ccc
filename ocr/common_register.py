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
    uuid = data["uuid"]
    captcha_key = data["captcha_key"]
    if "," in img_str:
        img_str = img_str.split(",", 1)[1]

    path = "register_captchaImage.jpg"
    return save_captcha(img_str, path), captcha_key


def get_passwd():
    return "11111111"


def register(phone):
    captcha_code, captcha_key = getcaptchaImage()

    phonenum = random_phonenum()
    payload = {
        "phone": phone,
        "password": get_passwd(),
        "password_confirmation": get_passwd(),
        "transaction_passcode_confirmation": "111111",
        "transaction_passcode": "111111",
        "invitation_code": "447966",
        "captcha_key": captcha_key,
        "captcha_value": captcha_code,
    }
    s = requests.Session()
    resp = req_api(register_url, session=s, payload=payload, flag="post")
    print(resp)
    token = resp["data"]["token"]
    return token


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


def main():
    real_info = randommsg.get_realinfo()
    print(real_info)
    token = register(real_info["phone"])
    real_verify(token, real_info)
    bind_bank(token, real_info)


if __name__ == "__main__":
    main()