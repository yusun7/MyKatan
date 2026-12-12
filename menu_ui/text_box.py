import pygame

# —— 文本框样式 ——
TEXT_BOX_COLOR = (255, 253, 245)
TEXT_BOX_BORDER_COLOR = (150, 120, 80)
TEXT_BOX_ACTIVE_BORDER_COLOR = (184, 124, 20)
TEXT_BOX_TEXT_COLOR = (50, 40, 30)
TEXT_BOX_BLINK_FRAMES = 30      # 光标闪烁周期（帧，60fps 下约 0.5 秒）
TEXT_BOX_PADDING_X = 10
TEXT_BOX_PADDING_Y = 6

class TextBox:
    """一个简单的单行文本框（pygame 本身没有输入框控件）"""
    def __init__(self, font: pygame.font.Font, rect: pygame.Rect, text: str = "",
                 max_length: int = 24):
        self.font = font
        self.rect = pygame.Rect(rect)
        self.text = text
        self.max_length = max_length
        self.cursor = len(text)        # 光标插在 text[self.cursor] 之前
        self.active = False
        self.frame = 0
        self.show_cursor = True

    def setText(self, text: str):
        self.text = text
        self.cursor = len(text)

    def getText(self) -> str:
        return self.text

    def setActive(self, active: bool):
        self.active = active
        self.frame = 0
        self.show_cursor = True

    def update(self):
        """每帧调用一次，用来做光标闪烁"""
        if not self.active:
            return

        self.frame += 1
        if self.frame >= TEXT_BOX_BLINK_FRAMES:
            self.frame = 0
            self.show_cursor = not self.show_cursor

    def handleEvent(self, event: pygame.event.Event) -> bool:
        """处理键盘/文本输入事件，返回是否消费了这个事件"""
        if not self.active:
            return False

        if event.type == pygame.TEXTINPUT:
            self._insertText(event.text)
            return True

        if event.type != pygame.KEYDOWN:
            return False

        if event.key == pygame.K_BACKSPACE:
            if self.cursor > 0:
                self.text = self.text[:self.cursor - 1] + self.text[self.cursor:]
                self.cursor -= 1
        elif event.key == pygame.K_DELETE:
            self.text = self.text[:self.cursor] + self.text[self.cursor + 1:]
        elif event.key == pygame.K_LEFT:
            self.cursor = max(0, self.cursor - 1)
        elif event.key == pygame.K_RIGHT:
            self.cursor = min(len(self.text), self.cursor + 1)
        elif event.key == pygame.K_HOME:
            self.cursor = 0
        elif event.key == pygame.K_END:
            self.cursor = len(self.text)
        else:
            return False

        self.show_cursor = True
        self.frame = 0
        return True

    def render(self, screen: pygame.Surface):
        """把输入框画到 screen 上"""
        pygame.draw.rect(screen, TEXT_BOX_COLOR, self.rect, border_radius=6)
        pygame.draw.rect(
            screen,
            TEXT_BOX_ACTIVE_BORDER_COLOR if self.active else TEXT_BOX_BORDER_COLOR,
            self.rect, width=2, border_radius=6,
        )

        inner_rect = self.rect.inflate(-TEXT_BOX_PADDING_X * 2, -TEXT_BOX_PADDING_Y * 2)

        # 超出输入框的文字直接裁掉
        screen.set_clip(inner_rect)
        text_img = self.font.render(self.text, True, TEXT_BOX_TEXT_COLOR)
        text_rect = text_img.get_rect(midleft=(inner_rect.left, inner_rect.centery))
        screen.blit(text_img, text_rect)

        if self.active and self.show_cursor:
            caret_x = inner_rect.left + self.font.size(self.text[:self.cursor])[0]
            pygame.draw.line(
                screen, TEXT_BOX_TEXT_COLOR,
                (caret_x, inner_rect.top + 2), (caret_x, inner_rect.bottom - 2), 2,
            )
        screen.set_clip(None)

    def _insertText(self, text: str):
        text = "".join(ch for ch in text if ch.isprintable())
        room = self.max_length - len(self.text)
        if room <= 0:
            return

        text = text[:room]
        self.text = self.text[:self.cursor] + text + self.text[self.cursor:]
        self.cursor += len(text)
