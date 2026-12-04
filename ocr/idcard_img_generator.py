import sys, os, argparse
import PIL.Image as PImage
from PIL import ImageFont, ImageDraw
import cv2
import numpy as np

base_dir = os.path.join(os.path.dirname(__file__), 'usedres')

def generate_idcard_front(name, sex, nation, year, mon, day, addr, idn,
                    avatar_path, use_cutout=False, out_prefix="zhengmian"):
    im = PImage.open(os.path.join(base_dir, 'zhengmian.png'))
    avatar = PImage.open(avatar_path)

    name_font = ImageFont.truetype(os.path.join(base_dir, 'hei.ttf'), 72)
    other_font = ImageFont.truetype(os.path.join(base_dir, 'hei.ttf'), 60)
    bdate_font = ImageFont.truetype(os.path.join(base_dir, 'fzhei.ttf'), 60)
    id_font = ImageFont.truetype(os.path.join(base_dir, 'ocrb10bt.ttf'), 72)

    draw = ImageDraw.Draw(im)
    draw.text((630, 690-440), name, fill=(0, 0, 0), font=name_font)
    draw.text((630, 840-450), sex, fill=(0, 0, 0), font=other_font)
    draw.text((1030, 840-450), nation, fill=(0, 0, 0), font=other_font)
    draw.text((630, 980-450), year, fill=(0, 0, 0), font=bdate_font)
    draw.text((950, 980-450), mon, fill=(0, 0, 0), font=bdate_font)
    draw.text((950, 1475-450), idn, fill=(0, 0, 0), font=id_font)
    draw.text((1150, 980-440), day, fill=(0, 0, 0), font=bdate_font)
    loc = 1120-450
    start = 0
    while start + 11 < len(addr):
        draw.text((630, loc), addr[start:start + 11], fill=(0, 0, 0), font=other_font)
        start += 11
        loc += 100
    # draw.text((630, loc), addr[start:], fill=(0, 0, 0), font=other_font)
    # draw.text((1050, 2750), org, fill=(0, 0, 0), font=other_font)
    # draw.text((1050, 2895), life, fill=(0, 0, 0), font=other_font)

    # 头像处理（简化版：直接贴，不抠图）
    avatar = avatar.resize((500, 670)).convert('RGBA')
    im.paste(avatar, (1500, 690-450), mask=avatar)

    im.save(f'{out_prefix}_color.png')
    im.convert('L').save(f'{out_prefix}_bw.png')
    print(f"已生成 {out_prefix}_color.png / {out_prefix}_bw.png")
    return addr
def generate_idcard_back(addr, org, life, use_cutout=False, out_prefix="fanmian"):
    im = PImage.open(os.path.join(base_dir, 'fanmian.png'))

    other_font = ImageFont.truetype(os.path.join(base_dir, 'hei.ttf'), 60)

    draw = ImageDraw.Draw(im)
    draw.text((1050, 890), org, fill=(0, 0, 0), font=other_font)
    draw.text((1050, 1030), life, fill=(0, 0, 0), font=other_font)

    im.save(f'{out_prefix}_color.png')
    im.convert('L').save(f'{out_prefix}_bw.png')
    print(f"已生成 {out_prefix}_color.png / {out_prefix}_bw.png")

if __name__ == "__main__":
    addr = generate_idcard_front(
        name="张三", sex="男", nation="汉",
        year="1990", mon="01", day="01",
        addr="北京市朝阳区某某街道某某号",
        idn="110101199001010011",
        avatar_path="avatar.jpg",
    )
    generate_idcard_back(
        addr,
        org="北京市公安局朝阳分局",
        life="2020.01.01-2040.01.01",
    )

            
