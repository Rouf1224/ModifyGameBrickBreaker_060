import tkinter as tk

# --- Kelas Dasar ---

class GameObject(object):
    """Kelas dasar untuk semua objek dalam game."""
    def __init__(self, canvas, item):
        self.canvas = canvas
        self.item = item
    
    def get_position(self):
        return self.canvas.coords(self.item)
    
    def move(self, x, y):
        self.canvas.move(self.item, x, y)
    
    def delete(self):
        self.canvas.delete(self.item)

# --- Kelas Bata (MODIFIKASI) ---

class Brick(GameObject):
    """Mewakili bata yang harus dihancurkan."""
    COLORS = {1: '#4535AA', 2: '#ED639E', 3: '#8FE1A2'}
    # MODIFIKASI: Menambahkan poin untuk setiap jenis bata
    POINTS = {1: 10, 2: 20, 3: 30} 

    def __init__(self, canvas, x, y, hits):
        self.width = 75
        self.height = 20
        self.hits = hits
        self.initial_hits = hits # Menyimpan hit awal untuk lookup skor
        color = Brick.COLORS[hits]
        item = canvas.create_rectangle(x - self.width / 2, y - self.height / 2, x + self.width / 2, y + self.height / 2, fill=color, tags='brick')
        super(Brick, self).__init__(canvas, item)
    
    def hit(self):
        """Menangani pukulan pada bata."""
        self.hits -= 1
        if self.hits == 0:
            self.delete()
            # Mengembalikan skor bata yang hancur
            return Brick.POINTS.get(self.initial_hits, 0) 
        else:
            self.canvas.itemconfig(self.item, fill=Brick.COLORS[self.hits])
            return 0 # Belum hancur, skor 0

# --- Kelas Bola (MODIFIKASI) ---

class Ball(GameObject):
    """Mewakili bola yang bergerak dan memantul."""
    def __init__(self, canvas, x, y):
        self.radius = 10
        self.direction = [1, -1]
        self.speed = 5
        item = canvas.create_oval(x-self.radius, y-self.radius, x+self.radius, y+self.radius, fill='white')
        super(Ball, self).__init__(canvas, item)
        
    def update(self):
        coords = self.get_position()
        width = self.canvas.winfo_width()
        
        # Pantulan dinding horizontal
        if coords[0] <= 0 or coords[2] >= width:
            self.direction[0] *= -1
        # Pantulan dinding atas
        if coords[1] <= 0:
            self.direction[1] *= -1
            
        x = self.direction[0] * self.speed
        y = self.direction[1] * self.speed
        self.move(x, y)

    # MODIFIKASI: Menambahkan game_instance untuk pembaruan skor
    def collide(self, game_objects, game_instance=None): 
        coords = self.get_position()
        x = (coords[0] + coords[2]) * 0.5

        # Logika pantulan dari objek (termasuk paddle)
        if len(game_objects) > 1:
            self.direction[1] *= -1
        elif len(game_objects) == 1:
            game_object = game_objects[0]
            obj_coords = game_object.get_position()
            
            # Pantulan horizontal dari samping objek
            if x > obj_coords[2]:
                self.direction[0] = 1
            elif x < obj_coords[0]:
                self.direction[0] = -1
            # Pantulan vertikal dari atas/bawah objek
            else:
                self.direction[1] *= -1

        # Pemrosesan Pukulan Bata dan Pembaruan Skor
        for game_object in game_objects:
            if isinstance(game_object, Brick):
                score = game_object.hit()
                if score > 0 and game_instance is not None:
                    # MODIFIKASI: Tambahkan skor dan perbarui tampilan
                    game_instance.score += score
                    game_instance.update_score_text()

# --- Kelas Paddle ---

class Paddle(GameObject):
    """Mewakili tongkat yang dikendalikan pemain."""
    def __init__(self, canvas, x, y):
        self.width = 80
        self.height = 10
        self.ball = None
        item = canvas.create_rectangle(x - self.width / 2, y - self.height / 2, x + self.width / 2, y + self.height / 2, fill='#FFB643')
        super(Paddle, self).__init__(canvas, item)
    
    def set_ball(self, ball):
        self.ball = ball

    def move(self, offset):
        coords = self.get_position()
        width = self.canvas.winfo_width()
        if coords[0] + offset >= 0 and coords[2] + offset <= width:
            super(Paddle, self).move(offset, 0)
            if self.ball is not None:
                self.ball.move(offset, 0)

# --- Kelas Game (MODIFIKASI) ---

