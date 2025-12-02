import tkinter as tk

class GameObject:
    def __init__(self, canvas, item):
        self.canvas = canvas
        self.item = item

    def get_position(self):
        return self.canvas.coords(self.item)

    def move(self, x, y):
        self.canvas.move(self.item, x, y)

    def delete(self):
        self.canvas.delete(self.item)


class Ball(GameObject):
    def __init__(self, canvas, x, y, speed):
        self.radius = 10
        self.direction = [1, -1]
        self.speed = speed
        item = canvas.create_oval(
            x - self.radius, y - self.radius,
            x + self.radius, y + self.radius,
            fill='white'
        )
        super().__init__(canvas, item)

    def update(self):
        coords = self.get_position()
        width = self.canvas.winfo_width()
        if coords[0] <= 0 or coords[2] >= width:
            self.direction[0] *= -1
        if coords[1] <= 0:
            self.direction[1] *= -1
        self.move(self.direction[0] * self.speed, self.direction[1] * self.speed)

    def collide(self, game_objects, game):
        coords = self.get_position()
        x = (coords[0] + coords[2]) / 2
        if len(game_objects) > 1:
            self.direction[1] *= -1
        elif len(game_objects) == 1:
            obj = game_objects[0]
            obj_coords = obj.get_position()
            if x > obj_coords[2]:
                self.direction[0] = 1
            elif x < obj_coords[0]:
                self.direction[0] = -1
            else:
                self.direction[1] *= -1
        for obj in game_objects:
            if isinstance(obj, Brick):
                obj.hit()
                game.score += 10
                game.update_score()


class Paddle(GameObject):
    def __init__(self, canvas, x, y, width):
        self.width = width
        self.height = 10
        self.ball = None
        item = canvas.create_rectangle(
            x - self.width / 2, y - self.height / 2,
            x + self.width / 2, y + self.height / 2,
            fill="#7E416A"
        )
        super().__init__(canvas, item)

    def set_ball(self, ball):
        self.ball = ball

    def move(self, offset):
        coords = self.get_position()
        width = self.canvas.winfo_width()
        if 0 <= coords[0] + offset and coords[2] + offset <= width:
            super().move(offset, 0)
            if self.ball:
                self.ball.move(offset, 0)


class Brick(GameObject):
    COLORS = {1: "#EB92D2", 2: '#ED639E', 3: "#700644"}

    def __init__(self, canvas, x, y, hits):
        self.width = 75
        self.height = 20
        self.hits = hits
        color = Brick.COLORS[hits]
        item = canvas.create_rectangle(
            x - self.width / 2, y - self.height / 2,
            x + self.width / 2, y + self.height / 2,
            fill=color, tags='brick'
        )
        super().__init__(canvas, item)

    def hit(self):
        self.hits -= 1
        if self.hits <= 0:
            self.delete()
        else:
            self.canvas.itemconfig(self.item, fill=Brick.COLORS[self.hits])


class Game(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.width = 610
        self.height = 400
        self.canvas = tk.Canvas(self, bg="#FF0BB6", width=self.width, height=self.height)
        self.canvas.pack()
        self.pack()

        self.mode = None
        self.score = 0
        self.lives = 3
        self.items = {}

        self.draw_mode_menu()

    def draw_mode_menu(self):
        self.canvas.delete("all")
        self.canvas.create_text(305, 100, text="Select Mode", font=('Forte', 32))
        self.create_button(305, 180, "EASY", self.select_mode, "easy")
        self.create_button(305, 240, "HARD", self.select_mode, "hard")
        self.create_button(305, 300, "EXTREME", self.select_mode, "extreme")
        self.canvas.focus_set()

    def create_button(self, x, y, text, command, arg=None):
        rect = self.canvas.create_rectangle(x - 120, y - 30, x + 120, y + 30, fill="#783A62", outline="white")
        label = self.canvas.create_text(x, y, text=text, font=('Arial', 22), fill="white")
        self.canvas.tag_bind(rect, "<Button-1>", lambda e: command(arg))
        self.canvas.tag_bind(label, "<Button-1>", lambda e: command(arg))

    def select_mode(self, mode):
        self.mode = mode
        self.score = 0
        self.lives = 3
        self.canvas.delete("all")
        self.items = {}

        paddle_sizes = {"easy": 140, "hard": 100, "extreme": 70}
        ball_speeds = {"easy": 4, "hard": 6, "extreme": 8}
        self.paddle_width = paddle_sizes[mode]
        self.base_ball_speed = ball_speeds[mode]

        # Paddle & Ball
        self.paddle = Paddle(self.canvas, self.width / 2, 330, self.paddle_width)
        self.items[self.paddle.item] = self.paddle
        self.ball = Ball(self.canvas, self.width / 2, 310, self.base_ball_speed)
        self.paddle.set_ball(self.ball)

        # Bricks
        for x in range(5, self.width - 5, 75):
            self.add_brick(x + 37.5, 50, 3)
            self.add_brick(x + 37.5, 80, 2)
            self.add_brick(x + 37.5, 110, 1)

        # HUD
        self.score_text = self.canvas.create_text(520, 20, text=f"Score: {self.score}", font=('Arial', 16))
        self.lives_text = self.canvas.create_text(80, 20, text=f"Lives: {self.lives}", font=('Arial', 16))

        # Start message
        self.msg = self.canvas.create_text(305, 200, text="Press SPACE to start", font=('Forte', 24))
        self.canvas.bind('<space>', lambda e: self.start_game())

        self.canvas.bind('<Left>', lambda e: self.paddle.move(-10))
        self.canvas.bind('<Right>', lambda e: self.paddle.move(10))

    def add_brick(self, x, y, hits):
        b = Brick(self.canvas, x, y, hits)
        self.items[b.item] = b

    def update_score(self):
        self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")

    def start_game(self):
        self.canvas.delete(self.msg)
        self.paddle.ball = None
        self.game_loop()

    def game_loop(self):
        self.check_collisions()
        if len(self.canvas.find_withtag("brick")) == 0:
            self.show_end_message("You Win!")
            return
        if self.ball.get_position()[3] >= self.height:
            self.lives -= 1
            self.canvas.itemconfig(self.lives_text, text=f"Lives: {self.lives}")
            if self.lives < 0:
                self.show_end_message("Game Over")
                return
            else:
                self.reset_ball()
                return
        self.ball.update()
        self.after(30, self.game_loop)

    def reset_ball(self):
        self.ball.delete()
        self.ball = Ball(self.canvas, self.width / 2, 310, self.base_ball_speed)
        self.paddle.set_ball(self.ball)

    def check_collisions(self):
        coords = self.ball.get_position()
        objs = [self.items[i] for i in self.canvas.find_overlapping(*coords) if i in self.items]
        self.ball.collide(objs, self)

    def show_end_message(self, text):
        self.canvas.delete("all")
        self.canvas.create_text(305, 150, text=f"{text}\nScore: {self.score}", font=('Forte', 32))
        # Buttons
        self.create_button(200, 250, "Restart", self.select_mode, self.mode)
        self.create_button(410, 250, "Menu", lambda _: self.draw_mode_menu())

if __name__ == '__main__':
    root = tk.Tk()
    root.title("Break those Bricks!")
    game = Game(root)
    game.mainloop()
