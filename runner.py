import math
import random
from pygame import Rect
TITLE  = "Sky Runner"
WIDTH  = 800
HEIGHT = 600
FPS    = 60
GRAVITY      = 0.7
JUMP_SPEED   = -14.0
GROUND_Y     = 504         
GAME_SPEED_INIT  = 5.0
GAME_SPEED_MAX   = 12.0
SPEED_INCREMENT  = 0.0008   
STATE_MENU    = "menu"
STATE_PLAYING = "playing"
STATE_WIN     = "win"
STATE_LOSE    = "lose"
WIN_SCORE = 30     
COL_TEXT        = (220, 215, 255)
COL_TITLE       = (255, 220, 70)
COL_BTN         = (45,  38,  85)
COL_BTN_HOVER   = (85,  70, 150)
COL_BTN_BORDER  = (130, 110, 210)
COL_SCORE       = (255, 210, 50)
COL_HP_BG       = (70,  20,  20)
COL_HP_FG       = (210,  55,  55)
class SpriteSheet:
    def __init__(self, name: str, frame_w: int, frame_h: int):
        self.surf        = images.load(name)
        self.frame_w     = frame_w
        self.frame_h     = frame_h
        self.frame_count = self.surf.get_width() // frame_w
    def get_frame(self, index: int):
        idx  = index % self.frame_count
        area = Rect(idx * self.frame_w, 0, self.frame_w, self.frame_h)
        return self.surf.subsurface(area).copy()
class AnimatedEntity:
    def __init__(self, x, y, fw, fh):
        self.x            = float(x)
        self.y            = float(y)
        self.frame_w      = fw
        self.frame_h      = fh
        self.anim_frame   = 0
        self.anim_timer   = 0.0
        self.anim_speed   = 0.10   
        self.sheets: dict = {}
        self.state        = "idle"
        self.facing_left  = False
    def load_sheet(self, key, name, fw, fh):
        self.sheets[key] = SpriteSheet(name, fw, fh)
    def update_anim(self, dt):
        self.anim_timer += dt
        if self.anim_timer >= self.anim_speed:
            self.anim_timer -= self.anim_speed
            sheet = self.sheets.get(self.state)
            if sheet:
                self.anim_frame = (self.anim_frame + 1) % sheet.frame_count
    def current_frame(self):
        sheet = self.sheets.get(self.state) or next(iter(self.sheets.values()))
        frame = sheet.get_frame(self.anim_frame)
        if self.facing_left:
            import pygame
            frame = pygame.transform.flip(frame, True, False)
        return frame
    @property
    def rect(self):
        return Rect(int(self.x), int(self.y), self.frame_w, self.frame_h)
    def draw(self, screen):
        screen.blit(self.current_frame(), (int(self.x), int(self.y)))
class Hero(AnimatedEntity):
    MAX_HP          = 3
    INVINCIBLE_TIME = 1.5
    def __init__(self):
        super().__init__(120, GROUND_Y, 32, 40)
        self.vel_y      = 0.0
        self.on_ground  = True
        self.hp         = self.MAX_HP
        self.invincible = 0.0
        self.load_sheet("idle", "hero_idle", 32, 40)
        self.load_sheet("run",  "hero_run",  32, 40)
        self.load_sheet("jump", "hero_jump", 32, 40)
        self.anim_speed = 0.09
    def jump(self, sound_on):
        if self.on_ground:
            self.vel_y     = JUMP_SPEED
            self.on_ground = False
            if sound_on:
                sounds.jump.play()
    def take_damage(self, sound_on):
        if self.invincible > 0:
            return
        self.hp         = max(0, self.hp - 1)
        self.invincible = self.INVINCIBLE_TIME
        if sound_on:
            sounds.hit.play()
    def update(self, dt):
        if self.invincible > 0:
            self.invincible -= dt
        if not self.on_ground:
            self.vel_y = min(self.vel_y + GRAVITY, 18.0)
            self.y    += self.vel_y
            if self.y >= GROUND_Y:
                self.y         = GROUND_Y
                self.vel_y     = 0.0
                self.on_ground = True
        if not self.on_ground:
            self.state = "jump"
        else:
            self.state = "run"
        self.update_anim(dt)
    def draw(self, screen):
        if self.invincible > 0 and int(self.invincible * 10) % 2 == 0:
            return
        super().draw(screen)
