print("脚本开始执行", flush=True)
import json
import time
import csv, os
import ddddocr
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoAlertPresentException
from altcha import Challenge, solve_challenge, Payload
import undetected_chromedriver as uc
import randommsg
import myproxy
from selenium.webdriver.chrome.service import Service

ocr = ddddocr.DdddOcr(show_ad=False)
# ============================================================
# 工具函数
# ============================================================
def get_passwd():
    return "11111111"


def solve_altcha_if_present(driver, wait, timeout=30):
    """
    如果当前页面存在 Altcha 验证，自动完成它。
    返回 True 表示执行了验证，False 表示页面没有验证。
    """
    try:
        WebDriverWait(driver, 3).until(
            EC.presence_of_element_located((By.ID, "verification-form"))
        )
    except TimeoutException:
        return False

    print("检测到 Altcha 验证，开始处理...", flush=True)
    old_url = driver.current_url
    driver.set_script_timeout(timeout)

    challenge_json = driver.execute_async_script("""
        const done = arguments[arguments.length - 1];
        fetch('/access-verification/challenge', {
            headers: { 'accept': '*/*' },
            credentials: 'include'
        })
        .then(r => r.text())
        .then(text => {
            try { done({ ok: true, data: JSON.parse(text) }); }
            catch(e) { done({ ok: false, error: '不是JSON: ' + text.substring(0, 200) }); }
        })
        .catch(err => done({ ok: false, error: String(err) }));
    """)

    if not challenge_json.get('ok'):
        raise RuntimeError(f"获取 challenge 失败：{challenge_json.get('error')}")

    challenge = Challenge.from_dict(challenge_json['data'])
    solution = solve_challenge(challenge)
    if solution is None:
        raise RuntimeError("Altcha 计算超时")

    payload_b64 = Payload(challenge, solution).to_base64()
    print("payload 已生成", flush=True)

    driver.execute_script("""
        document.getElementById('verification-proof').value = arguments[0];
        document.getElementById('verification-form').submit();
    """, payload_b64)

    wait.until(EC.url_changes(old_url))
    print("Altcha 验证通过，当前 URL：", driver.current_url, flush=True)
    return True


# ============================================================
# 封装：身份认证
# ============================================================
def do_identity_verification(driver, wait, real_info):
    """
    进入身份页，处理可能的 Altcha、填写并提交身份表单、处理确认弹窗。
    返回 True 表示流程执行完毕（不代表服务端一定通过）。
    """
    try:
        driver.get("https://wap.hongchuan.shop/apply/identity")
        print("身份页已打开", flush=True)

        solve_altcha_if_present(driver, wait)

        wait.until(EC.presence_of_element_located((By.NAME, "id_number")))
        print("身份表单已加载", flush=True)

        # 从页面实时读取隐藏字段（当前用按钮提交，浏览器会自动带上；保留读取便于后续改用 requests）
        _ = driver.find_element(By.NAME, "_token").get_attribute("value")
        _ = driver.find_element(By.NAME, "operation_key").get_attribute("value")

        #driver.find_element(By.NAME, "name").send_keys(real_info["name"])
        driver.find_element(By.NAME, "id_number").send_keys(real_info["idcard"])

        consent = driver.find_element(By.NAME, "consent")
        if not consent.is_selected():
            consent.click()

        driver.find_element(By.CSS_SELECTOR, "form button[type='submit']").click()
        print("身份表单已提交", flush=True)

        # 处理确认弹窗
        try:
            wait.until(EC.visibility_of_element_located((By.ID, "global-modal")))
            print("检测到确认弹窗", flush=True)
            try:
                alert = driver.switch_to.alert
                alert.accept()
                print("已处理原生弹窗", flush=True)
            except NoAlertPresentException:
                #modal = driver.find_element(By.ID, "global-modal")
                #print("弹窗 HTML：", modal.get_attribute("outerHTML")[:1000], flush=True)
                wait.until(EC.element_to_be_clickable((By.ID, "modal-confirm"))).click()
                print("已点击弹窗确认", flush=True)
        except TimeoutException:
            print("未出现弹窗，继续后续流程", flush=True)

        time.sleep(2)
        if solve_altcha_if_present(driver, wait):
            print("身份提交后再次触发验证，已处理", flush=True)

        return True
    except Exception as e:
        print("失败")
        print(e)
        raise

