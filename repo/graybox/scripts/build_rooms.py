# -*- coding: utf-8 -*-
"""
长明戏院 · 房间灰盒批量生成器
- 按 CAD 一层/二层平面图的轴网与房间边界，逐间生成 Three.js 灰盒场景
- 每个房间输出 <房间名>_灰盒.html（three.js 内联，file:// 可直接打开）
- 尺寸全部来自图纸，不做臆测；假设项在页面标题里标注
"""
import io, os, json, re, math

BASE = os.path.dirname(os.path.abspath(__file__))
# three.js 从 graybox/vendor 读取（vendored，离线可用）
_GRAYBOX = os.path.dirname(BASE)
THREE_SRC = io.open(os.path.join(_GRAYBOX, 'vendor', 'three.module.js'), encoding='utf-8').read()

# ---------------- 轴网（单位 m，严格按修订版平面图） ----------------
# ===== 地上（一层/二层）=====
# X 轴（1-6）：7.2 / 2.4 / 9.6 / 2.4 / 7.2 = 28.8
XS = [0.0, 7.2, 9.6, 19.2, 21.6, 28.8]   # 1,2,3,4,5,6 轴
# Z 轴（A-F）：6.0 / 7.2 / 18.0 / 7.2 / 6.0 = 44.4（A=0 南 → F=44.4 北）
ZS = {'A': 0.0, 'B': 6.0, 'C': 13.2, 'D': 31.2, 'E': 38.4, 'F': 44.4}
# 观戏大厅内部 C-D 段被侧房切分：13/14 占 C-D 上半，05/19 占下半
Z_MID = 22.2   # C-D 段中点（13.2 + 18.0/2）

# ===== 地下层 −3.000（轴网独立，与地上不同）=====
# X 轴（1-4）：5.4 / 7.8 / 6.6 = 24.0
XSB = [0.0, 5.4, 13.2, 19.8]             # 1,2,3,4 轴（注意 19.8 是 3 轴，24.0 是 4 轴）
XSB.append(24.0)
# Z 轴（A-E）：5.8 / 6.2 / 6.6 / 6.2 / 3.2 = 27.0（A=0 南 → E=27.0 北）
# 其中 E 轴以南 3.2m 为"未开挖区域"，不计入可用空间
ZSB = {'A': 0.0, 'B': 5.8, 'C': 12.0, 'D': 18.6, 'E': 24.8}
ZSB_UNEXCAVATED = (24.8, 28.0)   # 未开挖区域（3.2m）


def X(i, basement=False):  # 轴号
    return (XSB if basement else XS)[i - 1]


def Z(a, basement=False):
    return (ZSB if basement else ZS)[a]

# ---------------- 房间表（严格按修订版一层平面图） ----------------
# x1,x2 用轴号；z1,z2 用轴字母（南→北）；zmid 用于 C-D 段被切分的房间
ROOMS = [
    # ===== 一层 ±0.000 =====
    dict(code='01', name='戏院正门',      x=(3, 4), z=('A', 'A'), note='门楼，南向主入口', depth=6.0),
    dict(code='02', name='接待大厅',      x=(3, 4), z=('A', 'B'), note='门厅，通观众厅'),
    dict(code='03', name='售票账房',      x=(1, 2), z=('A', 'B'), note='票据·账本'),
    dict(code='04', name='值守门房',      x=(5, 6), z=('A', 'B'), note='钥匙·登记簿'),
    dict(code='05', name='后勤室',        x=(1, 2), z=('B', 'C'), note='物资·下楼梯'),
    dict(code='06', name='观戏大厅',      x=(3, 4), z=('B', 'E'), note='挑高观众席'),
    dict(code='07', name='长明戏台',      x=(3, 4), z=('D', 'E'), note='影窗·影灯'),
    dict(code='08', name='戏台后台',      x=(3, 4), z=('E', 'F'), note='演出准备·上二层'),
    dict(code='09', name='影箱库',        x=(1, 2), z=('E', 'F'), note='地下暗门'),
    dict(code='10', name='刻影工坊',      x=(1, 2), z=('D', 'E'), note='皮影修复'),
    dict(code='11', name='师傅旧居',      x=(5, 6), z=('E', 'F'), note='日记·信件'),
    dict(code='12', name='乐器排练房',    x=(5, 6), z=('D', 'E'), note='乐谱·乐器'),
    dict(code='13', name='杂物间',        x=(1, 2), z=('C', 'D'), note='维修工具', z1=Z_MID),
    dict(code='14', name='弟子居室',      x=(5, 6), z=('C', 'D'), note='近期活动', z1=Z_MID),
    dict(code='19', name='设备室',        x=(5, 6), z=('B', 'C'), note='供电·照明'),
    # ===== 二层 +6.000 =====
    dict(code='15', name='藏影阁',        x=(1, 2), z=('E', 'F'), note='珍藏影人·样谱', lv=2),
    dict(code='16', name='二层观戏廊',    x=(3, 4), z=('B', 'E'), note='环廊观戏', lv=2),
    dict(code='20', name='戏班档案室',    x=(5, 6), z=('E', 'F'), note='旧档案·剧本', lv=2),
    dict(code='21', name='旧排练室',      x=(1, 2), z=('D', 'E'), note='动作记录', lv=2),
    dict(code='22', name='戏服储藏室',    x=(1, 2), z=('C', 'D'), note='戏服·箱柜', lv=2, z1=Z_MID),
    dict(code='23', name='灯光控制室',    x=(5, 6), z=('D', 'E'), note='灯光机关', lv=2),
    dict(code='24', name='旧休息室',      x=(5, 6), z=('C', 'D'), note='人物往事', lv=2, z1=Z_MID),
    dict(code='25', name='维修间',        x=(1, 2), z=('B', 'C'), note='备用器材', lv=2),
    dict(code='26', name='封闭包厢',      x=(5, 6), z=('B', 'C'), note='隐藏线索', lv=2),
    # ===== 地下层 −3.000（轴网独立：X 1-4 = 5.4/7.8/6.6，Z A-E = 5.8/6.2/6.6/6.2）=====
    # 北侧 A-B 段（进深 5.8m）
    dict(code='18', name='封存室',        x=(2, 3), z=('A', 'B'), note='戏班遗物·真相', lv=0, basement=True),
    dict(code='17', name='地下储藏室',    x=(1, 2), z=('A', 'B'), note='木箱·旧物', lv=0, basement=True),
    dict(code='27', name='旧器材库',      x=(3, 4), z=('A', 'B'), note='废弃演出器材', lv=0, basement=True),
    # 中部 B-C 段（进深 6.2m）
    dict(code='28', name='旧道具修理室',  x=(2, 3), z=('B', 'C'), note='废旧道具·工具', lv=0, basement=True),
    dict(code='29', name='废弃机房',      x=(3, 4), z=('B', 'C'), note='旧电机·管线', lv=0, basement=True),
    # 中部 C-D 段（进深 6.6m）
    dict(code='30', name='清洁杂物间',    x=(1, 2), z=('C', 'D'), note='后勤工具', lv=0, basement=True),
    dict(code='31', name='封闭储物间',    x=(2, 3), z=('C', 'D'), note='被遗忘的旧物', lv=0, basement=True),
    # 南侧 D-E 段（进深 6.2m）
    dict(code='32', name='地下配电室',    x=(2, 3), z=('D', 'E'), note='供电恢复机关', lv=0, basement=True),
    dict(code='33', name='管线检修室',    x=(3, 4), z=('D', 'E'), note='维修记录', lv=0, basement=True),
]