class Enemy(AnimatedEntity):
    def __init__(self, x, y, fw, fh):
        super().__init__(x, y, fw, fh)
        self.alive = True
    def update(self, dt, speed):
        self.x -= speed * 60 * dt
        self.update_anim(dt)
    def off_screen(self):
        return self.x + self.frame_w < 0
class Goblin(Enemy):
    def __init__(self, x):
        super().__init__(x, GROUND_Y + 4, 32, 36)
        self.load_sheet("walk", "goblin_walk", 32, 36)
        self.load_sheet("idle", "goblin_idle", 32, 36)
        self.state      = "walk"
        self.anim_speed = 0.10
        self.facing_left = True
    def update(self, dt, speed):
        self.state = "walk"
        super().update(dt, speed)
class Bat(Enemy):
    def __init__(self, x):
        y = random.randint(GROUND_Y - 160, GROUND_Y - 80)
        super().__init__(x, y, 40, 24)
        self.load_sheet("fly",  "bat_fly",  40, 24)
        self.load_sheet("idle", "bat_idle", 40, 24)
        self.state       = "fly"
        self.anim_speed  = 0.07
        self.base_y      = float(self.y)
        self.hover_phase = random.uniform(0, math.pi * 2)
        self.facing_left = True
    def update(self, dt, speed):
        self.hover_phase += dt * 3
        self.y = self.base_y + math.sin(self.hover_phase) * 14
        self.state = "fly"
        super().update(dt, speed)
class Coin:
    FW, FH = 20, 20
    def __init__(self, x):
        y = random.choice([GROUND_Y - 30, GROUND_Y - 70, GROUND_Y - 110])
        self.x         = float(x)
        self.y         = float(y)
        self.collected = False
        self.sheet     = SpriteSheet("coin", self.FW, self.FH)
        self.frame     = 0
        self.timer     = 0.0
    @property
    def rect(self):
        return Rect(int(self.x), int(self.y), self.FW, self.FH)
    def update(self, dt, speed):
        self.x    -= speed * 60 * dt
        self.timer += dt
        if self.timer >= 0.10:
            self.timer -= 0.10
            self.frame  = (self.frame + 1) % self.sheet.frame_count
    def off_screen(self):
        return self.x + self.FW < 0
    def draw(self, screen):
        if not self.collected:
            screen.blit(self.sheet.get_frame(self.frame), (int(self.x), int(self.y)))
