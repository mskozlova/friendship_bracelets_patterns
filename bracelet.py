import random
from PIL import Image, ImageDraw

import constants as c
import util


class Thread:
    def __init__(self, colour):
        assert util.is_hex_colour(colour), f"Provided colour is not hex: {colour}"
        self.colour = colour
        
        
class Knot:
    def __init__(self, in_left, in_right, mode=0):
        self.in_left = in_left
        self.in_right = in_right
        if mode == 0:
            self.colour = in_left.colour
            self.direction = "left"
            self.out_left = in_left
            self.out_right = in_right
        elif mode == 1:
            self.colour = in_left.colour
            self.direction = "right"
            self.out_left = in_right
            self.out_right = in_left
        elif mode == 2:
            self.colour = in_right.colour
            self.direction = "left"
            self.out_left = in_right
            self.out_right = in_left
        elif mode == 3:
            self.colour = in_right.colour
            self.direction = "right"
            self.out_left = in_left
            self.out_right = in_right
        else:
            raise ValueError(f"Incorrect mode {mode}") 


class Bracelet:
    def __init__(self, colours):
        if len(colours) % 2 == 1:
            raise NotImplementedError("Provide even number of colours")
        if len(colours) < 4:
            raise NotImplementedError("Provide more than 3 colours")

        self.colours = colours
        self.input_threads = [Thread(c) for c in colours]
        self.width = len(self.input_threads)
        self.rows = []
        self.pattern_size = None
        
    def _get_current_threads(self):
        if len(self.rows) == 0:
            return self.input_threads
        
        threads = []
        for knot in self.rows[-1]:
            threads.append(knot.out_left)
            threads.append(knot.out_right)
        
        if len(self.rows) % 2 == 1:
            threads = threads[1:-1]
        else:
            threads = [self.rows[-2][0].out_left] + threads + [self.rows[-2][-1].out_right]
        return threads
        
    def _generate_mode(self):
        return random.randint(0, 3)
    
    def _generate_row_modes(self, row_length, is_symmetrical=False):
        if not is_symmetrical:
            return [self._generate_mode() for _ in range(row_length)]
        half_row = [self._generate_mode() for _ in range((row_length + 1) // 2)]
        reversed_half_row = half_row[:row_length // 2][::-1]
        symmetrical_half_row = [3 - mode for mode in reversed_half_row]
        return half_row + symmetrical_half_row
        
    def _generate_row(self, is_symmetrical=False):
        threads = self._get_current_threads()
        assert len(threads) % 2 == 0, f"Odd number of threads: {threads}"
        
        modes = self._generate_row_modes(len(threads) // 2, is_symmetrical)
        
        row = [Knot(left, right, mode) 
               for left, right, mode 
               in zip(threads[::2], threads[1::2], modes)]
            
        self.rows.append(row)
        
    def generate(self, n_rows=5, is_symmetrical=False):
        for _ in range(n_rows):
            self._generate_row(is_symmetrical)
        self.pattern_size = None
            
    def generate_repeated(self, pattern_size, n_repeats, is_symmetrical=False):
        assert pattern_size % 2 == 0, f"Can only generate even length patterns, got {pattern_size}"
        while True:
            self.rows = []
            self.generate(pattern_size, is_symmetrical)
            threads = self._get_current_threads()
            matches = True
            for t_input, t_cur in zip(self.input_threads, threads):
                if t_input.colour != t_cur.colour:
                    matches = False
                    break
            if matches:
                break
        self.rows = self.rows * n_repeats
        self.pattern_size = pattern_size
            
        
    def show_str(self):
        for i, row in enumerate(self.rows):
            if i % 2 == 1:
                print(" " * 4, end="")
            for knot in row:
                print(knot.colour, end=" ")
            print()
            
    def _drawable_rows(self):
        if self.pattern_size is not None:
            return self.rows[:self.pattern_size]
        return self.rows
            
    def _draw_final_look(self, img):
        draw = ImageDraw.Draw(img)
        for row_num, row in enumerate(self.rows):
            start_point = (c.IMG_CELL_WIDTH * row_num // 2, c.IMG_CELL_WIDTH // 2)
            if row_num % 2 == 1:
                start_point = (c.IMG_CELL_WIDTH * (row_num - 1) // 2 + c.IMG_CELL_WIDTH // 2, c.IMG_CELL_WIDTH)
            
            for knot in row[::-1]:
                draw.polygon(
                    [
                        start_point, util.add(start_point, (c.IMG_CELL_WIDTH // 2, -c.IMG_CELL_WIDTH // 2)), 
                        util.add(start_point, (c.IMG_CELL_WIDTH, 0)), util.add(start_point, (c.IMG_CELL_WIDTH // 2, c.IMG_CELL_WIDTH // 2))
                    ], 
                    fill=knot.colour, outline=c.OUTLINE_LIGHT
                )
                start_point = util.add(start_point, (0, c.IMG_CELL_WIDTH))
                
    
    def _draw_pattern_threads(self, img, from_height):
        draw = ImageDraw.Draw(img)

        for row_num, row in enumerate(self._drawable_rows()):
            start_point = (c.PATTERN_KNOT_GAP, from_height + 2 * c.PATTERN_KNOT_GAP * (row_num + 1))
            if row_num % 2 == 1:
                start_point = (0, from_height + 2 * c.PATTERN_KNOT_GAP * (row_num + 1))
                # draw thread that's right loose in this row
                util.draw_thread(
                    draw, start_point, 
                    length=2 * c.PATTERN_KNOT_GAP, 
                    width=c.PATTERN_KNOT_RADIUS // 2,
                    direction="right",
                    fill=self._drawable_rows()[row_num - 1][0].out_left.colour
                )
                start_point = util.add(start_point, (c.PATTERN_KNOT_GAP * 2, 0))
                
            for _, knot in enumerate(row):
                util.draw_thread(
                    draw, start_point, 
                    length=2 * c.PATTERN_KNOT_GAP, 
                    width=c.PATTERN_KNOT_RADIUS // 2,
                    direction="left",
                    fill=knot.in_left.colour
                )
                util.draw_thread(
                    draw, start_point, 
                    length=2 * c.PATTERN_KNOT_GAP, 
                    width=c.PATTERN_KNOT_RADIUS // 2,
                    direction="right",
                    fill=knot.in_right.colour
                )
                start_point = util.add(start_point, (c.PATTERN_KNOT_GAP * 2, 0))
            
            if row_num % 2 == 1:
                # draw thread that's left loose in this row
                util.draw_thread(
                    draw, start_point, 
                    length=2 * c.PATTERN_KNOT_GAP, 
                    width=c.PATTERN_KNOT_RADIUS // 2,
                    direction="left",
                    fill=self._drawable_rows()[row_num - 1][-1].out_right.colour
                )
    
    def _draw_pattern_knots(self, img, from_height):
        draw = ImageDraw.Draw(img)
        
        for row_num, row in enumerate(self._drawable_rows()):
            start_point = (c.PATTERN_KNOT_GAP, from_height + 2 * c.PATTERN_KNOT_GAP * (row_num + 1))
            if row_num % 2 == 1:
                start_point = (c.PATTERN_KNOT_GAP * 2, from_height + 2 * c.PATTERN_KNOT_GAP * (row_num + 1))
            for _, knot in enumerate(row):
                draw.circle(
                    start_point,
                    radius=c.PATTERN_KNOT_RADIUS,
                    fill=knot.colour,
                    outline=c.OUTLINE_DARK,
                    width=2
                )
                util.draw_arrow(
                    draw, start_point, c.PATTERN_KNOT_RADIUS, 
                    knot.direction, c.OUTLINE_LIGHT
                ) # TODO: adjust colour to background
                start_point = util.add(start_point, (c.PATTERN_KNOT_GAP * 2, 0))
    
    def show_img(self, include_pattern=False):
        if len(self.rows) == 0:
            print("Generate a bracelet first")
            return

        width = (len(self.rows) + 1) // 2 * c.IMG_CELL_WIDTH + (1 - len(self.rows) % 2) * c.IMG_CELL_WIDTH // 2
        init_height = len(self.rows[0]) * c.IMG_CELL_WIDTH
        
        if include_pattern:
            width = max(width, c.PATTERN_WIDTH)
            height = init_height + c.PATTERN_BLANK_SPACE * 2
            if self.pattern_size is not None:
                height += c.PATTERN_KNOT_GAP * 2 * self.pattern_size
            else:
                height += c.PATTERN_KNOT_GAP * 2 * len(self.rows)
        else:
            height = init_height
        
        img = Image.new("RGB", (width + c.IMG_SIZE_ADD, height + c.IMG_SIZE_ADD), color="white")
        
        self._draw_final_look(img)
        if include_pattern:
            self._draw_pattern_threads(img, from_height=init_height+c.PATTERN_BLANK_SPACE)
            self._draw_pattern_knots(img, from_height=init_height+c.PATTERN_BLANK_SPACE)
        
        return img