# 层高
LEVEL_H = {0: 3.0, 1: 6.0, 2: 3.6}   # 地下 −3.0→±0.0；一层 ±0→+6.0；二层 +6.0→+9.6
LEVEL_Z = {0: -3.0, 1: 0.0, 2: 6.0}

# ---------------- 家具坐标自适应收拢 ----------------
# 家具坐标是按"标准房间 7.2×7.2"手写的局部坐标（房间中心为原点）。
# 但实际房间从 7.2×7.2 到 9.6×24 不等，硬套会穿墙/悬空。
# 这里按比例把家具收进墙内：留 0.35m 净距，超出则等比压缩。
#
# 例外：部分房间的家具是按实际房间尺寸精确摆放的（如 07 戏台的影窗贴台口），
# 这类房间在 PRECISE_ROOMS 里登记，跳过收拢，避免层次被压塌。
PRECISE_ROOMS = {'07', '08', '12', '15', '17', '18', '27', '28', '29', '30', '31', '32', '33'}


def fit_furniture(F, w, d, margin=0.35, code=None):
    if code in PRECISE_ROOMS:
        return F
    hx, hz = w / 2 - margin, d / 2 - margin
    if hx <= 0.2 or hz <= 0.2:
        return F
    out = []
    for f in F:
        g = dict(f)
        # 允许的最大偏移 = 墙内边界 - 自身半尺寸
        mx = max(0.0, hx - f['w'] / 2 - 0.02)
        mz = max(0.0, hz - f['d'] / 2 - 0.02)
        # 原始设计基准半宽/半深（标准房 3.6 / 3.6）
        base_x, base_z = 3.6, 3.6
        if abs(f['x']) > mx:
            g['x'] = mx if f['x'] > 0 else -mx
        if abs(f['z']) > mz:
            g['z'] = mz if f['z'] > 0 else -mz
        # 家具本身比房间还宽 → 等比缩小
        if f['w'] > hx * 2:
            k = (hx * 2) / f['w']
            g['w'] = f['w'] * k
        if f['d'] > hz * 2:
            k = (hz * 2) / f['d']
            g['d'] = f['d'] * k
        # 高度不超过净高
        out.append(g)
    return out

