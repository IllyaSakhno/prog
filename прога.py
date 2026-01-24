import pygame, random, math

# ---------------- INITIALIZATION ----------------
pygame.init()
WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Vector Survivor")
clock = pygame.time.Clock()

font = pygame.font.SysFont("consolas", 20)
big = pygame.font.SysFont("consolas", 40)
small = pygame.font.SysFont("consolas", 16)

# ---------------- COLORS ----------------
BG = (10, 10, 25)
CYAN = (0, 255, 200)
WHITE = (230, 230, 230)
RED = (255, 80, 80)
BLUE = (0, 180, 255)
GRAY = (50, 50, 70)
GOLD = (255, 215, 0)
ORANGE = (255, 160, 60)
PURPLE = (180, 80, 255)
YELLOW = (255, 255, 100)
GREEN = (0, 200, 0)
LIGHTBLUE = (100, 180, 255)
PINK = (255, 100, 200)
TURQUOISE = (0, 200, 200)
SILVER = (180,180,180)

# ---------------- STATES ----------------
MENU, GAME, UPGRADE, SKINS, ENEMIES = "menu", "game", "upgrade", "skins", "enemies"
state = MENU

# ---------------- DATA ----------------
SKIN_DATA = {"NEON": CYAN, "PHANTOM": (150, 0, 255), "EMERALD": (50, 255, 50), "GOLDEN": GOLD, "RUBY": (255, 50, 50)}

ENEMY_DB = {
    "Chaser": {"color": RED, "hp": 3, "spd": 1.5, "rad": 18, "desc": "Standard hunter."},
    "Fast": {"color": ORANGE, "hp": 2, "spd": 2.7, "rad": 12, "desc": "Small and agile."},
    "Tank": {"color": PURPLE, "hp": 12, "spd": 0.7, "rad": 35, "desc": "Huge and heavy."},
    "Zigzag": {"color": (255,120,120), "hp": 4, "spd": 1.4, "rad": 20, "desc": "Unpredictable."},
    "Dasher": {"color": (255,200,80), "hp": 5, "spd": 1.2, "rad": 22, "desc": "Strong lunges."},
    "Swarm": {"color": YELLOW, "hp": 1, "spd": 2.1, "rad": 8, "desc": "Tiny and fast."},
    "Slower": {"color": LIGHTBLUE, "hp": 4, "spd": 1.2, "rad": 20, "desc": "Slows you on touch.", "effect": "slow"},
    "Poison": {"color": GREEN, "hp": 3, "spd": 1.5, "rad": 18, "desc": "Poisons over time.", "effect": "poison"},
    "Splitter": {"color": PINK, "hp": 4, "spd": 1.5, "rad": 16, "desc": "Splits on death.", "effect": "split"},
    "Jumper": {"color": TURQUOISE, "hp": 5, "spd": 1.0, "rad": 18, "desc": "Jumps quickly towards player.", "effect": "jump"},
    "Shielded": {"color": SILVER, "hp": 8, "spd": 0.9, "rad": 25, "desc": "Reduces damage taken.", "effect": "shield"}
}

current_skin = "NEON"
selected_enemy = None

# ---------------- UTILS ----------------
def get_angle(pos1,pos2):
    return math.atan2(pos2.y-pos1.y,pos2.x-pos1.x)

def button(rect,text,clicked,color=GRAY):
    mouse = pygame.mouse.get_pos()
    hover = rect.collidepoint(mouse)
    pygame.draw.rect(screen, tuple(min(c+40,255) for c in color) if hover else color, rect, border_radius=6)
    t = font.render(text, True, WHITE)
    screen.blit(t, t.get_rect(center=rect.center))
    return clicked and hover

