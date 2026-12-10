import json, pathlib

M1 = "测二氧化碳浓度（要真正测二氧化碳的传感器，读数准确可靠），同时测温度和湿度"
M2 = "小屏幕随时显示二氧化碳、温度、湿度读数"
M3 = "底部一圈灯：空气好时绿色，变差时转橙色，提醒开窗"
M4 = "光线暗时灯圈自动调暗，只在空气很差时才亮起提醒"
M5 = "USB 供电，插上就能用"

rows = [
 # ---- 程序 ----
 {"requirement": M1 + "（程序读数、校验）", "title": "程序能解析二氧化碳和温湿度读数",
  "status": "ok", "category": "code", "kind": "",
  "evidence": "checks/native_test.json：电脑上逻辑测试 7 项通过、0 项失败，含校验码、正常读数（850ppm/25.0℃/45%）、坏数据被拒绝。工作台另用板子配置编译了一遍：成功，内存用 5.1%，存储用 26.1%。",
  "do": ""},
 {"requirement": M2 + "（显示内容）", "title": "屏幕三行读数的格式算对了",
  "status": "ok", "category": "code", "kind": "",
  "evidence": "06-firmware/test：显示格式测试通过，850ppm 显示为“CO2   850 ppm”，读不到时显示“----”。",
  "do": ""},
 {"requirement": M3 + "（变色规则）", "title": "1000ppm 变橙，留 100ppm 回差",
  "status": "ok", "category": "code", "kind": "",
  "evidence": "06-firmware/test：999→绿，1000→橙，950 仍橙，899 回绿；1500 算很差。空气好时只亮绿、变差时红多绿少不带蓝，测试通过。",
  "do": ""},
 {"requirement": M4 + "（调暗规则）", "title": "天黑时只有空气很差才亮灯",
  "status": "ok", "category": "code", "kind": "",
  "evidence": "06-firmware/test：光线读数低于 300 算天黑、高于 450 回白天；天黑时好和变差都灭，很差才亮；环境越亮灯越亮。测试通过。",
  "do": ""},
 {"requirement": "程序在真主控芯片上跑", "title": "程序在真芯片上没跑过",
  "status": "unverified", "category": "code", "kind": "real",
  "evidence": "编译通过，但模拟开机只支持经典款 ESP32，这块 C3 没有模拟（checks/qemu.json）。二氧化碳模块的地址和命令是按同系列资料写的，没对过这颗的数据手册。",
  "do": "第一次上电跑自检，看各项是否 OK。"},
 # ---- 电源 ----
 {"requirement": M5 + "（电压够不够）", "title": "USB 5V 够用，最低 4.97 伏",
  "status": "ok", "category": "power", "kind": "",
  "evidence": "checks/power_sim.json：平时 0.07 安、最费电 0.22 安，电压最低 4.97 伏，高于 4.5 伏底线；普通 USB 口给 0.5 安。电源内阻 0.1 欧和电容 1000 微法是假设的数。",
  "do": ""},
 {"requirement": M5, "title": "主板 3.3V 能不能带三个模块",
  "status": "unverified", "category": "power", "kind": "real",
  "evidence": "3.3V 这一路最大约 115 毫安（04-wiring/wiring.md），主板稳压芯片能出多少查不到。灯圈经 1N4007 降到约 4.2V 是按二极管常见压降估的。",
  "do": "上电后量 3.3V 排和灯圈供电点电压。"},
 # ---- 功能与使用 ----
 {"requirement": M1, "title": "二氧化碳读数准不准",
  "status": "unverified", "category": "use", "kind": "real",
  "evidence": "STCC4 是真测二氧化碳的传感器，商品页精度 ±(100ppm+10%)，1000ppm 时约 ±200ppm，比红外式粗一倍（02-plan）。外壳里主控和灯圈的热会让温度读高多少，没算过。",
  "do": "哈气看读数涨，开窗看读数回落到 400-600。"},
 {"requirement": M2, "title": "坐在桌前看不看得清屏幕",
  "status": "unverified", "category": "use", "kind": "real",
  "evidence": "1.3 寸 128×64 黑白屏，深色前面板开窗。显示区在模块上的位置是按正中画的，偏不偏要到货看（05-structure/assembly_path.md）。",
  "do": "坐在平常的位置看三行字。"},
 {"requirement": M3, "title": "灯圈从灯带透出来匀不匀",
  "status": "unverified", "category": "use", "kind": "real",
  "evidence": "灯珠朝上照白色中层板，再从半透明灯带透出，没试过亮度和均匀度；平时亮度限在约 25%。",
  "do": "装好后白天看绿色、哈气看橙色。"},
 {"requirement": M4, "title": "天黑门槛 300 合不合你的房间",
  "status": "unverified", "category": "use", "kind": "real",
  "evidence": "天黑门槛（光线读数 300）是估的（decisions.json 第 6 步）。光线模块装在顶上 Φ4 小孔后面，孔会让读数变小多少不知道。",
  "do": "晚上关灯看灯圈是否熄灭，再调门槛。"},
 # ---- 外形与尺寸 ----
 {"requirement": "外形不超过 100×100×100 毫米", "title": "整机 66×62×87 毫米",
  "status": "ok", "category": "size", "kind": "",
  "evidence": "工作台从 05-structure/assembly.step 量外框：宽 66.0、深 62.0、高 87.0 毫米，都在 100 以内。",
  "do": ""},
 {"requirement": "重量不超过 300 克", "title": "整机重量没称过",
  "status": "unverified", "category": "size", "kind": "real",
  "evidence": "切片估的打印件用料共约 66.9 立方厘米（不含试件），按 PLA 每立方厘米 1.24 克约 83 克。五块模块和螺丝的重量商品页没写，是 unknown，所以总重没法算。",
  "do": "装好后放厨房秤上称。"},
 # ---- 装配与结构 ----
 {"requirement": "零件在模型里互不相碰", "title": "15 个零件 0 处相碰",
  "status": "ok", "category": "fit", "kind": "",
  "evidence": "checks/clash.json：15 个实体、15 组配对，相碰 0、坏实体 0；工作台交付前重跑一遍结果一样。",
  "do": ""},
 {"requirement": "能按顺序装进去", "title": "装配路径 33 项检查 0 处卡住",
  "status": "ok", "category": "fit", "kind": "",
  "evidence": "checks/path.json：按 15 件的装配顺序逐件推进，33 项检查，卡住 0、松动 0。只查了零件路径，手指和镊子伸不伸得进去没法查。",
  "do": ""},
 {"requirement": "买来的模块尺寸和外壳对得上", "title": "模块尺寸多数是猜的",
  "status": "unverified", "category": "fit", "kind": "real",
  "evidence": "主控、屏幕、灯圈、二氧化碳模块的尺寸商品页没写，外壳按猜的尺寸画（05-structure/assembly_path.md）。二氧化碳模块比 32×27 大，后壁导槽要重排。USB-C 孔高度也是猜的。",
  "do": "到货先量，再打试件和外壳。"},
 {"requirement": "打印件之间的配合松紧", "title": "灯圈凸台、面板槽、铜螺母孔要试",
  "status": "unverified", "category": "fit", "kind": "printer",
  "evidence": "中层板上有 2 处缝隙偏紧（checks/dfm.json）。灯圈凸台 Φ25、面板槽 2.4 毫米宽、铜螺母孔 Φ4 都取决于打印机的胖瘦。",
  "do": "先打试件，四样都合适再打外壳。"},
 # ---- 打印 ----
 {"requirement": "打印件都能切片打印", "title": "6 件都切出来了，约 6.5 小时",
  "status": "ok", "category": "print", "kind": "",
  "evidence": "checks/slice.json：6 件全部切片成功，都不会倒，都不用支撑，合计约 6.5 小时（外壳 206 分钟最长）。这是工作台的估算，换你的打印机要重切。",
  "do": ""},
 {"requirement": "外壳倒着打的悬空处", "title": "外壳有一处 8.2 毫米搭桥",
  "status": "unverified", "category": "print", "kind": "printer",
  "evidence": "checks/dfm.json：print_shell 有约 8.2 毫米搭桥、0.3 平方厘米悬空，不加支撑。搭得好不好看打印机冷却。",
  "do": "打外壳时风扇开足；下垂明显就在这处加支撑。"},
 {"requirement": "半透明灯带的透光效果", "title": "灯带用料决定透光",
  "status": "unverified", "category": "print", "kind": "printer",
  "evidence": "print_band 设计成半透明 PETG，直立打，只要 11 分钟。不同牌子的料透光差很多。",
  "do": "先打一圈灯带对着灯看，太透就换偏乳白的料。"},
 # ---- 成本 ----
 {"requirement": "零件钱不超过 200 元", "title": "零件钱 233.56 元，超 33.56 元",
  "status": "warn", "category": "cost", "kind": "",
  "evidence": "02-plan/plan.json 合计 233.56 元（其中辅料 15 元、打印料 8 元是估的）。用户在 asks.json 回答：“Accepted in the studio”。铜螺母、M3 螺丝、脚垫、泡棉胶、二极管、电容、洞洞板、USB 线价格查不到，不在这个数里，实际还会更高。",
  "do": "按 bom.csv 买，待确认的小件自己比价。"},
 {"requirement": "售价不超过 600 元", "title": "按零件钱推算售价约 700 元",
  "status": "warn", "category": "cost", "kind": "",
  "evidence": "售价上限是按零件钱 ×3 倒推的；233.56 元 ×3 约 700 元，超 600。asks.json 里用户接受的那一题写明“售价跟着约 700 元”，回答是“Accepted in the studio”。",
  "do": "自用不卖可以不管；要卖再重新定价。"},
]