# ---------------- 按房间类型给家具/道具（灰盒占位，尺寸合理） ----------------
def furniture(code):
    """返回 [(kind, w,h,d, x,y,z, ry, label)]，局部坐标以房间中心为原点"""
    F = []
    def b(w, h, d, x, y, z, label, ry=0, kind='box'):
        F.append(dict(kind=kind, w=w, h=h, d=d, x=x, y=y, z=z, ry=ry, label=label))

    if code == '01':   # 戏院正门（门楼：门洞、匾额、门柱）
        b(9.0, 0.30, 5.6, 0, 0.15, 0, '门厅地面', kind='platform')
        b(1.6, 3.2, 0.30, -2.4, 1.6, -2.4, '门柱')
        b(1.6, 3.2, 0.30,  2.4, 1.6, -2.4, '门柱')
        b(6.4, 0.5, 0.25, 0, 3.5, -2.4, '匾额')
        b(0.5, 2.6, 0.5, -3.6, 1.3, 2.2, '立灯')
        b(0.5, 2.6, 0.5,  3.6, 1.3, 2.2, '立灯')
    elif code == '02':   # 接待大厅
        b(2.4, 0.9, 0.9, 0, 0.45, -0.6, '接待柜台')
        b(0.5, 1.6, 0.5, -2.0, 0.8, 1.2, '立灯')
        b(0.5, 1.6, 0.5, 2.0, 0.8, 1.2, '立灯')
        # 戏单/海报架（民国戏院戏单文化）
        b(1.20, 1.60, 0.10, -2.60, 1.10, -2.60, '戏单海报架')
        b(1.00, 1.30, 0.04, -2.60, 1.10, -2.54, '戏单')
    elif code == '03':  # 售票账房
        b(1.6, 0.85, 0.8, 0, 0.43, 0.8, '账桌')
        b(0.45, 0.9, 0.45, 0, 0.45, 0.0, '座椅')
        b(0.9, 1.8, 0.45, 0, 0.9, -2.2, '票据柜')
        # 售票口带窗口的隔断（真光剧场"两侧设售票处"）
        b(2.40, 2.20, 0.12, 0, 1.10, 2.40, '售票隔断')
        b(0.70, 0.50, 0.14, 0, 1.35, 2.40, '售票窗口')
    elif code == '04':  # 值守门房
        b(1.2, 0.8, 0.7, -0.9, 0.4, 0.6, '登记桌')
        b(0.45, 0.9, 0.45, -0.9, 0.45, -0.2, '座椅')
        b(0.6, 1.9, 0.5, 1.6, 0.95, -2.0, '钥匙柜')
        # 班社木牌（班主门首悬小木牌书班名）
        b(0.40, 0.60, 0.06, 2.20, 2.00, 2.60, '班社木牌')

    elif code == '05':  # 后勤室
        b(1.8, 1.6, 0.6, -1.4, 0.8, -1.8, '物资架')
        b(1.8, 1.6, 0.6, 1.4, 0.8, -1.8, '物资架')
        b(0.9, 0.9, 0.9, 1.6, 0.45, 1.4, '木箱')
    elif code == '06':  # 观戏大厅（民国座位规制：池座对号位 + 两侧普通位，折叠椅）
        # 房间约 9.6×24m，容 ~200 席（真光剧场楼下 500 余席的量级参照）
        # 8 列 × 25 排 = 200 席；中间 4 列为对号位，两侧各 2 列为普通位
        rows, cols = 25, 8
        for r in range(rows):
            for c in range(cols):
                x = -3.5 + c * 1.0
                z = -10.8 + r * 0.90
                label = '对号座' if 2 <= c <= 5 else '普通座'
                b(0.46, 0.42, 0.46, x, 0.21, z, label, kind='seat')
        # 地面色差条带：中间对号区（深色薄板示意）
        b(4.60, 0.02, 22.4, 0, 0.01, 0, '对号区地面', kind='mat')

    elif code == '07':  # 长明戏台（非遗硬参数：麻纸影窗 1.75×1.21m、悬吊麻油灯）
        # 台面 9.6×7.2，北侧（z 正方向）为台口/影窗，南侧为观众方向
        b(9.6, 0.35, 7.2, 0, 0.17, 0, '台面', kind='platform')
        # 影窗：孝义皮影麻纸窗标准 1.75m 宽 × 1.21m 高，贴北墙（台口）
        # 窗底沿离台面 0.9m，窗中心高 0.9 + 1.21/2 = 1.505m
        b(1.75, 1.21, 0.10, 0, 1.51, 3.30, '麻纸影窗', kind='screen')
        # 影窗两侧上下场门洞（0.9m 宽 × 1.9m 高，与影窗留 0.4m 间隙，避免遮挡窗面）
        b(0.90, 1.90, 0.12, -1.95, 0.95, 3.30, '上场门', kind='doorway')
        b(0.90, 1.90, 0.12,  1.95, 0.95, 3.30, '下场门', kind='doorway')
        # 影灯：悬吊麻油灯，位于影窗正后方（更靠北，z 略大于影窗）
        b(0.30, 0.30, 0.30, 0, 2.30, 3.52, '悬吊麻油灯', kind='lamp')
        b(0.04, 0.90, 0.04, 0, 2.95, 3.52, '灯绳', kind='cord')
        # 影窗后方挂影人长绳（两道细横杆，只挂在影窗两侧，不横穿窗面）
        b(0.70, 0.04, 0.04, -1.30, 2.05, 2.90, '挂影绳', kind='cord')
        b(0.70, 0.04, 0.04,  1.30, 2.05, 2.90, '挂影绳', kind='cord')
        b(0.70, 0.04, 0.04, -1.30, 1.75, 2.90, '挂影绳', kind='cord')
        b(0.70, 0.04, 0.04,  1.30, 1.75, 2.90, '挂影绳', kind='cord')
        # 签手椅（影窗正后方偏南，坐姿操纵，距影窗约 1.0m）
        b(0.45, 0.90, 0.45, 0, 0.45, 2.30, '签手椅', kind='seat')

    elif code == '08':  # 戏台后台（按班社分工：前声/签手/后槽/掌灯）
        # 化妆台（民国戏班后台惯例）
        b(1.8, 0.85, 0.8, -1.2, 0.43, 1.6, '化妆台')
        b(0.6, 1.9, 0.5, 2.2, 0.95, -1.6, '道具柜')
        b(0.9, 1.4, 0.6, 0.0, 0.7, 2.4, '衣箱')
        # 摆台：两道挂影人长绳，挂一排薄影人片（示意 150 件戳子）
        b(3.20, 0.04, 0.04, 0, 2.10, -1.20, '挂影人长绳', kind='cord')
        b(3.20, 0.04, 0.04, 0, 1.80, -1.20, '挂影人长绳', kind='cord')
        # 薄影人片阵列：片宽 0.22、间距 0.38（留缝可分辨），片顶贴下横杆向下垂挂
        for i in range(8):
            b(0.22, 0.55, 0.02, -1.33 + i * 0.38, 1.51, -1.20, '影人片', kind='puppet')
        # 前声位小桌 + 戏本摞（前声管戏本）
        b(0.90, 0.75, 0.60, -2.20, 0.38, 0.60, '前声桌')
        b(0.30, 0.18, 0.24, -2.20, 0.84, 0.60, '戏本摞')
        # 影偶包（布包体块）
        b(0.55, 0.35, 0.45, 1.80, 0.18, 0.80, '影偶包')
        b(0.55, 0.35, 0.45, 1.80, 0.53, 0.80, '影偶包')
        # 灯具架（麻油灯、灯捻罐，后槽保管）
        b(0.70, 1.60, 0.35, 2.60, 0.80, 1.60, '灯具架')
        b(0.22, 0.22, 0.22, 2.60, 1.72, 1.60, '麻油灯')
        b(0.18, 0.24, 0.18, 2.60, 1.20, 1.60, '灯捻罐')
        # 楼梯口（下地下：民国戏院化妆室常在舞台下地下室，呼应地下层封存室）
        b(1.20, 0.06, 1.00, -2.60, 0.03, -2.40, '下地下梯口', kind='mat')

    elif code == '09':  # 影箱库（12 包按行当分包，签手管头茬/帮签管身子/后槽管铜器亮子）
        # 成组码放：3 箱一摞、两摞并排（行当包：文女/武女/文生/武生/纱帽包…）
        for row in range(2):
            for i in range(3):
                for k in range(2):   # 每摞 2 层
                    b(1.10, 0.60, 0.70,
                      -1.60 + i * 1.60, 0.30 + k * 0.62, -1.40 + row * 1.80,
                      '影箱（行当包）')
        # 行当标签位（箱面小色块，灰盒阶段用薄片示意）
        for i in range(3):
            b(0.30, 0.10, 0.02, -1.60 + i * 1.60, 0.55, -1.74, '行当标签')
        # 亮子箱（影窗专用，后槽保管，比影箱略大更扁）
        b(1.50, 0.30, 0.90, 1.90, 0.15, 2.20, '亮子箱')
        # 铜器箱（打击乐器，后槽保管）
        b(0.80, 0.55, 0.60, -2.20, 0.28, 2.20, '铜器箱')
        # 门边班名木牌（"凡班主多于住宅门首悬小木牌，上书其班名"）
        b(0.40, 0.60, 0.06, 0, 2.10, 3.40, '班名木牌')

    elif code == '10':  # 刻影工坊（推皮法：刀尖扎枣木板不动，右手推皮）
        b(2.2, 0.12, 1.0, 0, 0.95, 2.2, '刻影工作台')
        # 枣木板（推皮法承垫物，孝义特色技法标志）
        b(0.55, 0.06, 0.42, 0, 1.04, 2.10, '枣木板')
        b(0.08, 1.6, 2.2, 3.3, 1.7, 1.0, '工具架')
        # 雕凿挂排（40 多把，一排细长体块）+ 铁笔、锥子小盒
        for i in range(12):
            b(0.025, 0.28, 0.025, 3.24, 1.75, -0.10 + i * 0.16, '雕凿')
        b(0.14, 0.08, 0.22, 3.24, 1.20, 1.60, '铁笔盒')
        b(0.14, 0.08, 0.22, 3.24, 1.20, 1.90, '锥子盒')
        b(0.08, 1.8, 1.6, -3.3, 1.0, -2.4, '牛皮原料架')
        # 醒皮湿布包裹堆（矮体块）
        b(0.60, 0.28, 0.50, -2.40, 0.14, -1.20, '醒皮湿布堆')
        b(1.0, 1.3, 0.05, 1.8, 2.2, 4.4, '样谱挂墙')
        # 颜料架（铜绿、栀子黄、银朱瓶）
        b(0.60, 1.20, 0.30, 2.60, 0.60, 3.60, '颜料架')
        b(0.10, 0.16, 0.10, 2.45, 0.90, 3.60, '铜绿瓶')
        b(0.10, 0.16, 0.10, 2.65, 0.90, 3.60, '栀子黄瓶')
        b(0.10, 0.16, 0.10, 2.85, 0.90, 3.60, '银朱瓶')
        b(0.06, 1.2, 2.0, -3.4, 2.4, 1.4, '成品影人挂架')
        # 影人部件分格柜（头茬/身子/四肢分开放，组装才插头）
        b(1.20, 1.60, 0.45, 0.60, 0.80, -2.80, '影人部件分格柜')

    elif code == '11':  # 师傅旧居
        b(1.9, 0.5, 1.2, 0, 0.25, -1.8, '木床')
        b(1.2, 0.8, 0.7, 0, 0.4, 1.2, '书桌')
        b(0.45, 0.9, 0.45, 0, 0.45, 0.4, '座椅')
        b(0.9, 1.8, 0.45, 2.4, 0.9, -1.4, '衣柜')
    elif code == '12':  # 乐器排练房（两派并存：皮腔纸窗 vs 碗碗腔纱窗）
        for i in range(4):
            b(0.40, 0.90, 0.40, -1.80 + i * 1.20, 0.45, 0.60, '鼓架')
        b(1.80, 0.50, 0.60, 0, 0.25, -2.20, '乐器箱')
        b(0.45, 0.90, 0.45, 1.40, 0.45, -1.20, '座椅')
        # 皮腔主奏乐器挂架：小唢呐 / 笙 / 笛子（"吹唱艺术"）
        # 灰盒阶段乐器体块适度放大（真实尺寸太小，缩略图看不出），挂在板前方
        b(1.60, 1.80, 0.08, -2.40, 1.40, -2.40, '皮腔乐器挂架')
        b(0.10, 0.80, 0.10, -2.95, 1.45, -2.10, '小唢呐')
        b(0.10, 0.80, 0.10, -2.70, 1.45, -2.10, '小唢呐')
        b(0.30, 0.60, 0.30, -2.30, 1.45, -2.10, '笙')
        b(0.08, 0.85, 0.08, -1.90, 1.50, -2.10, '笛子')
        # 碗碗腔乐器架：胡胡 / 二弦 / 月琴 / 铜铃（陕西传入，纱窗）
        b(1.60, 1.80, 0.08, 2.40, 1.40, -2.40, '碗碗腔乐器架')
        b(0.22, 0.85, 0.16, 2.95, 1.45, -2.10, '胡胡')
        b(0.20, 0.80, 0.14, 2.65, 1.43, -2.10, '二弦')
        b(0.40, 0.40, 0.14, 2.20, 1.45, -2.10, '月琴')
        b(0.26, 0.26, 0.10, 1.80, 1.40, -2.10, '铜铃')

    elif code == '13':  # 杂物间
        b(1.6, 1.8, 0.6, -1.4, 0.9, -1.6, '工具架')
        b(0.8, 0.8, 0.8, 1.4, 0.4, 1.4, '杂物箱')
        b(0.8, 0.8, 0.8, 1.4, 1.2, 1.4, '杂物箱')
    elif code == '14':  # 弟子居室
        b(1.9, 0.5, 1.1, 0, 0.25, -1.8, '木床')
        b(1.0, 0.75, 0.6, 0, 0.38, 1.0, '书桌')
        b(0.45, 0.9, 0.45, 0, 0.45, 0.2, '座椅')
        b(0.5, 1.2, 0.4, 2.4, 0.6, -1.0, '行李箱')
        # 废皮练习片（弟子从废皮练起刻影）
        b(0.60, 0.03, 0.45, 0.60, 0.77, 1.00, '废皮练习片')
        b(0.60, 0.03, 0.45, 0.60, 0.81, 1.00, '废皮练习片')

    elif code == '19':  # 设备室
        b(1.2, 1.8, 0.7, -1.4, 0.9, -1.8, '配电柜')
        b(1.2, 1.8, 0.7, 0.4, 0.9, -1.8, '配电柜')
        b(0.8, 0.6, 0.6, 1.6, 0.3, 1.2, '工具箱')
    elif code == '15':  # 藏影阁（分格抽屉柜 + 样谱挂架 + 老影人展示挂架）
        # 分格抽屉柜（头茬/身段/四肢/砌末分格）
        for i in range(4):
            b(0.90, 1.90, 0.50, -1.80 + i * 1.20, 0.95, -2.00, '分格抽屉柜')
        # 抽屉格（每柜 4 层，薄板示意分格）
        for i in range(4):
            for k in range(4):
                b(0.80, 0.02, 0.46, -1.80 + i * 1.20, 0.45 + k * 0.45, -2.00, '抽屉格')
        b(1.00, 0.80, 0.60, 0, 0.40, 1.60, '样谱箱')
        # 样谱挂架（样谱卷存、展示时挂）
        b(1.60, 1.20, 0.08, -2.40, 1.80, 2.60, '样谱挂架')
        # 老影人展示挂架（"全堂影子"4 椅 4 马 / "半堂"2 椅 2 马）
        b(2.40, 0.04, 0.04, 1.40, 2.20, 2.60, '展示挂杆', kind='cord')
        for i in range(4):   # 片顶贴挂杆，向下垂挂
            b(0.36, 0.52, 0.02, 0.40 + i * 0.60, 1.92, 2.60, '老影人', kind='puppet')

    elif code == '16':  # 二层观戏廊（环廊：长椅 + 栏杆 + 靠戏台端包厢）
        for i in range(5):
            b(0.9, 0.45, 0.9, -3.2, 0.22, -12.0 + i * 6.0, '长椅')
            b(0.9, 0.45, 0.9,  3.2, 0.22, -12.0 + i * 6.0, '长椅')
        b(0.10, 1.0, 30.0, -4.4, 0.5, 0, '栏杆', kind='rail')
        b(0.10, 1.0, 30.0,  4.4, 0.5, 0, '栏杆', kind='rail')
        # 靠戏台一端 3 个包厢（民国"楼上前 3 排设包厢"，半围合体块）
        for i in range(3):
            px = -3.0 + i * 3.0
            b(2.40, 0.10, 2.00, px, 0.05, -12.60, '包厢地台')
            b(0.12, 1.10, 2.00, px - 1.20, 0.55, -12.60, '包厢隔板')
            b(0.12, 1.10, 2.00, px + 1.20, 0.55, -12.60, '包厢隔板')
            b(2.20, 0.40, 0.50, px, 0.30, -11.80, '包厢长椅')

    elif code == '20':  # 戏班档案室（前声师傅的房间：戏本归前声保管）
        for i in range(4):
            b(0.50, 2.00, 0.90, -1.80 + i * 1.20, 1.00, -2.00, '档案架')
        b(1.20, 0.75, 0.60, 0, 0.38, 1.40, '阅档桌')
        # 剧本箱（孝义现藏 200 余本剧本设定）
        b(0.90, 0.55, 0.60, -2.20, 0.28, 1.40, '剧本箱')
        b(0.90, 0.55, 0.60, -2.20, 0.85, 1.40, '剧本箱')
        b(0.30, 0.14, 0.22, 2.20, 0.90, -1.60, '戏本摞')
        b(0.30, 0.14, 0.22, 2.20, 1.05, -1.60, '戏本摞')

    elif code == '21':  # 旧排练室
        b(1.2, 0.05, 2.4, 0, 0.03, 0, '练功垫', kind='mat')
        b(0.5, 1.6, 0.5, -2.6, 0.8, -2.0, '木桩')
    elif code == '22':  # 戏服储藏室
        for i in range(3):
            b(1.2, 1.8, 0.6, -1.6 + i * 1.6, 0.9, -2.0, '戏服柜')
        b(0.9, 0.9, 0.9, 1.6, 0.45, 1.2, '箱柜')
    elif code == '23':  # 灯光控制室
        b(1.6, 0.9, 0.7, 0, 0.45, 1.6, '控制台')
        b(0.45, 0.9, 0.45, 0, 0.45, 0.8, '座椅')
        b(0.6, 1.8, 0.4, 2.4, 0.9, -1.6, '配电极')
    elif code == '24':  # 旧休息室
        b(0.8, 0.4, 1.9, -1.6, 0.2, 0, '长榻')
        b(0.6, 0.7, 0.6, 1.4, 0.35, 1.2, '茶几')
        b(0.45, 0.9, 0.45, 1.4, 0.45, 0.2, '座椅')
    elif code == '25':  # 维修间
        b(1.8, 0.85, 0.8, 0, 0.43, 0.8, '维修台')
        b(1.6, 1.8, 0.5, -1.6, 0.9, -2.0, '器材架')
        b(0.6, 0.6, 0.6, 1.6, 0.3, -1.6, '工具箱')
    elif code == '26':  # 封闭包厢
        b(1.8, 0.45, 0.8, 0, 0.22, 1.4, '长椅')
        b(0.6, 0.7, 0.6, 0, 0.35, 0.4, '小几')
    # ===== 地下层 −3.000 =====
    elif code == '17':  # 地下储藏室（木箱·旧物）
        for i in range(3):
            for k in range(2):
                b(1.00, 0.60, 0.75, -1.40 + i * 1.40, 0.30 + k * 0.62, -1.10, '木箱')
        b(0.80, 1.60, 0.45, 1.90, 0.80, 1.60, '杂物架')
        b(0.60, 0.50, 0.50, -1.80, 0.25, 1.60, '陶罐')
    elif code == '18':  # 封存室（戏班遗物·真相）——剧情核心房间
        # 封条木箱（戏班遗物，分三处封存）
        for i in range(3):
            b(0.90, 0.70, 0.70, -1.30 + i * 1.30, 0.35, -1.30, '封存木箱')
        # 供桌 + 瓦罐（呼应"还愿戏唱完即焚，灰装瓦罐埋西墙根"）
        b(1.20, 0.75, 0.60, 0, 0.38, 1.40, '供桌')
        b(0.32, 0.40, 0.32, -0.30, 0.95, 1.40, '瓦罐')
        b(0.28, 0.36, 0.28, 0.30, 0.93, 1.40, '瓦罐')
        # 西墙根的埋灰痕迹（地面凹陷示意）
        b(0.80, 0.04, 0.60, -2.00, 0.02, 1.80, '西墙根埋灰处', kind='mat')
        # 影人匣（"火中人"六根签的影人）
        b(0.70, 0.30, 0.40, 1.80, 0.15, 1.60, '影人匣')
    elif code == '27':  # 旧器材库（废弃演出器材）
        for i in range(3):
            b(1.10, 1.80, 0.55, -1.50 + i * 1.50, 0.90, -1.80, '器材架')
        b(1.40, 0.90, 0.80, 0, 0.45, 1.20, '布景片堆')
        b(0.70, 0.70, 0.70, 1.80, 0.35, 1.60, '道具箱')
    elif code == '28':  # 旧道具修理室（废旧道具·工具）
        b(2.00, 0.85, 0.85, 0, 0.43, 1.40, '修理台')
        b(0.50, 0.10, 0.35, -0.40, 0.90, 1.40, '待修道具')
        b(0.08, 1.60, 2.00, -2.60, 1.70, -0.60, '工具挂板')
        for i in range(6):
            b(0.04, 0.30, 0.04, -2.56, 1.70, -1.40 + i * 0.32, '工具')
        b(0.90, 0.60, 0.60, 1.90, 0.30, -1.60, '零件箱')
    elif code == '29':  # 废弃机房（旧电机·管线）
        b(1.40, 1.20, 1.00, -1.40, 0.60, -1.20, '旧电机')
        b(0.90, 1.80, 0.70, 1.60, 0.90, -1.60, '配电柜')
        # 管线（沿墙的水平管）
        b(4.20, 0.12, 0.12, 0, 2.30, 1.90, '管线', kind='cord')
        b(0.12, 0.12, 3.60, 2.30, 2.20, 0, '管线', kind='cord')
        b(0.60, 0.60, 0.60, 1.40, 0.30, 1.60, '工具箱')
    elif code == '30':  # 清洁杂物间（后勤工具）
        b(1.60, 1.80, 0.50, -1.60, 0.90, -1.80, '工具架')
        b(0.80, 0.60, 0.60, 1.20, 0.30, 1.40, '水桶')
        b(0.50, 1.40, 0.15, 2.20, 0.70, 0.60, '扫帚拖把')
        # 密道口（通旧舞台地基，已封堵）
        b(1.00, 1.60, 0.20, -2.20, 0.80, 2.00, '封堵密道口', kind='doorway')
    elif code == '31':  # 封闭储物间（被遗忘的旧物）
        for i in range(3):
            b(1.00, 1.70, 0.60, -1.60 + i * 1.60, 0.85, -1.80, '储物架')
        b(1.20, 0.80, 0.80, 0, 0.40, 1.40, '大木箱')
        b(0.70, 0.50, 0.50, 1.80, 0.25, 1.60, '旧皮箱')
    elif code == '32':  # 地下配电室（供电恢复机关）——游戏机制房间
        # 主配电柜（供电恢复的交互点）
        b(1.80, 1.90, 0.60, -1.20, 0.95, -1.80, '主配电柜')
        b(0.90, 1.60, 0.55, 1.40, 0.80, -1.80, '副配电柜')
        # 闸刀开关面板（交互点，用薄片示意）
        b(0.50, 0.70, 0.08, -1.20, 1.40, -2.06, '闸刀开关面板')
        b(0.40, 0.40, 0.40, 0, 0.20, 0.80, '电缆盘')
        # 电缆桥架（顶部）
        b(4.40, 0.10, 0.30, 0, 2.40, -0.60, '电缆桥架', kind='cord')
    elif code == '33':  # 管线检修室（维修记录）
        b(1.60, 0.85, 0.75, 0, 0.43, 1.20, '检修台')
        b(0.40, 0.12, 0.30, -0.40, 0.90, 1.20, '维修记录本')
        b(0.90, 1.70, 0.45, 1.90, 0.85, -1.60, '资料架')
        # 管线穿墙
        b(0.14, 0.14, 3.40, -2.00, 2.10, 0, '管线', kind='cord')
        b(3.40, 0.14, 0.14, 0, 1.90, -1.90, '管线', kind='cord')
        b(0.60, 0.60, 0.60, -1.60, 0.30, 1.60, '工具箱')
    return F


