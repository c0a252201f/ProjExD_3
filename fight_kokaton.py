import os
import random
import sys
import time
import pygame as pg


WIDTH = 1100  # ゲームウィンドウの幅
HEIGHT = 650  # ゲームウィンドウの高さ
NUM_OF_BOMBS = 5  # ★追加：爆弾の数

os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内or画面外を判定し，真理値タプルを返す関数
    引数：こうかとんや爆弾，ビームなどのRect
    戻り値：横方向，縦方向のはみ出し判定結果（画面内：True／画面外：False）
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


class Bird:
    """
    ゲームキャラクター（こうかとん）に関するクラス
    """
    delta = {  # 押下キーと移動量の辞書
        pg.K_UP: (0, -5),
        pg.K_DOWN: (0, +5),
        pg.K_LEFT: (-5, 0),
        pg.K_RIGHT: (+5, 0),
    }
    img0 = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    img = pg.transform.flip(img0, True, False)  # デフォルトのこうかとん（右向き）
    imgs = {  # 0度から反時計回りに定義
        (+5, 0): img,  # 右
        (+5, -5): pg.transform.rotozoom(img, 45, 0.9),  # 右上
        (0, -5): pg.transform.rotozoom(img, 90, 0.9),  # 上
        (-5, -5): pg.transform.rotozoom(img0, -45, 0.9),  # 左上
        (-5, 0): img0,  # 左
        (-5, +5): pg.transform.rotozoom(img0, 45, 0.9),  # 左下
        (0, +5): pg.transform.rotozoom(img, -90, 0.9),  # 下
        (+5, +5): pg.transform.rotozoom(img, -45, 0.9),  # 右下
    }

    def __init__(self, xy: tuple[int, int]):
        self.img = __class__.imgs[(+5, 0)]
        self.rct: pg.Rect = self.img.get_rect()
        self.rct.center = xy

    def change_img(self, num: int, screen: pg.Surface):
        self.img = pg.transform.rotozoom(pg.image.load(f"fig/{num}.png"), 0, 0.9)
        screen.blit(self.img, self.rct)

    def update(self, key_lst: list[bool], screen: pg.Surface):
        sum_mv = [0, 0]
        for k, mv in __class__.delta.items():
            if key_lst[k]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        self.rct.move_ip(sum_mv)
        if check_bound(self.rct) != (True, True):
            self.rct.move_ip(-sum_mv[0], -sum_mv[1])
        if not (sum_mv[0] == 0 and sum_mv[1] == 0):
            self.img = __class__.imgs[tuple(sum_mv)]
        screen.blit(self.img, self.rct)


class Beam:
    """
    こうかとんが放つビームに関するクラス
    """
    def __init__(self, bird:"Bird"):
        self.img = pg.image.load(f"fig/beam.png")
        self.rct = self.img.get_rect()
        self.rct.centery = bird.rct.centery
        self.rct.left = bird.rct.right
        self.vx, self.vy = +5, 0

    def update(self, screen: pg.Surface):
        if check_bound(self.rct) == (True, True):
            self.rct.move_ip(self.vx, self.vy)
            screen.blit(self.img, self.rct)


class Bomb:
    """
    爆弾に関するクラス
    """
    def __init__(self, color: tuple[int, int, int], rad: int):
        self.img = pg.Surface((2*rad, 2*rad))
        pg.draw.circle(self.img, color, (rad, rad), rad)
        self.img.set_colorkey((0, 0, 0))
        self.rct = self.img.get_rect()
        self.rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
        self.vx, self.vy = +5, +5

    def update(self, screen: pg.Surface):
        yoko, tate = check_bound(self.rct)
        if not yoko:
            self.vx *= -1
        if not tate:
            self.vy *= -1
        self.rct.move_ip(self.vx, self.vy)
        screen.blit(self.img, self.rct)

class Score:
    def __init__(self):
        self.fonto = pg.font.Font(None, 50)
        self.color = (0, 0, 255)
        self.score = 0
        # 最初の文字列Surface
        self.img = self.fonto.render(f"Score: {self.score}", 0, self.color)
        self.rect = self.img.get_rect()
        self.rect.center = (100, HEIGHT - 50)

    def update(self, screen: pg.Surface):
        # 現在のスコアで文字列Surfaceを作り直す
        self.img = self.fonto.render(f"Score: {self.score}", 0, self.color)
        # 描画
        screen.blit(self.img, self.rect)
class Explosion:
    def __init__(self, center: tuple[int, int]):
        img0 = pg.image.load("fig/explosion.gif")
        img1 = pg.transform.flip(img0, True, False)
        self.imgs = [img0, img1]

        self.rct = img0.get_rect()
        self.rct.center = center

        self.life = 20  # 爆発が続くフレーム数
        self.count = 0  # 画像切り替え用

    def update(self, screen: pg.Surface):
        if self.life > 0:
            # 画像を交互に切り替える
            img = self.imgs[(self.count // 2) % 2]
            screen.blit(img, self.rct)
            self.count += 1
            self.life -= 1


def main():
    pg.display.set_caption("たたかえ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")
    bird = Bird((300, 200))

    bombs = [Bomb((255, 0, 0), 10) for _ in range(NUM_OF_BOMBS)]
    beams = []  # 複数ビーム
    # 複数爆弾を生成
    bombs = [Bomb((255, 0, 0), 10) for _ in range(NUM_OF_BOMBS)]

    beam = None
    explosions = []  # 爆発エフェクト用リスト
    clock = pg.time.Clock()
    tmr = 0
    score = Score()

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
            if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
                beams.append(Beam(bird))  # ビーム追加

        screen.blit(bg_img, [0, 0])

        # こうかとん vs 爆弾
        for bomb in bombs:
            if bird.rct.colliderect(bomb.rct):
                fonto = pg.font.Font(None, 80)
                txt = fonto.render("Game Over", True, (255, 0, 0))
                screen.blit(txt, [WIDTH/2-150, HEIGHT/2])
                bird.change_img(8, screen)
                pg.display.update()
                time.sleep(1)
                return

        # ビーム vs 爆弾（複数対応）
        for bi, beam in enumerate(beams):
            if beam is None:
                continue
            for bj, bomb in enumerate(bombs):
                if bomb is None:
                    continue
        # ビーム vs 爆弾
        if beam is not None:
            for i, bomb in enumerate(bombs):
                if beam.rct.colliderect(bomb.rct):

                    # 喜び画像
                    bird.change_img(6, screen)
                    pg.display.update()

                    # スコア加算
                    score.score += 1

                    # 爆弾とビームを消す
                    bombs[bj] = None
                    beams[bi] = None
                    explosions.append(Explosion(bomb.rct.center))
                    bombs[i] = None
                    beam = None
                    break

        # None を除去
        bombs = [b for b in bombs if b is not None]
        beams = [b for b in beams if b is not None]

        # 画面外ビームを削除
        beams = [b for b in beams if check_bound(b.rct) == (True, True)]

        # こうかとん更新
        key_lst = pg.key.get_pressed()
        bird.update(key_lst, screen)

        # ビーム更新
        for beam in beams:
            beam.update(screen)

        # 爆弾更新
        for bomb in bombs:
            bomb.update(screen)
        
        # 爆発エフェクト更新（life > 0 のものだけ残す）
        explosions = [ex for ex in explosions if ex.life > 0]
        for ex in explosions:
            ex.update(screen)

        # スコア表示
        score.update(screen)

        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
