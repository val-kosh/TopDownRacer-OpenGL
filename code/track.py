TILE_SIZE = 64  # мировой размер тайла в пикселях (совпадает со спрайтом)


class Track:
    def __init__(self, name, grid):
        self.name = name
        self.grid = grid
        self.height = len(grid)
        self.width = len(grid[0]) if grid else 0

        # Ищем стартовую клетку 'S', запоминаем её центр
        self.start_pos = (TILE_SIZE / 2, TILE_SIZE / 2)
        for y, row in enumerate(grid):
            for x, ch in enumerate(row):
                if ch == 'S':
                    self.start_pos = ((x + 0.5) * TILE_SIZE,
                                      (y + 0.5) * TILE_SIZE)
                    break

    def get_tile(self, wx, wy):
        """Мировая точка → символ клетки. Вне карты — земля."""
        tx = int(wx // TILE_SIZE)
        ty = int(wy // TILE_SIZE)
        if 0 <= ty < self.height and 0 <= tx < self.width:
            return self.grid[ty][tx]
        return '.'

    def is_track(self, wx, wy):
        return self.get_tile(wx, wy) in ('#', 'S')

    @classmethod
    def load(cls, path):
        with open(path) as f:
            lines = [l.rstrip('\n') for l in f]
        lines = [l for l in lines if l.strip()]
        name = lines[0]
        grid = lines[1:]
        width = max(len(r) for r in grid)
        grid = [r.ljust(width, '.') for r in grid]
        return cls(name, grid)