HTML_TMPL = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>__TITLE__</title>
<style>
html,body{margin:0;padding:0;background:#0a0908;overflow:hidden;width:1600px;height:900px}
canvas{display:block}
#hud{position:absolute;left:26px;top:22px;color:#e8d9b0;font:13px/1.75 "Microsoft YaHei",sans-serif;pointer-events:none;
     text-shadow:0 1px 3px #000}
#hud b{color:#ffd98a;font-size:19px;letter-spacing:1px}
#hud .sub{color:#b8a888;font-size:12px}
#hud .tag{display:inline-block;margin-top:6px;padding:2px 8px;border:1px solid #6b5a3a;border-radius:3px;color:#c9b48a;font-size:11px}
#vig{position:absolute;left:0;top:0;width:1600px;height:900px;pointer-events:none;
     background:radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 45%, rgba(0,0,0,0.42) 100%)}
</style>
</head>
<body>
<div id="vig"></div>
<div id="hud">
  <b>__CODE__ · __NAME__</b><br>
  <span class="sub">开间 __W__m × 进深 __D__m · 净高 __H__m · 标高 __LEVEL__</span><br>
  <span class="sub">轴网 __XSPAN__ / __ZSPAN__</span><br>
  <span class="tag">__NOTE__</span>
  <span class="tag">灰盒：家具为占位体块，尺寸待美术细化</span>
