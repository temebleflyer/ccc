import runpy
import time
import csv
import sys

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
            row["invite_code"]
            for row in reader
            if row["td_balance"] == "0.00"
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
def do18():
    data1234 = get18()
    print("in do18")
    print(data1234)
    for i in range(len(data1234)):
        print(data1234[i])
        sys.argv = ["shibie.py", "1", data1234[i]]
        runpy.run_path("shibie.py")
        time.sleep(3*60)
    phonenumber = get18_phone()
    print(phonenumber)
    for i in range(len(phonenumber)):
            print(phonenumber[i])
            sys.argv = ["shibie.py", "2", phonenumber[i]]
            runpy.run_path("shibie.py")
            time.sleep(2*60)

def do00():
    data1234 = get00()
    print("in do00")
    print(data1234)
    for i in range(len(data1234)):
        sys.argv = ["shibie.py", "3", data1234[i]]
        runpy.run_path("shibie.py")
        time.sleep(60)


while True:
    try:
        print("begin do18")
        do18()
        time.sleep(10*60)
        do00()
        time.sleep(10*60)
    except KeyboardInterrupt:
        print("手动停止")
        break
    except Exception as e:
        print("本轮出错:", e)
        time.sleep(60)
#runpy.run_path("shibie.py")