real_world = [
 {"title": "第一次上电和自检", "category": "power",
  "how": "按 bringup.md 在壳外桌面上一步步上电，烧好程序看串口自检。主控、I2C、二氧化碳通信、光线四项都 OK，屏幕逐行出字，灯圈 12 颗依次亮，3.3V 排在 3.2-3.4 伏之间，就算过。",
  "covers": ["程序在真主控芯片上跑", M5]},
 {"title": "到货量尺寸，打试件再试装", "category": "fit",
  "how": "到货先量四块模块的长宽厚，和 assembly.py 里的数对照；再打试件和外壳试装。模块放得进挡边、屏幕显示区在窗口正中、USB-C 线插得到底，装好后称重在 300 克以内，就算过。",
  "covers": ["买来的模块尺寸和外壳对得上", "重量不超过 300 克"]},
 {"title": "二氧化碳读数对一对", "category": "use",
  "how": "装好壳通电 30 分钟以上再看。对着通气口哈气，读数几十秒内明显上升；开窗 10 分钟，读数回到约 400-600ppm。温度和房间里别的温度计比，差 2 度以内算正常，差太多说明壳里的热传过去了。",
  "covers": [M1]},
 {"title": "放到书桌上用一天一夜", "category": "use",
  "how": "白天坐在平常的位置看屏幕三行字看得清；关上门窗等读数过 1000，灯圈转橙。晚上关灯，灯圈应熄灭，只有过 1500 才亮。熄不了或白天就熄了，就改程序里的天黑门槛。",
  "covers": [M2, M3, M4]},
]

# 自查：每条 real 行都被覆盖
for r in rows:
    if r["status"] == "unverified" and r["kind"] == "real":
        assert any(r["requirement"].startswith(c) or c.startswith(r["requirement"]) for g in real_world for c in g["covers"]), r["requirement"]
    if r["status"] == "warn" or r["kind"] == "printer":
        assert r["do"], r["requirement"]
    assert len(r["title"]) <= 30, r["title"]

out = pathlib.Path(__file__).with_name("check.json")
out.write_text(json.dumps({"rows": rows, "real_world": real_world}, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(rows), "rows,", len(real_world), "groups")