</div>
<script id="three-src" type="text/plain">
__THREE__
</script>
<script type="module">
const THREE = await import(URL.createObjectURL(new Blob([document.getElementById('three-src').textContent], {type:'text/javascript'})));

const W = 1600, H = 900;
const ROOM = __ROOM__;
const FURN = __FURN__;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0d0b09);
scene.fog = new THREE.Fog(0x0d0b09, __FOGNEAR__, __FOGFAR__);

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.35;
document.body.appendChild(renderer.domElement);

// 灰盒用正交相机（等距俯视），保证各房间比例一致、无透视畸变
const viewW = __ORTHOW__;
const camera = new THREE.OrthographicCamera(-viewW/2, viewW/2, viewW/2*(H/W), -viewW/2*(H/W), 0.1, 300);
camera.position.set(__CAMX__, __CAMY__, __CAMZ__);
camera.lookAt(__TGX__, __TGY__, __TGZ__);

/* ---------- 光照：窗光（冷）+ 室内暖灯 ---------- */
// 灰盒用途是"看清体块关系"，所以环境光给足，避免暗角吞掉家具轮廓
// 地下层无窗，环境光加倍（否则一片黑）
const IS_BASEMENT = __IS_BASEMENT__;
scene.add(new THREE.HemisphereLight(0x9aa8bc, 0x4a3826, IS_BASEMENT ? 4.2 : 2.2));
scene.add(new THREE.AmbientLight(0xfff0d8, IS_BASEMENT ? 2.0 : 0.9));
const sun = new THREE.DirectionalLight(0xdce6f5, IS_BASEMENT ? 1.2 : 2.6);
sun.position.set(__SUNX__, __SUNY__, __SUNZ__);
scene.add(sun);
const warm = new THREE.PointLight(0xffc47a, __WARM__, __WARMDIST__, 1.4);
warm.position.set(0, __WARMY__, __WARMZ__);
scene.add(warm);
const fill = new THREE.PointLight(0xd8b088, IS_BASEMENT ? 40 : 22, 30, 1.4);
fill.position.set(-ROOM.w * 0.3, ROOM.h * 0.75, -ROOM.d * 0.3);
scene.add(fill);
const fill2 = new THREE.PointLight(0xc8d4e8, IS_BASEMENT ? 34 : 18, 30, 1.4);
fill2.position.set(ROOM.w * 0.32, ROOM.h * 0.7, ROOM.d * 0.28);
scene.add(fill2);

