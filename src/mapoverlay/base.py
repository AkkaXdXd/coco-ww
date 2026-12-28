"""自带的底图, 只读。玩家自己扫到的盖在上面(见 world.World.read), 从来不改也不写进玩家的文件夹, 所以清空之后它还在。

assets/map_overlay/base/<地图编号>.zip, 里面一块一张 <块x>_<块y>.webp, 比例和分块跟 world 一样, 透明的地方没有图。是在大地图上缩到不显示自定义标记的比例扫的, 去掉了地区名和探索度; 只有地面那层。
"""
import threading
import zipfile
from collections import OrderedDict

import cv2
import numpy as np

from . import ASSETS

TILE = 512  # 和 world.TILE 一样
KEEP = 64  # 内存里最多留几块, 一块 1 MB


class Base:
    def __init__(self, path):
        self._zip = zipfile.ZipFile(path)
        self._names = {tuple(map(int, name[:-5].split('_'))): name for name in self._zip.namelist()}
        self._tiles = OrderedDict()
        self._lock = threading.Lock()

    def __contains__(self, key):
        return key in self._names

    def __iter__(self):
        return iter(self._names)

    def _tile(self, key):
        """(图, 有没有图 0/1), 这一块没有是 None。"""
        if key not in self._names:
            return None
        if key not in self._tiles:
            pixels = cv2.imdecode(np.frombuffer(self._zip.read(self._names[key]), np.uint8), cv2.IMREAD_UNCHANGED)
            if pixels.shape[2] == 3:  # 整块都有图的, 存的时候省掉了透明那一路
                self._tiles[key] = pixels, np.ones(pixels.shape[:2], np.uint8)
            else:
                self._tiles[key] = pixels[..., :3], (pixels[..., 3] > 127).astype(np.uint8)
            while len(self._tiles) > KEEP:
                self._tiles.popitem(last=False)
        self._tiles.move_to_end(key)
        return self._tiles[key]

    def read(self, left, top, width, height):
        """和 World.read 一样的坐标: (图, 有没有图 0/1)。"""
        image, known = np.zeros((height, width, 3), np.uint8), np.zeros((height, width), np.uint8)
        with self._lock:
            for y in range(top // TILE, (top + height - 1) // TILE + 1):
                for x in range(left // TILE, (left + width - 1) // TILE + 1):
                    tile = self._tile((x, y))
                    if tile is None:
                        continue
                    a, b = max(left, x * TILE), min(left + width, x * TILE + TILE)
                    c, d = max(top, y * TILE), min(top + height, y * TILE + TILE)
                    for whole, part in zip((image, known), tile):
                        whole[c - top:d - top, a - left:b - left] = part[c - y * TILE:d - y * TILE, a - x * TILE:b - x * TILE]
        return image, known


_open = {}


def of(map_id):
    """这张地图自带的底图, 没有或打不开是 None。"""
    if map_id not in _open:
        try:
            _open[map_id] = Base(ASSETS / 'base' / f'{map_id}.zip')
        except (OSError, ValueError, zipfile.BadZipFile):
            _open[map_id] = None
    return _open[map_id]
