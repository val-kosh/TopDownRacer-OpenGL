import pygame
from OpenGL.GL import *


def _tobytes(surface):
    """pygame 2.x: tobytes; старые версии: tostring."""
    try:
        return pygame.image.tobytes(surface, "RGBA", True)
    except AttributeError:
        return pygame.image.tostring(surface, "RGBA", True)


class Renderer:
    def __init__(self, screen_w, screen_h):
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.textures = {}       # name -> (tex_id, w, h)
        self.text_cache = {}     # (text, size, color) -> (tex_id, w, h)
        self.font_cache = {}     # size -> pygame.font.Font

        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    def load_texture(self, name, path):
        surf = pygame.image.load(path).convert_alpha()
        w, h = surf.get_size()
        data = _tobytes(surf)
        tex = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0,
                     GL_RGBA, GL_UNSIGNED_BYTE, data)
        self.textures[name] = (tex, w, h)

    def draw_quad(self, tex_name, x, y, size, angle_deg=0.0, color=(1, 1, 1, 1)):
        """Квадратный спрайт по центру (x,y), поворот вокруг Z."""
        tex, w, h = self.textures[tex_name]
        glBindTexture(GL_TEXTURE_2D, tex)
        glColor4f(*color)
        glPushMatrix()
        glTranslatef(x, y, 0)
        glRotatef(angle_deg, 0, 0, 1)
        glBegin(GL_QUADS)
        glTexCoord2f(0, 0); glVertex2f(-size / 2, -size / 2)
        glTexCoord2f(1, 0); glVertex2f( size / 2, -size / 2)
        glTexCoord2f(1, 1); glVertex2f( size / 2,  size / 2)
        glTexCoord2f(0, 1); glVertex2f(-size / 2,  size / 2)
        glEnd()
        glPopMatrix()

    def _get_font(self, size):
        if size not in self.font_cache:
            self.font_cache[size] = pygame.font.Font(None, size)
        return self.font_cache[size]

    def draw_text(self, text, x, y_from_top, size=28, color=(255, 255, 255)):
        """Текст в экранных координатах: (x, y_from_top) — верхний левый угол."""
        key = (text, size, color)
        if len(self.text_cache) > 200:
            for tid, _, _ in self.text_cache.values():
                glDeleteTextures([tid])
            self.text_cache.clear()

        if key not in self.text_cache:
            surf = self._get_font(size).render(text, True, color)
            w, h = surf.get_size()
            data = _tobytes(surf)
            tex = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, tex)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0,
                         GL_RGBA, GL_UNSIGNED_BYTE, data)
            self.text_cache[key] = (tex, w, h)

        tex, w, h = self.text_cache[key]
        # Экранная Y растёт вверх → конвертируем «от верха»
        sy = self.screen_h - y_from_top - h
        glBindTexture(GL_TEXTURE_2D, tex)
        glColor4f(1, 1, 1, 1)
        glBegin(GL_QUADS)
        glTexCoord2f(0, 0); glVertex2f(x, sy)
        glTexCoord2f(1, 0); glVertex2f(x + w, sy)
        glTexCoord2f(1, 1); glVertex2f(x + w, sy + h)
        glTexCoord2f(0, 1); glVertex2f(x, sy + h)
        glEnd()