/* ---------- 材质 ---------- */
const M = {
  floor: new THREE.MeshStandardMaterial({ color: 0x4a3a26, roughness: 0.94 }),
  wall:  new THREE.MeshStandardMaterial({ color: 0x6a5842, roughness: 0.92 }),
  wood:  new THREE.MeshStandardMaterial({ color: 0x7a5a38, roughness: 0.85 }),
  dark:  new THREE.MeshStandardMaterial({ color: 0x352818, roughness: 0.9 }),
  paper: new THREE.MeshStandardMaterial({ color: 0xe0d0a8, roughness: 0.9 }),
  metal: new THREE.MeshStandardMaterial({ color: 0x60666e, roughness: 0.45, metalness: 0.55 }),
  red:   new THREE.MeshStandardMaterial({ color: 0x8a3224, roughness: 0.7 }),
  hide:  new THREE.MeshStandardMaterial({ color: 0xc8a878, roughness: 0.8 }),
  cloth: new THREE.MeshStandardMaterial({ color: 0x6a3a3a, roughness: 0.95 }),
  glow:  new THREE.MeshBasicMaterial({ color: 0xffc86a }),
};

const rw = ROOM.w, rd = ROOM.d, rh = ROOM.h;
const hx = rw / 2, hz = rd / 2;

function box(w, h, d, x, y, z, mat, ry = 0) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.position.set(x, y, z); m.rotation.y = ry; scene.add(m); return m;
}

/* ---------- 房间壳体（剖切视图：隐藏顶棚 + 靠近相机的南墙/西墙） ---------- */
// 灰盒俯视图必须"切掉"遮挡视线的面，否则正交相机只能看到外壳
const CUT_SOUTH = true, CUT_WEST = true, CUT_CEIL = true;