# ---------------- CLASSES ----------------
class Player:
    def __init__(self): self.reset()
    def reset(self):
        self.pos = pygame.Vector2(WIDTH//2,HEIGHT//2)
        self.radius = 22
        self.speed,self.max_hp = 4.0,10
        self.hp,self.damage,self.cd = 10,1,350
        self.last,self.attacking,self.start,self.atk_angle = 0,False,0,0
        self.slow_timer,self.poison_timer = 0,0
    def move(self):
        k = pygame.key.get_pressed()
        d = pygame.Vector2(k[pygame.K_d]-k[pygame.K_a],k[pygame.K_s]-k[pygame.K_w])
        if d.length()>0:d.normalize_ip()
        speed=self.speed
        if pygame.time.get_ticks()<self.slow_timer:speed*=0.7
        self.pos+=d*speed
        self.pos.x = max(self.radius,min(WIDTH-self.radius,self.pos.x))
        self.pos.y = max(self.radius,min(HEIGHT-self.radius,self.pos.y))
    def attack(self):
        now=pygame.time.get_ticks()
        if now-self.last>self.cd:
            self.last,self.attacking,self.start=now,True,now
            self.atk_angle=get_angle(self.pos,pygame.Vector2(pygame.mouse.get_pos()))
    def update_attack(self):
        if self.attacking and pygame.time.get_ticks()-self.start>150:self.attacking=False
    def update_debuffs(self,dt):
        if pygame.time.get_ticks()<self.poison_timer:self.hp-=0.02*dt
    def hit(self,target):
        if not self.attacking:return False
        if self.pos.distance_to(target.pos)>120:return False
        en_angle=get_angle(self.pos,target.pos)
        diff=(en_angle-self.atk_angle+math.pi*3)%(math.pi*2)-math.pi
        return abs(diff)<1.0
    def draw(self,color):
        # дебаф кольори
        outline=WHITE
        if pygame.time.get_ticks()<self.slow_timer:outline=LIGHTBLUE
        elif pygame.time.get_ticks()<self.poison_timer:outline=GREEN
        pygame.draw.circle(screen,color,self.pos,self.radius)
        pygame.draw.circle(screen,outline,self.pos,self.radius,3)
        if self.attacking:
            rect=pygame.Rect(self.pos.x-110,self.pos.y-110,220,220)
            pygame.draw.arc(screen,color,rect,-self.atk_angle-1.0,-self.atk_angle+1.0,10)

class Enemy:
    def __init__(self,kind,wave_num):
        self.kind=kind
        self.pos=pygame.Vector2(random.choice([-50,WIDTH+50]),random.randint(0,HEIGHT))
        data=ENEMY_DB[kind]
        mult=1+(wave_num-1)*0.12
        spd_mult=1+(wave_num-1)*0.02
        self.hp=data["hp"]*mult
        self.speed=data["spd"]*spd_mult
        self.radius=data["rad"]
        self.color=data["color"]
        self.damage_power=0.05*mult
        self.effect=data.get("effect",None)
        self.last_jump=pygame.time.get_ticks()
    def update(self,target):
        if self.effect=="jump" and pygame.time.get_ticks()-self.last_jump>2000:
            self.pos+=(target-self.pos).normalize()*40
            self.last_jump=pygame.time.get_ticks()
        else:
            d=(target-self.pos)
            if d.length()>0:d.normalize_ip()
            self.pos+=d*self.speed
    def draw(self):
        pygame.draw.circle(screen,self.color,self.pos,self.radius)
        pygame.draw.circle(screen,(0,0,0),self.pos,self.radius,1)

class Boss:
    def __init__(self,wave_num):
        self.pos=pygame.Vector2(WIDTH//2,-100)
        self.max_hp=60+(wave_num*15)
        self.hp=self.max_hp
        self.speed=0.9+(wave_num*0.04)
        self.radius=70
        self.last_spawn=pygame.time.get_ticks()
    def update(self,target,enemies,wave):
        d=(target-self.pos)
        if d.length()>0:d.normalize_ip()
        self.pos+=d*self.speed
        # спавн 2-5 ворогів
        if pygame.time.get_ticks()-self.last_spawn>3000:
            self.last_spawn=pygame.time.get_ticks()
            for _ in range(random.randint(2,5)):
                enemies.append(Enemy(random.choice(list(ENEMY_DB.keys())),wave))
    def draw(self):
        pygame.draw.circle(screen,(150,0,0),self.pos,self.radius)
        pygame.draw.rect(screen,RED,(self.pos.x-50,self.pos.y-95,(self.hp/self.max_hp)*100,12))

# ---------------- MAIN ----------------
player=Player()
enemies,boss,wave,spawned,spawn_timer=[],None,1,0,0
upgrade_opts=[]

running=True
while running:
    dt=clock.tick(60)
    clicked=False
    screen.fill(BG)
    for e in pygame.event.get():
        if e.type==pygame.QUIT:running=False
        if e.type==pygame.MOUSEBUTTONDOWN and e.button==1:clicked=True

    if state==MENU:
        screen.blit(big.render("NEON SURVIVOR",True,CYAN),(310,100))
        if button(pygame.Rect(350,220,200,50),"PLAY",clicked):
            state=GAME;player.reset();wave,spawned=1,0;enemies,boss=[],None
        if button(pygame.Rect(350,300,200,50),"SKINS",clicked):state=SKINS
        if button(pygame.Rect(350,380,200,50),"ENEMIES",clicked):state=ENEMIES

    elif state==SKINS:
        y=120
        for name,col in SKIN_DATA.items():
            if button(pygame.Rect(350,y,200,45),name,clicked,col):current_skin=name
            y+=55
        if button(pygame.Rect(350,500,200,50),"BACK",clicked):state=MENU

    elif state==ENEMIES:
        y=130
        for name in ENEMY_DB:
            if button(pygame.Rect(100,y,200,45),name,clicked,ENEMY_DB[name]["color"]):selected_enemy=name
            y+=60
        pygame.draw.rect(screen,GRAY,(450,130,350,320),border_radius=10)
        if selected_enemy:
            d=ENEMY_DB[selected_enemy]
            screen.blit(font.render(selected_enemy,True,d["color"]),(470,150))
            screen.blit(small.render(f"SIZE: {d['rad']} | HP: {d['hp']}",True,WHITE),(470,200))
            pygame.draw.circle(screen,d["color"],(625,350),d["rad"])
        if button(pygame.Rect(350,520,200,50),"BACK",clicked):state=MENU

    elif state==GAME:
        if clicked:player.attack()
        player.move();player.update_attack();player.update_debuffs(dt)

        if wave%5==0 and boss is None and spawned==0:boss=Boss(wave)

        max_spawn=wave*5
        spawn_timer+=dt
        if spawned<max_spawn and wave%5!=0 and spawn_timer>700:
            spawn_timer=0;spawned+=1
            enemies.append(Enemy(random.choice(list(ENEMY_DB.keys())),wave))

        for en in enemies[:]:
            en.update(player.pos);en.draw()
            if player.hit(en):
                dmg=player.damage*0.75 if en.effect=="shield" else player.damage
                en.hp-=dmg
                if en.hp<=0:
                    if en.effect=="split":
                        for _ in range(2):enemies.append(Enemy(random.choice(list(ENEMY_DB.keys())),wave))
                    enemies.remove(en)
            elif en.pos.distance_to(player.pos)<(player.radius+en.radius):
                if en.effect=="slow":player.slow_timer=pygame.time.get_ticks()+1500
                elif en.effect=="poison":player.poison_timer=pygame.time.get_ticks()+3000
                player.hp-=en.damage_power

        if boss:
            boss.update(player.pos,enemies,wave)
            boss.draw()
            if player.hit(boss):
                boss.hp-=player.damage
            if boss.hp<=0:boss=None;spawned=max_spawn
            elif boss.pos.distance_to(player.pos)<(boss.radius+player.radius):
                if random.random()<0.3:player.slow_timer=pygame.time.get_ticks()+1500
                elif random.random()<0.3:player.poison_timer=pygame.time.get_ticks()+3000
                player.hp-=0.15

        # Малюємо HP-панель
        pygame.draw.rect(screen,GRAY,(20,50,200,15))
        hp_ratio = player.hp / player.max_hp
        pygame.draw.rect(screen,RED,(20,50,200*hp_ratio,15))

        player.draw(SKIN_DATA[current_skin])
        screen.blit(font.render(f"WAVE: {wave} | HP: {int(player.hp)}",True,WHITE),(20,15))

        # Перевірка на завершення хвилі
        if not enemies and spawned>=max_spawn and boss is None:
            state=UPGRADE
            upgrade_opts=random.sample([
                {"n":"DAMAGE +1","t":"d"},{"n":"SPEED +1","t":"s"},
                {"n":"HEAL +3","t":"l"},{"n":"MAX HP +5","t":"h"}
            ],3)

        if player.hp<=0:state=MENU

    elif state==UPGRADE:
        screen.blit(big.render("LEVEL UP!",True,GOLD),(350,120))
        y=230
        for o in upgrade_opts:
            if button(pygame.Rect(300,y,300,50),o["n"],clicked,BLUE):
                if o["t"]=="d":player.damage+=1
                elif o["t"]=="s":player.speed+=1.0
                elif o["t"]=="l":player.hp=min(player.max_hp,player.hp+3)
                elif o["t"]=="h":player.max_hp+=5;player.hp+=3
                print("UPGRADE:",o["n"],"Damage:",player.damage,"Speed:",player.speed,"Max HP:",player.max_hp,"HP:",player.hp)
                # після вибору апгрейду збільшуємо хвилю і скидаємо спавн
                wave+=1
                spawned=0
                state=GAME
                enemies=[]
                boss=None
            y+=75

    pygame.display.flip()
pygame.quit()