class Button:
    def __init__(self, label, cx, cy, w=260, h=50):
        self.label   = label
        self.rect    = Rect(cx - w//2, cy - h//2, w, h)
        self.hovered = False
    def check_hover(self, mx, my):
        self.hovered = self.rect.collidepoint(mx, my)
    def clicked(self, mx, my):
        return self.rect.collidepoint(mx, my)
    def draw(self, screen):
        bg = COL_BTN_HOVER if self.hovered else COL_BTN
        screen.draw.filled_rect(self.rect, bg)
        screen.draw.rect(self.rect, COL_BTN_BORDER)
        screen.draw.text(self.label, center=self.rect.center,
                         fontsize=26, color=COL_TEXT)
class BackgroundScroller:
    def __init__(self):
        self.offset = 0.0
    def update(self, dt, speed):
        self.offset = (self.offset + speed * 60 * dt * 0.4) % WIDTH
    def draw(self, screen):
        bg = images.load("background")
        x  = -int(self.offset)
        screen.blit(bg, (x,         0))
        screen.blit(bg, (x + WIDTH, 0))
class Spawner:
    def __init__(self):
        self.timer    = 0.0
        self.interval = 2.2  
    def update(self, dt, speed, enemies, coins):
        self.timer += dt
        self.interval = max(1.0, 2.2 - (speed - GAME_SPEED_INIT) * 0.12)
        if self.timer >= self.interval:
            self.timer = 0.0
            self._spawn(speed, enemies, coins)
    def _spawn(self, speed, enemies, coins):
        roll = random.random()
        x    = WIDTH + 20
        if roll < 0.35:
            enemies.append(Goblin(x))
        elif roll < 0.60:
            enemies.append(Bat(x))
        elif roll < 0.85:
            coins.append(Coin(x))
        else:
            enemies.append(Goblin(x + 80))
            coins.append(Coin(x))
class Game:
    def __init__(self):
        self.state      = STATE_MENU
        self.sound_on   = True
        self.music_on   = False
        self.btn_start  = Button("▶  Oyuna Başla",  WIDTH//2, 270)
        self.btn_sound  = Button("🔊  Ses: Açık",    WIDTH//2, 340)
        self.btn_quit   = Button("✖  Çıkış",         WIDTH//2, 410)
        self._reset()
    def _reset(self):
        self.hero     = Hero()
        self.enemies  = []
        self.coins    = []
        self.score    = 0          
        self.speed    = GAME_SPEED_INIT
        self.bg       = BackgroundScroller()
        self.spawner  = Spawner()
        self.distance = 0.0 
    def start(self):
        self._reset()
        self.state = STATE_PLAYING
        if self.sound_on and not self.music_on:
            pass  
            pass  
            self.music_on = True
    def stop_music(self):
        try:
            pass  
        except Exception:
            pass
        self.music_on = False
    def toggle_sound(self):
        self.sound_on = not self.sound_on
        lbl = "🔊  Ses: Açık" if self.sound_on else "🔇  Ses: Kapalı"
        self.btn_sound.label = lbl
        if self.sound_on:
            if not self.music_on and self.state == STATE_PLAYING:
                pass  
                pass  
                self.music_on = True
        else:
            self.stop_music()
    def update(self, dt):
        if self.state != STATE_PLAYING:
            return
        self.speed     = min(self.speed + SPEED_INCREMENT, GAME_SPEED_MAX)
        self.distance += self.speed * 60 * dt
        self.bg.update(dt, self.speed)
        self.hero.update(dt)
        self.spawner.update(dt, self.speed, self.enemies, self.coins)
        for e in self.enemies:
            e.update(dt, self.speed)
            if e.alive and e.rect.colliderect(self.hero.rect):
                self.hero.take_damage(self.sound_on)
        for c in self.coins:
            c.update(dt, self.speed)
            if not c.collected and c.rect.colliderect(self.hero.rect):
                c.collected  = True
                self.score  += 1
                if self.sound_on:
                    sounds.coin.play()
        self.enemies = [e for e in self.enemies if not e.off_screen()]
        self.coins   = [c for c in self.coins
                        if not c.off_screen() and not c.collected]
        if self.score >= WIN_SCORE:
            self.state = STATE_WIN
            self.stop_music()
            if self.sound_on:
                sounds.win.play()
        elif self.hero.hp <= 0:
            self.state = STATE_LOSE
            self.stop_music()
            if self.sound_on:
                sounds.death.play()
    def draw(self, screen):
        if self.state == STATE_MENU:
            self._draw_menu(screen)
        elif self.state == STATE_PLAYING:
            self._draw_game(screen)
        elif self.state == STATE_WIN:
            self._draw_end(screen, "🏆 KAZANDIN!", COL_TITLE,
                           f"Topladığın coin: {self.score}/{WIN_SCORE}")
        elif self.state == STATE_LOSE:
            self._draw_end(screen, "💀 GAME OVER", (220, 60, 60),
                           f"Skor: {self.score}  |  Mesafe: {int(self.distance)}")
    def _draw_menu(self, screen):
        bg = images.load("background")
        screen.blit(bg, (0, 0))
        screen.draw.text("SKY RUNNER", center=(WIDTH//2, 110),
                         fontsize=72, color=COL_TITLE)
        screen.draw.text("Coinleri topla, düşmanlardan kaç!",
                         center=(WIDTH//2, 185), fontsize=22, color=COL_TEXT)
        screen.draw.text(f"Hedef: {WIN_SCORE} coin",
                         center=(WIDTH//2, 218), fontsize=20, color=COL_SCORE)
        self.btn_start.draw(screen)
        self.btn_sound.draw(screen)
        self.btn_quit.draw(screen)
        screen.draw.text("↑ / Boşluk  →  Zıpla",
                         center=(WIDTH//2, 490), fontsize=18,
                         color=(140, 130, 180))
    def _draw_game(self, screen):
        self.bg.draw(screen)
        screen.draw.filled_rect(Rect(0, GROUND_Y + 40, WIDTH, 60), (35, 25, 15))
        screen.draw.filled_rect(Rect(0, GROUND_Y + 40, WIDTH, 5),  (60, 45, 25))
        for c in self.coins:
            c.draw(screen)
        for e in self.enemies:
            if e.alive:
                e.draw(screen)
        self.hero.draw(screen)
        self._draw_hud(screen)
    def _draw_hud(self, screen):
        bar = Rect(14, 14, 120, 16)
        screen.draw.filled_rect(bar, COL_HP_BG)
        hp_w = int(120 * self.hero.hp / Hero.MAX_HP)
        screen.draw.filled_rect(Rect(14, 14, hp_w, 16), COL_HP_FG)
        screen.draw.rect(bar, COL_BTN_BORDER)
        screen.draw.text(f"HP {self.hero.hp}/{Hero.MAX_HP}",
                         topleft=(18, 15), fontsize=14, color=COL_TEXT)
        screen.draw.text(f"💰 {self.score}/{WIN_SCORE}",
                         topleft=(14, 36), fontsize=22, color=COL_SCORE)
        screen.draw.text(f"Hız: {self.speed:.1f}",
                         topright=(WIDTH - 14, 14), fontsize=18,
                         color=(160, 150, 200))
        screen.draw.text("↑ / Boşluk  →  Zıpla",
                         bottomleft=(10, HEIGHT - 8),
                         fontsize=16, color=(120, 110, 160))
    def _draw_end(self, screen, title, title_col, subtitle):
        bg = images.load("background")
        screen.blit(bg, (0, 0))
        screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT), (0, 0, 0))
        screen.draw.text(title,    center=(WIDTH//2, HEIGHT//2 - 70),
                         fontsize=68, color=title_col)
        screen.draw.text(subtitle, center=(WIDTH//2, HEIGHT//2 + 5),
                         fontsize=28, color=COL_TEXT)
        screen.draw.text("Tekrar oynamak için ENTER",
                         center=(WIDTH//2, HEIGHT//2 + 60),
                         fontsize=22, color=(160, 150, 200))
        screen.draw.text("Menüye dönmek için ESC",
                         center=(WIDTH//2, HEIGHT//2 + 92),
                         fontsize=20, color=(130, 120, 170))
game = Game()
def update(dt):
    game.update(dt)
def draw():
    screen.clear()
    game.draw(screen)
def on_mouse_move(pos):
    if game.state == STATE_MENU:
        mx, my = pos
        game.btn_start.check_hover(mx, my)
        game.btn_sound.check_hover(mx, my)
        game.btn_quit.check_hover(mx, my)
def on_mouse_down(pos):
    if game.state == STATE_MENU:
        mx, my = pos
        if game.btn_start.clicked(mx, my):
            game.start()
        elif game.btn_sound.clicked(mx, my):
            game.toggle_sound()
        elif game.btn_quit.clicked(mx, my):
            import sys; sys.exit()
def on_key_down(key):
    from pgzero.keyboard import keys
    if game.state == STATE_PLAYING:
        if key in (keys.UP, keys.W, keys.SPACE):
            game.hero.jump(game.sound_on)
        elif key == keys.ESCAPE:
            game.state = STATE_MENU
            game.stop_music()
    elif game.state in (STATE_WIN, STATE_LOSE):
        if key == keys.RETURN:
            game.start()
        elif key == keys.ESCAPE:
            game.state = STATE_MENU
            game.stop_music()
    elif game.state == STATE_MENU:
        if key == keys.RETURN:
            game.start()
        elif key == keys.ESCAPE:
            import sys; sys.exit()