import sys, os, argparse
import PIL.Image as PImage
from PIL import ImageFont, ImageDraw
import cv2
import numpy as np
from randallmsg import randommsg


base_dir = os.path.join(os.path.dirname(__file__), 'usedres')

def generate_idcard_front(realinfo, avatar_path, use_cutout=False, out_prefix="zhengmian"):
    im = PImage.open(os.path.join(base_dir, 'zhengmian.png'))
    avatar = PImage.open(avatar_path)

    name_font = ImageFont.truetype(os.path.join(base_dir, 'hei.ttf'), 72)
    other_font = ImageFont.truetype(os.path.join(base_dir, 'hei.ttf'), 60)
    bdate_font = ImageFont.truetype(os.path.join(base_dir, 'fzhei.ttf'), 60)
    id_font = ImageFont.truetype(os.path.join(base_dir, 'ocrb10bt.ttf'), 72)

    draw = ImageDraw.Draw(im)
    draw.text((630, 690-440), realinfo["name"], fill=(0, 0, 0), font=name_font)
    draw.text((630, 840-450), realinfo["sex"], fill=(0, 0, 0), font=other_font)
    draw.text((1030, 840-450), realinfo["nation"], fill=(0, 0, 0), font=other_font)
    draw.text((630, 980-450), realinfo["birth_year"], fill=(0, 0, 0), font=bdate_font)
    draw.text((950, 980-450), realinfo["birth_month"], fill=(0, 0, 0), font=bdate_font)
    draw.text((950, 1475-450), realinfo["idcard"], fill=(0, 0, 0), font=id_font)
    draw.text((1150, 980-450), realinfo["birth_day"], fill=(0, 0, 0), font=bdate_font)
    addr = realinfo["address"]
    print(addr)
    loc = 1120-450
    start = 0
    while start + 11 < len(addr):
        draw.text((630, loc), addr[start:start + 11], fill=(0, 0, 0), font=other_font)
        start += 11
        loc += 100
    draw.text((630, loc), addr[start:], fill=(0, 0, 0), font=other_font)

    avatar = avatar.resize((500, 670)).convert('RGBA')
    im.paste(avatar, (1500, 690-450), mask=avatar)

    im.save(f'{out_prefix}_color.png')
    im.convert('L').save(f'{out_prefix}_bw.png')
    print(f"已生成 {out_prefix}_color.png / {out_prefix}_bw.png")

def generate_idcard_back(realinfo, use_cutout=False, out_prefix="fanmian"):
    im = PImage.open(os.path.join(base_dir, 'fanmian.png'))

    other_font = ImageFont.truetype(os.path.join(base_dir, 'hei.ttf'), 60)

    draw = ImageDraw.Draw(im)
    draw.text((1000, 890), realinfo["org"], fill=(0, 0, 0), font=other_font)
    draw.text((1000, 1030), realinfo["life"], fill=(0, 0, 0), font=other_font)

    im.save(f'{out_prefix}_color.png')
    im.convert('L').save(f'{out_prefix}_bw.png')
    print(f"已生成 {out_prefix}_color.png / {out_prefix}_bw.png")

def main():
    realinfo = randommsg.get_realinfo()
    generate_idcard_front(realinfo, avatar_path="avatar.jpg",)
    generate_idcard_back(realinfo)

if __name__ == "__main__":
    main()