# ============================================================
# 封装：每日签到
# ============================================================
def do_daily_checkin(driver, wait):
    """
    进入签到页，处理可能的 Altcha，判断是否已签到并执行签到。
    返回 True 表示已签到或今天已签到，False 表示签到结果未确认。
    """
    try:
        driver.get("https://wap.hongchuan.shop/checkins")
        print("签到页已打开", flush=True)

        solve_altcha_if_present(driver, wait)

        checkin_btn = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button.checkin-submit"))
        )
        print("签到按钮已找到", flush=True)

        page_text = driver.find_element(By.TAG_NAME, "body").text
        if "未签到" not in page_text:
            print("今天可能已签到，跳过", flush=True)
            return True

        checkin_btn.click()
        print("已点击签到", flush=True)

        # 签到后可能弹确认弹窗
        try:
            wait.until(EC.visibility_of_element_located((By.ID, "global-modal")))
            print("检测到签到确认弹窗", flush=True)
            wait.until(EC.element_to_be_clickable((By.ID, "modal-confirm"))).click()
            print("已确认弹窗", flush=True)
        except TimeoutException:
            print("无弹窗，继续", flush=True)

        # 签到后可能再次触发 Altcha，处理后重新签到
        time.sleep(1)
        if solve_altcha_if_present(driver, wait):
            print("签到触发验证，已处理，重新点击签到", flush=True)
            wait.until(EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "button.checkin-submit"))).click()

        try:
            wait.until(lambda d: "已签到" in d.find_element(By.TAG_NAME, "body").text
                    or d.current_url != "https://wap.hongchuan.shop/checkins")
            print("签到完成，当前 URL：", driver.current_url, flush=True)
            return True
        except TimeoutException:
            print("签到结果未确认，请检查页面", flush=True)
            return False
    except Exception as e:
        print("失败")
        print(e)
        raise

def start_browser():
    # ============================================================
    # 1. 启动浏览器（含代理）
    # ============================================================
    print("启动浏览器")
    proxies = myproxy.get_usable_proxy()
    proxy_url = proxies["https"]
    options = webdriver.ChromeOptions()
    options.binary_location = "/opt/chrome-linux64/chrome"
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--lang=zh-CN")
    options.add_argument("--window-size=1920,1080")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    #options.add_argument(f"--proxy-server={proxy_url}")
    options.add_argument("Mozilla/5.0 (Linux; arm; Android13; RMX3700) AppleWebKit/537.36(KHTML, like Gecko) Chrome/96.0.4664.116YaApp_Android/22.10.1 YaSearchBrowser/22.10.1 BroPP/1.0 SA/3 Mobile Safari/537.36")
    # options = uc.ChromeOptions()
    # options.add_argument("--disable-dev-shm-usage")
    # options.binary_location = "/opt/chrome-linux64/chrome"
    # options.add_argument("--headless=new")
    # options.add_argument("--no-sandbox")
    # options.add_argument("--disable-gpu")
    # options.add_argument("--lang=zh-CN")
    # options.add_argument("--window-size=1920,1080")
    # options.add_argument(f"--proxy-server={proxy_url}")
    # driver = uc.Chrome(options=options, version_main=158)
    print(1)
    service = Service(
        executable_path="/usr/local/bin/chromedriver",  # 你之前手动装好的驱动路径
        log_path="/tmp/chromedriver.log",
    )
    driver = webdriver.Chrome(service=service, options=options)
    driver.execute_cdp_cmd("Network.enable", {})
    driver.execute_cdp_cmd("Network.setExtraHTTPHeaders", {
        "headers": {
            "Accept-Language": "zh-CN,zh;q=0.9",
            "X-Custom": "value",
        }
    })
    #driver = webdriver.Chrome(options=options)
    # driver.execute_cdp_cmd(
    #     "Page.addScriptToEvaluateOnNewDocument",
    #     {"source": "Object.defineProperty(navigator,'webdriver',{get:()=>undefined})"}
    # )
    print(2)
    wait = WebDriverWait(driver, 20)
    print(3)
    return driver, wait