box(rw, 0.25, rd, 0, -0.125, 0, M.floor);            // 地板
if (!CUT_CEIL) box(rw, 0.2, rd, 0, rh + 0.1, 0, M.dark);   // 顶棚
if (!CUT_SOUTH) box(rw, rh, 0.22, 0, rh / 2, -hz, M.wall); // 南墙
if (!CUT_WEST)  box(0.22, rh, rd, -hx, rh / 2, 0, M.wall); // 西墙
box(0.22, rh, rd,  hx, rh / 2, 0, M.wall);           // 东墙
// 南墙/西墙被剖切时，用地面上的细线示意墙位（剖切线）
const cutMat = new THREE.MeshStandardMaterial({ color: 0x9a7a52, roughness: 0.8 });
if (CUT_SOUTH) box(rw, 0.06, 0.10, 0, 0.03, -hz, cutMat);
if (CUT_WEST)  box(0.10, 0.06, rd, -hx, 0.03, 0, cutMat);

/* 北墙开窗（采光来源，古建木格窗）；地下层无窗，整墙封闭 */
if (IS_BASEMENT) {
  box(rw, rh, 0.22, 0, rh / 2, hz, M.wall);   // 地下层北墙整面封闭
} else {
const winW = Math.min(rw * 0.5, 3.2), winH = Math.min(rh * 0.42, 2.2);
const winY = rh * 0.55;
box((rw - winW) / 2, rh, 0.22, -(rw + winW) / 4, rh / 2, hz, M.wall);
box((rw - winW) / 2, rh, 0.22,  (rw + winW) / 4, rh / 2, hz, M.wall);
box(winW, (rh - winH) / 2, 0.22, 0, winH + (rh - winH) / 2, hz, M.wall);
box(winW, winY - winH / 2, 0.22, 0, (winY - winH / 2) / 2, hz, M.wall);
box(winW, winH, 0.05, 0, winY, hz - 0.08,
    new THREE.MeshStandardMaterial({ color: 0xa8c0d8, roughness: 0.25, transparent: true, opacity: 0.28, emissive: 0x22303c, emissiveIntensity: 0.6 }));
for (let i = 1; i < 4; i++) box(0.06, winH, 0.06, -winW / 2 + i * winW / 4, winY, hz - 0.12, M.wood);
box(winW, 0.06, 0.06, 0, winY, hz - 0.12, M.wood);
}

/* 南墙门洞（朝走廊）——用半透明深色表示"可通行开口"，避免在暗环境里成黑洞 */
const doorW = Math.min(1.6, rw * 0.3), doorH = 2.4;
const doorMat = new THREE.MeshStandardMaterial({
  color: 0x1a1410, roughness: 0.95, transparent: true, opacity: 0.45,
  side: THREE.DoubleSide
});
box(doorW, doorH, 0.06, 0, doorH / 2, -hz + 0.14, doorMat);
box(0.05, doorH, 0.05, -doorW / 2, doorH / 2, -hz + 0.1, M.wood);
box(0.05, doorH, 0.05,  doorW / 2, doorH / 2, -hz + 0.1, M.wood);
box(doorW + 0.1, 0.08, 0.05, 0, doorH, -hz + 0.1, M.wood);

/* ---------- 家具/道具 ---------- */
const matFor = (label) => {
  if (/影窗|样谱|挂墙|纸|戏单|记录本|开关面板/.test(label)) return M.paper;
  if (/灯/.test(label)) return M.glow;
  if (/影箱|箱柜|衣箱|档案|票据|影人柜|戏服柜|器材架|物资架|工具架|乐器箱|道具柜|衣柜|钥匙柜|配电|配电极|档案架|影人挂架|分格柜|抽屉柜|亮子箱|铜器箱|剧本箱|颜料架|乐器架|挂架|木牌|木箱|封存|储物架|资料架|器材架|零件箱|道具箱|皮箱|影人匣|电缆盘/.test(label)) return M.wood;
  if (/座椅|长椅|长榻|练功垫|木床|包厢/.test(label)) return M.cloth;
  if (/蜡版|台面|柜台|控制台|维修台|化妆台|账桌|书桌|阅档桌|登记桌|茶几|台|桌|枣木板|工作台|供桌|检修台|修理台/.test(label)) return M.wood;
  if (/灯柱|立灯|雕凿|铁笔|锥子|电机|管线|桥架|工具$|开关/.test(label)) return M.metal;
  if (/牛皮|成品影人|醒皮|影人片|老影人/.test(label)) return M.hide;
  if (/影偶包|布|水桶|扫帚|拖把/.test(label)) return M.cloth;
  if (/瓦罐|陶罐/.test(label)) return M.dark;
  return M.wood;
};

for (const f of FURN) {
  const mat = f.kind === 'screen' ? M.paper : (f.kind === 'lamp' ? M.glow : matFor(f.label));
  if (f.kind === 'seat') {
    box(f.w, f.h, f.d, f.x, f.y, f.z, M.cloth);
    box(f.w, 0.5, 0.08, f.x, f.y + 0.25, f.z - f.d / 2, M.wood);
  } else if (f.kind === 'lamp') {
    box(f.w, f.h, f.d, f.x, f.y, f.z, M.dark);
    const fl = new THREE.Mesh(new THREE.SphereGeometry(0.07, 8, 8), M.glow);
    fl.position.set(f.x, f.y + f.h / 2 + 0.06, f.z); scene.add(fl);
    const pl = new THREE.PointLight(0xffc070, 8, 6, 2);
    pl.position.copy(fl.position); scene.add(pl);
  } else if (f.kind === 'screen') {
    const sc = box(f.w, f.h, f.d, f.x, f.y, f.z,
      new THREE.MeshStandardMaterial({ color: 0xf0e4c0, roughness: 0.9, emissive: 0xffcf8a, emissiveIntensity: 0.55, side: THREE.DoubleSide }));
    box(f.w + 0.2, 0.12, 0.16, f.x, f.y + f.h / 2 + 0.06, f.z, M.wood);
    box(f.w + 0.2, 0.12, 0.16, f.x, f.y - f.h / 2 - 0.06, f.z, M.wood);
    box(0.12, f.h + 0.24, 0.16, f.x - f.w / 2 - 0.06, f.y, f.z, M.wood);
    box(0.12, f.h + 0.24, 0.16, f.x + f.w / 2 + 0.06, f.y, f.z, M.wood);
    const sl = new THREE.PointLight(0xffb060, 14, 9, 2);
    sl.position.set(f.x, f.y, f.z - 0.9); scene.add(sl);
  } else if (f.kind === 'platform') {
    box(f.w, f.h, f.d, f.x, f.y, f.z, M.wood);
    box(f.w, 0.1, 0.14, f.x, f.h + 0.05, f.z + f.d / 2 - 0.07, M.red);
  } else if (f.kind === 'mat') {
    box(f.w, f.h, f.d, f.x, f.y, f.z, M.cloth);
  } else if (f.kind === 'rail') {
    // 栏杆：立柱 + 上下横杆
    box(f.w, f.h, f.d, f.x, f.y, f.z, M.wood);
    box(f.w * 2.2, 0.08, f.d, f.x, f.y + f.h / 2, f.z, M.red);
  } else if (f.kind === 'doorway') {
    // 上下场门洞：只画门框（左右立柱 + 上楣），中间留空表示通行
    const jw = 0.10;
    box(jw, f.h, f.d, f.x - f.w / 2 - jw / 2, f.y, f.z, M.dark);
    box(jw, f.h, f.d, f.x + f.w / 2 + jw / 2, f.y, f.z, M.dark);
    box(f.w + jw * 2, 0.12, f.d, f.x, f.y + f.h / 2 + 0.06, f.z, M.dark);
  } else if (f.kind === 'cord') {
    // 挂影绳 / 灯绳：细长杆，用深色细体块表示
    box(f.w, f.h, f.d, f.x, f.y, f.z, M.dark);
  } else if (f.kind === 'puppet') {
    // 薄影人片：薄板 + 轻微自发光，示意皮影质感
    box(f.w, f.h, f.d, f.x, f.y, f.z,
      new THREE.MeshStandardMaterial({ color: 0xd8b878, roughness: 0.7,
        emissive: 0x6a4a20, emissiveIntensity: 0.25, side: THREE.DoubleSide }));
  } else {
    box(f.w, f.h, f.d, f.x, f.y, f.z, mat, f.ry);
  }
}

