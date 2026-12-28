"""W 机位拟合。独立运行 python src/fit_tailwater.py，需 NumPy。

局部坐标以米计，X 顺流，Y 朝泄水侧，Z 为高程。原图左上角为像素原点。
点位取自用户提供的 1080 × 1440 竖幅照片，坐标是人工判读的近似值。
地物坐标是拟合时的几何假设，后续调整网格不会自动改变这些拟合点。
"""

import json
from pathlib import Path

import numpy as np


WIDTH, HEIGHT, SENSOR = 1080, 1440, 36.0
CENTER = np.array([WIDTH / 2, HEIGHT / 2])

# 名称，模型 X、Y、Z，实拍 u、v。门机、桥端及跌水位置不明确的点也予以保留，
# 让稳健损失降低它们对解的影响。与设计图 3 对照后估计末端跌水的纵向位置。
MARKS = [
    ("桥面右侧主跨支承附近", 209, -75, 68.9, 186, 800),
    ("桥面中央支承近泄水侧墩片", 209, 4.25, 68.9, 345, 798),
    ("桥面左侧主跨支承附近", 209, 75, 68.9, 505, 793),
    ("桥面左端", 215, 251, 68.46, 948, 785),
    ("主桥中墩泄水侧墩片水线", 209, 4.25, 35, 345, 872),
    ("主桥左墩水线", 209, 75, 35, 505, 872),
    ("下闸首右侧闸室外缘", 196, -54, 35, 240, 870),
    ("下闸首右侧闸室内缘", 196, -20, 35, 309, 864),
    ("下闸首左侧闸室内缘", 196, 20, 35, 392, 866),
    ("下闸首左侧闸室外缘", 196, 54, 35, 468, 859),
    ("辅导航墙端头水线", 308, 0, 35, 215, 902),
    ("辅导航墙端头顶边", 308, 0, 39.5, 215, 890),
    ("下闸首门机横梁右端", 192.52, -93, 83, 153, 763),
    ("下闸首门机横梁左端", 192.52, 93, 83, 526, 753),
    ("远处泄水闸红色设备", -180, 201, 84, 818, 753),
    ("桥下泄水渠近主航道侧壁", 217, 171.5, 61.90, 732, 808),
    ("桥下泄水渠近山侧壁", 217, 209.5, 61.90, 841, 806),
    ("左岸靠船墩一水线", 375, 85, 35, 371, 932),
    ("左岸靠船墩二水线", 400, 85, 35, 331, 950),
    ("左岸靠船墩三水线", 425, 85, 35, 280, 970),
    ("左岸靠船墩四水线", 450, 85, 35, 218, 994),
    ("左岸靠船墩五水线", 475, 85, 35, 145, 1020),
    ("左岸靠船墩六水线", 500, 85, 35, 44, 1061),
    ("近主航道侧墙下游端水线", 373, 173, 35, 705, 930),
    ("近山侧墙下游端水线", 373, 208, 35, 846, 932),
    ("跌水顶缘近主航道侧", 289, 174.5, 52.57, 735, 838),
    ("跌水顶缘近山侧", 289, 206.5, 52.57, 831, 838),
    ("跌水水线近主航道侧", 296.56, 174.5, 35, 734, 893),
    ("跌水水线近山侧", 296.56, 206.5, 35, 831, 894),
]


def axes(p):
    """Return world vectors for image right, up and optical forward."""
    az, tilt, roll = p[3:6]
    f = np.array([-np.cos(az) * np.cos(tilt), -np.sin(az) * np.cos(tilt), -np.sin(tilt)])
    u = np.cross(f, [0, 0, 1])
    u = u / np.linalg.norm(u)
    v = np.cross(u, f)
    return np.array([np.cos(roll) * u + np.sin(roll) * v,
                     -np.sin(roll) * u + np.cos(roll) * v, f])


def project(p, xyz):
    """Blender AUTO uses the longer frame dimension for a 36 mm sensor."""
    q = (np.atleast_2d(xyz) - p[:3]) @ axes(p).T
    return CENTER + p[-1] * (max(WIDTH, HEIGHT) / SENSOR) * q[:, :2] * [1, -1] / q[:, 2:]


def plan_at_height(p, uv, z):
    """Intersect image rays with an assumed constant elevation for comparison."""
    xy = (np.atleast_2d(uv) - CENTER) * [1, -1] / (p[-1] * max(WIDTH, HEIGHT) / SENSOR)
    rays = np.column_stack((xy, np.ones(len(xy)))) @ axes(p)
    return p[:3] + (z - p[2]) * rays / rays[:, 2:]


def fit():
    points = np.asarray([point[1:] for point in MARKS], dtype=float)
    # Damped Gauss-Newton with a soft-L1 penalty and bounded step.
    # Coordinates and angles have different scales.
    p=np.array([660,210,102,.28,.05,.006,27.])
    lo=np.array([400,8,60,.02,-.10,-.08,15])
    hi=np.array([1150,550,167,.9,.2,.08,100])
    scale=np.array([100.,100.,40.,.10,.10,.03,6.])
    def residual(v): return (project(v,points[:,:3])-points[:,3:]).ravel()
    def loss(r): return np.sum(np.sqrt(1.+(r/4.)**2)-1.)
    damp=.02
    for _ in range(150):
        r=residual(p)
        w=(1.+(r/4.)**2)**(-.25)
        J=np.stack([(residual(p+d)-residual(p-d))/(2e-6)
                    for d in np.diag(scale*1e-6)],axis=1)*w[:,None]
        step=np.linalg.solve(J.T@J+damp*np.eye(7),-J.T@(r*w))
        trial=np.clip(p+step*scale,lo,hi)
        if np.linalg.norm(step)<1.e-9:break
        if loss(residual(trial)) < loss(r):
            p=trial
            damp=max(1.e-6,damp*.57)
        else:damp*=6.
    else:raise RuntimeError("相机参数未收敛")
    estimate = project(p, points[:, :3])
    distances = np.linalg.norm(estimate - points[:, 3:], axis=1)
    return {
        "eye": p[:3].tolist(),
        "aim": (p[:3] + 500 * axes(p)[2]).tolist(),
        "lens36": float(p[-1]),
        "roll_rad": float(p[5]),
        "width": WIDTH, "height": HEIGHT,
        "sensor_fit": "AUTO", "sensor_width_mm": SENSOR,
        "blender_rotation": "(Vector(aim) - Vector(eye)).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), roll_rad)",
        "source": "用户提供的下游竖幅实拍，像素坐标自左上角起向右、向下。未使用 EXIF。",
        "method": "主点在图像中心，方形像素，针孔模型，不估计镜头畸变。使用 soft_l1 损失拟合视点、方位、俯仰、滚转和焦距，尺度参数为 4 像素。",
        "limits": "图中水位和墙顶高程未知，拟合时采用模型水位及工程图推定的位置。机位与焦距只用来近似复现构图。误差来自同一批拟合点，不衡量竣工精度或修订后网格与影像的真实误差。单张照片无法独立确定高程和深度。",
        "median_pixel_residual": float(np.median(distances)),
        "max_pixel_residual": float(np.max(distances)),
        "landmarks": [row[0] for row in MARKS],
        "marks_xyz_uv": points.tolist(),
        "predicted_uv": estimate.round(2).tolist(),
        "pixel_residuals": distances.round(2).tolist()
    }


if __name__ == "__main__":
    shot = fit()
    target = Path(__file__).resolve().parents[1] / "references" / "bridge_shot.json"
    target.write_text(json.dumps(shot, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print({k: shot[k] for k in ("eye", "aim", "lens36", "roll_rad", "median_pixel_residual")})

