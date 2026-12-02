import pygame


PANEL_HEIGHT = 76


class PygameDisplay:
    def __init__(self, width, height, output_path):
        self.width = width
        self.height = height
        self.output_path = output_path
        self.window = pygame.display.set_mode((width, height + PANEL_HEIGHT))
        self.font = pygame.font.Font(None, 22)
        self.small_font = pygame.font.Font(None, 18)
        self.save_button = pygame.Rect(12, height + 12, 132, 34)
        self.render_toggle_area = pygame.Rect(width - 112, height + 8, 104, 38)
        self.render_checkbox = pygame.Rect(width - 104, height + 17, 20, 20)
        self.frame_surface = self.make_frame_surface(bytes(width * height * 4))

    def make_frame_surface(self, frame):
        surface = pygame.image.frombuffer(
            frame,
            (self.width, self.height),
            "RGBA",
        )
        return pygame.transform.flip(surface, False, True)

    def draw(self, frame_surface, status, render_enabled):
        self.window.fill((24, 26, 30))
        self.window.blit(frame_surface, (0, 0))

        pygame.draw.rect(
            self.window,
            (35, 38, 44),
            (0, self.height, self.width, PANEL_HEIGHT),
        )
        pygame.draw.rect(
            self.window,
            (75, 112, 165),
            self.save_button,
            border_radius=5,
        )
        button_text = self.font.render("Save PNG  [P]", True, (255, 255, 255))
        self.window.blit(
            button_text,
            (self.save_button.x + 10, self.save_button.y + 8),
        )

        status_text = self.small_font.render(
            status[:26],
            True,
            (225, 228, 232),
        )
        self.window.blit(status_text, (156, self.height + 10))

        checkbox_color = (
            (90, 160, 110) if render_enabled else (95, 99, 108)
        )
        pygame.draw.rect(
            self.window,
            (48, 52, 60),
            self.render_toggle_area,
            border_radius=5,
        )
        pygame.draw.rect(
            self.window,
            checkbox_color,
            self.render_checkbox,
            border_radius=3,
        )

        if render_enabled:
            pygame.draw.line(
                self.window,
                (255, 255, 255),
                (self.render_checkbox.x + 4, self.render_checkbox.y + 10),
                (self.render_checkbox.x + 8, self.render_checkbox.y + 15),
                2,
            )
            pygame.draw.line(
                self.window,
                (255, 255, 255),
                (self.render_checkbox.x + 8, self.render_checkbox.y + 15),
                (self.render_checkbox.x + 16, self.render_checkbox.y + 5),
                2,
            )

        checkbox_label = self.small_font.render(
            "Render",
            True,
            (235, 238, 242),
        )
        self.window.blit(
            checkbox_label,
            (self.render_checkbox.right + 5, self.render_checkbox.y + 2),
        )
        pygame.display.flip()
