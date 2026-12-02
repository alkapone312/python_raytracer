import pygame


class InputHandler:
    def __init__(self, width, height, on_save, on_toggle_render):
        self.width = width
        self.height = height
        self.on_save = on_save
        self.on_toggle_render = on_toggle_render
        self.pressed_keys = set()
        self.movement_keys = {
            pygame.K_w,
            pygame.K_a,
            pygame.K_s,
            pygame.K_d,
            pygame.K_SPACE,
            pygame.K_LCTRL,
            pygame.K_RCTRL,
        }
        self.window_focused = True
        self.mouse_look_active = False
        self.running = True
        self.save_button = pygame.Rect(12, height + 12, 132, 34)
        self.render_toggle_area = pygame.Rect(width - 112, height + 8, 104, 38)

    def process_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.WINDOWFOCUSGAINED:
                self.window_focused = True

            elif event.type == pygame.WINDOWFOCUSLOST:
                self.window_focused = False
                self.pressed_keys.clear()
                self._stop_mouse_look()

            elif event.type == pygame.KEYDOWN:
                if event.key in self.movement_keys:
                    self.pressed_keys.add(event.key)

                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key in (pygame.K_p, pygame.K_F12):
                    self.on_save()

            elif event.type == pygame.KEYUP:
                self.pressed_keys.discard(event.key)

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.save_button.collidepoint(event.pos):
                    self.on_save()
                elif self.render_toggle_area.collidepoint(event.pos):
                    self.on_toggle_render()
                elif event.pos[1] < self.height and self.window_focused:
                    self.mouse_look_active = True
                    pygame.event.set_grab(True)
                    pygame.mouse.set_visible(False)
                    pygame.mouse.get_rel()

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self._stop_mouse_look()

        return self.running

    def camera_input(self):
        keyboard_state = pygame.key.get_pressed()
        polled_keys = (
            {
                key
                for key in self.movement_keys
                if keyboard_state[key]
            }
            if self.window_focused
            else set()
        )
        keys = self.pressed_keys | polled_keys
        mouse_delta = (
            pygame.mouse.get_rel()
            if self.window_focused and self.mouse_look_active
            else (0, 0)
        )
        return keys, mouse_delta

    def _stop_mouse_look(self):
        self.mouse_look_active = False
        pygame.event.set_grab(False)
        pygame.mouse.set_visible(True)
        pygame.mouse.get_rel()