/* ---------- 相机自适应：房间越大拉越远 ---------- */
renderer.render(scene, camera);
requestAnimationFrame(() => {
  renderer.render(scene, camera);
  window.__READY__ = true;
});
</script>
</body>
</html>
'''


def build(room):
    lv = room.get('lv', 1)
    bs = room.get('basement', False)   # 地下层：轴网与地上不同
    x1, x2 = room['x']
    # 纵向：支持 z1/z2 覆盖（C-D 段被侧房切分）与 depth 覆盖（门楼）
    z1 = room.get('z1', Z(room['z'][0], bs))
    z2 = room.get('z2', Z(room['z'][1], bs))
    if room.get('depth'):
        z2 = z1 + room['depth']
    w = X(x2, bs) - X(x1, bs)
    d = z2 - z1
    if d <= 0.1:                      # 兜底：零进深房间给最小可用深度
        d = 4.0
    h = LEVEL_H[lv]
    # 净高：一层 6.0-梁0.5=5.5；二层 3.6-梁0.4=3.2；地下 3.0-梁0.4=2.6
    nh = {1: 5.5, 2: 3.2, 0: 2.6}[lv]

    # 相机：正交等距俯视（灰盒标准视角）
    # 相机在房间外上方，从西南 45° 俯视房间中心；正交投影不会穿墙变形
    diag = math.hypot(w, d)
    cx, cz = 0.0, 0.0
    dist = max(w, d) * 1.5 + 8
    camx = cx - dist * 0.55
    camy = dist * 0.72
    camz = cz - dist * 0.55
    tgx, tgy, tgz = cx, 0.4, cz
    # 正交视野宽度：覆盖房间对角线 + 高度投影
    ortho_w = max(w, d) * 1.55 + nh * 0.65
    fov = 45

    furns = fit_furniture(furniture(room['code']), w, d, code=room['code'])

    html = HTML_TMPL
    rep = {
        '__TITLE__': f"{room['code']} {room['name']} · 灰盒",
        '__CODE__': room['code'],
        '__NAME__': room['name'],
        '__W__': f'{w:.1f}',
        '__D__': f'{d:.1f}',
        '__H__': f'{nh:.1f}',
        '__LEVEL__': '±0.000' if lv == 1 else f"{LEVEL_Z[lv]:+.3f}",
        '__IS_BASEMENT__': 'true' if bs else 'false',
        '__XSPAN__': f"X {x1}-{x2} 轴",
        '__ZSPAN__': f"Z {z1}-{z2} 轴",
        '__NOTE__': room['note'],
        '__THREE__': THREE_SRC,
        '__ROOM__': json.dumps(dict(w=w, d=d, h=nh, code=room['code'], name=room['name']), ensure_ascii=False),
        '__FURN__': json.dumps(furns, ensure_ascii=False),
        '__FOGNEAR__': f'{diag*0.9:.2f}',
        '__FOGFAR__': f'{diag*3.2:.2f}',
        '__FOV__': str(fov),
        '__ORTHOW__': f'{ortho_w:.2f}',
        '__CAMX__': f'{camx:.2f}',
        '__CAMY__': f'{camy:.2f}',
        '__CAMZ__': f'{camz:.2f}',
        '__TGX__': f'{tgx:.2f}',
        '__TGY__': f'{tgy:.2f}',
        '__TGZ__': f'{tgz:.2f}',
        '__SUNX__': f'{w*0.1:.2f}',
        '__SUNY__': f'{nh*1.4:.2f}',
        '__SUNZ__': f'{d*0.9:.2f}',
        '__WARM__': '16' if w * d > 40 else '12',
        '__WARMDIST__': f'{diag*1.1:.2f}',
        '__WARMY__': f'{nh*0.55:.2f}',
        '__WARMZ__': f'{d*0.18:.2f}',
    }
    # 用 re.sub + 函数替换，避免 THREE_SRC 里的 `$` 被当成反向引用（`$&` / `$\``）
    for k, v in rep.items():
        html = re.sub(re.escape(k), lambda m, _v=v: _v, html)
    return html


def main():
    # 输出到 graybox/rooms/（仓库正式位置，与 manifest.json、预览图同级）
    out = os.path.join(_GRAYBOX, 'rooms')
    os.makedirs(out, exist_ok=True)
    manifest = []
    for r in ROOMS:
        fn = f"{r['code']}_{r['name']}_灰盒.html"
        p = os.path.join(out, fn)
        io.open(p, 'w', encoding='utf-8').write(build(r))
        lv = r.get('lv', 1)
        lv_name = {0: '地下层', 1: '一层', 2: '二层'}[lv]
        lv_elev = {0: '-3.000', 1: '±0.000', 2: '+6.000'}[lv]
        manifest.append(dict(code=r['code'], name=r['name'], file=fn,
                             lv=lv, level=lv_name, elevation=lv_elev,
                             note=r['note'],
                             basement=r.get('basement', False)))
        print('OK', fn)
    # manifest 写到 graybox/ 根目录（与 rooms/ 同级）
    io.open(os.path.join(_GRAYBOX, 'manifest.json'), 'w', encoding='utf-8').write(
        json.dumps(manifest, ensure_ascii=False, indent=1))
    print('total', len(manifest))


if __name__ == '__main__':
    main()