def register(driver, wait, real_info):
    # ============================================================
    # 2. 打开注册页（可能触发 Altcha）
    # ============================================================
    print("打开注册页")
    try:
        driver.get("https://wap.hongchuan.shop/register")
        print("注册页已打开", flush=True)

        solve_altcha_if_present(driver, wait)

        wait.until(EC.presence_of_element_located((By.ID, "phone")))
        print("注册表单已加载", flush=True)


        # ============================================================
        # 3. 填写注册信息
        # ============================================================
        print("填写注册信息")
        driver.find_element(By.ID, "phone").send_keys(real_info["phone"])
        driver.find_element(By.ID, "name").send_keys(real_info["name"])
        driver.find_element(By.ID, "invite_code").send_keys("804069")
        driver.find_element(By.ID, "password").send_keys(get_passwd())
        driver.find_element(By.ID, "password_confirmation").send_keys(get_passwd())


        # ============================================================
        # 4. 识别图形验证码
        # ============================================================
        captcha_img = wait.until(
            EC.presence_of_element_located((By.ID, "captcha-image"))
        )
        wait.until(lambda d: d.execute_script(
            "return arguments[0].complete && arguments[0].naturalWidth > 0", captcha_img
        ))

        captcha_img.screenshot("register_captcha.png")
        with open("register_captcha.png", "rb") as f:
            captcha_code = ocr.classification(f.read()).strip()
        print("识别到的验证码：", captcha_code, flush=True)

        captcha_input = driver.find_element(By.ID, "captcha")
        captcha_input.clear()
        captcha_input.send_keys(captcha_code)


        # ============================================================
        # 5. 勾选协议并提交
        # ============================================================
        consent = driver.find_element(By.CSS_SELECTOR, "input[name='consent']")
        if not consent.is_selected():
            consent.click()

        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
        print("注册表单已提交", flush=True)


        # ============================================================
        # 6. 等待注册结果
        # ============================================================
        try:
            print("等待注册结果")
            wait.until(EC.url_changes("https://wap.hongchuan.shop/register"))
            print("注册后 URL：", driver.current_url, flush=True)
        except Exception:
            print("未跳转，检查页面提示", flush=True)
            try:
                toast = driver.find_element(By.ID, "global-toast")
                print("toast 文本：", toast.text, "| hidden=", toast.get_attribute("hidden"), flush=True)
            except Exception:
                pass
            body_text = driver.find_element(By.TAG_NAME, "body").text
            for kw in ["验证码", "错误", "已注册", "失败", "邀请码", "手机号"]:
                if kw in body_text:
                    idx = body_text.find(kw)
                    print(f"页面含'{kw}'：", body_text[max(0, idx-30):idx+60], flush=True)
        # 保存截图和源码，方便排查
        driver.save_screenshot("register_fail.png")
        with open("register_fail.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print("已保存 register_fail.png / register_fail.html", flush=True)
    except Exception as e:
        print("失败")
        print(e)
        raise

def get_invite_code(wait):
    invite_code = wait.until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "button[data-copy]"))
        ).get_attribute("data-copy")
    print("邀请码：", invite_code, flush=True)
    return invite_code

def save_info_to_csv(info, filepath="accounts.csv"):
    file_exists = os.path.exists(filepath)
    with open(filepath, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "phone", "idcard", "invite_code"])
        if not file_exists:
            writer.writeheader()   # 文件不存在时先写表头
        writer.writerow(info)

def main():
    real_info = randommsg.get_realinfo()
    driver, wait = start_browser()
    register(driver, wait, real_info)
    invite_code = get_invite_code(wait)
    real_info["invite_code"] = invite_code
    save_info_to_csv(real_info)
    flag = do_identity_verification(driver, wait, real_info)
    
    #if flag :

    do_daily_checkin(driver, wait)
    driver.quit()

if __name__ == "__main__":
    main()