class Game(tk.Frame):
    """Kelas utama yang mengatur logika permainan."""
    def __init__(self, master):
        super(Game, self).__init__(master)
        self.lives = 3
        self.score = 0 # MODIFIKASI: Inisialisasi skor
        self.width = 610
        self.height = 400
        self.canvas = tk.Canvas(self, bg='#D6D1F5', width=self.width, height=self.height,)
        self.canvas.pack()
        self.pack()
        
        self.items = {}
        self.ball = None
        self.paddle = Paddle(self.canvas, self.width/2, 326)
        self.items[self.paddle.item] = self.paddle
        
        # Menambahkan bata dengan kapasitas hit berbeda
        for x in range(5, self.width - 5, 75):
            self.add_brick(x + 37.5, 50, 3) # 3 hits
            self.add_brick(x + 37.5, 70, 2) # 2 hits
            self.add_brick(x + 37.5, 90, 1) # 1 hit
            
        self.hud = None        # Untuk display Lives
        self.hud_score = None  # MODIFIKASI: Untuk display Score
        
        self.setup_game()
        self.canvas.focus_set()
        self.canvas.bind('<Left>', lambda _: self.paddle.move(-10))
        self.canvas.bind('<Right>', lambda _: self.paddle.move(10))

    def setup_game(self):
        """Menyiapkan bola, paddle, dan teks awal."""
        self.add_ball()
        self.update_lives_text()
        self.update_score_text() # MODIFIKASI: Tampilkan skor
        self.text = self.draw_text(300, 200, 'Press Space to start')
        self.canvas.bind('<space>', lambda _: self.start_game())

    def add_ball(self):
        if self.ball is not None:
            self.ball.delete()
        paddle_coords = self.paddle.get_position()
        x = (paddle_coords[0] + paddle_coords[2]) * 0.5
        self.ball = Ball(self.canvas, x, 310)
        self.paddle.set_ball(self.ball)
    
    def add_brick(self, x, y, hits):
        brick = Brick(self.canvas, x, y, hits)
        self.items[brick.item] = brick
        
    def draw_text(self, x, y, text, size='40'):
        font = ('Forte', size)
        return self.canvas.create_text(x, y, text=text, font=font)

    def update_lives_text(self):
        """Memperbarui teks jumlah nyawa (Lives)."""
        text = 'Lives: %s' % self.lives
        if self.hud is None:
            self.hud = self.draw_text(50, 20, text, 15)
        else:
            self.canvas.itemconfig(self.hud, text=text)

    # MODIFIKASI: Metode baru untuk memperbarui teks skor
    def update_score_text(self): 
        """Memperbarui teks skor."""
        text = 'Score: %s' % self.score
        if self.hud_score is None:
            self.hud_score = self.draw_text(self.width - 70, 20, text, 15)
        else:
            self.canvas.itemconfig(self.hud_score, text=text)

    def start_game(self):
        self.canvas.unbind('<space>')
        self.canvas.delete(self.text)
        self.paddle.ball = None
        # Mengatur ulang kecepatan bola saat memulai permainan/nyawa baru
        self.ball.speed = 5 
        self.game_loop()

    def game_loop(self):
        self.check_collisions()
        
        # Logika Kemenangan
        num_bricks = len(self.canvas.find_withtag('brick'))
        if num_bricks == 0:
            self.ball.speed = None
            self.draw_text(300, 200, 'You win! Score: %s' % self.score)
        
        # Logika Kehilangan Nyawa/Game Over
        elif self.ball.get_position()[3] >= self.height:
            self.ball.speed = None
            self.lives -= 1
            if self.lives < 0:
                self.draw_text(300, 200, 'You Lose! Score: %s' % self.score)
            else:
                self.after(1000, self.setup_game)
        
        # Lanjutkan permainan
        else:
            self.ball.update()
            self.after(50, self.game_loop)

    def check_collisions(self):
        ball_coords = self.ball.get_position()
        items = self.canvas.find_overlapping(*ball_coords)
        objects = [self.items[x] for x in items if x in self.items]
        
        # MODIFIKASI: Peningkatan Kecepatan Bola pada Pantulan Paddle
        is_paddle_hit = any(isinstance(obj, Paddle) for obj in objects)
        # Cek apakah bola bergerak ke bawah dan mengenai paddle
        if is_paddle_hit and self.ball.direction[1] > 0:
            self.ball.speed = min(self.ball.speed * 1.05, 15) # Tingkatkan 5%, batas maks 15

        # Panggil fungsi collide, sekarang juga memproses pembaruan skor di Ball
        self.ball.collide(objects, self) 

        # Hapus bata yang hancur dari dictionary self.items
        items_to_delete = []
        for x, obj in self.items.items():
            if isinstance(obj, Brick) and obj.hits == 0:
                items_to_delete.append(x)
        
        for x in items_to_delete:
            del self.items[x]

if __name__ == '__main__':
    root = tk.Tk()
    root.title('Break those Bricks! (Modified)')
    game = Game(root)
    game.mainloop()